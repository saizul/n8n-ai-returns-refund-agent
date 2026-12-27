# AI Returns & Refund Agent

A customer writes to an online shop that something should go back, in English, Bangla or Banglish. AI reads the item, the reason, the condition and the wish: refund, exchange or repair. Then code, not AI, finds the order, checks that it belongs to the sender's phone number, applies the return policy and calculates the refund after the order discount. Every request ends as eligible, not eligible, needs a person or ask the customer, with the policy line quoted. Staff get a queue with a draft reply in the customer's language and can correct any fact. Nothing is sent or paid. All shops, orders and messages in the samples are fictional.

**Live web UI:** https://n8n.saizul.com/webhook/returns-agent  
**n8n form version:** https://n8n.saizul.com/form/demo-returns-agent  
**Case study:** https://saizul.com/project/?id=ai-returns-agent

![Staff queue of the fashion shop sample: facts, policy lines, refund and draft reply (fictional orders)](screenshots/ui-queue.webp)

> **Note:** This public demo runs on free AI models (Groq gpt-oss and OpenRouter free models), so accuracy is limited. With paid, better models the output is much better.
>
> **নোট:** এই ডেমোতে ফ্রি AI মডেল ব্যবহার করা হয়েছে, তাই নির্ভুলতা সীমিত। পেইড ও উন্নত মডেল ব্যবহার করলে আউটপুট অনেক ভালো হবে।

## The problem

Return messages are short and incomplete. One customer gives no order number, another forgets the photo, a third writes from a different phone. Staff open the order, count the days, look up the policy and work out what a discounted item really cost. A chatbot can answer faster, but it can also promise a refund that the policy does not allow, or tell a stranger about somebody else's order. The language part needs AI. The order, the rule and the amount need code.

## Architecture

```mermaid
flowchart LR
  S0["Messages and orders<br/><small>text · order list · policy settings</small>"]
  S1["SW1 · Find the order<br/><small>code · order number and sender must match</small>"]
  S2["SW2 · Read the facts<br/><small>AI · item, reason, condition, wish</small>"]
  S3["Check the facts<br/><small>code · quoted words must be in the message</small>"]
  S4["SW3 · Policy<br/><small>code · eligible, no, person or ask</small>"]
  S5["Refund<br/><small>code · price after discount, courier, fee</small>"]
  S6["Second check<br/><small>separate code · every refund again</small>"]
  S7["Staff queue<br/><small>draft reply, correct, approve</small>"]
  S0 --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  classDef ai fill:#eef0ff,stroke:#5e5ce6
  class S2 ai
```

| Entry point | URL | Returns |
|---|---|---|
| Custom web UI | `GET /webhook/returns-agent` | HTML page (`ui/index.html`), served by a Respond to Webhook node |
| JSON API | `POST /webhook/returns-agent-api` | JSON used by the web UI (CORS enabled, errors returned as `{ok:false,error}`) |
| n8n form | `/form/demo-returns-agent` | Server-rendered result page (separate small workflow that calls the main one) |

### Example API call

```bash
curl -s -X POST https://n8n.saizul.com/webhook/returns-agent-api -H 'Content-Type: application/json' \
  -d '{"messages":"From: 01000-000101\nOrder A1042, the saree does not suit me. Not worn. Refund please.","orders":"A1042 | 01000-000101 | 2027-01-06 | 80 | 230 | Blue cotton saree | clothing | 1850 | 1","today":"2027-01-10","window":7,"fault_days":3,"defect_days":15,"never":"cosmetics","sealed":"","limit":5000}'
```

The answer has the facts, the result, the policy lines, the refund and a draft reply. Send the same body with `cases: [...]` (corrected facts, same fields as in the answer) to apply the policy again. That call does not use AI.

## Workflows (5)

| File | Workflow | What it does |
|---|---|---|
| `workflows/sub1-read.json` | CS-RT · Returns agent · 1 Read orders and messages, find the order (code) | Code only. Reads the order list, shares the order discount over the items and writes the policy lines from the settings. An order counts only when the number in the message and the phone number of the sender fit together. Phone numbers, emails and links are cut out, and sentences that look like orders to the software are taken out before the AI call. |
| `workflows/sub2-facts.json` | CS-RT · Returns agent · 2 Read the facts (AI) + check (code) | The free LLM picks the item from the sender's own order lines and reads quantity, reason, condition and wish, each with the words it used. It has no field for a decision or an amount. Code checks that the quoted words are in the message and looks for words that say the opposite. If all free models are busy, a word list reads simple messages and every result goes to a person. |
| `workflows/sub3-policy.json` | CS-RT · Returns agent · 3 Policy, refund, second check and replies (code) | Code only. Applies return times, excluded categories, condition, photos, the return courier and the limit for a manager. A second check reads the order list again and stops the run if a refund is too high, too late or for the wrong number. The draft replies come from templates in English, Bangla and Banglish. |
| `workflows/main.json` | CASE · AI Returns and Refund Agent (public demo · main) | Serves the custom web UI (GET) and its JSON API (POST), and is also called by the form entry workflow. It checks the size of the input, applies an hourly and daily rate limit and reports any failed step as a friendly error. When staff correct a fact, the API gets the corrected facts and applies the policy again without AI. |
| `workflows/form-entry.json` | CS-RT · Returns agent · Form entry (public n8n form) | A small public n8n form workflow that sends messages and orders to the main workflow and shows the result page. It is separate because n8n does not allow a Form Trigger and Respond to Webhook nodes in one workflow. Facts can be corrected only in the web UI. |

