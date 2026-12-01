from inbox_catchup.ingest import load_emails
from inbox_catchup.threads import RAW_DIR, MEERA_EMAIL, group_threads, summarise_thread


def apply_rules(summary):
    """Apply rules to a thread summary and return result with category and reason."""
    result = {}

    subject = summary["subject"].lower()

    if "automatic reply" in subject or "out of office" in subject:
        result["category"] = "fyi"
        result["reason"] = "Auto-reply"

    elif (
        summary["meera_in_cc"]
        and not summary["meera_ever_in_to"]
        and not summary["meera_started"]
        and not summary["meera_mentioned"]
    ):
        result["category"] = "fyi"
        result["reason"] = "Meera never in To, only copied"

    elif summary["meera_started"] and summary["last_sender"] == MEERA_EMAIL:
        result["category"] = "left_open"
        result["reason"] = "Meera started this thread and no one replied"
    else:
        result["category"] = None
        result["reason"] = "Needs AI"

    # print(f"Actions: {result}")
    return result


if __name__ == "__main__":
    emails = load_emails(RAW_DIR)
    threads = group_threads(emails)
    fyi_count = 0
    left_open_count = 0
    ai_count = 0

    for label, thread_emails in threads.items():
        summary = summarise_thread(thread_emails)
        result = apply_rules(summary)
        print(
            f"Subject: {summary['subject']}| Category: {result['category']}| Reason: {result['reason']}"
        )

        if result["category"] == "fyi":
            fyi_count += 1
        elif result["category"] == "left_open":
            left_open_count += 1
        else:
            ai_count += 1

    print(
        f"FYI count: {fyi_count}, Left Open count: {left_open_count}, Needs AI count: {ai_count}"
    )
