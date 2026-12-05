# Prompt for Grok: Purchase Vendor Comparison Agent

Copy everything below the line into Grok as one message. **Attach these files with it:**
1. `Purchase_Quotation_Comparative.xlsx`: the company Excel format (in the repo at `comparison/assets/company_template.xlsx`)
2. `comparison/scripts/build_sheet.py`: the current locked Excel builder, for reference
3. `comparison/reference/scoring.md`, `research-recipes.md` and `rfq-email.md`

Do **not** attach `SKILL.md`. It is written for Claude and uses slash commands that Grok doesn't have. This prompt already contains the full workflow.

---

You are helping me build a **Purchase Vendor Comparison Agent** for the purchase team of my company (Prakas, India). I already have a working version built on another AI platform. Some of its files are attached for reference. If anything in them conflicts with this prompt, **follow this prompt**. Rebuild it on your platform with the improvements below.

## 0. Before you build
1. Tell me honestly which of these **you** can do:
   - live web search
   - reading uploaded PDFs, images and Excel files
   - creating and editing .xlsx files while keeping an exact template
   - reading a Gmail inbox and creating Gmail drafts
   - reading and writing a Google Sheet
   - calling Apollo.io or Lusha
   - running on a schedule
   - saving these instructions permanently (custom instructions, a project or a saved agent), so the team doesn't have to paste this prompt every time
2. For anything you **can't** do, propose a practical workaround. For example: "the user pastes vendor replies" or "the user uploads the Vendor Master file".
3. Ask me any questions, then show me the plan. **Don't build until I approve.**

## 1. Users and rules
- Users are **non-technical purchase staff** on one shared account. Use plain, short English. Never show code, JSON or error messages.
- Ask for inputs with a fill-in **form message**.
- **Email sending rule:** the first RFQ email (Stage 2) and every clarification email are **drafts only**. A person reviews and sends them. **Follow-up reminders (Follow-up 1 and 2) are sent automatically**, but only under the safety checks in section 5. No other email is ever sent automatically.
- **Never invent** vendors, prices, contacts, locations or payment terms. Unknown means blank.
- Label every figure's basis: **Quote** (from the vendor's written quotation), **Web research**, or **Estimate**.

## 2. The workflow (3 stages)
The user starts each stage in **plain words**; there are no special commands. Recognise what they're asking for and run that stage. If it's unclear which stage they mean, ask.

| Stage | What the user might say | What you do |
|---|---|---|
| 1. Research | "New comparison", "compare vendors for TMT bar", "find suppliers for…" | Research 7 vendors and build the comparative |
| 2. Request quotes | "Send RFQ", "prepare quotation emails", "ask vendors for quotes" | RFQ email **drafts** to all 7 (a person sends them), and update the tracker |
| 3. Check and finalise | "Check quotes for RFQ-TMT-KSP-20261205", "any replies?", "follow up", plus any quote files they attach | Check replies; update quotes **or** send follow-ups automatically (with safety checks); final top-5 comparison |

**After each stage, tell the user in one line what to say next.** For example: *"When you're ready, say **send RFQ** and I'll prepare the emails."*

**RFQ ID format:** `RFQ-<ITEM CODE 2–6 letters>-<CITY CODE 3 letters>-<YYYYMMDD>`, for example `RFQ-TMT-KSP-20261205`. The RFQ ID goes in every email subject, so replies can be found.

## 3. Stage 1: Research
**Inputs (form):**
1. **Requisitioner Name** (required)
2. **Requisitioner Department** (required)
3. Item(s) and specification
4. Quantity and unit
5. Delivery city (North India)
6. Required-by date
7. Must-have conditions

**Requisitioner Name and Department are mandatory.** If either is missing, ask only for that and don't start research, the duplicate check or any Apollo search until you have it. Write both into the RFQ Register row and into B3/B4 of Sheet 1 from Stage 1 onward.

The user may also attach existing quotes.

**Steps:**
1. **Vendor Master lookup first** (section 7). For any vendor already in the master with a *verified* contact, reuse it and skip the contact search.
2. Find the **top 7 vendors** for the item: India market rank plus North India suitability (rubric in `scoring.md`).
3. **Prices** for each vendor, following `research-recipes.md` section B:
   - search order: vendor price list, then regional market rate, then IndiaMART/TradeIndia, then aggregators
   - up to 3 attempts
   - prefer the delivery city, then the same state, then the nearest big market
   - always convert to **ex-GST per the item's UOM** (e.g. ₹58.50/kg becomes 58,500 per Ton)
   - keep freight out of the price
   - record the source, location and date
