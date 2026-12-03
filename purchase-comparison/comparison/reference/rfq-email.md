# RFQ Email Template (fixed)

Write one email per vendor. Keep this structure **exactly**. Only fill the `{…}` fields.

The RFQ ID **must** appear in the subject. Stage 3 finds the replies by searching the mailbox for it.

---

**Subject:** {RFQ_ID} | Request for Quotation: {ITEM} | {BUYER_COMPANY}

Dear {CONTACT_NAME or "Sales Team"},

{BUYER_COMPANY} invites your quotation for the following requirement:

| Item | Specification | Quantity | Delivery Location | Required By |
|---|---|---|---|---|
| {ITEM} | {SPEC} | {QUANTITY} | {DELIVERY_ADDRESS_OR_CITY} | {REQUIRED_BY} |

Please include the following in your quotation:

1. Unit price (ex-GST) and applicable GST %
2. Freight up to {DELIVERY_CITY}: included, or charged separately per unit
3. Minimum order quantity (MOQ)
4. Lead time from PO to delivery
5. **Payment terms:** advance % (if any) and credit days
6. Price validity period
7. Warranty or guarantee, and certifications (BIS, ISO, etc.)
8. Dispatch location (plant or depot) for North India supply

{ONLY IF THE VENDOR SELLS THROUGH DEALERS: "If supply to {DELIVERY_CITY} is handled by your authorised distributor, please forward this RFQ to them and copy us in your reply."}

Please send your quotation by **{QUOTE_DEADLINE}**, replying to this email with the subject line unchanged (keep **{RFQ_ID}**).

Regards,
{SENDER_NAME}
{SENDER_DESIGNATION}, Purchase Department
{BUYER_COMPANY}
{SENDER_PHONE} | {SENDER_EMAIL}

---

## Follow-up template (for vendors that have not replied)

**Subject:** Re: {RFQ_ID} | Request for Quotation: {ITEM} | {BUYER_COMPANY}

Dear {CONTACT_NAME or "Sales Team"},

This is a reminder about our RFQ {RFQ_ID} for {QUANTITY} of {ITEM}, sent on {RFQ_SENT_DATE}. We have not yet received your quotation.

Please share it by **{NEW_DEADLINE}** so that we can include you in our evaluation.

Regards,
{SENDER_NAME}

## Rules

- Never invent a contact name. Use "Sales Team" if none is known.
- Prefer the vendor's official sales or enquiry email from its website. If only a web form exists, say so and give the form link instead of an email address.
- The default quote deadline is **5 working days** from today, unless the user gives one.
- Do not mention competitors, target prices, or other vendors' quotes.
