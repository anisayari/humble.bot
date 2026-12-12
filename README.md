# Humble activity logs

Read historical CSVs locally with Python 3. No account, password or network
connection is needed for the report.

```sh
python3 activity_report.py path/to/activity.csv
python3 activity_report.py path/to/activity.csv --totals-only
python3 -m unittest -v test_activity_report
```

The JSON output contains row counts per day and the totals for likes and
follows. It excludes names, numeric account identifiers and choices. Both
the old four-field layout and the six-field logs from `growth_old.py` are
accepted. Invalid rows are reported by line number. Keep the original file
private, even when sharing aggregates.

Use `--totals-only` to omit the daily breakdown when dates are sensitive.
The report validates timestamps even in that mode. Both historical header
layouts may appear more than once in a single log. Reordered or unknown
headers, incomplete quoted records and invalid counters stop the report
before any totals are printed. Keep original logs and reports in a private
location. The CLI accepts regular UTF-8 files and skips no invalid records.

The older Python 2 scripts in `instagram/` interact with unofficial services
and can modify account state. The offline report is independent of them.
