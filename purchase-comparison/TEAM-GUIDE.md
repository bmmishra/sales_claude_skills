# Vendor Comparison: Guide for the Purchase Team

## One-time setup (5 minutes, done once on the team's Claude account)

1. Open **claude.ai** → click your name (bottom-left) → **Settings** → **Capabilities**.
2. Turn **ON** "Code execution and file creation". It is needed to create the Excel file.
3. Under **Skills**, click **Upload skill** and choose `comparison.zip`.
4. Make sure the **comparison** skill is switched **ON**.
5. *(Recommended)* **Settings → Connectors → Gmail → Connect** with the purchase mailbox. Claude can then:
   - save the RFQ emails as **drafts** for you
   - find vendor replies automatically
6. In each new chat, keep **Web search** ON (the tools / "+" menu under the message box).

## Daily use: 3 steps

### Step 1: Start a comparison
Type: **`/comparison start`**

- Claude sends a short form. Fill it in and send it.
- If you already have quotes, attach them with 📎.
- You get:
  - the top 5 vendors
  - a recommendation
  - a **Preliminary Excel** to download
  - a **reference number** (for example `RFQ-TMT-LDH-20261202`). **Note it down.**

### Step 2: Send quotation requests
Type: **`/comparison rfq`**

- Claude asks for your name and company details once, then prepares one email per vendor.
- With Gmail connected, the emails appear in **Gmail → Drafts**. Check each one and press **Send**.
- Claude never sends emails by itself.

### Step 3: Check quotes and get the final sheet
Type: **`/comparison check RFQ-TMT-LDH-20261202`** (use your reference number)

- Claude checks the mailbox (or the quotes you attach) and shows who has replied.
- **If all quotes are in**, you get the **Final Excel**, ready for a decision.
- **If some are missing**, Claude offers reminder emails. Run the check again later, or type **"proceed"** to decide with the quotes you have.

Note that Claude does not watch the mailbox on its own. **Run step 3 whenever you want to check.**

## Tips

- You can chat normally at any time, for example:
  - "Why not vendor B?"
  - "Remove vendor D"
  - "Add Kamdhenu"
  - "Make payment terms 50%"
- To change the SOP weights, type **`/comparison weights`**, or edit the yellow cells in the Excel.
- **Starting a new chat for step 2 or 3?** Attach the latest Excel file so Claude has the history.
- **Grey cells** in the sheet are estimates from research, not vendor quotes.
- The **Preliminary** sheet is for shortlisting. Make the purchase decision only on the **Final** sheet.

## What's in the Excel (the same format every time)

| Sheet | What it shows |
|---|---|
| **Decision** | Recommended vendor, scores, weighted total, rank, reasons, risks, next steps |
| **Details** | North India plant or depot, distance, lead time, price, GST, freight, landed cost, MOQ, advance %, credit days, warranty |
| **RFQ Tracker** | Who was sent the RFQ, quote status, dates, quote reference |
| **Sources** | Where each figure came from (quote, website, or estimate) |
