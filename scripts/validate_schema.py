#!/usr/bin/env python3
"""
validate_schema.py
==================

Validate a JSON document against the negotiation output schema.

USAGE
-----

    python validate_schema.py --input output.json
    cat output.json | python validate_schema.py --stdin

Exits 0 on success, 1 on validation failure. Tries `jsonschema` first;
falls back to a built-in checker if the library isn't installed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, List

SCHEMA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "schemas")
SCHEMA_FILE = os.path.join(SCHEMA_DIR, "negotiation_output.schema.json")


def load_schema() -> dict:
    with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _type_ok(value: Any, expected) -> bool:
    """Type check supporting both single string and list of types."""
    if isinstance(expected, list):
        return any(_type_ok(value, t) for t in expected)
    return {
        "string": isinstance(value, str),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "array": isinstance(value, list),
        "object": isinstance(value, dict),
        "null": value is None,
    }.get(expected, False)


def _resolve_ref(schema_root: dict, ref: str) -> dict:
    """Minimal $ref resolution for #/definitions/foo."""
    if not ref.startswith("#/"):
        return {}
    parts = ref[2:].split("/")
    node = schema_root
    for p in parts:
        node = node.get(p, {})
    return node


def _validate(value: Any, schema: dict, path: str, errors: List[str], root: dict) -> None:
    # Resolve $ref
    if "$ref" in schema:
        resolved = _resolve_ref(root, schema["$ref"])
        _validate(value, resolved, path, errors, root)
        return

    if "type" in schema:
        expected = schema["type"]
        if not _type_ok(value, expected):
            errors.append(f"{path}: expected {expected}, got {type(value).__name__}")
            return

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in enum {schema['enum']}")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: string length {len(value)} < minLength {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: does not match pattern {schema['pattern']!r}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} > maximum {schema['maximum']}")

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: array has {len(value)} items, minItems is {schema['minItems']}")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: array has {len(value)} items, maxItems is {schema['maxItems']}")
        if "items" in schema:
            for i, item in enumerate(value):
                _validate(item, schema["items"], f"{path}[{i}]", errors, root)

    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errors.append(f"{path}: missing required field '{req}'")
        properties = schema.get("properties", {})
        for k, v in value.items():
            if k in properties:
                _validate(v, properties[k], f"{path}.{k}", errors, root)
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected property '{k}' (additionalProperties=false)")


def _builtin_validate(data: Any, schema: dict) -> List[str]:
    errors: List[str] = []
    _validate(data, schema, "$", errors, schema)
    return errors


def validate(data: Any, schema: dict) -> List[str]:
    try:
        import jsonschema  # type: ignore
        validator = jsonschema.Draft7Validator(schema)
        return [f"{'.'.join(str(p) for p in e.absolute_path) or '$'}: {e.message}" for e in validator.iter_errors(data)]
    except ImportError:
        return _builtin_validate(data, schema)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--input", help="Path to JSON file.")
    src.add_argument("--stdin", action="store_true", help="Read JSON from stdin.")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    raw = sys.stdin.read() if args.stdin else open(args.input, "r", encoding="utf-8").read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        if not args.quiet:
            print(f"Invalid JSON: {e}", file=sys.stderr)
        return 1

    schema = load_schema()
    errors = validate(data, schema)

    if errors:
        if not args.quiet:
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            print(f"\n{len(errors)} validation error(s).", file=sys.stderr)
        return 1

    if not args.quiet:
        print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
