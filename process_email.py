# process_email.py

import imaplib
import email
from email.header import decode_header
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

GMAIL_USER = os.environ.get("GMAIL")
GMAIL_PASS = os.environ.get("PASSWORD")
SEARCH_SUBJECT = "New customer message from"

def parse_email_body(body: str) -> dict:
    """
    Parses a plain text email body with key-value pairs separated by colons.
    """
    customer_data = {}
    lines = [line.strip() for line in body.strip().split('\n') if line.strip()]
    
    key = None
    value_lines = []

    for line in lines:
        if ':' in line:
            if key is not None:
                # Store the previously collected value
                customer_data[key] = '\n'.join(value_lines).strip()
            
            # Start a new key-value pair
            parts = line.split(':', 1)
            key = parts[0].strip()
            value_lines = [parts[1].strip()]
        elif key is not None:
            # This is a continuation of the previous value
            value_lines.append(line)

    # Add the last key-value pair
    if key is not None:
        customer_data[key] = '\n'.join(value_lines).strip()
        
    # Standardize keys to be more code-friendly (e.g., "analyticsId")
    standardized_data = {
        'name': customer_data.get('name'),
        'email': customer_data.get('email'),
        # 'phone': customer_data.get('phone'),
        'postcode': customer_data.get('postcode'),
        'interest': customer_data.get('interest'),
        'analyticsId': customer_data.get('analyticsId')
    }
    print(standardized_data)
    return standardized_data

def imap_gmail_reader(limit=10):
    """
    Reads emails from Gmail, parses their content, and returns structured data.
    """
    try:
        imap = imaplib.IMAP4_SSL("imap.gmail.com")
        imap.login(GMAIL_USER, GMAIL_PASS)
        imap.select("inbox")

        # Search for emails with the specified subject
        status, messages = imap.search(None, f'(SUBJECT "{SEARCH_SUBJECT}")')
        if status != 'OK':
            return {"success": False, "data": [], "message": "Failed to search emails."}

        email_ids = messages[0].split()
        if not email_ids:
            logging.info("No new customer messages found.")
            return {"success": True, "data": [], "message": "No new emails to process."}

        # Get the most recent emails up to the limit
        recent_email_ids = email_ids[-limit:]
        
        all_customer_data = []

        for email_id in reversed(recent_email_ids):
            status, msg_data = imap.fetch(email_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Find the plain text body of the email
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode()
                                customer_info = parse_email_body(body)
                                all_customer_data.append(customer_info)
                                break
                    else:
                        if msg.get_content_type() == "text/plain":
                            body = msg.get_payload(decode=True).decode()
                            customer_info = parse_email_body(body)
                            all_customer_data.append(customer_info)

        imap.close()
        imap.logout()
        
        return {"success": True, "data": all_customer_data}

    except Exception as e:
        logging.error(f"Failed to read emails: {e}")
        return {"success": False, "data": [], "message": str(e)}