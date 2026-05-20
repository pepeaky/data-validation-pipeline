"""CLI for the Data Validation Pipeline."""

import argparse
import json
import logging
from pathlib import Path

from src.config import get_config
from src.validator import validate_file, write_report


def cmd_validate(args):
    cfg = get_config()
    input_path = Path(args.file or cfg["input_dir"])
    rules_path = args.rules or cfg["rules_file"]
    output_dir = args.output or cfg["output_dir"]
    threshold = args.threshold if args.threshold is not None else cfg["fail_threshold"]

    files = sorted(input_path.glob("*.csv")) if input_path.is_dir() else [input_path]

    for f in files:
        report = validate_file(f, rules_path, threshold)
        report_path = write_report(report, output_dir)

        status = "PASS" if report.fail_rate <= threshold else "FAIL"
        print(f"[{status}] {report.source}: {report.passed}/{report.total} passed ({report.failed} violations) → {report_path}")


def cmd_inspect(args):
    from src.rules import load_rules
    rules = load_rules(args.rules)
    for r in rules:
        print(f"  {r['name']:.<30} type={r['type']}")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    parser = argparse.ArgumentParser(description="Automated Data Validation Pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="Validate CSV files against rules")
    p_val.add_argument("--file", help="CSV file or directory")
    p_val.add_argument("--rules", help="Rules JSON file")
    p_val.add_argument("--output", help="Output directory for reports")
    p_val.add_argument("--threshold", type=float, help="Fail rate threshold (0.0-1.0)")

    p_inspect = sub.add_parser("inspect", help="List rules in a ruleset")
    p_inspect.add_argument("rules", help="Rules JSON file")

    args = parser.parse_args()
    {"validate": cmd_validate, "inspect": cmd_inspect}[args.command](args)


if __name__ == "__main__":
    main()
