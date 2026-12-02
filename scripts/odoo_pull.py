#!/usr/bin/env python3
"""
Odoo CRM Pull — AI Sales Team for Claude Code
Reads leads/opportunities out of Odoo CRM (crm.lead model) via the standard
XML-RPC external API so they can be handed to /sales prospect for research.

This script is PULL-ONLY. It never writes back to Odoo.

Requires no third-party packages (xmlrpc.client is in the Python standard
library) and works against both self-hosted Odoo and Odoo Online/SH.

Configuration is read from environment variables — never pass credentials
as command-line arguments (they would leak into shell history):

    ODOO_URL        e.g. https://your-company.odoo.com
    ODOO_DB         database name (Odoo Online: usually same as subdomain)
    ODOO_USERNAME   the login email for the account that owns the API key
    ODOO_API_KEY    an API key generated under Settings > My Profile > Account
                    Security > API Keys (do NOT use your account password)

Usage:
    python3 odoo_pull.py --output json
    python3 odoo_pull.py --stage "Qualified" --limit 20 --output md
    python3 odoo_pull.py --type opportunity --min-probability 40 --output md
"""

import argparse
import json
import os
import re
import sys
import xmlrpc.client

FIELDS = [
    "id", "name", "partner_name", "contact_name", "function",
    "email_from", "phone", "mobile", "website",
    "stage_id", "user_id", "team_id", "tag_ids",
    "expected_revenue", "probability", "priority",
    "type", "create_date",
]

PRIORITY_LABELS = {"0": "Low", "1": "Medium", "2": "High", "3": "Very High"}


def slugify(name):
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "lead"


