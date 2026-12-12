from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from activity_report import main, summarize


class ReportTest(unittest.TestCase):
    def test_historical_and_current_rows(self):
        source = StringIO(
            "time,name,liked,followed\n"
            "04/05/201812:13:14,example,123,2,1,6\n"
            "04/05/201813:00:00,another,1,0\n"
            "time,name,user_id,liked,followed,choice\n"
            "05/05/201814:00:00,example,123,1,0,9\n"
        )
        self.assertEqual(summarize(source), {
            "records": 3, "likes": 4, "follows": 1,
            "days": {"2018-05-04": 2, "2018-05-05": 1},
        })

    def test_bad_rows_are_reported_without_identifiers(self):
        for row in ["invalid,private,1,1", "04/05/201812:13:14,private,1,3", "private"]:
            with self.assertRaisesRegex(ValueError, "^Invalid record on line 1$"):
                summarize(StringIO(row))

    def test_empty_file(self):
        self.assertEqual(summarize(StringIO(""))["records"], 0)

    def test_bad_header_or_unfinished_csv_never_returns_partial_totals(self):
        prefix = "04/05/201812:10:04,fake,1,1\n"
        for invalid in (
            '04/05/201812:10:04,fake,3,2,1,"unfinished',
            "time,name,followed,liked",
            "time,name,unknown",
            "04/05/201812:10:04,fake,1_000,1",
            "31/02/201812:10:04,fake,1,1",
        ):
            for days in (True, False):
                with self.subTest(row=invalid, days=days):
                    with self.assertRaisesRegex(ValueError, "^Invalid record on line 2$"):
                        summarize(StringIO(prefix + invalid), include_days=days)

    def test_totals_only_omit_dates_and_identifiers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SYNTHETIC_PRIVATE.csv"
            path.write_bytes((
                'time,name,liked,followed\r\n'
                '29/02/202012:10:04,"SYNTHETIC,PRIVATE",123,2,1,6\r\n'
                'time,name,user_id,liked,followed,choice\r\n'
                '01/03/202013:00:00,SYNTHETIC_PRIVATE,4,0\r\n'
            ).encode("utf-8-sig"))
            output = StringIO()
            with redirect_stdout(output):
                main([str(path), "--totals-only"])
            self.assertEqual(json.loads(output.getvalue()), {"records": 2, "likes": 6, "follows": 1})

    def test_cli_errors_do_not_echo_paths_or_print_partial_results(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SYNTHETIC_PRIVATE.csv"
            for data in (None, b"\xff", b"04/05/201812:10:04,fake,1,1\nSYNTHETIC_PRIVATE"):
                if data is not None:
                    path.write_bytes(data)
                output, error = StringIO(), StringIO()
                with redirect_stdout(output), redirect_stderr(error):
                    with self.assertRaises(SystemExit) as result:
                        main([str(path)])
                self.assertEqual(result.exception.code, 2)
                self.assertNotIn("SYNTHETIC_PRIVATE", error.getvalue())
                self.assertEqual(output.getvalue(), "")
