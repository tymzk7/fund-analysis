import unittest
from datetime import date, datetime, timezone, timedelta
from funds.probe_basis import validate_trial_basis

JST = timezone(timedelta(hours=9))


class TrialBasisTests(unittest.TestCase):
    def assert_basis(self, raw, day=18, stage="暫定予想", slot="morning"):
        when = datetime(2026, 12, day, 11, tzinfo=JST)
        return validate_trial_basis({"stage": stage, "basis_date_raw": raw},
                                    when, slot=slot, slot_date=when.date())

    def test_forecast_stages_match_same_business_date(self):
        for stage in ("暫定予想", "最終予想"):
            self.assertEqual(self.assert_basis("12/18(金)", stage=stage), date(2026, 12, 18))

    def test_stale_or_wrong_weekday_is_rejected(self):
        for raw in ("12/17(木)", "12/18(木)", "12/18(X)", ""):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.assert_basis(raw)

    def test_morning_previous_business_day_final(self):
        for day in (19, 21):
            self.assertEqual(self.assert_basis("12/18(金)", day=day, stage="確定値"), date(2026, 12, 18))
        self.assertEqual(self.assert_basis("12/16(水)", day=17, stage="確定値"), date(2026, 12, 16))

    def test_evening_and_manual_prior_final_rejected(self):
        for slot in ("evening", "manual"):
            with self.subTest(slot=slot), self.assertRaises(ValueError):
                self.assert_basis("12/17(木)", stage="確定値", slot=slot)

    def test_evening_final_is_same_day(self):
        self.assertEqual(self.assert_basis("12/18(金)", stage="確定値", slot="evening"), date(2026, 12, 18))

    def test_saturday_future_forecast_and_outside_trial_rejected(self):
        with self.assertRaisesRegex(ValueError, "no same-day"):
            self.assert_basis("12/21(月)", day=19)
        with self.assertRaisesRegex(ValueError, "outside reviewed"):
            self.assert_basis("12/24(木)", day=24)

    def test_explicit_year_still_gets_date_validation(self):
        when = datetime(2026, 12, 18, 11, tzinfo=JST)
        for raw in ("2025-12-18", "2026-12-17"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                validate_trial_basis({"stage": "暫定予想", "basis_date": raw}, when,
                                     slot="manual", slot_date=when.date())

    def test_overnight_delay_rejected(self):
        when = datetime(2026, 12, 19, 0, 15, tzinfo=JST)
        with self.assertRaisesRegex(ValueError, "different slot and fetch"):
            validate_trial_basis({"stage": "確定値", "basis_date_raw": "12/18(金)"}, when,
                                 slot="evening", slot_date=date(2026, 12, 18))
