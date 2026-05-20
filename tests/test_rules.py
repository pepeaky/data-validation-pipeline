import pytest
from src.rules import validate_record


def _rules(type_, **kwargs):
    return [{**{"name": "test_rule", "type": type_}, **kwargs}]


class TestNotNull:
    def test_pass(self):
        assert validate_record({"id": "1", "email": "a@b.com"}, _rules("not_null", columns=["id", "email"])) == []

    def test_fail_none(self):
        result = validate_record({"id": None}, _rules("not_null", columns=["id"]))
        assert len(result) == 1

    def test_fail_empty_string(self):
        result = validate_record({"id": ""}, _rules("not_null", columns=["id"]))
        assert len(result) == 1

    def test_fail_missing_key(self):
        result = validate_record({}, _rules("not_null", columns=["id"]))
        assert len(result) == 1


class TestRegex:
    def test_valid_email(self):
        assert validate_record({"email": "test@example.com"}, _rules("regex", column="email", pattern=r"^.+@.+\..+$")) == []

    def test_invalid_email(self):
        result = validate_record({"email": "not-email"}, _rules("regex", column="email", pattern=r"^.+@.+\..+$"))
        assert len(result) == 1

    def test_empty_value_skipped(self):
        assert validate_record({"email": ""}, _rules("regex", column="email", pattern=r"^.+@.+\..+$")) == []


class TestRange:
    def test_in_range(self):
        assert validate_record({"amount": "50"}, _rules("range", column="amount", min=0, max=100)) == []

    def test_below_min(self):
        result = validate_record({"amount": "-1"}, _rules("range", column="amount", min=0))
        assert len(result) == 1

    def test_above_max(self):
        result = validate_record({"amount": "101"}, _rules("range", column="amount", max=100))
        assert len(result) == 1

    def test_not_a_number(self):
        result = validate_record({"amount": "abc"}, _rules("range", column="amount", min=0))
        assert result[0]["error"] == "Not a number"

    def test_null_skipped(self):
        assert validate_record({"amount": None}, _rules("range", column="amount", min=0)) == []


class TestEnum:
    def test_allowed_value(self):
        assert validate_record({"status": "active"}, _rules("enum", column="status", allowed=["active", "inactive"])) == []

    def test_disallowed_value(self):
        result = validate_record({"status": "DELETED"}, _rules("enum", column="status", allowed=["active", "inactive"]))
        assert len(result) == 1


class TestUnique:
    def test_unique_values(self):
        seen = {}
        rules = _rules("unique", column="id")
        assert validate_record({"id": "1"}, rules, seen) == []
        assert validate_record({"id": "2"}, rules, seen) == []

    def test_duplicate_detected(self):
        seen = {}
        rules = _rules("unique", column="id")
        validate_record({"id": "1"}, rules, seen)
        result = validate_record({"id": "1"}, rules, seen)
        assert len(result) == 1
        assert result[0]["error"] == "Duplicate value"


class TestDateMax:
    def test_past_date(self):
        assert validate_record({"d": "2020-01-01"}, _rules("date_max", column="d", max="today")) == []

    def test_future_date(self):
        result = validate_record({"d": "2099-12-31"}, _rules("date_max", column="d", max="today"))
        assert len(result) == 1

    def test_invalid_format(self):
        result = validate_record({"d": "not-a-date"}, _rules("date_max", column="d", max="today"))
        assert "Invalid date" in result[0]["error"]
