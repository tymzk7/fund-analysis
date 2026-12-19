import unittest

from funds.innovation_card import extract_nested_final, extract_nested_forecast
from funds.kabulab import NAMES

CARD = f"""<div><span>暫定予想</span>
<div><div><div>{NAMES['innovation']}</div></div></div>
<div><div><div><span>12/18(金)</span></div><div>推定基準価額</div>
<div>9,800<span>円</span></div><div>+100円</div>
<div><span>予想レンジ</span><span>9,700<b>〜</b>9,900</span></div>
<div>前日<span>12/17(木)</span>基準価額 <b>9,700円</b></div></div></div></div>"""


class MorningForecastTests(unittest.TestCase):
    def test_provisional_values_and_date_without_year(self):
        row = extract_nested_forecast(CARD.encode())
        self.assertEqual((row["stage"], row["nav"], row["previous_nav"]),
                         ("暫定予想", 9800, 9700))
        self.assertEqual((row["low"], row["high"]), (9700, 9900))
        self.assertEqual(row["basis_month_day"], (12, 18))
        self.assertEqual(row["basis_date_raw"], "12/18(金)")
        self.assertNotIn("basis_date", row)

    def test_masked_separator_can_be_empty(self):
        self.assertEqual(extract_nested_forecast(CARD.replace("〜", "").encode())["low"], 9700)

    def test_final_forecast_remains_forecast_not_official(self):
        final_forecast = CARD.replace("暫定予想", "最終予想").encode()
        row = extract_nested_forecast(final_forecast)
        self.assertEqual((row["stage"], row["nav"], row["low"], row["high"]),
                         ("最終予想", 9800, 9700, 9900))
        self.assertNotIn("basis_date", row)
        for html in (CARD.encode(), final_forecast):
            with self.subTest(html=html):
                with self.assertRaises(ValueError):
                    extract_nested_final(html)

    def test_two_different_forecast_cards_are_ambiguous(self):
        with self.assertRaisesRegex(ValueError, "duplicate nested forecast"):
            extract_nested_forecast((CARD + CARD.replace("暫定予想", "最終予想")).encode())

    def test_rejects_duplicates_and_other_fund(self):
        for html in (CARD + CARD, CARD.replace(NAMES["innovation"], "別ファンド")):
            with self.subTest(html=html):
                with self.assertRaises(ValueError):
                    extract_nested_forecast(html.encode())

    def test_rejects_bad_range_or_wrong_stage(self):
        for html in (
            CARD.replace("9,900", "9,750"),
            CARD.replace("予想レンジ", "参考"),
            CARD.replace("暫定予想", "確定値"),
            CARD.replace("暫定予想", "暫定予想</span><span>確定値"),
        ):
            with self.subTest(html=html):
                with self.assertRaises(ValueError):
                    extract_nested_forecast(html.encode())
