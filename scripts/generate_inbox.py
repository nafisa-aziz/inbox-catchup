import csv
import os

PLAN_PATH = os.path.join("data", "scenario", "thread_plan.csv")
SCENARIO_PATH = os.path.join("docs", "scenario.md")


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


rows = load_plan()
scenario = load_scenario()

for row in rows:
    if row["thread_id"] == "B1":
        prompt = build_prompt(row, scenario)
        print(prompt)
        break
