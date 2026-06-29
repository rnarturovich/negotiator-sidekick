"""Tests that the JSON → markdown renderer produces the expected output."""

from __future__ import annotations

import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXAMPLES_DIR = os.path.join(ROOT, "examples")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from output_renderer import render  # noqa: E402


def _load_example(name: str) -> dict:
    with open(os.path.join(EXAMPLES_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)["output"]


def test_render_includes_headline_money_on_table():
    data = _load_example("agency_client_sow.json")
    output = render(data)
    # The headline number should appear prominently
    assert "Money currently on the table" in output
    assert "$70,000" in output  # from agency_client_sow example


def test_render_includes_all_red_flags():
    data = _load_example("agency_client_sow.json")
    output = render(data)
    # Each red flag clause should appear
    for flag in data["red_flags"]:
        assert flag["clause"] in output, f"Missing clause {flag['clause']}"


def test_render_counter_positions_are_quoted():
    data = _load_example("agency_client_sow.json")
    output = render(data)
    # Counter positions should be rendered as blockquotes
    assert "Counter-position (paste-ready):" in output


def test_render_walk_away_section_present():
    data = _load_example("agency_client_sow.json")
    output = render(data)
    assert "Walk-away triggers" in output


def test_render_low_confidence_warning():
    data = _load_example("agency_client_sow.json").copy()
    data["confidence"] = 0.4
    output = render(data)
    assert "partial or ambiguous" in output


def test_render_works_on_all_examples():
    """Smoke test: all bundled examples should render without errors."""
    for fname in (
        "agency_client_sow.json",
        "saas_vendor_agreement.json",
        "employment_offer.json",
        "mutual_nda_bigco.json",
    ):
        data = _load_example(fname)
        output = render(data)
        assert "Money currently on the table" in output
        assert "Summary" in output
        assert "Walk-away" in output


def test_render_handles_missing_yellow_flags():
    data = _load_example("agency_client_sow.json").copy()
    data["yellow_flags"] = []
    output = render(data)
    # Section should be skipped when empty
    assert "Yellow flags" not in output or "soft asks (0)" in output


def test_render_caveats_appear():
    data = _load_example("agency_client_sow.json")
    output = render(data)
    assert "Caveats" in output or "not legal advice" in output
