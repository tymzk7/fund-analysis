from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import unittest
from funds.validation import Observation, validate, valuation, price_change

class ValidationTests(unittest.TestCase):
    def setUp(self):
        now = datetime(2026, 1, 5, 0, tzinfo=timezone.utc)
        self.obs = Observation("example", date(2026, 1, 5), now, now,
                               "forecast", 10000, 9900, "https://example.com", "a"*64, 9990, 10010)
    def check(self, obs):
        return validate(obs, expected_fund="example", expected_date=date(2026, 1, 5),
                        expected_status="forecast", max_age=timedelta(hours=3))
    def test_valid(self):
        self.assertEqual(self.check(self.obs), [])
    def test_stale(self):
        self.assertIn("stale_or_future_update", self.check(replace(self.obs, page_updated_at=self.obs.fetched_at-timedelta(days=1))))
    def test_wrong_date_status_fund(self):
        errors = self.check(replace(self.obs, basis_date=date(2026,1,4), status="final", fund_id="other"))
        self.assertEqual(set(errors), {"wrong_basis_date", "wrong_status", "wrong_fund"})
    def test_missing_evidence_and_range(self):
        self.assertEqual(set(self.check(replace(self.obs, evidence_sha256="", low=None))), {"missing_evidence", "invalid_range"})
    def test_rounding(self):
        self.assertEqual(valuation(5000, 10001), 5001)
        self.assertEqual(price_change(5000, 10000, 10001), -1)
        self.assertEqual(price_change(5000, 10001, 10000), 1)
