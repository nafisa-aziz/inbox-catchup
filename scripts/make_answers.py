"""Create a first draft of the answer key from the thread plan.

Each conversation starts with its intended category from the plan.
You then review the generated emails and correct any label they don't support.
"""

import csv
import os

PLAN_PATH = os.path.join("data", "scenario", "thread_plan.csv")
ANSWER_KEY_PATH = os.path.join("data", "labels", "answer_key.csv")

if os.path.exists(ANSWER_KEY_PATH):
    raise SystemExit(
        f"{ANSWER_KEY_PATH} already exists. Not overwriting it, "
        "so your manual labels are safe. Delete it first to start again."
    )

with open(PLAN_PATH, "r", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

os.makedirs(os.path.dirname(ANSWER_KEY_PATH), exist_ok=True)
with open(ANSWER_KEY_PATH, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["thread_id", "category", "note"])
    for row in rows:
        writer.writerow([row["thread_id"], row["intended_category"], ""])

print(f"Wrote {len(rows)} rows to {ANSWER_KEY_PATH}")
