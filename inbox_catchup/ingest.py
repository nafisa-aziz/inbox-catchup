import os
from email import policy
from email.parser import BytesParser

def load_emails(raw_dir):
    """Load all .eml files from the raw_dir and return a list of parsed emails."""
    emails = []
    for file_name in os.listdir(raw_dir):
        if not file_name.endswith(".eml"):
            continue
        with open(os.path.join(raw_dir, file_name), "rb") as f:
            msg = BytesParser(policy=policy.default).parse(f)
            email_data = {"file": file_name, "subject": msg["Subject"]}
            emails.append(email_data)

    return emails


if __name__ == "__main__":
    # Set the folder path
        RAW_DIR = os.path.join("data", "raw")

    # 10. Call load_emails with that path and store the result
        emails = load_emails(RAW_DIR)

    # 11. Print how many emails were loaded
        print(f"Loaded {len(emails)} emails from {RAW_DIR}")

    # 12. Print the subject of the first email
        
        if emails:
            print(f"Subject of the first email: {emails[0]['subject']}")    