import json
import unittest
from datetime import date, datetime, timezone, timedelta
from funds.innovation_card import extract_nested_final, extract_nested_forecast
from funds.kabulab import NAMES
from funds.probe_basis import matching_index_card, validate_trial_basis
from funds.probe_diagnostics import new_diagnostic, note_card, note_failure, safe_reason
from funds.fixture_html import sanitize

# Real observed shape, synthetic amounts and date, not captured figures.
FINAL = f"""<div><span>確定値</span><div><a>{NAMES['all_country']}</a></div>
<div><div><span>12/22(火)</span></div><div>基準価額（実績）</div>
<div>35,500<span>円</span></div><div>+100円</div>
<div>前日<span>12/21(月)</span>基準価額 <b>35,400円</b></div></div></div>"""
FORECAST = FINAL.replace("確定値", "最終予想").replace("基準価額（実績）", "推定基準価額").replace(
    "<div>前日", "<div><span>予想レンジ</span><span>35,300<b>〜</b>35,700</span></div><div>前日")
ROW = {"nav": 35500, "previous_nav": 35400}

class DiagnosticTests(unittest.TestCase):
    def test_final_label_with_qualifier_and_index_agreement(self):
        row = matching_index_card(FINAL.encode(), "all_country", ROW)
        self.assertEqual(row["stage"], "確定値")
        for suffix in ("推定", "翌日", "不明"):
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ValueError, "unsupported final"):
                extract_nested_final(FINAL.replace("実績", suffix).encode(), "all_country")
        with self.assertRaises(ValueError):
            extract_nested_final(FINAL.replace("確定値", "暫定予想").encode(), "all_country")

    def test_unmasked_relation_failure_is_not_hidden(self):
        record = new_diagnostic("all_country")
        with self.assertRaisesRegex(ValueError, "previous NAV") as exc:
            matching_index_card(FINAL.encode(), "all_country", dict(ROW, previous_nav=35399))
        self.assertEqual(note_failure(record, exc.exception), "index card and row disagree (previous NAV)")
        self.assertFalse(record["row_card_agreement"])
        self.assertFalse(record["basis_verified"])

    def test_forecast_range_and_unknown_reason(self):
        record = new_diagnostic("all_country")
        with self.assertRaisesRegex(ValueError, "outside range") as exc:
            extract_nested_forecast(FORECAST.replace("35,700", "35,450").encode(), "all_country")
        self.assertEqual(note_failure(record, exc.exception), "forecast NAV outside range")
        self.assertFalse(record["forecast_range_valid"])
        self.assertEqual(safe_reason(ValueError("secret price 35500")), "unclassified value error")
        self.assertNotIn("35500", json.dumps(record))

    def test_date_and_numeric_checks_with_synthetic_data(self):
        card = matching_index_card(FORECAST.encode(), "all_country", dict(ROW, stage="推定"))
        record = new_diagnostic("all_country")
        note_card(record, card)
        self.assertTrue(record["forecast_range_valid"])
        self.assertTrue(record["row_card_agreement"])
        when = datetime(2026, 12, 22, 12, tzinfo=timezone(timedelta(hours=9)))
        self.assertEqual(validate_trial_basis(card, when, slot="morning", slot_date=when.date()), date(2026,12,22))
        for raw in ("12/21(月)", "12/22(月)"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                validate_trial_basis(dict(card, basis_date_raw=raw), when, slot="morning", slot_date=when.date())
        self.assertNotIn("35,500", json.dumps(record, ensure_ascii=False))
        self.assertNotIn("12/22", json.dumps(record, ensure_ascii=False))

    def test_sanitizer_keeps_labels_and_weekday_but_not_prices_dates_attributes(self):
        html = sanitize('<div id="secret">基準価額（実績）12/22(火)35,500円</div>'.encode())
        self.assertEqual(html, '<div>基準価額（実績）11/11(火)11,111円</div>')
