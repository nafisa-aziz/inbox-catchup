import json

from inbox_catchup.classify import OUTPUT_PATH

REPORT_PATH = "data/output/catchup_report.md"
REPORT_DATE = "Monday 16 Nov 2026"

# Section order = urgency. Each category gets a heading Meera would recognise.
SECTIONS = [
    ("needs_decision", "Needs your decision"),
    ("waiting_on_me", "Waiting on you"),
    ("left_open", "You left open"),
    ("fyi", "FYI"),
    (None, "Check by hand (AI could not classify)"),
]


def load_predictions():
    """Read the saved predictions."""
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        return json.load(f)


def build_report(predictions):
    """Turn the predictions into a Markdown catch-up report."""
    text = f"# Catch-up report: {REPORT_DATE}\n\n"
    text += f"{len(predictions)} conversations sorted while you were away.\n"

    for category, heading in SECTIONS:
        items = [p for p in predictions if p["category"] == category]
        if not items:
            continue

        text += f"\n## {heading} ({len(items)})\n\n"
        for item in items:
            text += f"- **{item['subject']}**  \n  {item['reason']}\n"

    return text


def save_report(text):
    """Write the report to a Markdown file."""
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    predictions = load_predictions()
    report = build_report(predictions)
    save_report(report)
    print(report)
    print(f"Saved report to {REPORT_PATH}")