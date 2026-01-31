# Zone Insights Automation

This Integration automates the extraction of email links, handles redirections, and updates HubSpot contact information based on extracted data from emails and webpages. The main functionality includes reading emails from a Gmail account, extracting specific information, processing the extracted data, and then updating or creating contacts in HubSpot.

### Features
- Extracts email URLs from specific emails with the subject "Profile for".
- Handles JavaScript redirections and retrieves the final URL after redirection.
- Extracts details such as name, email, primary style, and secondary Qstyle from the target webpage.
- Updates or creates a new contact in HubSpot with the extracted details.
- Generates logs for each run, including the date, email, and URL, along with error or success messages.

### Prerequisites
- **Python 3.x**: Ensure Python 3.x is installed.
- **Gmail Account**: Required for accessing emails via IMAP.
- **HubSpot Account**: Required for updating or creating contacts in HubSpot.

### Installation

#### 1. Clone the Repository
Clone the repository using Git:

git clone https://github.com/your-username/zone-insights-automation.git
cd zone-insights-automation

#### 2. Install Required Libraries
Install the dependencies using pip:

pip install -r requirements.txt


This will install:
- requests
- beautifulsoup4
- python-dotenv
- playwright

#### 3. Set Up Playwright
After installing Playwright, install the required browsers:

playwright install


### Configuration
Create a `.env` file in the root directory with the following content:

GMAIL=your-email@gmail.com
PASSWORD=your-email-password
HUBSPOT_API_KEY=your-hubspot-api-key

**Notes:**
- If you are using 2-Step Verification with Gmail, use an app-specific password.
- Ensure that IMAP is enabled in your Gmail account settings.

### Running the Script
To run the script, execute:

python main.py


The script will:
1. Read the most recent email with the subject "Profile for".
2. Extract the URL from the email and resolve any JavaScript redirections using Playwright.
3. Retrieve details from the final webpage (name, email, primary style, secondary style).
4. Update or create a HubSpot contact with the extracted details.
5. Log all operations with timestamps, email, and URL details in a log file.

### Logging
Logs are generated in a file named with the current date (e.g., `log_2025-02-20.log`) and include:
- Date and time of each run.
- Extracted email and URL.
- Success or error messages for each operation.

### Supported Formats

#### Email Format
The script expects emails with the subject in the format:
