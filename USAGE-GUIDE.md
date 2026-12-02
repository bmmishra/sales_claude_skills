# AI Sales Team for Claude Code — Usage Guide

A step-by-step guide to installing and using this skill pack.

---

## 1. Prerequisites

| Requirement | Required? | Check |
|---|---|---|
| Claude Code CLI | Yes | `claude --version` |
| Python 3.8+ | Optional (for scripts/PDF) | `python3 --version` |
| pip packages: `reportlab`, `beautifulsoup4`, `requests` | Optional | see step 3 |

---

## 2. Install the skills

You already have the repo cloned locally at:
`C:\Users\PGPL\Desktop\CaudeSkill\ai-sales-team-claude`

Run the installer from inside that folder:

```bash
cd "C:\Users\PGPL\Desktop\CaudeSkill\ai-sales-team-claude"
bash install.sh
```

This copies everything into your Claude Code config:
- Skills → `~/.claude/skills/`
- Agents → `~/.claude/agents/`
- Scripts → `~/.claude/skills/sales/scripts/`
- Templates → `~/.claude/skills/sales/templates/`

**Verify it worked:** open (or restart) Claude Code and type `/sales` — it should autocomplete/route as a recognized skill.

---

## 3. (Optional) Install Python dependencies

Needed only if you want PDF pipeline reports or better HTML parsing:

```bash
pip install -r requirements.txt
```

This installs `reportlab` (PDF generation), `beautifulsoup4` (parsing), and `requests` (fallback HTTP fetching). Without these, everything still works except `/sales report-pdf`.

---

## 4. Basic usage pattern

Every command follows the same shape inside a Claude Code session:

```
/sales <command> <argument>
```

The `<argument>` is usually a company URL (e.g. `https://example.com`) or a plain text description, depending on the command.

---

## 5. Commands, step by step

### Step 1 — Start with a full prospect audit
```
/sales prospect https://target-company.com
```
- Launches 5 parallel agents (company research, contacts, opportunity/BANT scoring, competitive intel, outreach strategy)
- Produces `PROSPECT-ANALYSIS.md` in your current directory with a 0–100 Prospect Score and grade (A+ to D)
- This is the recommended starting point for any new lead

### Step 2 — Or get a fast read first
```
/sales quick https://target-company.com
```
- 60-second snapshot, no subagents, printed straight to the terminal — good for a quick gut-check before committing to a full audit

### Step 3 — Drill into specific angles as needed
| Command | What it does | Output file |
|---|---|---|
| `/sales research https://url.com` | Company research & firmographics | `COMPANY-RESEARCH.md` |
| `/sales qualify https://url.com` | BANT + MEDDIC lead scoring | `LEAD-QUALIFICATION.md` |
| `/sales contacts https://url.com` | Finds decision makers | `DECISION-MAKERS.md` |
| `/sales competitors https://url.com` | Competitive intelligence | `COMPETITIVE-INTEL.md` |

### Step 4 — Generate outreach
```
/sales outreach "Prospect Company Name"
```
- Builds a 5-email cold sequence. Automatically uses data from Steps 1–3 if those files already exist in your working directory (so run prospect/research/contacts first for best personalization).
- Output: `OUTREACH-SEQUENCE.md`

For leads you've already contacted:
```
/sales followup "Prospect Company Name"
```
→ `FOLLOWUP-SEQUENCE.md`

### Step 5 — Prep for a call
```
/sales prep https://target-company.com
```
- Pulls together everything known about the prospect into a meeting brief: attendee profiles, talking points, discovery questions, likely objections
- Output: `MEETING-PREP.md`

### Step 6 — Handle objections / build a proposal
```
/sales objections "enterprise pricing"
/sales proposal "Client Name"
```
→ `OBJECTION-PLAYBOOK.md`, `CLIENT-PROPOSAL.md`

### Step 7 — Define your ICP (do this anytime, independent of a specific prospect)
```
/sales icp "B2B SaaS, 50-200 employees, US-based"
```
→ `IDEAL-CUSTOMER-PROFILE.md`

### Step 7b — (Optional) Pull leads from Odoo CRM instead of starting from a blank list

If your leads already live in Odoo, you can pull them in read-only rather than typing URLs one at a time:

```bash
export ODOO_URL="https://your-company.odoo.com"
export ODOO_DB="your-database-name"
export ODOO_USERNAME="you@example.com"
export ODOO_API_KEY="..."   # Settings > My Profile > Account Security > API Keys — not your password
```

Then in Claude Code:
```
/sales odoo pull stage Qualified
```
→ `ODOO-LEADS.md` — split into leads ready for `/sales prospect` (have a website on file) and ones missing a website (need a quick manual lookup first).

This is **pull-only**: it reads Odoo, it never writes anything back. Set the environment variables in your own shell — never paste the API key into a Claude Code prompt.

### Step 8 — Roll up your pipeline
Once you've run `/sales prospect` on several companies:
```
/sales report
```
→ `SALES-REPORT.md` (Markdown summary across all prospects)

```
/sales report-pdf
```
→ `SALES-REPORT-<date>.pdf` (requires `reportlab`, see step 3)

---

## 6. Typical end-to-end workflow

```
/sales prospect https://acme.com        # 1. Full audit → PROSPECT-ANALYSIS.md
/sales outreach "Acme"                  # 2. Draft cold email sequence
...send emails, wait for replies...
/sales followup "Acme"                  # 3. If no reply, follow-up sequence
/sales prep https://acme.com            # 4. Before the discovery call
/sales objections "pricing"             # 5. If they push back on cost
/sales proposal "Acme"                  # 6. Once they're ready to buy
/sales report-pdf                       # 7. Weekly/monthly pipeline rollup
```

---

## 7. Where output files go

All generated `.md`/`.pdf` reports are saved to your **current working directory** (wherever you run Claude Code from) — not inside the skill install folder. Run Claude Code from a dedicated project/CRM folder if you want reports to accumulate in one place.

---

## 8. Uninstalling

```bash
cd "C:\Users\PGPL\Desktop\CaudeSkill\ai-sales-team-claude"
bash uninstall.sh
```
Removes all skills and agents from `~/.claude/`. Python packages (reportlab, etc.) are not removed — uninstall those separately with `pip uninstall reportlab beautifulsoup4` if desired.
