import unittest
from datetime import date, datetime, timezone
from funds.kabulab import adapt, NAMES

class KabulabTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2025, 1, 6, 12, tzinfo=timezone.utc)
        self.row = dict(name=NAMES["all_country"], basis_date="2025-01-06",
                        stage="確定", nav="12,345円", previous_nav="12,300円")
    def run_adapter(self, rows):
        return adapt(rows, fund_id="all_country", expected_date=self.now.date(),
                     fetched_at=self.now, page_updated_at=self.now,
                     source_url="https://example.com", body=b"synthetic")
    def test_final(self):
        self.assertEqual(self.run_adapter([self.row]).nav, 12345)
    def test_forecast(self):
        row = dict(self.row, stage="最終予想", low="12,300円", high="12,400円")
        self.assertEqual(self.run_adapter([row]).status, "forecast")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            self.run_adapter([self.row, self.row])
    def test_wrong_date(self):
        with self.assertRaises(ValueError):
            self.run_adapter([dict(self.row, basis_date="2025-01-03")])
    def test_wrong_fund(self):
        with self.assertRaises(ValueError):
            self.run_adapter([dict(self.row, name=NAMES["innovation"])])
    def test_missing_range(self):
        with self.assertRaises(KeyError):
            self.run_adapter([dict(self.row, stage="暫定予想")])
