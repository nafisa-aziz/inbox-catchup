import csv
import os

PLAN_PATH = os.path.join("data", "scenario", "thread_plan.csv")

total_threads = 0
total_emails = 0
emails_by_project = {}


with open(PLAN_PATH, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        emails = int(row["emails"])
        print(
            f"{row['thread_id']:<4}| {row['project']:<9} | {emails} emails | {row['subject']}"
        )
        total_threads = total_threads + 1
        total_emails = emails + total_emails
        project = row["project"]
        emails_by_project[project] = emails_by_project.get(project, 0) + emails


print(f"\n{total_threads} threads, {total_emails} emails")

for project, count in emails_by_project.items():
    print(f"{project}: {count} emails")
