from inbox_catchup.ingest import load_emails

RAW_DIR = "data/raw"
MEERA_EMAIL = "meera.rao@larkfieldbank.example"


def group_threads(emails):
    """Group emails into conversations, keyed by the starter's message_id."""
    threads = {}
    for email in emails:
        if email["references"]:
            thread_id = email["references"][0]
        else:
            thread_id = email["message_id"]

        if thread_id not in threads:
            threads[thread_id] = []
        threads[thread_id].append(email)

    return threads


def summarise_thread(thread_emails):
    """Return the key facts about one conversation."""
    first = thread_emails[0]
    last = thread_emails[-1]

    meera_ever_in_to = False
    meera_mentioned = False

    for email in thread_emails:
        if MEERA_EMAIL in email["to"]:
            meera_ever_in_to = True
            break

    for email in thread_emails:
            if 'meera' in email["body"].lower():
                meera_mentioned = True
                break
            

 
    summary = {
        "subject": first["subject"],
        "email_count": len(thread_emails),
        "started_by": first["from_email"],
        "meera_started": first["from_email"] == MEERA_EMAIL,
        "last_sender": last["from_email"],
        "meera_in_to": MEERA_EMAIL in last["to"],
        "meera_ever_in_to": meera_ever_in_to,
        "meera_mentioned": meera_mentioned,
        "meera_in_cc": MEERA_EMAIL in last["cc"],
        "first_date": first["date"],
        "last_date": last["date"],

        
    }
    return summary


if __name__ == "__main__":
    emails = load_emails(RAW_DIR)

    threads = group_threads(emails)
    print("Threads:", len(threads))

    total_emails = 0
    for label, thread_emails in threads.items():
        total_emails = total_emails + len(thread_emails)
        print(summarise_thread(thread_emails))
        print()

    print("Total emails:", total_emails)
