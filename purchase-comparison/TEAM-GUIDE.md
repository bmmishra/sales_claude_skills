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

- Claude sends a short form. Fill it in and send it. **Requisitioner Name and Department are required.**
- If you already have quotes, attach them with 📎.
- You get:
  - the top 5 vendors
  - a recommendation
  - the **comparative Excel** (company format, filled from research) to download
  - a **reference number** (for example `RFQ-TMT-LDH-20261202`). **Note it down.**

### Step 2: Send quotation requests
Type: **`/comparison rfq`**

- Claude asks for your name and company details once, then prepares one email per vendor.
- With Gmail connected, the emails appear in **Gmail → Drafts**. Check each one and press **Send**.
- Claude never sends emails by itself.

### Step 3: Check quotes and get the final sheet
Type: **`/comparison check RFQ-TMT-LDH-20261202`** (use your reference number)

- Claude checks the mailbox (or the quotes you attach) and shows who has replied.
- **If all quotes are in**, Claude confirms the Requisitioner Name and Department you gave in Step 1 and updates the comparative with the quoted prices.
- **If some are missing**, Claude offers reminder emails. Run the check again later, or type **"proceed"** to decide with the quotes you have.

Note that Claude does not watch the mailbox on its own. **Run step 3 whenever you want to check.**

## Tips

- You can chat normally at any time, for example:
  - "Why not vendor B?"
  - "Remove vendor D"
  - "Add Kamdhenu"
  - "Make payment terms 50%"
- To change the SOP weights, type **`/comparison weights`**.
- **Starting a new chat for step 2 or 3?** Attach the latest comparative Excel so Claude has the history.
- Text marked **(estimate)** or **(web)** is from research, not a vendor quote.
- Make the purchase decision only after Step 3, when the sheet has quoted prices.

## What's in the Excel (your company format, every time)

| Sheet | What it shows |
|---|---|
| **Purchase Comparison** | The company's *Purchase Quotation Comparative*: requisitioner, items, each vendor's Price and Amount, Total Amount, Vendor Location, Freight & Insurance, Payment Terms, Lead Time, Approve / Reject |
| **RFQ Tracker** | Vendor contacts, RFQ sent date, quote status, quote reference, and the **Data Basis** for each vendor (Quote, or Web research / Estimate) |

- Step 1 fills the sheet from web research. Figures marked "(estimate)" or "(web)" aren't confirmed by the vendor.
- Step 1 needs the **Requisitioner Name and Department**; Claude won't start without them. Step 3 updates the **same sheet** with the quoted figures.
- Scores and the recommendation appear **in chat**. The sheet stays exactly in the company format.
- Need a change (add an item, fix a price)? Attach the sheet and ask. Claude rebuilds it in the same format. Don't change the layout by hand.
