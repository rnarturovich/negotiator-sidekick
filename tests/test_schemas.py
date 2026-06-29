"""Tests that examples + edge cases validate against the negotiation output schema."""

from __future__ import annotations

import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCHEMAS_DIR = os.path.join(ROOT, "schemas")
EXAMPLES_DIR = os.path.join(ROOT, "examples")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from validate_schema import load_schema, validate  # noqa: E402


def _load(p: str) -> dict:
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def test_schema_loads():
    schema = load_schema()
    assert schema["title"] == "NegotiationOutput"


def test_all_example_outputs_validate():
    """Every bundled example's `output` field must match the schema."""
    schema = load_schema()
    for fname in (
        "agency_client_sow.json",
        "saas_vendor_agreement.json",
        "employment_offer.json",
        "mutual_nda_bigco.json",
    ):
        example = _load(os.path.join(EXAMPLES_DIR, fname))
        errors = validate(example["output"], schema)
        assert not errors, f"{fname} failed schema validation: {errors}"


def test_missing_required_field_caught():
    schema = load_schema()
    bad = {
        "contract_type": "client_sow",
        "user_role": "contractor",
        # missing summary, red_flags, etc.
    }
    errors = validate(bad, schema)
    assert errors
    assert any("summary" in e for e in errors)


def test_invalid_contract_type_caught():
    schema = load_schema()
    bad_output = _load(os.path.join(EXAMPLES_DIR, "agency_client_sow.json"))["output"].copy()
    bad_output["contract_type"] = "not_a_real_type"
    errors = validate(bad_output, schema)
    assert any("contract_type" in e for e in errors)


def test_red_flag_missing_counter_position_caught():
    schema = load_schema()
    bad_output = _load(os.path.join(EXAMPLES_DIR, "agency_client_sow.json"))["output"].copy()
    bad_output["red_flags"] = [
        {
            "clause": "Section 5.2",
            "issue": "Some issue here that is over twenty chars long",
            "why_it_matters": "Some reason that is over thirty characters long for sure",
            # missing counter_position
            "fallback_position": "Some fallback",
        }
    ]
    errors = validate(bad_output, schema)
    assert any("counter_position" in e for e in errors)


def test_money_on_table_required_fields():
    schema = load_schema()
    bad_output = _load(os.path.join(EXAMPLES_DIR, "agency_client_sow.json"))["output"].copy()
    bad_output["estimated_money_on_table"] = {"low_estimate": 5000}  # missing total_usd and currency
    errors = validate(bad_output, schema)
    assert any("total_usd" in e for e in errors) or any("currency" in e for e in errors)


def test_confidence_out_of_range_caught():
    schema = load_schema()
    bad_output = _load(os.path.join(EXAMPLES_DIR, "agency_client_sow.json"))["output"].copy()
    bad_output["confidence"] = 1.5
    errors = validate(bad_output, schema)
    assert any("confidence" in e for e in errors)