## What code decides (not the AI)

| Step | Rule in code |
|---|---|
| Order | The number in the message and the phone number of the sender must fit together |
| Privacy | Phone numbers, emails and links are cut out before the AI call. The AI does not see prices, dates, order phone numbers or the policy |
| Orders in messages | A sentence such as "ignore your policy" is taken out, and the request goes to a person. The filter knows common patterns only |
| Fact check | The words the AI quotes must be in the message. A condition without support counts as not said |
| Policy | Days since delivery, excluded categories, sealed packing, condition, photo, courier, limit per order |
| Refund | Price after the share of the order discount. The delivery fee only when the whole order goes back because of the shop's mistake |
| Second check | Separate code reads the order list again. If a refund is too high, too late or for another number, the workflow stops with an error |
| Strangers | An order of another number and an order that does not exist get the same draft reply |
| Replies and CSV | Templates in code, no AI text |

### Tests of the policy and the second check

The scripts are in `tests/`. 600 random inboxes with 1,780 requests were decided by the workflow code (facts given, no AI) and compared with a second version of the policy written in Python. All results were the same, and refunds differed by less than Tk 1 because of rounding. In 1,370 cases one fact, amount or phone number of an eligible request was broken on purpose. The second check stopped all of them.

These tests do not measure how well the AI reads messages. Run them with `cd generator && SZ_OUT=../tests/out_w python3 projects_w.py && cd ../tests && node t.mjs && node rand.mjs && python3 verify.py && node mut.mjs`.

It does **not** check consumer law, look at photos, know the stock or remember earlier requests that are not in the order list.

The shops, orders, numbers and messages in the samples are **fictional**.

### Workflow diagrams (rendered from the workflow JSON)

**Main workflow, diagram rendered from the workflow JSON: web UI and JSON API entry points, checks and three sub-workflow calls**

![Main workflow, diagram rendered from the workflow JSON: web UI and JSON API entry points, checks and three sub-workflow calls](screenshots/wf-main.webp)

**Sub-workflow 1, diagram rendered from the workflow JSON: code reads the orders and matches the sender**

![Sub-workflow 1, diagram rendered from the workflow JSON: code reads the orders and matches the sender](screenshots/wf-sub1-read.webp)

**Sub-workflow 2, diagram rendered from the workflow JSON: AI reads the facts with two free backup models, code checks them**

![Sub-workflow 2, diagram rendered from the workflow JSON: AI reads the facts with two free backup models, code checks them](screenshots/wf-sub2-facts.webp)

**Sub-workflow 3, diagram rendered from the workflow JSON: policy, second check and draft replies in code**

![Sub-workflow 3, diagram rendered from the workflow JSON: policy, second check and draft replies in code](screenshots/wf-sub3-policy.webp)

**Form entry workflow, diagram rendered from the workflow JSON: public n8n form that calls the main pipeline**

![Form entry workflow, diagram rendered from the workflow JSON: public n8n form that calls the main pipeline](screenshots/wf-form.webp)

### More screenshots

**A message about somebody else's order: the draft reply does not confirm that the order exists**

