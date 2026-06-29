#!/usr/bin/env python3
"""
contract_preprocessor.py
========================

Mechanical pre-analysis of a contract document. The model handles the
qualitative work (red/yellow/green flags, counter-positions, dollar
estimates). This script handles the deterministic structural pass:

  - Word/clause count
  - Section detection (numbered, lettered, headed)
  - Contract type heuristic (sow / vendor / employment / nda / term sheet)
  - Common red-flag pattern matches (auto-renewal, unlimited liability,
    asymmetric indemnification, perpetual license, etc.)
  - Dollar amounts mentioned

Use the output to ground your qualitative analysis. The script is a
starting point, not a verdict.

USAGE
-----

    python contract_preprocessor.py --input contract.txt --out stats.json
    cat contract.txt | python contract_preprocessor.py --stdin
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from typing import List

WORD_RE = re.compile(r"\b[A-Za-z']+\b")
SECTION_HEADER_RE = re.compile(
    r"(?m)^(?:\s*)("
    r"\d+\.\s+[A-Z][A-Za-z ]+|"             # "1. Definitions"
    r"\d+\.\d+\.?\s+[A-Z][A-Za-z ]+|"       # "5.2 Limitation of Liability"
    r"Section\s+\d+[\.:]?\s+[A-Z][A-Za-z ]+|"  # "Section 5: Term"
    r"Article\s+[IVX]+[\.:]?\s+[A-Z][A-Za-z ]+|"
    r"[A-Z][A-Z ]{4,}:?\s*$"                # "ALL CAPS HEADER"
    r")"
)

DOLLAR_AMOUNT_RE = re.compile(r"\$\s?([\d,]+(?:\.\d{1,2})?)\s*(k|K|m|M|million|thousand)?")

# Heuristic patterns for contract type classification.
TYPE_PATTERNS = {
    "client_sow": (
        "scope of work", "deliverables", "milestones", "statement of work", "sow"
    ),
    "vendor_agreement": (
        "saas", "software-as-a-service", "subscription", "service level agreement",
        "platform fee", "vendor", "service provider"
    ),
    "employment": (
        "base salary", "at-will", "stock options", "vesting", "employee",
        "compensation package", "offer of employment", "company shall employ"
    ),
    "term_sheet": (
        "preferred stock", "valuation cap", "pre-money", "post-money",
        "liquidation preference", "pro rata", "anti-dilution", "board seat"
    ),
    "nda": (
        "non-disclosure", "confidential information", "receiving party",
        "disclosing party", "trade secret", "mutually agree to keep"
    ),
    "msa": (
        "master service agreement", "msa", "governing agreement",
        "applies to all statements of work"
    ),
    "partnership": (
        "joint venture", "revenue share", "profit share", "partnership agreement"
    ),
}

# Common clauses that often warrant scrutiny — surface them for the model to evaluate.
RED_FLAG_PATTERNS = {
    "auto_renewal": (
        "automatically renew", "auto-renew", "evergreen", "shall renew for successive"
    ),
    "unlimited_liability": (
        "without limitation of liability", "unlimited liability",
        "no cap on damages", "uncapped liability"
    ),
    "asymmetric_indemnification": (
        "indemnify and hold harmless", "indemnification"
    ),
    "ip_assignment_broad": (
        "all work product", "all intellectual property", "perpetual license",
        "irrevocable license", "all rights, title and interest"
    ),
    "non_compete": (
        "non-compete", "noncompete", "shall not compete", "restraint of trade"
    ),
    "non_solicit": (
        "non-solicit", "nonsolicit", "shall not solicit", "shall not hire"
    ),
    "exclusivity": (
        "exclusive", "exclusivity", "sole and exclusive"
    ),
    "payment_net_60_plus": (
        "net 60", "net 90", "net sixty", "net ninety"
    ),
    "termination_for_convenience": (
        "terminate for convenience", "terminate without cause",
        "terminate at any time"
    ),
    "broad_warranty": (
        "warrants and represents that", "warranties and representations"
    ),
    "personal_guarantee": (
        "personal guarantee", "personally guarantees", "individual liability"
    ),
    "change_of_control": (
        "change of control", "change in control"
    ),
    "moral_rights_waiver": (
        "moral rights", "waiver of moral rights"
    ),
    "jurisdiction_far": (
        "jurisdiction of the state of", "jurisdiction of the courts of"
    ),
}


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def detect_sections(text: str) -> List[str]:
    return [m.group(1).strip() for m in SECTION_HEADER_RE.finditer(text)]


def detect_contract_type(text: str) -> str:
    text_lower = text.lower()
    scores: dict[str, int] = {}
    for type_name, patterns in TYPE_PATTERNS.items():
        scores[type_name] = sum(text_lower.count(p) for p in patterns)
    best = max(scores.items(), key=lambda kv: kv[1])
    return best[0] if best[1] > 0 else "other"


def detect_red_flag_patterns(text: str) -> dict:
    text_lower = text.lower()
    out = {}
    for flag_name, patterns in RED_FLAG_PATTERNS.items():
        hits = sum(text_lower.count(p) for p in patterns)
        if hits > 0:
            out[flag_name] = hits
    return out


def extract_dollar_amounts(text: str) -> List[float]:
    """Pull dollar amounts mentioned in the document. Useful for sizing deal."""
    out = []
    for m in DOLLAR_AMOUNT_RE.finditer(text):
        raw = m.group(1).replace(",", "")
        try:
            value = float(raw)
        except ValueError:
            continue
        unit = (m.group(2) or "").lower()
        if unit in ("k", "thousand"):
            value *= 1000
        elif unit in ("m", "million"):
            value *= 1_000_000
        out.append(value)
    return sorted(set(out), reverse=True)[:10]


def process(text: str) -> dict:
    return {
        "word_count": word_count(text),
        "detected_contract_type": detect_contract_type(text),
        "section_count": len(detect_sections(text)),
        "sections_detected": detect_sections(text)[:20],
        "red_flag_patterns": detect_red_flag_patterns(text),
        "dollar_amounts_mentioned": extract_dollar_amounts(text),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--input", help="Path to contract text file.")
    src.add_argument("--stdin", action="store_true", help="Read from stdin.")
    parser.add_argument("--out", help="Write JSON output to this file (default: stdout).")
    args = parser.parse_args()

    text = sys.stdin.read() if args.stdin else open(args.input, "r", encoding="utf-8").read()
    if not text.strip():
        print("Empty input.", file=sys.stderr)
        return 2

    result = process(text)
    payload = json.dumps(result, indent=2, ensure_ascii=False)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(payload)
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
