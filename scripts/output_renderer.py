#!/usr/bin/env python3
"""
output_renderer.py
==================

Convert a NegotiationOutput JSON object into a user-facing markdown report.

The skill always returns JSON internally so downstream tools (CRMs,
contract pipelines, automations) can consume the structured form. This
renderer is the final step before showing the analysis to a human.

USAGE
-----

    python output_renderer.py --input output.json
    cat output.json | python output_renderer.py --stdin
"""

from __future__ import annotations

import argparse
import json
import sys


def _fmt_dollars(n) -> str:
    if n is None:
        return "n/a"
    if isinstance(n, (int, float)):
        return f"${n:,.0f}"
    return str(n)


def render(data: dict) -> str:
    lines: list[str] = []

    # Headline: money on the table
    motm = data.get("estimated_money_on_table", {})
    total = motm.get("total_usd", 0)
    low = motm.get("low_estimate")
    high = motm.get("high_estimate")
    range_str = f" (range {_fmt_dollars(low)}–{_fmt_dollars(high)})" if low is not None and high is not None else ""
    lines.append(f"# Negotiation Analysis")
    lines.append("")
    lines.append(f"## 💰 Money currently on the table: **{_fmt_dollars(total)}**{range_str}")
    lines.append("")
    lines.append(f"_Contract type: {data.get('contract_type', '?')} · Your role: {data.get('user_role', '?')}_")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Summary
    lines.append("## 📄 Summary")
    lines.append("")
    lines.append(data.get("summary", "(no summary)"))
    lines.append("")

    # Red flags
    red_flags = data.get("red_flags", [])
    lines.append(f"## 🚩 Red flags — push back hard ({len(red_flags)})")
    lines.append("")
    if not red_flags:
        lines.append("_No material issues. Rare but it happens._")
        lines.append("")
    for i, f in enumerate(red_flags, 1):
        cost_str = _fmt_dollars(f.get("estimated_cost"))
        lines.append(f"### {i}. {f['clause']} — {cost_str}")
        lines.append("")
        lines.append(f"**Issue:** {f['issue']}")
        lines.append("")
        lines.append(f"**Why it matters:** {f['why_it_matters']}")
        lines.append("")
        lines.append(f"**Counter-position (paste-ready):**")
        lines.append("")
        lines.append(f"> {f['counter_position']}")
        lines.append("")
        lines.append(f"**Fallback:** {f['fallback_position']}")
        lines.append("")

    # Yellow flags
    yellow_flags = data.get("yellow_flags", [])
    if yellow_flags:
        lines.append(f"## 🟡 Yellow flags — soft asks ({len(yellow_flags)})")
        lines.append("")
        for i, f in enumerate(yellow_flags, 1):
            cost_str = _fmt_dollars(f.get("estimated_cost"))
            lines.append(f"**{i}. {f['clause']}** — {cost_str}")
            lines.append("")
            lines.append(f"{f['issue']} → *Counter:* \"{f['counter_position']}\" (fallback: {f['fallback_position']})")
            lines.append("")

    # Green
    green = data.get("green", [])
    if green:
        lines.append(f"## ✅ Green — accept as-is ({len(green)})")
        lines.append("")
        for item in green:
            lines.append(f"- {item}")
        lines.append("")

    # Market context
    lines.append("## 📊 Market context")
    lines.append("")
    lines.append(data.get("market_context", "(no context)"))
    lines.append("")

    # Walk-away
    walk = data.get("walk_away_triggers", [])
    lines.append(f"## 🚪 Walk-away triggers ({len(walk)})")
    lines.append("")
    for trigger in walk:
        lines.append(f"- {trigger}")
    lines.append("")

    # Confidence + caveats
    confidence = data.get("confidence")
    if confidence is not None:
        if confidence < 0.6:
            lines.append(f"_Analysis confidence: {confidence:.2f} — document was partial or ambiguous. Treat as a starting point._")
        else:
            lines.append(f"_Analysis confidence: {confidence:.2f}_")
        lines.append("")

    caveats = data.get("caveats") or []
    if caveats:
        lines.append("**Caveats:**")
        for c in caveats:
            lines.append(f"- {c}")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--input", help="Path to JSON file.")
    src.add_argument("--stdin", action="store_true", help="Read JSON from stdin.")
    args = parser.parse_args()

    raw = sys.stdin.read() if args.stdin else open(args.input, "r", encoding="utf-8").read()
    data = json.loads(raw)
    print(render(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