def connect():
    """Authenticate against Odoo using env-var credentials. Exits with a
    clear message if config is missing or auth fails."""
    url = os.environ.get("ODOO_URL", "").rstrip("/")
    db = os.environ.get("ODOO_DB", "")
    username = os.environ.get("ODOO_USERNAME", "")
    api_key = os.environ.get("ODOO_API_KEY", "")

    missing = [n for n, v in [
        ("ODOO_URL", url), ("ODOO_DB", db),
        ("ODOO_USERNAME", username), ("ODOO_API_KEY", api_key),
    ] if not v]
    if missing:
        print(
            "Error: missing Odoo configuration: " + ", ".join(missing) + "\n\n"
            "Set these as environment variables before running this script:\n"
            "  ODOO_URL=https://your-company.odoo.com\n"
            "  ODOO_DB=your-database-name\n"
            "  ODOO_USERNAME=you@example.com\n"
            "  ODOO_API_KEY=<generated under Settings > My Profile > Account Security > API Keys>\n\n"
            "Never put these values directly in a command or commit them to a file.",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        common = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/common")
        uid = common.authenticate(db, username, api_key, {})
    except Exception as exc:
        print(f"Error: could not reach Odoo at {url} ({exc})", file=sys.stderr)
        sys.exit(1)

    if not uid:
        print(
            "Error: Odoo authentication failed. Check ODOO_DB, ODOO_USERNAME, "
            "and ODOO_API_KEY.",
            file=sys.stderr,
        )
        sys.exit(1)

    models = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/object")
    return db, uid, api_key, models


def fetch_leads(args):
    db, uid, api_key, models = connect()

    domain = []
    if args.type in ("lead", "opportunity"):
        domain.append(("type", "=", args.type))
    if args.stage:
        domain.append(("stage_id.name", "ilike", args.stage))
    if args.min_probability is not None:
        domain.append(("probability", ">=", args.min_probability))
    if args.assigned_to:
        domain.append(("user_id.name", "ilike", args.assigned_to))

    records = models.execute_kw(
        db, uid, api_key, "crm.lead", "search_read",
        [domain, FIELDS],
        {"limit": args.limit, "order": "probability desc, expected_revenue desc"},
    )

    # Resolve tag names in one extra call rather than N+1 lookups.
    tag_ids = sorted({t for r in records for t in (r.get("tag_ids") or [])})
    tag_names = {}
    if tag_ids:
        tags = models.execute_kw(
            db, uid, api_key, "crm.tag", "read", [tag_ids, ["name"]],
        )
        tag_names = {t["id"]: t["name"] for t in tags}

    leads = []
    for r in records:
        stage = r.get("stage_id") or (False, "")
        salesperson = r.get("user_id") or (False, "")
        team = r.get("team_id") or (False, "")
        leads.append({
            "id": r["id"],
            "company": r.get("partner_name") or r.get("name") or "Unnamed",
            "opportunity_name": r.get("name") or "",
            "contact_name": r.get("contact_name") or "",
            "contact_title": r.get("function") or "",
            "email": r.get("email_from") or "",
            "phone": r.get("phone") or r.get("mobile") or "",
            "website": (r.get("website") or "").strip(),
            "stage": stage[1] if stage else "",
            "salesperson": salesperson[1] if salesperson else "Unassigned",
            "team": team[1] if team else "",
            "tags": [tag_names.get(t, str(t)) for t in (r.get("tag_ids") or [])],
            "expected_revenue": r.get("expected_revenue") or 0,
            "probability": round(r.get("probability") or 0, 1),
            "priority": PRIORITY_LABELS.get(r.get("priority"), "Low"),
            "type": r.get("type") or "lead",
            "created": (r.get("create_date") or "").split(" ")[0],
        })
    return leads


def to_markdown(leads, args):
    lines = ["# Odoo CRM Leads", ""]
    filt_bits = []
    if args.stage:
        filt_bits.append(f"stage ~ \"{args.stage}\"")
    if args.type in ("lead", "opportunity"):
        filt_bits.append(f"type = {args.type}")
    if args.min_probability is not None:
        filt_bits.append(f"probability >= {args.min_probability}%")
    if args.assigned_to:
        filt_bits.append(f"salesperson ~ \"{args.assigned_to}\"")
    filt = " · ".join(filt_bits) if filt_bits else "none"
    lines.append(f"> Pulled from Odoo | Filter: {filt} | {len(leads)} record(s)")
    lines.append("")
    lines.append(
        "This file is read-only intelligence pulled from Odoo. Nothing here "
        "is written back to your CRM."
    )
    lines.append("")

    ready = [l for l in leads if l["website"]]
    blocked = [l for l in leads if not l["website"]]

    lines.append(f"## Ready for `/sales prospect` ({len(ready)})")
    lines.append("")
    lines.append("| # | Company | Contact | Stage | Website | Probability | Salesperson |")
    lines.append("|---|---------|---------|-------|---------|-------------|-------------|")
    for i, l in enumerate(ready, 1):
        contact = f"{l['contact_name']}" + (f", {l['contact_title']}" if l["contact_title"] else "")
        lines.append(
            f"| {i} | {l['company']} | {contact or '—'} | {l['stage'] or '—'} | "
            f"{l['website']} | {l['probability']}% | {l['salesperson']} |"
        )
    if not ready:
        lines.append("| — | *(none — no pulled records have a website on file)* | | | | | |")
    lines.append("")

    if blocked:
        lines.append(f"## Missing a website — needs manual lookup ({len(blocked)})")
        lines.append("")
        lines.append("| # | Company | Contact | Stage | Probability | Salesperson |")
        lines.append("|---|---------|---------|-------|-------------|-------------|")
        for i, l in enumerate(blocked, 1):
            contact = f"{l['contact_name']}" + (f", {l['contact_title']}" if l["contact_title"] else "")
            lines.append(
                f"| {i} | {l['company']} | {contact or '—'} | {l['stage'] or '—'} | "
                f"{l['probability']}% | {l['salesperson']} |"
            )
        lines.append("")
        lines.append(
            "`/sales prospect` needs a company URL to research. Find each "
            "company's site (a quick web search on the name usually works), "
            "then run `/sales prospect <url>` manually for these."
        )
        lines.append("")

    lines.append("---")
    lines.append(
        "*Pulled by AI Sales Team `/sales odoo pull` — Odoo is the source of "
        "truth; re-run this command to refresh.*"
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Pull leads/opportunities from Odoo CRM (read-only).",
        epilog="Example: python3 odoo_pull.py --stage Qualified --output md",
    )
    parser.add_argument("--stage", help="Filter to stages whose name contains this text")
    parser.add_argument("--type", choices=["lead", "opportunity", "all"], default="all",
                         help="Restrict to leads, opportunities, or both (default: all)")
    parser.add_argument("--min-probability", type=float, default=None,
                         help="Only include records with probability >= this value")
    parser.add_argument("--assigned-to", help="Filter to salesperson name (substring match)")
    parser.add_argument("--limit", type=int, default=50, help="Max records to fetch (default: 50)")
    parser.add_argument("--output", choices=["json", "md"], default="json",
                         help="json prints to stdout; md writes ODOO-LEADS.md in the current directory")
    args = parser.parse_args()

    leads = fetch_leads(args)

    if args.output == "json":
        print(json.dumps({"count": len(leads), "leads": leads}, indent=2, ensure_ascii=False))
    else:
        content = to_markdown(leads, args)
        with open("ODOO-LEADS.md", "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Wrote ODOO-LEADS.md ({len(leads)} record(s), "
              f"{sum(1 for l in leads if l['website'])} with a usable website).")


if __name__ == "__main__":
    main()
