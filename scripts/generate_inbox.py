import time
import csv
import os
import json
from openai import OpenAI
from dotenv import load_dotenv


import uuid
from datetime import timezone
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid

from datetime import date, datetime, timedelta, timezone


load_dotenv()
PLAN_PATH = os.path.join("data", "scenario", "thread_plan.csv")
SCENARIO_PATH = os.path.join("docs", "scenario.md")
REQUIRED_FIELDS = ["from_name", "from_email", "to", "cc", "date", "subject", "body"]

RANGE_START = date.fromisoformat("2026-10-21")
RANGE_END = date.fromisoformat("2026-11-13")
LEAVE_START = date.fromisoformat("2026-11-02")
LEAVE_END = date.fromisoformat("2026-11-13")
MEERA_EMAIL = "meera.rao@larkfieldbank.example"

RAW_DIR = os.path.join("data", "raw")
MANIFEST_PATH = os.path.join("data", "scenario", "generated.json")
MAIL_DOMAIN = "larkfieldbank.example"

MAX_ATTEMPTS = 3
PAUSE_SECONDS = 20  # free tier: about 8,000 tokens per minute


SAMPLE_REPLY = """[
  {"from_name": "Arjun Nair", "from_email": "arjun.nair@larkfieldbank.example",
   "to": ["meera.rao@larkfieldbank.example"], "cc": [],
   "date": "2026-11-02T09:30", "subject": "First mail - POC interim results",
   "body": "Hi Meera, the POC is at 87% against a 92% target."},
  {"from_name": "Sofia Martins", "from_email": "sofia.martins@larkfieldbank.example",
   "to": ["meera.rao@larkfieldbank.example"], "cc": ["arjun.nair@larkfieldbank.example"],
   "date": "2026-11-09T10:15", "subject": "Second mail - POC interim results",
   "body": "Hi Meera, we need your decision by 23 Nov."},
    {"from_name": "alex Rao", "from_email": "alex.rao@larkfieldbank.example",
     "to": ["meera.rao@larkfieldbank.example"], "cc": ["arjun.nair@larkfieldbank.example"],
     "date": "2026-11-10T14:20", "subject": "Third mail - POC interim results",
     "body": "Hi Meera, I've reviewed the POC results."}
]"""

SAMPLE_FENCED = "```json\n" + SAMPLE_REPLY + "\n```"
SAMPLE_BROKEN = """[
  {"from_name": "Arjun Nair", "date": "2026-11-06T09:30"}
  {"from_name": "Sofia Martins", "date": "2026-11-09T10:15"}
]"""
SAMPLE_NOT_LIST = """{"from_name": "Arjun Nair", "date": "2026-11-06T09:30"}"""

SAMPLE_BAD_ITEM = """[
  {"from_name": "Arjun Nair", "date": "2026-11-06T09:30"},
  "Sorry, I could only write one email."
]"""

SAMPLE_WRONG_TYPES = """[
  {"from_name": "Sofia Martins", "from_email": "sofia.martins@larkfieldbank.example",
   "to": "meera.rao@larkfieldbank.example", "cc": [],
   "date": "2026-11-02T09:30", "subject": "First mail - POC interim results",
   "body": "Hi Meera, the POC is at 87% against a 92% target."},
  {"from_name": "Sofia Martins", "from_email": "sofia.martins@larkfieldbank.example",
   "to": ["meera.rao@larkfieldbank.example"], "cc": ["arjun.nair@larkfieldbank.example"],
   "date": "2026-11-09T10:15", "subject": "Second mail - POC interim results",
   "body": "Hi Meera, we need your decision by 23 Nov."},
  {"from_name": "alex Rao", "from_email": "alex.rao@larkfieldbank.example",
   "to": ["meera.rao@larkfieldbank.example"], "cc": ["arjun.nair@larkfieldbank.example"],
   "date": "2026-11-10T14:20", "subject": "Third mail - POC interim results",
   "body": "Hi Meera, I've reviewed the POC results."}
]"""

