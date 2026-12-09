import json
import os
import time

from dotenv import load_dotenv
from openai import OpenAI

from inbox_catchup.ingest import load_emails
from inbox_catchup.rules import apply_rules
from inbox_catchup.threads import RAW_DIR, group_threads, summarise_thread


CATEGORIES = ["waiting_on_me", "needs_decision", "left_open", "fyi"]
MAX_ATTEMPTS = 3
PAUSE_SECONDS = 20
OUTPUT_PATH = "data/output/predictions.json"


def format_thread(thread_emails):
    """Return a string representation of the thread for AI input."""
    thread_text = ""

    for email in thread_emails:
        thread_text += f"From: {email['from_name']} <{email['from_email']}>\n"
        thread_text += f"To: {', '.join(email['to'])}\n"
        thread_text += f"Cc: {', '.join(email['cc'])}\n"
        thread_text += f"Date: {email['date'].strftime('%Y-%m-%d %H:%M')}\n"
        thread_text += f"Subject: {email['subject']}\n"
        thread_text += f"Body:\n{email['body']}\n"
        thread_text += "-" * 40 + "\n"

    return thread_text


def build_prompt(thread_text):
    """Combine the briefing and the thread text into one prompt."""
    prompt = f"""You are helping Meera Rao, Senior Programme Manager at Larkfield Bank, catch up after leave from 2 to 13 Nov 2026. Judge the conversation as at Monday 16 Nov 2026, 08:00.

Sort the conversation into exactly one category:
- waiting_on_me: a named person needs Meera to do a specific task so they can proceed: reply, review, sign off a document, confirm a date or slot, provide information or an assessment, or approve a routine request.
- needs_decision: someone has put a real choice to Meera that affects the project's scope, budget, staffing, timeline or approach, and only she can make it.
- left_open: Meera started the conversation before leave, asking for something or committing to something, and it has not concluded.
- fyi: no one is blocked if she reads it later or not at all. This includes status reports, newsletters, announcements, calendar invitations, and issues others have already resolved.

Rules when more than one fits:
- A real choice with project consequences is needs_decision. A sign-off, confirmation or routine approval is waiting_on_me.
- If Meera started it: use waiting_on_me only if someone has since asked her directly for a specific action. Otherwise use left_open, even if others have replied, disagreed or acknowledged.
- Calendar invitations and newsletters are fyi unless someone explicitly asks Meera to reply.
- Being in CC alone does not make it fyi. Read what is asked and of whom.

Reply with JSON only, no other text, in exactly this shape:
{{"category": "<one of the 4>", "reason": "<one sentence naming who is waiting or what is open>"}}

=== CONVERSATION START ===
{thread_text}
=== CONVERSATION END ===
"""
    return prompt


def ask_ai(prompt):
    """Send the prompt to Groq and return the raw reply text."""
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")

    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            temperature=0,
            max_tokens=4000,
            reasoning_effort="low",
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as e:
        raise RuntimeError(f"AI call failed: {e}")

    if response.choices[0].finish_reason == "length":
        raise RuntimeError("AI reply was cut off (finish_reason: length)")

    return response.choices[0].message.content


def parse_result(raw_ai_response):
    """Check the reply is valid JSON with an allowed category; return it as a dict."""
    if not isinstance(raw_ai_response, str) or not raw_ai_response.strip():
        raise ValueError("AI response is empty")

    try:
        result = json.loads(raw_ai_response)
    except json.JSONDecodeError:
        raise ValueError(f"AI response is not valid JSON: {raw_ai_response[:100]}")

    if not isinstance(result, dict):
        raise ValueError("AI response is not a JSON object")

    for key in ["category", "reason"]:
        if key not in result:
            raise ValueError(f"Missing key: {key}")

    if result["category"] not in CATEGORIES:
        raise ValueError(f"Invalid category: {result['category']}")

    if not isinstance(result["reason"], str) or not result["reason"].strip():
        raise ValueError("Reason is empty or not text")

    return result


def classify_thread(thread_emails):
    """Run one thread through format, prompt, AI and checks; return the result."""
    thread_text = format_thread(thread_emails)
    prompt = build_prompt(thread_text)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            raw_reply = ask_ai(prompt)
            return parse_result(raw_reply)
        except (RuntimeError, ValueError) as error:
            print(f"Attempt {attempt} failed: {error}")
            if attempt < MAX_ATTEMPTS:
                print(f"Pausing for {PAUSE_SECONDS} seconds before retrying...")
                time.sleep(PAUSE_SECONDS)

    return {"category": None, "reason": f"AI failed after {MAX_ATTEMPTS} attempts"}


def classify_all(threads):
    """Sort every thread: rules first, AI for the rest. Return the predictions."""
    predictions = []

    for thread_id, thread_emails in threads.items():
        summary = summarise_thread(thread_emails)
        result = apply_rules(summary)
        source = "rules"

        if result["category"] is None:
            result = classify_thread(thread_emails)
            source = "ai"
            time.sleep(PAUSE_SECONDS)

        predictions.append(
            {
                "label": thread_id,
                "subject": summary["subject"],
                "category": result["category"],
                "reason": result["reason"],
                "source": source,
            }
        )
        print(f"{summary['subject']} | {result['category']} ({source})")

    return predictions


def save_predictions(predictions):
    """Write the predictions to OUTPUT_PATH as JSON."""
    os.makedirs("data/output", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(predictions, f, indent=2)


if __name__ == "__main__":
    emails = load_emails(RAW_DIR)
    threads = group_threads(emails)
    predictions = classify_all(threads)
    save_predictions(predictions)
    print(f"Saved {len(predictions)} predictions to {OUTPUT_PATH}")
