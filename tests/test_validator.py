import csv
import json
import pytest
from pathlib import Path
from src.validator import validate_file, write_report


@pytest.fixture
def rules_file(tmp_path):
    rules = {
        "rules": [
            {"name": "not_null_id", "type": "not_null", "columns": ["id"]},
            {"name": "positive_amount", "type": "range", "column": "amount", "min": 0},
            {"name": "valid_status", "type": "enum", "column": "status", "allowed": ["active", "inactive"]},
            {"name": "unique_id", "type": "unique", "column": "id"},
        ]
    }
    path = tmp_path / "rules.json"
    path.write_text(json.dumps(rules))
    return path


@pytest.fixture
def clean_csv(tmp_path):
    path = tmp_path / "clean.csv"
    path.write_text("id,amount,status\n1,100,active\n2,200,inactive\n")
    return path


@pytest.fixture
def dirty_csv(tmp_path):
    path = tmp_path / "dirty.csv"
    path.write_text("id,amount,status\n1,100,active\n,-50,INVALID\n1,200,active\n")
    return path


class TestValidateFile:
    def test_clean_file_passes(self, clean_csv, rules_file):
        report = validate_file(clean_csv, rules_file)
        assert report.failed == 0
        assert report.passed == 2

    def test_dirty_file_detects_violations(self, dirty_csv, rules_file):
        report = validate_file(dirty_csv, rules_file)
        assert report.failed > 0
        assert len(report.violations) > 0

    def test_fail_rate_calculated(self, dirty_csv, rules_file):
        report = validate_file(dirty_csv, rules_file)
        assert 0 < report.fail_rate <= 1.0

    def test_violations_have_row_numbers(self, dirty_csv, rules_file):
        report = validate_file(dirty_csv, rules_file)
        for v in report.violations:
            assert "row" in v

    def test_report_to_dict(self, clean_csv, rules_file):
        report = validate_file(clean_csv, rules_file)
        d = report.to_dict()
        assert "total_records" in d
        assert "violations" in d


class TestWriteReport:
    def test_creates_json_file(self, clean_csv, rules_file, tmp_path):
        report = validate_file(clean_csv, rules_file)
        path = write_report(report, tmp_path / "reports")
        assert path.exists()
        data = json.loads(path.read_text())
        assert data["source"] == "clean.csv"
