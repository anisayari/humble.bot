"""Summarize historical activity CSVs without printing any account identifiers."""

import argparse
import csv
from datetime import datetime
import json
from pathlib import Path


def summarize(source):
    stats = {"records": 0, "likes": 0, "follows": 0, "days": {}}
    reader = csv.reader(source)
    for row in reader:
        # Early log files have a four-field header but six fields per record.
        if not row or row[:2] == ["time", "name"]:
            continue
        try:
            if len(row) == 6:
                timestamp, _, _, liked, followed, _ = row
            elif len(row) == 4:
                timestamp, _, liked, followed = row
            else:
                raise ValueError
            date = datetime.strptime(timestamp, "%d/%m/%Y%H:%M:%S").date().isoformat()
            likes, follows = int(liked), int(followed)
            if likes < 0 or follows not in (0, 1):
                raise ValueError
        except ValueError:
            raise ValueError(f"Invalid record on line {reader.line_num}") from None
        stats["records"] += 1
        stats["likes"] += likes
        stats["follows"] += follows
        stats["days"][date] = stats["days"].get(date, 0) + 1
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8-sig", newline="") as source:
            result = summarize(source)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