SAMPLE_BAD_DATES = """[
  {"from_name": "Arjun Nair", "from_email": "arjun.nair@larkfieldbank.example",
   "to": ["meera.rao@larkfieldbank.example"], "cc": [],
   "date": "2026-11-07T09:30", "subject": "First mail - POC interim results",
   "body": "Hi Meera, the POC is at 87% against a 92% target."},
  {"from_name": "Sofia Martins", "from_email": "sofia.martins@larkfieldbank.example",
   "to": ["meera.rao@larkfieldbank.example"], "cc": ["arjun.nair@larkfieldbank.example"],
   "date": "2026-11-09T21:15", "subject": "Second mail - POC interim results",
   "body": "Hi Meera, we need your decision by 23 Nov."},
  {"from_name": "Meera Rao", "from_email": "meera.rao@larkfieldbank.example",
   "to": ["arjun.nair@larkfieldbank.example"], "cc": [],
   "date": "2026-11-05T10:00", "subject": "Third mail - POC interim results",
   "body": "Thanks both, I will review."}
]"""


api_key = os.environ.get("GROQ_API_KEY")
if api_key:
    # Show only the first 4 characters, never the full key
    print("Key found:", api_key[:4] + "...")
else:
    print("Key NOT found. Key should be in the .env file.")
    raise SystemExit(" Key not available ")
# Point the OpenAI library at Groq's servers
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=api_key,
)


