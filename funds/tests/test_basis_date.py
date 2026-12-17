import unittest
from datetime import date, datetime, timezone, timedelta
from funds.basis_date import resolve_basis_date

class BasisDateTests(unittest.TestCase):
    def resolve(self, raw, expected=date(2026,12,31), days=None):
        return resolve_basis_date(raw, datetime(2027,1,4,8,tzinfo=timezone(timedelta(hours=9))),
                                  expected_date=expected, business_days={expected} if days is None else days)
    def test_rollover(self):
        self.assertEqual(self.resolve("12/31(木)"), date(2026,12,31))
    def test_weekday(self):
        with self.assertRaises(ValueError):
            self.resolve("12/31(金)")
    def test_stale(self):
        with self.assertRaises(ValueError):
            self.resolve("12/24(木)", date(2026,12,24))
    def test_calendar(self):
        with self.assertRaises(ValueError):
            self.resolve("12/31(木)", days=set())
    def test_expected_mismatch(self):
        with self.assertRaises(ValueError):
            self.resolve("12/31(木)", date(2027,1,4))
