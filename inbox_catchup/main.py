from inbox_catchup.classify import OUTPUT_PATH, classify_all, save_predictions
from inbox_catchup.ingest import load_emails
from inbox_catchup.report import REPORT_PATH, build_report, save_report
from inbox_catchup.threads import RAW_DIR, group_threads


def main():
    """Run the full pipeline: read, group, sort, report."""
    emails = load_emails(RAW_DIR)
    threads = group_threads(emails)
    print(f"Read {len(emails)} emails in {len(threads)} conversations.\n")

    predictions = classify_all(threads)
    save_predictions(predictions)

    report = build_report(predictions)
    save_report(report)

    print(f"\nPredictions: {OUTPUT_PATH}")
    print(f"Report:      {REPORT_PATH}")


if __name__ == "__main__":
    main()
