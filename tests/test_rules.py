from inbox_catchup.rules import apply_rules
from inbox_catchup.threads import MEERA_EMAIL


def test_auto_reply():
    summary = {
        "subject": "Automatic reply: Out of office",
        "meera_in_cc": False,
        "meera_ever_in_to": False,
        "meera_started": False,
        "meera_mentioned": False,
        "last_sender": "claire@larkfieldbank.example",
    }

    result = apply_rules(summary)

    assert result["category"] == "fyi"


def test_cc_only():
    summary = {
        "subject": "Weekly status",
        "meera_in_cc": True,
        "meera_ever_in_to": False,
        "meera_started": False,
        "meera_mentioned": False,
        "last_sender": "claire@larkfieldbank.example",
    }

    result = apply_rules(summary)

    assert result["category"] == "fyi"


def test_meera_unanswered():
    summary = {
        "subject": "Architecture options",
        "meera_in_cc": False,
        "meera_ever_in_to": False,
        "meera_started": True,
        "meera_mentioned": False,
        "last_sender": MEERA_EMAIL,
    }

    result = apply_rules(summary)

    assert result["category"] == "left_open"


def test_needs_ai():
    summary = {
        "subject": "Please review the checklist",
        "meera_in_cc": False,
        "meera_ever_in_to": True,
        "meera_started": False,
        "meera_mentioned": False,
        "last_sender": "claire@larkfieldbank.example",
    }

    result = apply_rules(summary)

    assert result["category"] is None
