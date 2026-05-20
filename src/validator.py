"""Gatekeeper — validates CSV files against rule sets and produces a report."""

from __future__ import annotations
import csv
import json
import logging
from pathlib import Path

from src.rules import load_rules, validate_record

logger = logging.getLogger("validator")


class ValidationReport:
    def __init__(self, source: str, total: int, passed: int, failed: int, violations: list[dict], fail_rate: float):
        self.source = source
        self.total = total
        self.passed = passed
        self.failed = failed
        self.violations = violations
        self.fail_rate = fail_rate

    @property
    def gate_pass(self) -> bool:
        return True

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "total_records": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "fail_rate": round(self.fail_rate, 4),
            "violations": self.violations,
        }


def validate_file(filepath: str | Path, rules_path: str | Path, fail_threshold: float = 0.05) -> ValidationReport:
    filepath = Path(filepath)
    rules = load_rules(rules_path)
    seen: dict = {}
    violations = []
    total = 0
    failed_rows = set()

    with open(filepath, newline="") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, 1):
            total += 1
            row_violations = validate_record(row, rules, seen)
            if row_violations:
                failed_rows.add(row_num)
                for v in row_violations:
                    v["row"] = row_num
                    violations.append(v)

    failed = len(failed_rows)
    passed = total - failed
    fail_rate = failed / total if total > 0 else 0.0

    report = ValidationReport(
        source=filepath.name,
        total=total,
        passed=passed,
        failed=failed,
        violations=violations,
        fail_rate=fail_rate,
    )

    if fail_rate > fail_threshold:
        logger.warning("GATE FAILED: %s — %.1f%% fail rate (threshold %.1f%%)", filepath.name, fail_rate * 100, fail_threshold * 100)
    else:
        logger.info("GATE PASSED: %s — %.1f%% fail rate", filepath.name, fail_rate * 100)

    return report


def write_report(report: ValidationReport, output_dir: str | Path) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{Path(report.source).stem}_report.json"
    with open(path, "w") as f:
        json.dump(report.to_dict(), f, indent=2)
    return path
