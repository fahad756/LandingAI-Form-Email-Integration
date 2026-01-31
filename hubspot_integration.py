import os
import requests
import logging
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

# Get the HubSpot API token from the environment
HUBSPOT_API_KEY = os.getenv("HUBSPOT_API_KEY")

# Mapping for the 'interest' field to HubSpot's 'service_category'
SERVICE_CATEGORY_MAP = {
    "Solar & Battery": "Solar & Battery",
    "Solar": "Solar Only",
    "Battery": "Battery Only"
}

def create_deal_for_contact(customer_data: dict):
    """
    Finds a contact by email using the Search API, checks for existing deals by analyticsid,
    creates a new deal if no duplicates are found, and associates it with the contact.
    """
    if not HUBSPOT_API_KEY:
        logging.error("HubSpot API key not found in environment variables.")
        return False, "HubSpot API key not configured."

    headers = {
        "Authorization": f"Bearer {HUBSPOT_API_KEY}",
        "Content-Type": "application/json"
    }

    email = customer_data.get("email")
    if not email:
        logging.error("No email provided in customer data.")
        return False, "Email is missing from the data."
        
    try:
        # Step 1: Find the contact by email using the Search API
        logging.info(f"STEP 1: Attempting to find contact by email using Search API: {email}")
        
        search_url = "https://api.hubapi.com/crm/v3/objects/contacts/search"
        
        search_payload = {
            "filterGroups": [{
                "filters": [{
                    "propertyName": "email",
                    "operator": "EQ",
                    "value": email
                }]
            }],
            "properties": ["hs_object_source_detail_1"],
            "limit": 1
        }
        
        contact_response = requests.post(search_url, headers=headers, json=search_payload)
        contact_response.raise_for_status()
        
        results = contact_response.json().get("results", [])

        if not results:
            logging.error(f"Contact not found for email: {email}")
            return False, f"Contact not found for email: {email}"
            
        contact_data = results[0]
        contact_id = contact_data["id"]
        logging.info(f"SUCCESS: Found contact with ID: {contact_id}")

        # Check if the contact source is a desktop submission and should be skipped
        contact_properties = contact_data.get("properties", {})
        source_detail = contact_properties.get("hs_object_source_detail_1")

        if source_detail == "Ecolectrical LandingAI":
            skip_message = f"Skipping contact {email}: Source is a desktop submission."
            logging.info(skip_message)
            return True, skip_message

        # Step 2: Check for existing deals associated with the contact
        logging.info(f"STEP 2: Checking for existing deals for contact ID: {contact_id}")
        get_deals_url = f"https://api.hubapi.com/crm/v3/objects/contacts/{contact_id}/associations/deals"
        deals_response = requests.get(get_deals_url, headers=headers)
        deals_response.raise_for_status()
        associated_deals = deals_response.json().get("results", [])

        interest = customer_data.get("interest")
        service_category_value = SERVICE_CATEGORY_MAP.get(interest)
        
        if not service_category_value:
            error_msg = f"Invalid 'interest' value: '{interest}'. Cannot map to a service category."
            logging.error(error_msg)
            return False, error_msg

        # Prepare the properties of the potential new deal
        new_deal_properties = {
            "dealname": customer_data.get("name", email),
            "dealstage": "appointmentscheduled",
            "service_category": service_category_value,
            "enquiry_notes": f"Postcode (form entry): {customer_data.get('postcode', '')}",
            "master__deal_source": "Google Ads",
            "analyticsid": customer_data.get("analyticsId")
        }

        # ---> START: MODIFIED DUPLICATION CHECK <---
        # Check if a similar deal already exists based ONLY on analyticsid
        new_analytics_id = new_deal_properties.get("analyticsid")

        if new_analytics_id and associated_deals:
            for deal in associated_deals:
                deal_id = deal["id"]
                # Only request the analyticsid property for the check
                get_deal_details_url = f"https://api.hubapi.com/crm/v3/objects/deals/{deal_id}?properties=analyticsid"
                deal_details_response = requests.get(get_deal_details_url, headers=headers)
                
                if deal_details_response.ok:
                    existing_deal_properties = deal_details_response.json().get("properties", {})
                    existing_analytics_id = existing_deal_properties.get("analyticsid")
                    
                    if existing_analytics_id == new_analytics_id:
                        logging.info(f"Skipping deal creation. A deal with the same analyticsid ({new_analytics_id}) already exists (Deal ID: {deal_id}).")
                        return True, f"Skipping deal creation. A matching deal already exists for {email}."
        # ---> END: MODIFIED DUPLICATION CHECK <---

        # Step 3: If no duplicate is found, create a new deal
        logging.info("STEP 3: No duplicate deals found. Creating a new deal...")
        create_deal_url = "https://api.hubapi.com/crm/v3/objects/deals"
        deal_payload = {
            "properties": new_deal_properties,
            "associations": [
                {
                    "to": {"id": contact_id},
                    "types": [{"associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 3}]
                }
            ]
        }
        
        create_deal_response = requests.post(create_deal_url, headers=headers, json=deal_payload)
        create_deal_response.raise_for_status()
        new_deal_id = create_deal_response.json()["id"]
        logging.info(f"SUCCESS: New deal created with ID: {new_deal_id}")
        return True, f"Successfully created deal {new_deal_id} for contact {email}."

    except requests.exceptions.RequestException as e:
        error_message = e.response.text if e.response else str(e)
        logging.error(f"ERROR: API request failed: {error_message}")
        return False, f"An error occurred while communicating with HubSpot: {error_message}"
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        return False, f"An unexpected error occurred: {str(e)}"