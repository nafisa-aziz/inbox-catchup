import os
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses, parseaddr, parsedate_to_datetime


def address_list(header_value):
    """Turn a To or Cc header into a list of lowercase email addresses."""
    addresses = []
    for name, address in getaddresses([header_value or ""]):
        if address:
            addresses.append(address.lower())
    return addresses


def load_emails(raw_dir):
    """Load all .eml files from the raw_dir and return a list of parsed emails."""
    emails = []
    for file_name in os.listdir(raw_dir):
        if not file_name.endswith(".eml"):
            continue
        with open(os.path.join(raw_dir, file_name), "rb") as f:
            msg = BytesParser(policy=policy.default).parse(f)

            from_name, from_email = parseaddr(msg["From"])
            email_data = {
                "file": file_name,
                "message_id": msg["Message-ID"],
                "in_reply_to": msg["In-Reply-To"],
                "references": (msg["References"] or "").split(),
                "from_name": from_name,
                "from_email": from_email.lower(),
                "to": address_list(msg["To"]),
                "cc": address_list(msg["Cc"]),
                "date": parsedate_to_datetime(msg["Date"]),
                "subject": msg["Subject"],
                "body": msg.get_content().strip(),
            }

        emails.append(email_data)

    emails.sort(key=lambda x: x["date"])  # Sort emails by date
    return emails


if __name__ == "__main__":
    # Set the folder path
    RAW_DIR = os.path.join("data", "raw")

    # 10. Call load_emails with that path and store the result
    emails = load_emails(RAW_DIR)

    # 11. Print how many emails were loaded
    print(f"Loaded {len(emails)} emails from {RAW_DIR}")

    # 12. Print the subject of the first email

    for position, email in enumerate(emails[:3], start=1):
        print(f"--- Email {position} ---")
        print(f"Date:       {email['date']}")
        print(f"From:       {email['from_name']}")
        print(f"To:         {email['to']}")
        print(f"Cc:         {email['cc']}")
        print(f"Subject:    {email['subject']}")
        print(f"Message-ID: {email['message_id']}")
        print(f"References: {email['references']}")

    starters = 0
    for email in emails:
        if not email["in_reply_to"]:  # counting total number of conversation starters
            starters = starters + 1

    print(f"{starters}  conversation   starters")
