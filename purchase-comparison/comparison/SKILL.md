---
name: comparison
description: Purchase vendor comparison for the purchase team. It finds India's top 5 vendors for an item, judges them on North India suitability and payment terms, writes RFQ emails, tracks quotes, and fills the company's "Purchase Quotation Comparative" Excel format, first from web research and then from the vendors' quotes. Use when the user types "/comparison start", "/comparison rfq", "/comparison check", or asks to compare vendors or suppliers, send RFQs, check quotes received, or make or update a quotation comparative sheet.
---

# Purchase Vendor Comparison

Users are **non-technical purchase staff**:
- Use plain, short English.
- Ask for inputs one screen at a time.
- Never show JSON, code or error traces. If something fails, fix it yourself and retry.

## The cycle

| Command | Stage | Output |
|---|---|---|
| `/comparison start` | 1. Research | The company comparative sheet, **filled from web research**, plus a recommendation in chat |
| `/comparison rfq` | 2. RFQ emails | One email per vendor (Gmail drafts if Gmail is connected); the RFQ Tracker updated |
| `/comparison check <RFQ-ID>` | 3. Quotes | Quote status; confirms the Requisitioner Name and Department; **updates the same sheet with quoted figures** |
| `/comparison weights` | Change SOP weights | A new recommendation in chat (the sheet doesn't change) |

If the user just describes a need ("compare vendors for cement"), start at Stage 1. If they upload quotes, go to Stage 3. If they attach an existing comparative sheet and ask for a change, follow **Editing an existing sheet** below.

## THE GOLDEN RULE: the company format never changes

The workbook always has exactly **2 sheets**:
1. **"Purchase Comparison"**: the company's own format, from `assets/company_template.xlsx`.
2. **"RFQ Tracker"**: contacts, quote status, and the data basis for each vendor.

Rules:
- Create or update the workbook **only** with `scripts/build_sheet.py`. Never build or edit a workbook any other way.
- **Rows 6–7 are fixed headers.** Never rename, reorder, merge, colour or add anything. The template sets the layout.
- `python3 scripts/build_sheet.py --example` shows the exact data shape. Build with `--input data.json --output <file>.xlsx`.
- If it prints `DATA CHECK FAILED`, correct the data and run again. Never work around it.
- Save the file where the user can download it (in claude.ai, `/mnt/user-data/outputs/`).
- Name the file `Purchase_Comparative_<RFQ-ID>.xlsx`. It is **the same file name in every stage**: Stage 3 updates it rather than creating a new type of sheet.
- Also keep `<RFQ-ID>_data.json` next to it for later stages.

### Where each piece of data goes (for orientation; the script places it)

| Sheet cell or area | Data field |
|---|---|
| B3 Requisitioner Name, B4 Requisitioner Department | `requisitioner.name`, `requisitioner.department`. **Required in Stage 1** (the script refuses to build without them). |
| Rows 8 onward: Line number, Item description, Req. Qty, UOM | `items[]`: `description`, `qty` (number), `uom`. Line numbers I1, I2… are automatic; rows are added in the same style for more than 2 items. |
| Each vendor block: Vendor Name, Price, Amount | `vendors[i].name`, `vendors[i].prices[k]` (one per item, ex-GST unit price, `null` if unknown). Amount = Qty × Price, and Total Amount, are Excel formulas. |
| Vendor Location / Freight & Insurance / Payment Terms / Lead Time | `location`, `freight_insurance`, `payment_terms`, `lead_time` (short text) |
| RFQ Tracker | `contact_name`, `contact_email`, `contact_phone`, `rfq_sent_date`, `quote_status`, `quote_received_date`, `quote_ref`, `follow_up_due`, `data_basis`, `remarks` |
| Approve / Reject row | Left blank, for the approver |

Vendor order: put the recommended vendor as **Vendor 1**, then by preference, up to 5 vendors.

---

## Stage 1: `/comparison start`

### 1a. Ask for inputs (one message, form style)

Send exactly this, then wait:

```
🛒 New Vendor Comparison. Please copy, fill and send:

1. Requisitioner Name (required):
2. Requisitioner Department (required):
3. Item(s) and specification (one per line if more than one):
4. Quantity and unit for each item (e.g. 200 MT, 50 Nos):
5. Delivery city (North India):
6. Required by (date):
7. Must-have conditions (brand, certification, etc.), or "none":

📎 Already have vendor quotes? Attach them now (PDF / photo / Excel). It's optional.
```

If something essential is missing (requisitioner name, requisitioner department, item, quantity or city), ask only for that. **Don't start research without the requisitioner name and department.**

Create the RFQ ID as `RFQ-<ITEM CODE, 2–6 letters>-<CITY CODE, 3 letters>-<YYYYMMDD>`, for example `RFQ-TMT-LDH-20261203`. Tell the user: *"Your reference number is RFQ-…, keep it for the next steps."*

### 1b. Research (use web search and web fetch)

1. **India's top 5 for this item.** Search for market share, capacity and revenue by product line (industry reports, annual reports, credible press), as in `reference/scoring.md`. Prefer manufacturers.
2. **North India suitability, per vendor:**
   - plant or depot in North India, and distance to the delivery city
   - typical lead time
   - dealers in the user's state
   - public IndiaMART listings (`site:indiamart.com <item> <city>`) for North India dealers
3. **Payment terms.** Use any published terms, or typical terms clearly marked "(estimate)".
4. **Prices: a required step.** Follow `reference/research-recipes.md` section B for **every** vendor:
   - work through the search order, with up to 3 attempts using different search terms
   - prefer the delivery city or state
   - convert every price to **ex-GST per the item's UOM** (e.g. ₹58.50/kg becomes 58500 per Ton), with freight kept out of the price
   - record source, location and date in `remarks`
   - **Never invent a price.** If there's no vendor price, use a market rate tagged as an estimate. If nothing is found after 3 attempts, leave it blank and explain.
5. **Contacts: a required step.** Follow `reference/research-recipes.md` section A for **every** vendor:
   - official contact page, then a regional or branch office near the delivery city, then the dealer locator, then toll-free, and directories only as a last resort
   - target is **at least 1 email and 1 phone** per vendor, with up to 3 attempts
   - office addresses before an individual's email
   - label each contact's source in `remarks`
6. If the user attached quotes, read them. Those figures win, and that vendor's `data_basis` is `"Quote"`.

**Before building the sheet**, check that steps 4 and 5 were really done for every vendor. If any vendor is missing a price or a contact, run its remaining search attempts now. Don't hand over the sheet and wait for the user to ask again.

Text rules for web figures (rows 12–15): add "(estimate)" or "(web)" inside the text, for example `30 days credit (estimate)`, so readers of Sheet 1 can see it isn't a quoted figure. In the RFQ Tracker, set `data_basis: "Web research"` or `"Estimate"`.

### 1c. Build and present

- Data: `stage: "Preliminary"`, requisitioner name and department from the form, `quote_status: "Not sent"`.
- Run the script.
- In chat, show:
  1. **Recommendation** in one line: vendor and main reason.
  2. **The SOP scorecard, in chat only** (it is not in the sheet), following `reference/scoring.md`: Vendor | India Rank | North India score and reason | Payment score | Weighted total. Default weights: Rank 30%, North India 40%, Payment 30%.
  3. **Contact check** and **Price check** tables, in exactly the format of `reference/research-recipes.md` section C, with a line under each table for anything still missing.
  4. 2–3 risks or caveats, saying clearly which figures are estimates.
  5. The download link.
  6. Next step: *"Type **/comparison rfq** to prepare quotation request emails to these vendors."*

The same contact and price rules apply whenever vendors are added later, for example "add Kamdhenu". Research the new vendor fully before rebuilding.

---

## Stage 2: `/comparison rfq`

1. Use the current RFQ's data. In a new chat, ask the user to attach the comparative sheet and read it with `--read` (see **Editing**).
2. Ask **once** for any sender details you don't already have:
   - buyer company name
   - sender name and designation
   - phone and email
   - delivery address (optional)
   - quote deadline (default: 5 working days)
3. Write one email per vendor using `reference/rfq-email.md` **exactly**, with the RFQ ID in the subject.
4. **If a Gmail connector is available:** create one **draft** per vendor and tell the user to review and send them from Gmail. **Never send email yourself.**
   **If Gmail is not available:** show each email in a copy-ready block, with the To address.
5. Set `quote_status: "RFQ sent"`, `rfq_sent_date`, and `follow_up_due` (the deadline). Rebuild the same file, and give the user the updated sheet.
6. Tell them: *"Once vendors reply, type **/comparison check RFQ-…**."*

---

## Stage 3: `/comparison check <RFQ-ID>`

### 3a. Collect quotes
- **Gmail connected:**
  1. Search for the RFQ ID, including replies and forwards.
  2. Match each reply to a vendor by sender domain.
  3. Read the body and the attachments.
  4. Also search the vendor's domain and the item name since `rfq_sent_date`, to catch replies without the RFQ ID.
- **Otherwise, or as well:** read quotes the user attached.
- If you don't have the earlier data in this chat, ask the user to attach the latest comparative sheet and read it with `--read`.

### 3b. Show status first
Show a table: Vendor | Status | Received on | Missing information.

| Situation | What to do |
|---|---|
| All quotes in | Continue to 3c. |
| Some missing, deadline not passed | Offer follow-up drafts (`reference/rfq-email.md`). Continue to 3c only if the user says "proceed". |
| Some missing, deadline passed | Recommend proceeding. Mark the missing ones `No response` on the user's OK. |
| A quote is missing price or payment terms | List what's missing and offer a clarification email. |

### 3c. Requisitioner details (confirm)
They were collected in Stage 1. Show them and ask: *"Requisitioner: **<name>, <department>**. Is this still correct?"* Change them only if the user corrects them. If an older sheet has them blank, ask for both.

### 3d. Update the sheet with quotes
For each vendor that quoted, replace the web figures with the quoted figures:
- `prices[k]`: ex-GST unit price per item, in the same unit as the item's UOM. If you convert, say so in `remarks`.
- `location`: the dispatch location named in the quote.
- `freight_insurance`: e.g. "Included", "Extra ₹800/MT", "Insurance by buyer".
- `payment_terms`: e.g. "30% advance, balance 30 days".
- `lead_time`: e.g. "7 days from PO".
- `quote_status: "Quote received"`, `data_basis: "Quote"`, `quote_received_date`, `quote_ref`.

Then:
- Remove the "(estimate)" or "(web)" tags for vendors that quoted.
- Vendors without a quote: keep their web figures with tags, and set `No response` or `Declined`.
- Set `stage: "Final"`. Rebuild the **same file name**.

In chat, give:
- the recommended vendor, and their Total Amount from the sheet
- the payment terms and lead time
- the runner-up, and why
- any negotiation lever (e.g. "B is 2% cheaper but asks 50% advance; ask A to match on price")
- the SOP scorecard (chat only); Final weights default to Rank 25%, North India 35%, Payment 20%, Price 20%
- a reminder that only vendors who quoted can be recommended
- the download link

---

## Editing an existing sheet (any stage, including a new chat)

1. Read it: `python3 scripts/build_sheet.py --read <attached.xlsx> > <RFQ-ID>_data.json`.
2. Change the data as the user asks: add or remove an item or vendor, correct a price, swap vendor order, and so on.
3. Rebuild with `--input`/`--output`. **Never edit cells directly.** Rebuilding keeps the format exact.
4. If the attached file isn't in the company format (`--read` fails), say so, and offer to start a new comparative from it.

## Honesty rules
- Never invent vendors, prices, contacts, locations or payment terms. Unknown means blank (`null`).
- Web or estimated figures are tagged "(estimate)" or "(web)" in the text, and `data_basis` in the tracker. Only quotes count as confirmed.
- Don't present the research-stage sheet as a purchase decision. The decision uses quoted figures.
- Do not send emails, place orders or contact vendors yourself. Prepare drafts; the user sends them.
