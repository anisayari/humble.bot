"""Summarize historical activity CSVs without printing any account identifiers."""

import argparse
import csv
from datetime import datetime
import json
from pathlib import Path


HEADERS = (
    ["time", "name", "liked", "followed"],
    ["time", "name", "user_id", "liked", "followed", "choice"],
)


class InvalidRecord(ValueError):
    """A message limited to a line number, safe for the local CLI."""


def summarize(source, *, include_days=True):
    stats = {"records": 0, "likes": 0, "follows": 0}
    if include_days:
        stats["days"] = {}
    reader = csv.reader(source, strict=True)
    while True:
        try:
            row = next(reader)
        except StopIteration:
            break
        except csv.Error:
            raise InvalidRecord(f"Invalid record on line {reader.line_num}") from None
        # Early log files have a four-field header but six fields per record.
        if not row or row in HEADERS:
            continue
        try:
            if len(row) == 6:
                timestamp, _, _, liked, followed, _ = row
            elif len(row) == 4:
                timestamp, _, liked, followed = row
            else:
                raise ValueError
            date = datetime.strptime(timestamp, "%d/%m/%Y%H:%M:%S").date()
            if not all(s.isascii() and s.strip().isdecimal() for s in (liked, followed)):
                raise ValueError
            likes, follows = int(liked), int(followed)
            if likes < 0 or follows not in (0, 1):
                raise ValueError
        except ValueError:
            raise InvalidRecord(f"Invalid record on line {reader.line_num}") from None
        stats["records"] += 1
        stats["likes"] += likes
        stats["follows"] += follows
        if include_days:
            day = date.isoformat()
            stats["days"][day] = stats["days"].get(day, 0) + 1
    return stats


class PrivateParser(argparse.ArgumentParser):
    def error(self, message):
        super().error("Expected one CSV file and optionally --totals-only.")


def main(argv=None):
    parser = PrivateParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("log", type=Path)
    parser.add_argument("--totals-only", action="store_true", help="Omit all activity dates")
    args = parser.parse_args(argv)
    try:
        if args.log.is_symlink() or not args.log.is_file():
            parser.exit(2, "Choose a regular local CSV file.\n")
        with args.log.open(encoding="utf-8-sig", newline="") as source:
            result = summarize(source, include_days=not args.totals_only)
    except InvalidRecord as error:
        parser.exit(2, f"{error}\n")
    except (ValueError, OSError):
        parser.exit(2, "Cannot read the CSV. Check file permissions and UTF-8 encoding.\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
