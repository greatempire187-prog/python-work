Banking Transaction Analyzer
============================

Small, production-minded analyzer that reads CSV transactions, gathers per-user statistics, and emits fraud and summary reports.

Quickstart
---------

Install requirements:

```bash
python -m pip install -r requirements.txt
```

Run against the sample data:

```bash
python main.py data/sample_transactions.csv --workers 4 --report reports/summary.json --fraud reports/fraud.json
```

Tests
-----

```bash
python -m pytest -q
```

Continuous integration
----------------------

This repository includes a GitHub Actions workflow at `.github/workflows/python-tests.yml`.
It installs dependencies and runs the unit test suite on supported Python versions.

Project layout
--------------

- `analyzer/` core application modules
- `data/` sample CSV
- `reports/` output reports
- `logs/` runtime logs
- `tests/` unit tests
Banking Transaction Analyzer

Simple banking transaction analyzer demo project.

Usage:
- `python main.py --input data/sample_transactions.csv --report reports/summary.json`
