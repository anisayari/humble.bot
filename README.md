# Humble activity logs

Read historical CSVs locally with Python 3. No account, password or network
connection is needed for the report.

```sh
python3 activity_report.py path/to/activity.csv
python3 -m unittest -v test_activity_report
```

The JSON output contains row counts per day and the totals for likes and
follows. It excludes names, numeric account identifiers and choices. Both
the old four-field layout and the six-field logs from `growth_old.py` are
accepted. Invalid rows are reported by line number. Keep the original file
private, even when sharing aggregates.

The older Python 2 scripts in `instagram/` interact with unofficial services
and can modify account state. The offline report is independent of them.