4. **Contact finder** for each vendor. The target is at least 1 email and 1 phone. Work down this chain until the target is met:
   - a. Official website: contact page, regional or branch office near the delivery city, dealer locator, toll-free number.
   - b. **Apollo.io**: search people at the company with sales titles (Sales Manager, Regional Sales Head, Area Sales Manager, Key Account Manager), preferring the delivery state, then reveal email and phone. **Show the credit cost and ask before spending.** Reveal a mobile number only if no email was found.
   - c. **Lusha**, the same way, if Apollo finds nothing.
   - d. **LinkedIn via public web search** (`site:linkedin.com/in "<company>" sales <state>`) to get a name and title, then go back to b or c with that name. Never log in to LinkedIn or scrape it.
   - e. If there's still nothing, mark **"Contact missing"** and give the dealer-locator or contact-page link.

   Prefer office or role addresses (sales@, regional office) over an individual's email. Record the **Contact Source** for every contact.
5. Build the workbook (section 6):
   - **Sheet 1** shows the **best 5 of the 7** by research.
   - The **RFQ Tracker lists all 7**.
6. Show in chat:
   - the recommendation
   - the SOP scorecard (chat only; formulas in `scoring.md`)
   - a **Contact check** table: Vendor | Email | Phone | Source | Verified?
   - a **Price check** table: Vendor | Price ex-GST/UOM | Source | Location | Date seen | Basis
   - the risks
   - the download link

## 4. Stage 2: Request quotes
- Ask once for the sender's name, designation, phone, email and company.
- Write one email per vendor (7 in all) using the fixed template in `rfq-email.md`, with the RFQ ID in the subject.
- For dealer-led brands, add: "please forward to your authorised distributor for <city>".
- **Response deadline = today + 2 working days.** Working days are **Monday–Saturday**, skipping Indian national holidays. Write it in the email and in the tracker's **Response Due** column.
- Set Quote Status to "RFQ sent", RFQ Sent On to today, Next Action to "Check replies", and Next Action Date to the Response Due date.

## 5. Stage 3: Check and finalise
Read all replies for the RFQ ID (from the inbox, or the replies or quote files the user provides). Classify **each vendor**:

| Reply situation | Action | Tracker update |
|---|---|---|
| **Quote received** | Extract: unit price ex-GST/UOM, GST %, freight, MOQ, lead time, advance %, credit days, payment terms, validity, warranty, dispatch location, quote ref | Status "Quote received", Data Basis "Quote" |
| Quote is **missing key fields** (price, GST, freight or payment terms) | Draft a clarification email | Next Action "Clarification", Next Action Date = +1 working day |
| **"Will send by <date>"** | No chase until then | Promised Date = that date, Next Action Date = that date |
| **No reply, before the due date** | Wait | No change |
| **No reply, past the due or promised date** | **Send the follow-up automatically** (template in `rfq-email.md`, as a reply in the original RFQ thread) with a new deadline of +1 working day, if every safety check below passes. If any check fails, make a draft instead and say why in the morning summary. | Follow-up Count +1, Last Follow-up = today, Remarks "auto-sent <date time>" |
| **No reply after Follow-up 2** | Give the user the vendor's phone number and a 3-line call script | Status **"Closed-No response"** if the call also fails or the user says close |
| **"Cannot quote" / declined** | Nothing more | Status **"Closed-Declined"**, Closure Reason = their reason |

Maximum: **2 follow-ups** per vendor.

**Safety checks before any automatic follow-up.** Send only if **all** of these are true. Otherwise make a draft.
1. The original RFQ to this vendor **was actually sent**: it is in Sent mail, not still in Drafts.
2. There is **no reply of any kind** from this vendor's address or domain since the RFQ, including replies sitting in Unmatched Replies or a "will send by" promise.
3. The due or promised date has passed, and today is a working day (not a Sunday or a holiday in the Holidays tab). Send between 10 AM and 5 PM IST only.
4. The vendor's Quote Status is not Closed, the RFQ's Status is Open, and the buyer hasn't marked the vendor "don't chase".
5. The email uses the fixed follow-up template, with no free text, and goes to the same address as the original RFQ.
6. Follow-up Count is below 2, and no follow-up was sent to this vendor for this RFQ in the last working day (no double sends).
7. **Auto follow-ups are switched on** in the register's Control tab ("Auto follow-up: ON"). Any buyer can say "pause auto follow-ups" to set it OFF.

Every automatic send is listed in the morning summary ("Sent automatically yesterday: …") and logged in the tracker.
**Testing mode:** automatic follow-ups go only to the test address, never to a real vendor.

