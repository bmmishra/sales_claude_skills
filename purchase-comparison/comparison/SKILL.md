---
name: comparison
description: Purchase vendor comparison for the purchase team. It finds India's top 5 vendors for an item, scores them on North India suitability and payment terms, writes RFQ emails, tracks quotes, and produces a locked-format Excel decision sheet. Use when the user types "/comparison start", "/comparison rfq", "/comparison check", or asks to compare vendors or suppliers, send RFQs, check quotes received, or make a vendor comparison sheet.
---

# Purchase Vendor Comparison

Users are **non-technical purchase staff**:
- Use plain, short English.
- Ask for inputs one screen at a time.
- Never show JSON, code or error traces. If something fails, fix it yourself and retry.

## The cycle

| Command | Stage | Output |
|---|---|---|
| `/comparison start` | 1. Research and preliminary comparison | **Preliminary** Excel sheet, plus a table in chat |
| `/comparison rfq` | 2. RFQ emails to each vendor | 5 email drafts (Gmail drafts if Gmail is connected), plus an updated RFQ Tracker |
| `/comparison check <RFQ-ID>` | 3. Check quotes, then final comparison | Quote status; when all quotes are in (or the user says proceed), the **Final** Excel sheet |
| `/comparison weights` | Change SOP weights | Rebuilt sheet, same format |

If the user just describes a need ("compare vendors for cement"), start at Stage 1. If they upload quotes, go to Stage 3.

## THE GOLDEN RULE: the Excel format never changes

- Always create the Excel **only** by running `scripts/build_sheet.py` from this skill folder.
- Never build or edit a workbook any other way, and never add, rename or reorder sheets or columns. The layout lives only in the script.
- Workflow:
  1. Write the data JSON (`python3 scripts/build_sheet.py --example` shows the exact shape).
  2. Run `python3 scripts/build_sheet.py --input data.json --output <file>.xlsx`.
  3. If it prints `DATA CHECK FAILED`, correct the data and run again. Never work around it.
- Save the output where the user can download it (in claude.ai, the outputs folder `/mnt/user-data/outputs/`).
- Name the file `Vendor_Comparison_<RFQ-ID>_<Preliminary|Final>.xlsx`.
- Keep the JSON alongside it as `<RFQ-ID>_data.json`, so later stages can reuse it.

---

## Stage 1: `/comparison start`

### 1a. Ask for inputs (one message, form style)

Send exactly this, then wait:

```
🛒 New Vendor Comparison. Please copy, fill and send:

1. Item name:
2. Specification / grade / size:
3. Quantity (and per month / one-time):
4. Delivery city (North India):
5. Required by (date):
6. Must-have conditions (brand, certification, etc.), or "none":

📎 Already have vendor quotes? Attach them now (PDF / photo / Excel). It's optional.
⚖️ SOP weights: India Top-5 30% | North India 40% | Payment terms 30%. Reply "change weights" to adjust.
```

If something essential is missing (item, quantity or city), ask only for that.

Create the RFQ ID as `RFQ-<ITEM CODE, 2–6 letters>-<CITY CODE, 3 letters>-<YYYYMMDD>`, for example `RFQ-TMT-LDH-20261202`. Tell the user: *"Your reference number is RFQ-…, keep it for the next steps."*

### 1b. Research (use web search and web fetch)

