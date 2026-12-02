# Odoo CRM Pull

## Metadata
- **Title:** Odoo CRM Lead Pull
- **Invocation:** `/sales odoo pull [filters]`
- **Input:** Optional filters — stage name, lead/opportunity type, minimum probability, salesperson
- **Output:** `ODOO-LEADS.md` written to the current working directory (and a terminal summary)
- **Direction:** Read-only. This skill only reads from Odoo. It never creates, updates, or deletes any Odoo record.

---

## Purpose

Odoo CRM is the system of record for leads your team already has. This skill pulls those leads out so Claude can research and score them with the rest of the AI Sales Team commands — it is the bridge between "leads that exist in the CRM" and "prospects that have been analyzed." It does not push analysis results back into Odoo.

---

## Prerequisites

The underlying script (`scripts/odoo_pull.py`) authenticates against Odoo's standard XML-RPC external API using four environment variables. No extra Python packages are required.

| Variable | Value |
|---|---|
| `ODOO_URL` | e.g. `https://your-company.odoo.com` |
| `ODOO_DB` | the database name |
| `ODOO_USERNAME` | the login email tied to the API key |
| `ODOO_API_KEY` | generated under **Settings → My Profile → Account Security → API Keys** |

**Never ask the user to paste these values into chat.** They must be set as environment variables in their own shell/session before invoking this skill. If any are missing, the script fails with a clear message listing exactly which ones — relay that message to the user verbatim and stop. Do not attempt to guess, hardcode, or store credentials anywhere in the repo or generated files.

---

## Instructions

### Step 1: Parse the user's filter request

`/sales odoo pull` can be invoked bare (last 50 records, any stage/type) or with plain-language filters, e.g.:
- `/sales odoo pull stage Qualified`
- `/sales odoo pull opportunities only, probability above 40`
- `/sales odoo pull assigned to Sarah`

Translate these into script flags:

```bash
python3 scripts/odoo_pull.py \
  [--stage "<stage name substring>"] \
  [--type lead|opportunity|all] \
  [--min-probability <number>] \
  [--assigned-to "<salesperson substring>"] \
  --limit 50 \
  --output md
```

Always use `--output md` for the standalone invocation so results are saved to `ODOO-LEADS.md`.

### Step 2: Run the script and handle errors

If the script exits with an error about missing environment variables or failed authentication, show the user the exact error text and stop — do not proceed to any other step. Do not retry with fabricated values.

### Step 3: Present the results

Read the generated `ODOO-LEADS.md` and summarize it in the terminal:
- Total records pulled, split into "Ready for `/sales prospect`" (has a website) vs. "Missing a website" (needs manual lookup first)
- Call out the top 3 by probability/expected revenue as the ones most worth researching first

### Step 4: Offer to chain into research

Ask the user whether they want to run `/sales prospect` on some or all of the "ready" leads now. If they agree:

1. For **each** company, create a subdirectory named after the slugified company name (e.g. `acme-corp/`) in the current working directory, and run `/sales prospect <website>` **inside that subdirectory**.
2. This matters because `/sales prospect` always writes to a fixed filename (`PROSPECT-ANALYSIS.md`) — researching multiple companies in the same folder would silently overwrite each other. One subdirectory per company is how `/sales report` expects to find them later (it globs subdirectories for `PROSPECT-ANALYSIS.md`).
3. Run them one at a time (or in parallel via subagents if the user has several and wants speed), not all silently — report progress company by company.
4. After finishing, suggest `/sales report` to see the combined pipeline view across everything just researched.

---

## Quality Standards

1. **Read-only, always.** Never call `create`, `write`, `unlink`, or any other mutating Odoo method. If a future request asks this skill to push data back, treat that as a different feature requiring explicit new scope, not an extension of this one.
2. **No credential handling in chat.** Do not print `ODOO_API_KEY` or any other secret value back to the user, log it, or write it into any generated file.
3. **Honest about gaps.** If a lead has no website, no contact name, or no stage, say so plainly rather than inventing plausible-looking data.
4. **Odoo is the source of truth for stage/status.** Do not let `/sales report`'s inferred pipeline stage (based on which local files exist) contradict Odoo's actual stage without noting the discrepancy — if a lead pulled from Odoo says "Proposal" but no `CLIENT-PROPOSAL.md` exists locally yet, note that the local analysis hasn't caught up to the CRM.

## Cross-Skill References

- Feeds `/sales prospect <url>` — the primary consumer of pulled leads.
- `/sales report` should, when `ODOO-LEADS.md` is present, cross-reference Odoo stage against locally inferred stage and flag mismatches.
- Independent of `/sales icp` — running an ICP definition first helps you decide which filters to pull with (e.g. only stages/probabilities that match your ideal customer).