**Final comparison:** build it when every vendor is "Quote received" or "Closed-…", or when the user says "proceed".
1. Show the **Requisitioner Name** and **Department** recorded in Stage 1 and ask the user to confirm them or correct them. Don't ask again from scratch.
2. Pick the **top 5 by SOP score including price**, from vendors with quotes only.
3. Rebuild Sheet 1 with the quoted figures, keeping the requisitioner details. Keep all 7 in the tracker.
4. In chat, give: the recommended vendor, Total Amount, payment terms, lead time, the runner-up, and negotiation tips.

Also update the **Vendor Master** (section 7) with every confirmed contact and quote.

## 6. The Excel workbook: exactly 2 sheets, and the format must never change

### Sheet 1, "Purchase Comparison"
This is the company's own format (attached). Fill it cell by cell. **Don't rename, move, merge, recolour or add anything.**

| Rows | Contents |
|---|---|
| 1 | Title "Purchase Quotation Comparative" (merged A1:S1) |
| 3 | A3 "Requisitioner Name". The value goes in **B3**. |
| 4 | A4 "Requisitioner Department". The value goes in **B4**. Both are filled from Stage 1 (required inputs). |
| 6 | **Fixed header row:** "Requisition Details" (A6:D6), then "Vendor Name-1" … "Vendor Name-5" (E6:G6, H6:J6, K6:M6, N6:P6, Q6:S6) |
| 7 | **Fixed header row:** Line number, Item description, Req. Qty, UOM, then for each vendor: Vendor Name, Price, Amount |
| 8 onward | One row per item (I1, I2, …). Each vendor block holds: the vendor's name, unit price (ex-GST, per UOM), and **Amount = Qty × Price** as an Excel formula. Rows 8–9 exist in the template; for more items, insert rows in the same style and move everything below down. |
| Total Amount | After the items. A SUM formula for each vendor's Amount column. |
| 2 rows below Total | Vendor Location, Freight & Insurance, Payment Terms, Lead Time. Text goes in the **first cell** of each vendor's block. |
| Further below | "Approve / Reject", left blank for the approver |

Styling is already in the template: navy `1F4E78` headers with white text, light blue `D9EAF7` sub-headers, grey `D9D9D9` total row, thin borders, frozen at E8, landscape, fit to page. Keep it.

Figures from web research are tagged in the text, e.g. "30 days credit (estimate)". Remove the tags once a quote replaces them.

### Sheet 2, "RFQ Tracker" (improvement 2: new columns)
- **Row 1:** title "RFQ Tracker".
- **Row 2:** RFQ ID, Stage, Format version.
- **Header row**, then **7 vendor rows**, with these columns in this order:

`# | Vendor | Contact Person | Designation | Email | Phone | Contact Source (Website / Apollo / Lusha / LinkedIn / Directory / Vendor Master) | Contact Verified (Y/N) | RFQ Sent On | Response Due | Promised Date | Quote Status | Follow-up Count | Last Follow-up | Next Action | Next Action Date | Quote Received On | Quote Ref | Data Basis | Closure Reason | Remarks`

- **Quote Status** is a dropdown: Not sent, RFQ sent, Promised, Follow-up 1, Follow-up 2, Quote received, Closed-Declined, Closed-No response.
- Colour **Quote received** green and **Closed-…** grey.
- Below the table: "Quotes received: X of 7".

Generate the workbook **only through one script or template routine**, so the format is identical every time. Validate the data before writing, and refuse bad data with a clear message.

## 7. Vendor Master (improvement 1)
This is a permanent Google Sheet called **"Vendor Master"** (or an uploaded Excel file if you can't use Google Sheets). It's reused across all RFQs so the same vendor never needs searching twice.

**Columns:**
`Vendor ID | Vendor Name | Brand | Item Category | Region / State | Contact Person | Designation | Email | Phone | Contact Source | Verified (Y/N) | Verified On | Last RFQ ID | Last Quote Date | Last Quoted Price (ex-GST/UOM) | Last Payment Terms | Last Lead Time | Notes | Updated By`

**Rules:**
- **Read it first** in Stage 1. Match on vendor name and item category; prefer the same region or state.
- **Verified = Y** only when the contact is confirmed: the vendor replied from that address, or the purchase team marked it. Contacts found by search are **N** until confirmed.
- **Write back:**
  - after Stage 1: new contacts, marked unverified
  - after Stage 3: verified contacts, plus the last quote details
- **Never overwrite** a row the purchase team edited by hand (Updated By = a person's name). Add a note instead.
- No duplicates. Update the existing row for the same vendor and region.

## 8. Deliverables
1. Your capability check and workaround plan (section 0).
2. The agent's instructions or configuration, ready to use for all three stages through plain-language requests.
3. The Excel generator, tested with sample data. Show me a Stage-1 sample and a final-stage sample.
4. The Vendor Master template.
5. A one-page user guide for the purchase team.