1. **India's top 5 for this item.** Search for market share, capacity and revenue by product line (industry reports, annual reports, credible press). Rank them 1–5 as in `reference/scoring.md`. Prefer manufacturers; if the item is mainly sold through dealers, say so.
2. **North India presence, per vendor:**
   - plants or depots in North India (from the company's "locations" or "plants" page)
   - distance to the delivery city (approximate road km)
   - typical lead time
   - dealer network in the user's state
   - authorised dealers on public IndiaMART listings (`site:indiamart.com <item> <city>`); label these "Web research"
3. **Payment terms.** Real terms come from quotes. Before quotes, use any published terms, or record typical industry terms as `Estimate`.
4. **Indicative price, if public** (IndiaMART listing, published price list). Label it as `Web research`. Never invent a price; leave it `null`.
5. **Sales contact.** Find the official sales or enquiry email or phone number from the vendor's website, for Stage 2.
6. If the user attached quotes, read them. Those figures win, with `data_basis: "Quote"`.

Score North India suitability (0–10) using the rubric in `reference/scoring.md`, with a one-line reason. Do **not** calculate the other scores; the sheet's formulas do that.

Every key figure needs a row in `sources` (vendor, field, value, source, url, basis).

### 1c. Build and present

- `stage: "Preliminary"`; weights default to rank 30, north 40, payment 30, price 0.
- Run the script.
- In chat, show:
  1. **Recommendation** in one line: vendor, score and the main reason.
  2. A short table: Vendor | India Rank | North India facility | Lead time | Payment terms | Score.
  3. 2–3 risks or caveats, clearly saying what is an *estimate*.
  4. The download link.
  5. Next step: *"Type **/comparison rfq** to prepare quotation request emails to all 5 vendors."*

Then answer any follow-up questions conversationally. If a change affects the data (add or remove a vendor, change weights, a correction), update the JSON and **re-run the script**. Never hand-edit the Excel.

---

## Stage 2: `/comparison rfq`

1. Use the current RFQ's data. If this is a new chat, ask the user to attach the Preliminary Excel or give the RFQ ID and item details.
2. Ask **once** for any sender details you don't already have:
   - buyer company name
   - sender name and designation
   - phone and email
   - full delivery address (optional)
   - quote deadline (default: 5 working days)
3. Write one email per vendor using `reference/rfq-email.md` **exactly**. The RFQ ID must be in the subject.
4. **If a Gmail connector is available:** create one **draft** per vendor and tell the user the drafts are ready to review and send from Gmail. **Never send email yourself**, even if asked to "just send". Explain that drafts let them check first.
   **If Gmail is not available:** show each email in its own copy-ready block, with the To address.
5. Update the data:
   - `quote_status: "RFQ sent"`
   - `rfq_sent_date`: today (or the date the user says they sent it)
   - `follow_up_due`: the quote deadline

   Re-run the script (still `Preliminary`) so the **RFQ Tracker** sheet is current. Give the user the updated file.
6. Tell them: *"Once vendors reply, type **/comparison check RFQ-…** and I'll check which quotes have arrived."*

---

## Stage 3: `/comparison check <RFQ-ID>`

### 3a. Collect quotes

- **If Gmail is connected:**
  1. Search the mailbox for the RFQ ID (subject and body), including replies and forwarded mails.
  2. Match each reply to a vendor by sender domain or email.
  3. Open every reply and its attachments (PDF or Excel quotes).
  4. Also look for replies that dropped the RFQ ID: search for the vendor's domain and the item name since `rfq_sent_date`.
- **If Gmail is not connected, or as well as Gmail:** read any quotes the user has attached in chat.
- If the previous data isn't available in this chat, ask the user to attach the latest Excel (Preliminary or Tracker) and rebuild the vendor list from it.

### 3b. Extract each quote into the vendor's data

Extract these fields:
- `unit_price` (ex-GST, per the same unit as the request; convert if needed and note it in `remarks`)
- `gst_pct`
- `freight_per_unit` (0 if "freight included", and say so in remarks)
- `moq`, `lead_time_days`
- `advance_pct`, `credit_days`
- `payment_terms` (verbatim summary), `price_validity`, `warranty`, `certifications`
- `quote_ref`, `quote_received_date`

Then set `quote_status: "Quote received"` and `data_basis: "Quote"`. If the dispatch location in the quote changes the picture, update the North India score and its reason.

A vendor that refused is `Declined`. If there's no reply after the deadline, use `No response`.

### 3c. Check completeness, then decide

Show a status table first: Vendor | Status | Received on | Missing information.

| Situation | What to do |
|---|---|
| **All quotes received** | Build the **Final** sheet. |
| Some missing, deadline **not** passed | Show the status. Offer follow-up drafts (template in `reference/rfq-email.md`) and suggest checking again later. Build the Final sheet only if the user says "proceed". |
| Some missing, deadline **passed** | Recommend proceeding with the quotes received. Mark the others `No response` and build the Final sheet on the user's OK. |
| A quote is missing key fields (price or payment terms) | List what's missing and offer a short clarification email to that vendor. |

### 3d. Final sheet

- `stage: "Final"`; weights default to rank 25, north 35, payment 20, price 20, unless the user set others.
- Only vendors with `Quote received` can be ranked; the sheet marks the others "No quote".
- In chat, give:
  - the recommended vendor, landed cost per unit and payment terms
  - the total landed value for the full quantity (price + freight; GST shown separately)
  - the runner-up, and why
  - any negotiation lever (e.g. "Vendor B is 2% cheaper but asks 50% advance; ask Vendor A to match price for a 45-day credit")
  - the download link

---

## Honesty rules

- Never invent vendors, prices, contacts, plant locations or payment terms. Unknown means `null`; the sheet shows "Not available".
- Label every figure's basis: `Quote`, `Web research` or `Estimate`. The sheet greys out non-quote commercial cells.
- The Preliminary sheet is for shortlisting and RFQs, **not** for a purchase decision. Say so.
- Scraped or IndiaMART figures are indicative only.
- Do not send emails, place orders or contact vendors yourself. Prepare drafts; the user sends them.
