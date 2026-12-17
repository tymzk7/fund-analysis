import unittest
from funds.innovation_card import extract_nested_final
from funds.kabulab import NAMES

CARD = f"""<div><span>確定値</span><div><div><div>{NAMES['innovation']}</div></div></div>
<div><div><div><span>11/11(X)</span></div><div>基準価額</div><div>1,111<span>円</span></div>
<div>+111円</div><div>前日<span>11/10(X)</span>基準価額 <b>1,111円</b></div></div></div></div>"""

class NestedTests(unittest.TestCase):
    def test_final(self):
        r = extract_nested_final(CARD.encode())
        self.assertEqual(r["basis_month_day"], (11, 11))
        self.assertEqual(r["nav"], "1,111円")
        self.assertNotIn("basis_date", r)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            extract_nested_final((CARD + CARD).encode())
    def test_forecast_not_final(self):
        with self.assertRaises(ValueError):
            extract_nested_final(CARD.replace("確定値", "最終予想").encode())
