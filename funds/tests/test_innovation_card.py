import unittest
from funds.innovation_card import extract_card
from funds.kabulab import NAMES

def card(stage="確定", date="2025年1月6日", extra="", name=None):
    name = name or NAMES["innovation"]
    fields = [("基準価額", "9,500円"), ("前日基準価額", "9,400円"),
              ("基準日", date), ("確定区分", stage)]
    return "<div><h2>" + name + "</h2>" + "".join(
        "<div><span>" + k + "</span><b>" + v + "</b></div>" for k,v in fields
    ) + extra + "</div>"

class InnovationCardTests(unittest.TestCase):
    def test_final(self):
        result = extract_card(card().encode())
        self.assertEqual(result["basis_date"], "2025-01-06")
        self.assertEqual(result["nav"], "9,500円")
    def test_forecast(self):
        extra = "<div><span>予想下限</span><b>9,400円</b></div><div><span>予想上限</span><b>9,600円</b></div>"
        self.assertEqual(extract_card(card("最終予想", extra=extra).encode())["stage"], "最終予想")
    def test_missing_range(self):
        with self.assertRaises(ValueError):
            extract_card(card("最終予想").encode())
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            extract_card((card()+card()).encode())
    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            extract_card(card(date="2025年2月30日").encode())
    def test_wrong_fund(self):
        with self.assertRaises(ValueError):
            extract_card(card(name="Other fund").encode())
    def test_unknown_stage(self):
        with self.assertRaises(ValueError):
            extract_card(card("不明").encode())
