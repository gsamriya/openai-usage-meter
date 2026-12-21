# Usage Meter

A small in-memory usage meter for customer billing and daily-limit alerts.

## What it does

- Aggregates usage by customer and day.
- Ignores exact retries and rejects reused event IDs with different content.
- Emits 80% and 100% daily-limit alerts once per customer per day.
- Handles late-arriving events using the event timestamp.
- Reports customers in sorted order, including customers with no usage.
- Supports trailing 24-hour usage and per-customer day offsets.

## Run the tests

From the assignment's `companies/openai/starter` directory:

```powershell
python -m unittest discover -s tests -v
```

Run the requirement and stretch tests in PowerShell:

```powershell
$env:CHECK = "1"
$env:STRETCH = "1"
python -m unittest discover -s tests -v
```

The assignment's Makefile also provides `make check`, `make requirements` and
`STRETCH=1 make test` on environments with Make installed.

## Files

- `meter.py` — meter implementation.
- `NOTES.md` — implementation choices, duplicate semantics and scaling considerations.

This is an in-memory practice implementation. It does not include persistence,
distributed deduplication or production alert delivery.
