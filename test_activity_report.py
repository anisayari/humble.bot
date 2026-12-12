from io import StringIO
import unittest

from activity_report import summarize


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
