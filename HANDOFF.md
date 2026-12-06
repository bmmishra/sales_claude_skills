# Handoff: where we left off (3 Dec 2026)

## Done so far
1. **AI Sales Team skills:** installed and tested with `/sales prospect https://www.enmovil.ai/`. Result: 65/100, Grade B. The report is `PROSPECT-ANALYSIS.md`, which is git-ignored, so it is not in the repo.
2. **Purchase vendor comparison skill (`/comparison`).** Folder: `purchase-comparison/`.
   - `comparison/SKILL.md` covers 3 stages:
     - `start`: research India's top 5 vendors and create the Preliminary Excel
     - `rfq`: write RFQ email drafts
     - `check RFQ-ID`: collect quotes and create the Final Excel
   - `comparison/scripts/build_sheet.py`: the **locked** Excel format. 4 sheets (Decision, Details, RFQ Tracker, Sources), 5 vendor rows, formula-based scores.
   - `comparison/reference/scoring.md`: SOP scoring rules. Default weights: Preliminary 30/40/30/0, Final 25/35/20/20 (rank / North India / payment / price).
   - `comparison/reference/rfq-email.md`: fixed RFQ and follow-up email templates.
   - `TEAM-GUIDE.md`: guide for the purchase team. `package.sh` builds `dist/comparison.zip` (claude.ai → Settings → Capabilities → Skills → Upload).

## Current situation
- The user is testing the skill in their personal claude.ai account first. Production will be one shared claude.ai login, **it@prakas.com**, used by 3 teams: Purchase, Sales and HR.
- The requirement is for each team's emails to go from its own address: purchase@, sales@, hr@prakas.com.
- **Finding:** the claude.ai Gmail connector `create_draft` has **no "from" field**. Drafts are always from the connected account.

## Options given to the user
- **Option 1, one account:** add purchase@, sales@ and hr@ as aliases or Google Groups of it@, plus Gmail "Send mail as". The user changes the From address on each draft before sending.
- **Option 2, recommended:** a separate Claude login per team, or a Claude Team plan with org-shared skills. This removes the manual From change and protects HR privacy.

## DONE (3 Dec): company Excel format
- `build_sheet.py` v2.0 fills `assets/company_template.xlsx` (the company "Purchase Quotation Comparative") cell by cell. There are exactly 2 sheets: "Purchase Comparison" (company format; rows 6–7 are fixed headers) and "RFQ Tracker".
- Stage 1 fills the sheet from web research, with "(estimate)" or "(web)" tags in the text. Stage 3 asks for the Requisitioner Name and Department and rebuilds the same file with quoted figures.
- SOP scores are shown in chat only. `--read` turns an existing sheet back into JSON for editing. Extra items add rows in the same style.
- 3 Dec: contacts and prices are now required research steps (reference/research-recipes.md): search order, 3 retries, unit/GST normalisation, check tables in chat.
- PARKED (3 Dec): user tested the research-recipes update and results are still not satisfying (contacts/prices). Revisit later: ask the user for a concrete example chat and compare against research-recipes.md.

## Parked: sender alias (waiting on the IT team's decision)
- Add a **"sender address" setting** to the comparison skill. Purchase uses purchase@prakas.com. RFQ emails should:
  - CC that address
  - say "reply to purchase@prakas.com"
  - remind the user to change From before sending
  - in Stage 3, search `to:purchase@prakas.com <RFQ-ID>`
- Then rebuild the zip with `./package.sh`.
- Offered but not yet made: 3 dummy quote PDFs for testing Stage 3.

## Environment notes
- Git branch: `claude/ecstatic-turing-f49wd5`.
- Cloud environment `sales_claude_skills` allows only `enmovil.ai` and `www.enmovil.ai`. Vendor sites need adding if the comparison skill is tested here.

## PAUSED (6 Dec 2026): Grok Bot version of the comparison agent
- Prompt: `purchase-comparison/GROK-PROMPT.md`. Includes the requisitioner as a required Stage 1 input, and automatic follow-ups with 7 safety checks (the first RFQ and clarifications stay drafts).
- Grok has built Phase 1: Stages 1–3, RFQ Register (Google Sheet, with a Vendor Lines tab as the single source of truth), Vendor Master, reply matching, a 9 AM check and a 10:30 automatic follow-up run, and a Control tab. Saved as a Grok skill; backup in the `purchase_grok_bot` repo.
- Test kit: `purchase-comparison/test-data/` (3 TEST quote PDFs + TEST-REPLY-SCRIPT.md with expected results).
- Tested OK: Stage 1, Stage 2, threaded replies, clarification draft, promise, decline, unsent-draft reminder.
- Still to test: reply without an RFQ ID, final sheet, Follow-up 2 → call → Closed, the real 9 AM and 10:30 runs.
- Still to set up: source@prakash.com alias (IT, Monday) as the default Send-as on automation@; Buyers tab; company holiday list; seed the Vendor Master; one round of price and contact research quality work.
- Go-live plan: pilot with one buyer, auto follow-ups OFF in week 1, then ON.
