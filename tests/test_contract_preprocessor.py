"""Tests for the mechanical pre-analysis in contract_preprocessor.py."""

from __future__ import annotations

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from contract_preprocessor import (  # noqa: E402
    detect_contract_type,
    detect_red_flag_patterns,
    detect_sections,
    extract_dollar_amounts,
    process,
)


def test_detect_employment_contract():
    text = "This is an offer of employment. Base salary $185,000. Stock options vesting over 4 years."
    assert detect_contract_type(text) == "employment"


def test_detect_vendor_contract():
    text = "This SaaS subscription agreement governs the platform fee structure and service level agreement."
    assert detect_contract_type(text) == "vendor_agreement"


def test_detect_nda():
    text = "Non-disclosure agreement between the receiving party and the disclosing party regarding confidential information."
    assert detect_contract_type(text) == "nda"


def test_detect_term_sheet():
    text = "Preferred Stock financing with $10M valuation cap, liquidation preference, pro rata, anti-dilution, board seat."
    assert detect_contract_type(text) == "term_sheet"


def test_detect_sow():
    text = "Statement of Work: scope of work, deliverables, milestones for the website redesign."
    assert detect_contract_type(text) == "client_sow"


def test_detect_other_when_no_signal():
    text = "This is a random paragraph that does not match any contract type."
    assert detect_contract_type(text) == "other"


def test_detect_red_flag_auto_renewal():
    text = "This agreement shall automatically renew for successive three-year periods."
    flags = detect_red_flag_patterns(text)
    assert "auto_renewal" in flags


def test_detect_red_flag_unlimited_liability():
    text = "Each party shall have unlimited liability for any breach."
    flags = detect_red_flag_patterns(text)
    assert "unlimited_liability" in flags


def test_detect_red_flag_non_compete():
    text = "Employee shall not compete with the Company for 24 months following termination."
    flags = detect_red_flag_patterns(text)
    assert "non_compete" in flags


def test_extract_dollar_amounts_simple():
    text = "The contract is for $45,000 with a $5,000 deposit."
    amounts = extract_dollar_amounts(text)
    assert 45000 in amounts
    assert 5000 in amounts


def test_extract_dollar_amounts_with_k_suffix():
    text = "Annual fees are $48k."
    amounts = extract_dollar_amounts(text)
    assert 48000 in amounts


def test_extract_dollar_amounts_with_million():
    text = "Total contract value $1.5 million."
    amounts = extract_dollar_amounts(text)
    assert 1500000 in amounts


def test_detect_sections_numbered():
    text = """1. Definitions

Some text here.

2. Term

More text.

3.1 Termination for Convenience

Even more text."""
    sections = detect_sections(text)
    assert len(sections) >= 2
    assert any("Definitions" in s for s in sections)


def test_full_process_returns_all_fields():
    text = """This Master Service Agreement governs the SaaS subscription.

1. Term

The agreement shall automatically renew for successive 3-year periods.
Annual fee is $48,000.

2. Liability

Vendor's liability is capped at one month of fees.
    """
    result = process(text)
    assert "word_count" in result
    assert "detected_contract_type" in result
    assert "section_count" in result
    assert "red_flag_patterns" in result
    assert "dollar_amounts_mentioned" in result
    assert result["detected_contract_type"] == "vendor_agreement"
    assert "auto_renewal" in result["red_flag_patterns"]
    assert 48000 in result["dollar_amounts_mentioned"]
