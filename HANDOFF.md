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

## NEXT STEP (current priority)
- The user will provide **their company's own Excel format**. Rebuild `build_sheet.py` so the generated, and later edited, sheet matches that format **exactly**: sheets, headers, column order, styling, formulas. The format stays locked.
- Approach: use the user's file as a template. Load it with openpyxl and fill the data into its cells, rather than drawing a new layout. Keep the JSON validation, then map the SOP scores onto the user's columns.
- Ask the user which of our fields (scores, RFQ tracker, sources) to keep if their format lacks them.
- Then update `SKILL.md` and `TEAM-GUIDE.md`, test with LibreOffice recalc, and run `./package.sh`.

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