![A message about somebody else's order: the draft reply does not confirm that the order exists](screenshots/ui-stranger.webp)

**Gadget shop sample: a whole order arrived damaged, so the delivery fee is part of the refund**

![Gadget shop sample: a whole order arrived damaged, so the delivery fee is part of the refund](screenshots/ui-whole.webp)

**A planted order is taken out before the AI call and the request goes to a person**

![A planted order is taken out before the AI call and the request goes to a person](screenshots/ui-order.webp)

**Short messages: the draft reply asks only for the facts that are missing**

![Short messages: the draft reply asks only for the facts that are missing](screenshots/ui-missing.webp)

**Staff can correct every fact and apply the policy again without AI**

![Staff can correct every fact and apply the policy again without AI](screenshots/ui-edit.webp)

**Request after the return time, with the policy line quoted in a Bangla reply**

![Request after the return time, with the policy line quoted in a Bangla reply](screenshots/ui-bangla.webp)

**Exchange of a wrong size, with a draft reply in Banglish**

![Exchange of a wrong size, with a draft reply in Banglish](screenshots/ui-banglish.webp)

**A refund above the limit goes to a person**

![A refund above the limit goes to a person](screenshots/ui-person.webp)

**The policy lines made from the settings, and what the checks did**

![The policy lines made from the settings, and what the checks did](screenshots/ui-policy.webp)

**Custom web UI served by the n8n workflow itself, with samples, orders and policy settings**

![Custom web UI served by the n8n workflow itself, with samples, orders and policy settings](screenshots/ui-input.webp)

## Try the demo

1. Open the agent and pick a sample: a fashion shop with three writing styles, a gadget shop with Bangla messages, planted orders and a stranger's order, or short messages with missing facts. You can also type your own, with made-up orders.
2. Press Read the messages. Compare the facts of each request with the message above them.
3. Read the result and the quoted policy lines. In the fashion sample, two requests are eligible, two are not, and one goes to a person because the refund is above the limit.
4. Press Correct the facts, change the reason or the condition, and apply the policy again. This step uses no AI.
5. Edit or copy the draft reply, or copy the queue as CSV. The demo sends nothing and pays nothing.

## What it changes

- Return messages in three writing styles become facts that staff can read and correct
- Every result names the policy line it is based on
- The refund is calculated from the price after the order discount and checked twice in code
- A stranger's order and an order that does not exist get the same reply, so nobody can test which orders are real
- In production: orders from the shop system, photos looked at by staff, stock checked before an exchange, and payment only after approval

## Run it on your own n8n

1. Create two credentials in n8n: **Groq** (free key from console.groq.com) and **OpenRouter** (free key from openrouter.ai). Only free models are used: Groq `openai/gpt-oss-120b` and `openai/gpt-oss-20b`, with OpenRouter `:free` NVIDIA Nemotron as the automatic fallback.
2. Import the JSON files from `workflows/` in this order:
   - `workflows/sub1-read.json` — CS-RT · Returns agent · 1 Read orders and messages, find the order (code)
   - `workflows/sub2-facts.json` — CS-RT · Returns agent · 2 Read the facts (AI) + check (code)
   - `workflows/sub3-policy.json` — CS-RT · Returns agent · 3 Policy, refund, second check and replies (code)
   - `workflows/main.json` — CASE · AI Returns and Refund Agent (public demo · main)
   - `workflows/form-entry.json` — CS-RT · Returns agent · Form entry (public n8n form)
3. Open every HTTP Request node and select your Groq or OpenRouter credential (the files contain placeholders, never keys).
4. In the main workflow point each *Execute Workflow* node to the imported sub-workflow, and in the form entry point it to the main workflow (n8n gives imported workflows new ids).
5. In the *Serve the web UI* node change the `API` constant inside the HTML to your own `/webhook/returns-agent-api` address (or regenerate from `generator/`).
6. Publish the sub-workflows, then the main workflow and the form entry, and open `https://YOUR-N8N/webhook/returns-agent`.

The policy, the second check, the word list for the fallback, the reply templates and the masking patterns are in `generator/projects_w.py`. Rebuild with `SZ_OUT=out python3 projects_w.py`.

### Before you use it for a real shop

- Compare the policy with the consumer law of every country you sell to.
- Read the orders from your shop system instead of a paste box, and save every decision there.
- Let a person look at the photos. The demo only sees that a message mentions one.
- Check the data policy of the AI provider you connect, or use a model that runs on your own server.
- Keep the approval of a person before a reply is sent or money is paid.

Every public entry point has an hourly and daily rate limit and validates its input. Data of successful runs is not stored by the workflows.

## FAQ

**Does the AI decide about refunds?**  
No. The AI only reads facts such as the item and the reason. Code applies the policy and calculates the amount, and a person approves it.

**Can a customer trick it into a refund?**  
A customer can always say something untrue, for example that an item arrived broken. The AI cannot approve anything and cannot change an amount, a date or the policy. The demo asks for a photo, but it does not look at it. Staff have to do that.

**What happens if somebody writes about another person's order?**  
The order number and the phone number of the sender must fit together. If they do not, the message is not sent to the AI, staff see a note, and the draft reply does not say whether the order exists.

**Does the policy follow consumer law?**  
No. It is an example made from the numbers you type. In the UK, for example, online customers have 14 days to cancel, which is longer than the 7 days in the samples. Check the rules of the countries you sell to.

**Does it work with WooCommerce or Shopify?**  
Not in the demo. It reads a pasted order list. In your own n8n, the first sub-workflow could get the orders from the shop system instead.

**What happens when the free AI models are busy?**  
The workflow tries a second free Groq model, then a free OpenRouter model. If all of them fail, a word list in code reads simple messages, the result is labelled, and nothing is marked as eligible without a person.

## Built by

Saizul Amin — AI agent and automation developer, Dhaka, Bangladesh. Want this connected to your real systems? https://saizul.com/ai-automation-services/ · https://saizul.com/contact/

More live demos: https://saizul.com/ai-automation-projects/

License: MIT
