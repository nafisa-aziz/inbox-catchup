import csv
import os
import json
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()
PLAN_PATH = os.path.join("data", "scenario", "thread_plan.csv")
SCENARIO_PATH = os.path.join("docs", "scenario.md")
REQUIRED_FIELDS = ["from_name", "from_email", "to", "cc", "date", "subject", "body"]

SAMPLE_REPLY = """[
  {"from_name": "Arjun Nair", "from_email": "arjun.nair@larkfieldbank.example",
   "to": ["meera.rao@larkfieldbank.example"], "cc": [],
   "date": "2026-11-06T09:30", "subject": "First mail - POC interim results",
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
10. Emails are sent on weekdays between 08:00 and 19:00.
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
            messages=[
                {
                    "role": "system",
                    "content": "You write realistic business emails and return only valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        answer = response.choices[0].message.content
        #  print(f"AI: {answer}\n") temporarily commented out to avoid printing the AI response
        return answer
    except Exception as e:
        raise SystemExit(f"AI call failed: {e}")


def parse_emails(reply, thread_id):
    """Parse the JSON list of emails returned by the AI and return a list of email dicts."""
    reply = reply.strip()

    if reply.startswith("```"):
        reply = reply.split("\n", 1)[1]
        reply = reply.rsplit("```", 1)[0].strip()

    try:
        emails = json.loads(reply)
    except json.JSONDecodeError as e:
        raise SystemExit(
            f"thread_id={thread_id}: Failed to parse AI response as JSON: {e}"
        )

    if isinstance(emails, dict):
        emails = [emails]

    for position, item in enumerate(emails, start=1):
        if not isinstance(item, dict):
            raise SystemExit(f"Item {position} is not a email object, {item}.")

    for email in emails:
        email["thread_id"] = thread_id
    return emails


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

    return findings


rows = load_plan()
scenario = load_scenario()
CALL_AI = False  # Set to False to skip sending the prompt to the AI
for row in rows:
    if row["thread_id"] == "B1":
        prompt = build_prompt(row, scenario)
        if CALL_AI:
            reply = send_prompt_to_ai(prompt)
        else:
            #        print(prompt) Temporarily commented out to avoid printing the prompt. Remove the below line when you want to test the AI call.
            reply = SAMPLE_REPLY  # Use the sample reply for testing
        break


parsed_emails = parse_emails(reply, row["thread_id"])

num_emails = len(parsed_emails)
checks = check_emails(parsed_emails, row)


if checks:
    print(f"{row['thread_id']}: {len(checks)} problems found")
    for check in checks:
        print(f"  - {check}")

else:
    print(f"{row['thread_id']}: passed")
    print(f"{len(parsed_emails)} emails")
    for email in parsed_emails:
        print(f"  {email['date']} | {email['from_name']:<13} | {email['subject']}")
