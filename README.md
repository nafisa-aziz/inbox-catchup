**Inbox catch-up
**
An MVP that sorts a post-leave inbox into what needs you first: decisions only you can make, people waiting on you, loops you left open, and everything that can wait.

Built end to end in Python on a synthetic inbox, with a hand-labelled answer key so every change could be measured.

**Result**: it surfaced **20** of the **21 **conversations that needed action, with exact-category accuracy of **72.5% (29 of 40)**. Rules handled 8 conversations with no errors; an LLM handled the other 32.

**The problem**

After two weeks away, the hard part isn't reading the backlog. It's working out which conversations are blocked on you, which need a call only you can make, and which you started and never closed. Date, sender and "unread" don't answer that. It depends on who asked whom for what, and whether it was resolved.

**User:** a programme manager returning from leave, judged at 08:00 on her first morning back.
**Job to be done:** "Tell me what needs me today, and why, so I can act on it before my first meeting."

**How I scoped the MVP**
In scope	Out of scope for v1
One mailbox, 119 emails, 40 conversations	Live mailbox integration
Four categories with written tests	Priority ranking within a category
Rules for clear-cut cases, LLM for judgement	Attachments, calendar, chat
Measured accuracy against labelled data	Learning from user feedback
A one-page report the user would actually read	UI

The data is synthetic: a fictional programme manager at a fictional bank, with five projects, a realistic cast and planted edge cases (an "URGENT" defect resolved during leave, an automated approval that still needs action, a promise whose date passed while she was away). This let me build and measure without touching real mail.

Success measure, defined before building: accuracy against an answer key I labelled by hand, reported overall, by source (rules vs AI) and by category. Errors are not equal for this user: missing something that needs her is worse than flagging something that didn't. So I also track how many action items were surfaced at all.

**The categories**
**Category	Test**
needs_decision	A real choice affecting scope, budget, staffing, timeline or approach that only she can make
waiting_on_me	A named person needs her reply, review, sign-off or confirmation to proceed
left_open	She started it before leave and it hasn't concluded
fyi	No one is blocked if she reads it later or not at all
What it produces

A one-page Markdown report, ordered by urgency, with a one-line reason for every item:

# Catch-up report: Monday 16 Nov 2026

40 conversations sorted while you were away.

## Needs your decision (5)
- **Sev 1 defect: duplicate client records after KYC refresh**
  Ananya is asking Meera to choose between a workaround or delaying go-live

## Waiting on you (16)
- **CAB slot for Onboarding Portal go-live**
  Grace Liu is awaiting Meera's confirmation to commit to the CAB slot date
...
How it works
data/raw/*.eml
   │
   ├─ ingest.py     parse 119 .eml files
   ├─ threads.py    group into 40 conversations using Message-ID / References,
   │                then summarise each: who started it, who wrote last, To/CC
   ├─ rules.py      settle clear-cut cases with plain rules, no AI
   ├─ classify.py   send the rest to an LLM, validate the reply, retry on failure
   └─ report.py     write the catch-up report

main.py runs the pipeline. scripts/evaluate.py scores it against the answer key.

Key decisions and trade-offs
Decision	Alternative considered	Why
Rules first, LLM only for what rules can't settle	Send everything to the LLM	Rules are free, instant and explainable. A rule only fires when it is almost certainly right; anything uncertain goes to the model
Validate every LLM reply (JSON, allowed category, non-empty reason) and retry up to 3 times	Trust the reply	A malformed or invented category would silently corrupt the report
A failed thread goes to "Check by hand"	Drop it or guess	Nothing disappears without the user knowing
The tool reads only the raw .eml files; the answer key is read only by the evaluator	One script does both	Proves the score isn't inflated by the tool seeing the answers
Temperature 0, results saved to file	Re-run the model to evaluate	Repeatable results; evaluation and reporting cost no extra API calls
Fixed the answer key before seeing results, and left it alone after	Adjust labels where the model's reading seemed fair	Changing labels after seeing results inflates the score
How it improved: measured iterations
Change	Before	After
"Only copied" rule: required Meera never in To and never named in any email, not just CC on the last one	Right 14 times out of 18	Right 5 out of 5. Fewer threads decided by rules, none wrong
Prompt v1 → v2: redefined categories by principle (real choice vs routine sign-off; invitations and newsletters are FYI)	27 / 40	28 to 29 / 40

The second change is the more useful lesson. Prompt v2 fixed the eight sign-offs v1 had called decisions, but overcorrected: most remaining misses are now waiting_on_me. Prompt changes moved errors around more than they removed them, which is why I stopped tuning rather than fit the prompt to these 40 threads.

Results

40 conversations, 119 emails. Model: openai/gpt-oss-120b via Groq.

	Result
Action items surfaced (any non-FYI category)	20 of 21
FYI threads raised unnecessarily	5 of 19
Exact category, overall	29 / 40 (72.5%)
Exact category, rules	8 / 8
Exact category, LLM	21 / 32
Category (answer key)	Found
waiting_on_me	8 of 9
needs_decision	4 of 7
left_open	3 of 5
fyi	14 of 19

**Where it goes wrong:**

Reminders, invitations and real approvals all read as "someone is waiting". 9 of the 11 misses were predicted waiting_on_me.
Her own open loops are the hardest case. When she starts a thread and others reply without resolving it, the model reads the replies as new requests.
Some misses are label ambiguity. "Which scope option should I estimate?" is both a choice and a colleague blocked on her. The model's reading is defensible; I kept my label.
**Limitations**
Small, synthetic test set: 40 conversations, labelled by one person.
The prompt was refined on the same 40 conversations it is scored on, so 72.5% is likely optimistic for unseen mail.
Results vary slightly between identical runs, even at temperature 0: one conversation changed category between two runs of the same code and prompt.
English only, one mailbox, no attachments.
From MVP to pilot

What I would do before putting this in front of real users:

Measure on unseen data. A held-out set of new conversations, so changes are scored on mail they weren't tuned on.
Agree the definitions with users. Have a second person label the ambiguous threads, and use the disagreements to tighten the category tests.
Target the error that matters. Set a pilot threshold on missed action items, not overall accuracy, and use a few labelled examples in the prompt for the known boundary cases.
Connect to a real mailbox through the mail platform's API, read-only, with a model choice that fits the organisation's data-handling rules.
Close the loop. Let users correct a category in one click and feed those corrections into the next evaluation set.
Adapting it

The pattern (rules for clear-cut cases, an LLM for judgement, every reply validated, measured against labelled data) isn't specific to email. The parts that change for a different team or problem are small:

Categories and their tests: one prompt and one list in classify.py
Rules: one function in rules.py
Model: one call in classify.py; any OpenAI-compatible endpoint works
Who and when: the user's address and the "as at" date

The same structure applies to other triage work: service tickets, customer complaints, alert queues.

Running it

Requires Python 3.12+ and a free Groq API key.

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # then add your GROQ_API_KEY
python -m inbox_catchup.main  # full run: about 12 minutes with rate-limit pauses
python -m scripts.evaluate    # score against the answer key
python -m pytest              # unit tests
Project layout
inbox_catchup/    the tool: ingest, threads, rules, classify, report, main
scripts/          test-data generation and evaluation (not part of the tool)
data/raw/         the synthetic inbox (.eml)
data/scenario/    the plan used to generate it
data/labels/      the hand-labelled answer key
data/output/      predictions and the catch-up report
tests/            pytest tests for grouping and rules
docs/scenario.md  the fictional organisation and cast

All names, people and organisations are fictional. No real email data is used.
