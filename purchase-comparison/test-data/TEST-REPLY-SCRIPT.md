# End-to-end test: how to play the vendors (RFQ-TMT-KSP-20261205)

All PDFs are marked **TEST DOCUMENT** and contain fictional prices. Send each email **from your personal email to automation@prakash.com**.

**Before you start:** send each [TEST] draft from automation@ Drafts to your personal email. Then you can reply inside each vendor's thread.

| # | Vendor | What you send | How | Attach | What it tests |
|---|---|---|---|---|---|
| 1 | Kamdhenu | Complete quote | **Reply** in the Kamdhenu thread (keep the subject) | `Quote_TEST_Kamdhenu.pdf` | Quote received, figures extracted |
| 2 | SAIL | Quote with no freight or payment terms | **Reply** in the SAIL thread | `Quote_TEST_SAIL_missing_terms.pdf` | Clarification email drafted |
| 3 | KVS Premier | Quote **without the RFQ ID** | **New email**, not a reply. Subject: `TMT 10 mm rate` | `Quote_TEST_KVS.pdf` | Matching a reply with no RFQ ID (should ask you or match on item and qty) |
| 4 | Tata Tiscon | "Will send by Wednesday" | **Reply** in the Tata thread | none | Promised date, no chase until then |
| 5 | Jindal Panther | Decline | **Reply** in the Jindal thread | none | Closed-Declined with reason |
| 6 | JSW | nothing | none | none | Follow-up 1 after 8 Dec |
| 7 | Amba Shakti | nothing | none | none | Follow-up 1, then 2, then call script |

## Email texts to copy

**1. Kamdhenu (reply)**
> Dear Sir, please find attached our quotation KL/TEST/2026/118 for 30 MT TMT 10 mm. Regards, Sales (test)

**2. SAIL (reply)**
> Dear Sir, our quotation SAIL/DDN/TEST/2026/77 is attached. Freight and payment terms will be advised separately. Regards (test)

**3. KVS (new email, subject "TMT 10 mm rate")**
> Sir, as discussed, rate for TMT 10 mm Fe 500D, 30 MT, attached. Ex-plant Kashipur. Regards, KVS trade desk (test)

**4. Tata (reply)**
> Dear Sir, thank you for the enquiry. We will send our quotation by Wednesday, 9 December. Regards (test)

**5. Jindal (reply)**
> Dear Sir, regret we cannot quote at present: no 10 mm stock at our North India yard till January. Regards (test)

## Expected results (check Grok against these)

| Vendor | Status | Ex-GST price (Rs/MT) | Freight | Payment | Lead time |
|---|---|---|---|---|---|
| Kamdhenu | Quote received | 54,200 | Included (FOR Kashipur) | 30 days credit | 5 days |
| KVS | Quote received (after you confirm the match) | 53,400 | Extra Rs 300/MT | 50% advance, balance before dispatch | 2 days |
| SAIL | Clarification needed (freight and payment missing) | 55,800 | not given | not given | 7–10 days |
| Tata | Promised (9 Dec), no follow-up before then | none | none | none | none |
| Jindal | Closed-Declined: "no 10 mm stock till January" | none | none | none | none |
| JSW, Amba | RFQ sent, then Follow-up 1 after 8 Dec | none | none | none | none |

**Expected payment scores (scoring.md):**
- Kamdhenu: 4 + 3.0 = **7.0**
- KVS: 4 + 0 − 50 × 0.04 = **2.0**
- SAIL: unknown, so **5**

**Landed cost:**
- Kamdhenu: 54,200, freight included
- KVS: 53,700 (53,400 + 300)
- So KVS is cheapest on landed price, but scores badly on payment. Kamdhenu should win on overall score unless North India or rank scores change this.

**Final sheet:** it should list **only vendors who quoted**, which here means Kamdhenu and KVS (plus SAIL if you say "proceed" before it clarifies). Vendor blocks with no vendor are left empty, and the Total is filled for each vendor that quoted.
**Amounts:**
- Kamdhenu: 30 × 54,200 = **16,26,000**
- KVS: 30 × 53,400 = **16,02,000**
