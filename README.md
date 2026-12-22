# Fleet Hub • Reconstructing vehicle history

**Which vehicle carried plate TEST-01 on 31 March? What about the next morning?**

A lookup against today's register would attribute both days to vehicle B. This Python and SQLite demonstration keeps a permanent vehicle ID and records the dates each assignment was valid. It answers historical questions even after a plate changes hands.

| Snapshot | DEMO-A | DEMO-B |
|---|---|---|
| 31 March 2025 | TEST-01 · Shuttle | Unassigned |
| 1 April 2025 | TEST-02 · Workshop | TEST-01 · Delivery |
| 8 April 2025 | TEST-02 · Shuttle | TEST-01 · Delivery |

## Run the example

Python 3.12, standard library only. The database lives in memory and resets on each run.

```sh
python fleet.py
python -m unittest -v
```

## Why the dates matter

1. Each assignment includes the start date and excludes the stop date. This allows a same-day handover without counting both vehicles against one plate.
2. A database trigger rejects overlapping assignments for either the vehicle or the plate. A missing stop date keeps the interval open.
3. The snapshot query retrieves every assignment valid on a requested date. A vehicle absent from the results is unassigned on that date.

[Inspect the SQL and Python](fleet.py) · [Review the seven tests](test_fleet.py)

## Scope

This standalone example uses fictional records and independently written code. It isolates the history problem from a broader fleet management prototype. No employer data, internal code or live integrations are included.

The example imports known intervals and blocks ordinary edits and deletions. A live dispatch system would also need an audited transfer transaction to close the current interval and open its successor together. The demo uses whole days, so it cannot distinguish two handovers within a day.