def load_plan():
    """Read the thread plan and return it as a list of rows."""
    rows = []
    with open(PLAN_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    return rows


def load_scenario():
    """Read the scenario markdown file and return only the part before the categories section as a string."""
    with open(SCENARIO_PATH, "r", encoding="utf-8") as f:
        text = f.read()
    return text.split("## Categories")[0]


def working_days(start_date):
    """List the weekdays from the start date to the end of the range, e.g. 'Fri 30 Oct, Mon 2 Nov, ...'."""
    day = date.fromisoformat(start_date)
    days = []
    while day <= RANGE_END:
        if day.weekday() < 5:
            days.append(day.strftime("%a %d %b"))
        day = day + timedelta(days=1)
    return ", ".join(days)


def build_prompt(row, scenario):
    """Build the prompt that asks the AI to write one conversation."""
    return f"""You are generating realistic test email conversations for a fictional bank. In the scenario, 'you' refers to Meera Rao. 

SCENARIO
{scenario}

THIS CONVERSATION
- Subject: {row["subject"]}
- Started by: {row["started_by"]}
- First email date: {row["start_date"]}
- Number of emails: {row["emails"]}
- What happens: {row["situation"]}
- Note: {row["tricky_point"] or "none"}
- Working days you may use: {working_days(row["start_date"])}


RULES
1. Write exactly {row["emails"]} emails, in date order.
2. The first email is from {row["started_by"]}, sent on {row["start_date"]}.
3. Meera is on leave from 2 to 13 Nov 2026 and sends no emails in that period.
4. No email is dated after 13 Nov 2026.
5. Replies keep the subject with "Re: " in front.
6. Use only people and email addresses from the scenario's cast table.
7. Each body is 50 to 150 words, plain text, professional British English, signed with a first name.
8. The last email leaves the conversation exactly in the state described.
9. Never mention categories, labels, notes, or that these are test emails.
10. Use only the working days listed above, between 08:00 and 19:00.
11. Put Meera in 'to' only when the email is addressed to her; otherwise put her in 'cc' or leave her out, as the situation implies.
12. Return ONLY a JSON list, no other text, in this format:
[
  {{"from_name": "Rohit Malhotra", "from_email": "rohit.malhotra@larkfieldbank.example",
    "to": ["meera.rao@larkfieldbank.example"], "cc": [],
    "date": "2026-11-03T09:15", "subject": "...", "body": "..."}}
]
"""


def send_prompt_to_ai(prompt):
    """Send the prompt to the AI and return the response."""
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            temperature=0.4,
            max_tokens=4000,
            reasoning_effort="low",
            messages=[
                {
                    "role": "system",
                    "content": "You write realistic business emails and return only valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        answer = response.choices[0].message.content
        print(
            "finish_reason:",
            response.choices[0].finish_reason,
            "| tokens:",
            response.usage.completion_tokens,
        )
        #  print(f"AI: {answer}\n") temporarily commented out to avoid printing the AI response
        return answer
    except Exception as e:
        raise RuntimeError(f"AI call failed: {e}")


def parse_emails(reply, thread_id):
    """Parse the JSON list of emails returned by the AI and return a list of email dicts."""
    reply = reply.strip()

    if reply.startswith("```"):
        reply = reply.split("\n", 1)[1]
        reply = reply.rsplit("```", 1)[0].strip()

    try:
        emails = json.loads(reply)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"thread_id={thread_id}: Failed to parse AI response as JSON: {e}"
        )

    if isinstance(emails, dict):
        emails = [emails]

    for position, item in enumerate(emails, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Item {position} is not a email object, {item}.")

    for email in emails:
        email["thread_id"] = thread_id
    return emails


def check_dates(emails, row):
    """Check email dates: valid, in range, weekdays in office hours,
    no emails from Meera during leave, in order, and starting on the planned day."""
    findings = []
    previous = None  # date and time of the previous valid email, for the order check

    for position, email in enumerate(emails, start=1):
        if "date" not in email:
            continue  # already reported as a missing field by check_emails

        try:
            sent = datetime.fromisoformat(email["date"])
        except (ValueError, TypeError):
            findings.append(f"email {position}: date '{email['date']}' is not valid")
            continue

        day = sent.date()

        # Check 6: allowed range
        if day < RANGE_START or day > RANGE_END:
            findings.append(
                f"email {position}: date {day} is outside the allowed range"
            )

        # Check 7a: weekday
        if sent.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
            findings.append(f"email {position}: sent on {sent.strftime('%A')}")

        # Check 7b: office hours, 08:00 to 18:59
        if sent.hour < 8 or sent.hour > 18:
            findings.append(
                f"email {position}: sent at {sent.strftime('%H:%M')}, outside office hours"
            )

        # Check 8: nothing from Meera during her leave
        if email.get("from_email") == MEERA_EMAIL and LEAVE_START <= day <= LEAVE_END:
            findings.append(f"email {position}: Meera sent an email during her leave")

        # Check 9: in date order
        if previous is not None and sent < previous:
            findings.append(f"email {position} is dated before email {position - 1}")
        previous = sent

    # Check 10: first email on the planned start date
    if emails and "date" in emails[0]:
        try:
            first_day = datetime.fromisoformat(emails[0]["date"]).date()
            planned = date.fromisoformat(row["start_date"])
            if first_day != planned:
                findings.append(f"first email is dated {first_day}, expected {planned}")
        except (ValueError, TypeError):
            pass  # an invalid first date was already reported above

    return findings


def check_emails(emails, row):
    """Check the emails for the expected number of emails and the expected sender of the first email."""

    findings = []

    # Check 1: count
    expected = int(row["emails"])
    if len(emails) != expected:
        findings.append(f"expected {expected} emails, got {len(emails)}")

    # Check 2: required fields

    for position, email in enumerate(emails, start=1):
        missing = []
        for field in REQUIRED_FIELDS:
            if field not in email:
                missing.append(field)
        if missing:
            findings.append(
                #  f"thread_id={row['thread_id']}: Email {position} is missing required fields: {', '.join(missing)}"
                f"Email {position}: is missing required fields: {', '.join(missing)}"
            )

    # Check 3: 'to' and 'cc' must be lists
    for position, email in enumerate(emails, start=1):
        for field in ["to", "cc"]:
            if field in email and not isinstance(email[field], list):
                findings.append(f"email {position}: '{field}' is not a list")

    # Check 4: the first email is from the planned sender
    if emails and "from_name" in emails[0]:
        if emails[0]["from_name"] != row["started_by"]:
            findings.append(
                f"first email is from {emails[0]['from_name']}, expected {row['started_by']}"
            )

    date_findings = check_dates(emails, row)
    findings.extend(date_findings)

    return findings


def load_manifest():
    """Return the record of conversations already saved: {thread_id: [file names]}."""
    if not os.path.exists(MANIFEST_PATH):
        return {}
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_manifest(manifest):
    """Write the record of saved conversations back to disk."""
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)


def build_message(email_data, message_id, previous_ids):
    """Turn one email dictionary into a standard email message with linking headers."""
    msg = EmailMessage()
    msg["Message-ID"] = message_id
    msg["From"] = f"{email_data['from_name']} <{email_data['from_email']}>"
    msg["To"] = ", ".join(email_data["to"])
    if email_data["cc"]:
        msg["Cc"] = ", ".join(email_data["cc"])
    sent = datetime.fromisoformat(email_data["date"]).replace(tzinfo=timezone.utc)
    msg["Date"] = format_datetime(sent)
    msg["Subject"] = email_data["subject"]
    if previous_ids:
        msg["In-Reply-To"] = previous_ids[-1]
        msg["References"] = " ".join(previous_ids)
    msg.set_content(email_data["body"])
    return msg


def save_emails(emails, thread_id):
    """Save one conversation's emails as .eml files and record them in the manifest."""
    os.makedirs(RAW_DIR, exist_ok=True)
    file_names = []
    previous_ids = []
    for email_data in emails:
        message_id = make_msgid(domain=MAIL_DOMAIN)
        msg = build_message(email_data, message_id, previous_ids)
        file_name = f"{uuid.uuid4().hex[:12]}.eml"
        with open(os.path.join(RAW_DIR, file_name), "wb") as f:
            f.write(msg.as_bytes())
        file_names.append(file_name)
        previous_ids.append(message_id)
    manifest = load_manifest()
    manifest[thread_id] = file_names
    save_manifest(manifest)
    return file_names


rows = load_plan()
scenario = load_scenario()
manifest = load_manifest()

saved = 0
skipped = 0
failures = {}


CALL_AI = True  # Set to False to skip sending the prompt to the AI
for row in rows[:3]:
    thread_id = row["thread_id"]

    if thread_id in manifest:
        print(f"{thread_id}: already generated, skipping")
        skipped += 1
        continue

    for attempt in range(1, MAX_ATTEMPTS + 1):
        prompt = build_prompt(row, scenario)

        try:
            if CALL_AI:
                reply = send_prompt_to_ai(prompt)
            else:
                reply = SAMPLE_REPLY  # Use the sample reply for testing

            parsed_emails = parse_emails(reply, row["thread_id"])
            findings = check_emails(parsed_emails, row)

        except (ValueError, RuntimeError) as e:
            findings = [str(e)]

        if not findings:
            files = save_emails(parsed_emails, row["thread_id"])
            print(f"{thread_id}: saved {len(files)} emails (attempt {attempt})")
            saved += 1
            if CALL_AI:
                time.sleep(PAUSE_SECONDS)  # Pause to avoid hitting rate limits
            break  # exit the retry loop if successful

        print(f"{thread_id}: attempt {attempt} failed")
        for finding in findings:
            print(f"  - {finding}")
        if CALL_AI:
            time.sleep(PAUSE_SECONDS)  # Pause before retrying
    else:
        print(f"{thread_id}: gave up after {MAX_ATTEMPTS} attempts")
        failures[thread_id] = findings

print(f"\nDone: {saved} saved, {skipped} skipped, {len(failures)} failed")
for thread_id, findings in failures.items():
    print(f"Failed: {thread_id}")
    for finding in findings:
        print(f"  - {finding}")
