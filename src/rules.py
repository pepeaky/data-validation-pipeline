"""Rule engine — each rule type is a callable validator."""

from __future__ import annotations
import json
import re
from datetime import date, datetime
from pathlib import Path


def load_rules(path: str | Path) -> list[dict]:
    with open(path) as f:
        return json.load(f)["rules"]


def validate_record(record: dict, rules: list[dict], seen: dict | None = None) -> list[dict]:
    violations = []
    for rule in rules:
        result = _apply_rule(record, rule, seen)
        if result:
            violations.append(result)
    return violations


def _apply_rule(record: dict, rule: dict, seen: dict | None) -> dict | None:
    rule_type = rule["type"]
    dispatchers = {
        "not_null": _check_not_null,
        "regex": _check_regex,
        "range": _check_range,
        "enum": _check_enum,
        "unique": _check_unique,
        "date_max": _check_date_max,
    }
    handler = dispatchers.get(rule_type)
    if handler is None:
        return {"rule": rule["name"], "error": f"Unknown rule type: {rule_type}"}
    return handler(record, rule, seen)


def _check_not_null(record, rule, seen) -> dict | None:
    for col in rule["columns"]:
        val = record.get(col)
        if val is None or (isinstance(val, str) and val.strip() == ""):
            return {"rule": rule["name"], "column": col, "error": "Value is null or empty", "value": val}
    return None


def _check_regex(record, rule, seen) -> dict | None:
    col = rule["column"]
    val = record.get(col, "")
    if val and not re.match(rule["pattern"], str(val)):
        return {"rule": rule["name"], "column": col, "error": "Regex mismatch", "value": val}
    return None


def _check_range(record, rule, seen) -> dict | None:
    col = rule["column"]
    val = record.get(col)
    if val is None:
        return None
    try:
        num = float(val)
    except (ValueError, TypeError):
        return {"rule": rule["name"], "column": col, "error": "Not a number", "value": val}
    if "min" in rule and num < rule["min"]:
        return {"rule": rule["name"], "column": col, "error": f"Below minimum {rule['min']}", "value": val}
    if "max" in rule and num > rule["max"]:
        return {"rule": rule["name"], "column": col, "error": f"Above maximum {rule['max']}", "value": val}
    return None


def _check_enum(record, rule, seen) -> dict | None:
    col = rule["column"]
    val = record.get(col)
    if val is not None and val not in rule["allowed"]:
        return {"rule": rule["name"], "column": col, "error": f"Not in allowed values", "value": val}
    return None


def _check_unique(record, rule, seen) -> dict | None:
    if seen is None:
        return None
    col = rule["column"]
    val = record.get(col)
    key = f"unique_{col}"
    if key not in seen:
        seen[key] = set()
    if val in seen[key]:
        return {"rule": rule["name"], "column": col, "error": "Duplicate value", "value": val}
    seen[key].add(val)
    return None


def _check_date_max(record, rule, seen) -> dict | None:
    col = rule["column"]
    val = record.get(col)
    if val is None:
        return None
    try:
        dt = datetime.strptime(str(val), "%Y-%m-%d").date()
    except ValueError:
        return {"rule": rule["name"], "column": col, "error": "Invalid date format", "value": val}
    max_date = date.today() if rule.get("max") == "today" else datetime.strptime(rule["max"], "%Y-%m-%d").date()
    if dt > max_date:
        return {"rule": rule["name"], "column": col, "error": f"Date after {max_date}", "value": val}
    return None
