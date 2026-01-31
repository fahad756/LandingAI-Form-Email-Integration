
# main.py

import logging
from datetime import datetime
import os

from process_email import imap_gmail_reader
from hubspot_integration import create_deal_for_contact

# --- Logger Setup ---
log_folder = "Log"
if not os.path.exists(log_folder):
    os.makedirs(log_folder)
log_path = os.path.join(log_folder, f'log_{datetime.now().strftime("%Y-%m-%d")}.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_path),
        logging.StreamHandler()
    ]
)

def main():
    """
    Main function to read emails, parse customer data, and create deals in HubSpot.
    """
    logging.info("--- Starting email processing and HubSpot integration ---")
    
    email_result = imap_gmail_reader(limit=1)

    if not email_result["success"]:
        logging.error(f"Failed to retrieve emails: {email_result['message']}")
        return

    customer_leads = email_result.get("data", [])
    if not customer_leads:
        logging.info("No new customer leads found in emails.")
        return
        
    logging.info(f"Found {len(customer_leads)} new customer leads to process.")

    successful_deals = 0
    failed_deals = 0

    for lead in customer_leads:
        if not lead.get("email"):
            logging.warning(f"Skipping lead due to missing email. Data: {lead}")
            failed_deals += 1
            continue
        
        logging.info(f"Processing lead for: {lead.get('email')}")
        success, message = create_deal_for_contact(lead)
        
        if success:
            successful_deals += 1
            logging.info(message)
        else:
            failed_deals += 1
            logging.error(f"Failed to create deal for {lead.get('email')}: {message}")

    logging.info("--- Process Complete ---")
    logging.info(f"Successfully created deals: {successful_deals}")
    logging.info(f"Failed attempts: {failed_deals}")

if __name__ == "__main__":
    main()
