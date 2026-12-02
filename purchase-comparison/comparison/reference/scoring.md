# Scoring Rules (SOP)

The SOP has three points: **India's top 5**, **Best suited for North India**, **Payment terms**.
**Landed price** is a fourth, optional criterion. It is used once real quotes exist.

Three of the four scores are calculated by **Excel formulas inside the sheet**. Claude scores only the North India criterion, using the rubric below.

| Criterion | Who scores | Rule |
|---|---|---|
| India Top-5 Rank | Formula | Score = 11 − rank (#1 = 10, #5 = 6). Not ranked = 3. |
| North India Suitability | **Claude, using the rubric below** | 0–10, with a one-line reason |
| Payment Terms | Formula | 4 + credit days ÷ 10 − advance % × 0.04, capped 0–10. Unknown = 5 (neutral). |
| Landed Price | Formula | 10 × lowest landed cost ÷ this vendor's landed cost. Unknown = 5. |

Weighted Total (/100) = 10 × Σ(score × weight) ÷ Σ weights.

**Payment score examples:**
- 45 days credit, 0% advance = 8.5
- 30 days credit = 7.0
- 0 days credit, 0% advance = 4.0
- 100% advance = 0.0

## Default weights

| Stage | Rank | North India | Payment | Price |
|---|---|---|---|---|
| Preliminary (no quotes yet) | 30% | 40% | 30% | 0% |
| Final (quotes received) | 25% | 35% | 20% | 20% |

The user can change the weights in chat ("change weights to …"), or by editing the yellow cells in the sheet. Weights must total 100%.

## How to rank "India's Top 5"

Rank by **national market position for this item**. Use evidence in this order:
1. Market share or installed capacity: industry reports, the company's annual report, or credible press.
2. Revenue from this product line.
3. Brand recognition and BIS/ISI approvals for the item.

Record the evidence for each rank in the Sources sheet. If ranking evidence is weak, say so in the Sources sheet as "Estimate".

## North India Suitability rubric (0–10)

"North India" means Punjab, Haryana, Delhi NCR, Himachal Pradesh, J&K, Ladakh, Uttarakhand, Uttar Pradesh, Rajasthan and Chandigarh.

Start from the delivery city given by the user.

| Score | Meaning |
|---|---|
| 9–10 | Plant or company depot **within 300 km** of the delivery city, lead time ≤ 7 days, an authorised dealer or service presence in the same state |
| 7–8 | Plant or depot in North India (300–700 km), lead time 7–12 days, dealers in North India |
| 5–6 | Supplied into North India through dealers or distributors only, no own facility; lead time 12–20 days |
| 3–4 | Ships from West, South or East India, a thin North India network, lead time 20–30 days |
| 0–2 | No North India presence found, or the vendor does not serve the region |

Adjust by ±1 for:
- known service quality issues or awards in the region
- freight advantage or disadvantage
- local stock availability

Always write the reason, for example "Plant at Bawal (Haryana), ~280 km; 4-day lead time; 15 dealers in Punjab".

## Data basis labels (shown in the sheet)

| Label | Use when |
|---|---|
| `Quote` | The figure is from the vendor's written quotation. |
| `Web research` | The figure is from the vendor's site, an annual report, press, or an IndiaMART listing. |
| `Estimate` | The figure is industry-typical or inferred. Never present an estimate as fact. |
