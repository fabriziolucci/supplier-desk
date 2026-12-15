# Supplier Desk
**A packaging support simulator by Fabrizio Lucci** · Python, Streamlit, OpenAI API and pytest

I built this independent prototype over two days for my application to Phantm, using a packaging problem the company described publicly.

A supplier spends nearly an hour entering packaging details. The screen still says 75%. What should support ask next?

Open the **GitHub Pages demo** from the website link in the repository’s About section, or download the project and open [index.html](index.html) in a browser. Start with **Stuck at 75%** and select **Before & after**. Edit the reply, approve it and check **Product signals**. Review both absent-layer cases to see a product recommendation.

The design focuses on choosing between guidance, clarification and escalation. Fictional tickets only. No messages are sent.

| Experience | What you can test |
| --- | --- |
| Browser demo | Prepared drafts, editable reviews and session analytics. No key or paid calls. |
| Python app | Enter your own fictional ticket. Compare rules with optional live AI drafting, check evidence and review each decision. Requires your own API key for live calls. |

## Why I changed the reply

I tested a short message about a stalled record, then tried a more realistic version where the supplier said they were frustrated and had already spent nearly an hour on it. When reviewing the live AI draft, I initially thought it sounded like a normal support reply. Reading it from the supplier’s perspective made me reconsider.

**First live draft**

> Could you share the product code (SKU) and the name of the step still marked as pending? If there’s a message on that step, please include its wording without any personal details.

The draft avoided guessing the cause. But the supplier had just said they had no idea what was missing. Asking them to name the missing step could leave them stuck again.

**Revised example from the local safeguard**

> I’m sorry you’re still seeing 75% after nearly an hour of work. That sounds frustrating.
>
> Could you share one affected product code (SKU) and any step marked as pending? If no step is flagged, just tell us which one you completed last.

Working busy restaurant shifts taught me that customers notice when you recognise the effort they have already made. I want the next question to be one they can actually answer. Here, acknowledging the hour spent shows I read the message. Asking for the last completed step gives them a way forward even if the screen gives no clues.

### What changed in the implementation

1. I removed complete sample answers from the model input. The first draft matched the generic template word for word, so I suspected the example was influencing the wording. This is a hypothesis.
2. The prompt now supplies public evidence and asks for a specific acknowledgement of explicit frustration, a useful next step and a direct response for neutral questions.
3. For incomplete records with a percentage and explicit frustration, a local check can replace a generic model draft. The interface identifies this as **AI classification · Local personalised draft**. **AI draft** means the model wording passed the checks. **Local template** indicates fallback.
4. I added regression cases for the generic response, a suitable response, neutral wording, negated frustration and an existing product code. The check is a heuristic. Indirect emotion, multiple percentages or unfamiliar phrasing can fool it. Human review remains essential.

During a second live test, the model classified the ticket and the local safeguard supplied the revised wording shown above. Automated tests simulate API responses. To evaluate the revised model itself, run the same ticket in live mode and note the displayed origin. Check whether the draft acknowledges the time, avoids inventing a cause and offers a useful alternative. Repeat with **Unclear progress** to check for unnecessary apologies.

## How the Python app works

1. [Triage](triage.py) validates input, assigns rule-based priority and selects a possible route. Some sensitive or failed cases bypass the API.
2. [Drafting](drafting.py) makes at most one optional request to GPT-5.4 mini per eligible analysis. The model receives the ticket and short evidence summaries. Code checks the proposed category and draft and selects the public source locally.
3. [Review](app.py) lets the operator approve, edit, reject or record a handoff. The original draft, reviewed text, source, mode and time stay in session memory. Refreshing the page can clear history. No corrections are automatically reused.

## Run on macOS

From the repository folder with Python 3.12 installed, run

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python start.py
~~~

Press Enter at the hidden prompt for offline use. For live drafting, paste your own API key at the hidden prompt and select **Generate with OpenAI**. The launcher also accepts OPENAI_API_KEY from the environment. Live calls may incur charges. Stop with Control+C. Never commit a key. Only use synthetic inputs. Keyword filters can miss private data and malicious instructions.

## Product feedback and evidence

[Phantm’s published analysis](https://www.phantm.com/blog/when-complete-packaging-data-looks-incomplete) describes a known packaging-layer confirmation problem. A record stuck at 75% alone cannot establish that cause. The [supplier workflow](https://www.phantm.com/technology/supplier-data) describes saved progress. Feature availability for any specific account is unknown.

**Proposed experiment** — For recurring absent-layer tickets, first check that different suppliers are affected. Compare a short packing example with the existing guidance. Measure repeat contacts, whether the next reply provides enough detail and how often operators have to correct advice. A repeated symptom alone cannot confirm a cause.

**Illustrative estimates** — Python counts each logged review. Its draft automation estimate is unchanged approved guidance divided by all reviews. It assumes six minutes manually and two minutes for each such review. Neither time savings nor customer outcomes have been measured. The browser demo keeps the latest decision per example.

**At 10,000 tickets a month** I would track peak traffic, queue work by ticket ID, prevent duplicate processing, restrict access to stored decisions and monitor corrections and unresolved cases by category before expanding automation.

I used AI coding assistance to implement and test this prototype. I selected the support scenario, tested the live integration and prioritised personalised replies after reviewing the first result. This independent portfolio project is based on public material and has no affiliation with Phantm.
