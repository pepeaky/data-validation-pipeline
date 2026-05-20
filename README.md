# Data Validation Pipeline

A configurable gatekeeper that validates CSV datasets against JSON-defined rule sets, producing structured violation reports and pass/fail decisions based on a fail-rate threshold.

---

## Architecture

```
  CSV Files          Rules (JSON)
      │                   │
      ▼                   ▼
┌──────────────────────────────────┐
│          Rule Engine              │
│  not_null │ regex │ range │ enum  │
│  unique   │ date_max              │
│         src/rules.py              │
└─────────────┬────────────────────┘
              │ violations per row
              ▼
┌──────────────────────────────────┐
│         Validator                 │
│  • Aggregates violations          │
│  • Computes fail rate             │
│  • PASS / FAIL gate decision      │
│         src/validator.py          │
└─────────────┬────────────────────┘
              │
         ┌────┴────┐
         ▼         ▼
    JSON Report   CLI Output
```

## Rule Types

| Type | Description | Config |
|---|---|---|
| `not_null` | Checks columns are non-empty | `columns: [...]` |
| `regex` | Pattern match | `column`, `pattern` |
| `range` | Numeric bounds | `column`, `min`, `max` |
| `enum` | Allowed values | `column`, `allowed: [...]` |
| `unique` | No duplicates in column | `column` |
| `date_max` | Date not after limit | `column`, `max` (`"today"` or `YYYY-MM-DD`) |

## Quick Start

```bash
git clone <repo-url> && cd 05-data-validation
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# validate sample files
python main.py validate --file samples --rules rules/default.json

# inspect a ruleset
python main.py inspect rules/default.json
```

## Testing

```bash
pytest -v
```

**24 tests** — rule logic (not_null, regex, range, enum, unique, date), file validation, and report generation.

## Project Structure

```
├── main.py              # CLI: validate, inspect
├── rules/
│   └── default.json     # Example ruleset (6 rules)
├── samples/
│   ├── clean.csv        # 3 valid rows
│   └── dirty.csv        # 7 rows with 5 violations
├── src/
│   ├── config.py        # .env loader
│   ├── rules.py         # Rule engine (6 validators)
│   └── validator.py     # File validator + report writer
└── tests/
    ├── test_rules.py    # 18 tests — each rule type
    └── test_validator.py # 6 tests — file processing, reports
```
