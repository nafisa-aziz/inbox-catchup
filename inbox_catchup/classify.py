import json
import os
import time

from dotenv import load_dotenv
from openai import OpenAI, APIError

MAX_ATTEMPTS = 3
PAUSE_SECONDS = 20

from inbox_catchup.ingest import load_emails
from inbox_catchup.threads import RAW_DIR, MEERA_EMAIL, group_threads, summarise_thread


CATEGORIES = ["waiting_on_me", "needs_decision", "left_open", "fyi"]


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
- waiting_on_me: a named person is waiting on Meera's reply, review or confirmation.
- needs_decision: the open question is a choice only Meera can make or approve.
- left_open: Meera started it before leave, and it hasn't concluded.
- fyi: no one is blocked if she reads it later or not at all.

Rules when more than one fits:
- If Meera must choose between options or approve something, use needs_decision, even if someone is also waiting.
- If Meera started it but someone has since replied asking her for something, use waiting_on_me, not left_open.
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
    print(f"Prompt length: {len(prompt)} characters")

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            temperature=0,
            max_tokens=8000,
            reasoning_effort="low",
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                },
                {"role": "user", "content": prompt},
            ],
        )
        answer = response.choices[0].message.content
        print(
            "finish_reason:",
            response.choices[0].finish_reason,
            "| tokens:",
            response.usage.completion_tokens,
        )
        #  print(f"AI: {answer}\n") temporarily commented out to avoid printing the AI response
        return answer
    except Exception as e:
        raise RuntimeError(f"AI call failed: {e}")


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
    thread_text= format_thread(thread_emails)
    prompt = build_prompt(thread_text)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            raw_reply = ask_ai(prompt)
            return(parse_result(raw_reply))
            
        except (RuntimeError, ValueError) as error:
            print(f"Attempt {attempt} failed: {error}")
            if attempt < MAX_ATTEMPTS:
                print(f"Pausing for {PAUSE_SECONDS} seconds before retrying...")
                time.sleep(PAUSE_SECONDS)
            else:
                raise RuntimeError("Max attempts reached. Classification failed.")

    return {"category": None, "reason":  f"AI failed after {MAX_ATTEMPTS} attempts"}


if __name__ == "__main__":
    emails = load_emails(RAW_DIR)
    threads = group_threads(emails)
    first_thread = list(threads.values())[0]
    result = classify_thread(first_thread)
    print(f"Classification result: {result}")