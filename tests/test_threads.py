from inbox_catchup.threads import group_threads


def test_group_threads_practice():
    emails = [
        {"message_id": "<A>", "references": [], "subject": "Budget review"},
        {"message_id": "<X>", "references": [], "subject": "Go-live checklist"},
        {"message_id": "<B>", "references": ["<A>"], "subject": "Re: Budget review"},
        {
            "message_id": "<Y>",
            "references": ["<X>"],
            "subject": "Re: Go-live checklist",
        },
        {
            "message_id": "<C>",
            "references": ["<A>", "<B>"],
            "subject": "Re: Budget review",
        },
    ]

    threads = group_threads(emails)

    assert len(threads) == 2
    assert len(threads["<A>"]) == 3
    assert len(threads["<X>"]) == 2
