"""Print one generated conversation in date order, to help write the answer key.

Usage:  python scripts/show_thread.py B1
"""

import csv
import json
import os
import sys
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime

PLAN_PATH = os.path.join("data", "scenario", "thread_plan.csv")
MANIFEST_PATH = os.path.join("data", "scenario", "generated.json")
RAW_DIR = os.path.join("data", "raw")


def load_plan_row(thread_id):
    """Return the plan row for one conversation, or None if it isn't in the plan."""
    with open(PLAN_PATH, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["thread_id"] == thread_id:
                return row
    return None


def read_email(file_name):
    """Read one .eml file and return it as a parsed email message."""
    with open(os.path.join(RAW_DIR, file_name), "rb") as f:
        return BytesParser(policy=policy.default).parse(f)


if len(sys.argv) != 2:
    raise SystemExit("Usage: python scripts/show_thread.py <thread_id>   e.g. B1")

thread_id = sys.argv[1].upper()

with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
    manifest = json.load(f)

if thread_id not in manifest:
    raise SystemExit(f"{thread_id} not found. Known: {', '.join(sorted(manifest))}")

row = load_plan_row(thread_id)
messages = [read_email(name) for name in manifest[thread_id]]
messages.sort(key=lambda m: parsedate_to_datetime(m["Date"]))

print("=" * 70)
print(f"{thread_id}: {row['subject']}")
print(f"Planned category: {row['intended_category']}")
print(f"Situation: {row['situation']}")
if row["tricky_point"]:
    print(f"Tricky point: {row['tricky_point']}")
print("=" * 70)

for number, msg in enumerate(messages, start=1):
    print(f"\n--- Email {number} of {len(messages)} ---")
    print(f"Date:    {msg['Date']}")
    print(f"From:    {msg['From']}")
    print(f"To:      {msg['To']}")
    if msg["Cc"]:
        print(f"Cc:      {msg['Cc']}")
    print(f"Subject: {msg['Subject']}")
    print()
    print(msg.get_content().strip())
print()
