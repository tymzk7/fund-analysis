import unittest
from funds.html_rows import extract_index_nav
from funds.kabulab import NAMES

NAME = NAMES["all_country"]

def make_html(name=NAME, header=None, values=None):
    header = header or ["ファンド名", "基準価額", "前日基準価額", "前日比", "1ヶ月", "3ヶ月", "1年", "予想"]
    values = values or [name, "35,500", "35,600", "-0.2%", "1%", "2%", "3%", "予想"]
    return ("<table><thead><tr>" + "".join("<th>" + x + "</th>" for x in header)
            + "</tr></thead><tbody><tr>"
            + "".join("<td><a>" + x + "</a></td>" if i == 0 else "<td>" + x + "</td>" for i, x in enumerate(values))
            + "</tr></tbody></table>").encode("utf-8")

class IndexNavTests(unittest.TestCase):
    def test_header_driven(self):
        self.assertEqual(extract_index_nav(make_html(), NAME),
                         {"nav": 35500, "previous_nav": 35600})

    def test_reordered_columns(self):
        header = ["ファンド名", "前日基準価額", "基準価額", "前日比"]
        values = [NAME, "35,600円", "35,500円", "-0.2%"]
        self.assertEqual(extract_index_nav(make_html(header=header, values=values), NAME),
                         {"nav": 35500, "previous_nav": 35600})

    def test_no_exact_fund(self):
        with self.assertRaisesRegex(ValueError, "missing or duplicate"):
            extract_index_nav(make_html(name=NAME + " X"), NAME)

    def test_duplicate_fund(self):
        with self.assertRaisesRegex(ValueError, "missing or duplicate"):
            extract_index_nav(make_html() + make_html(), NAME)

    def test_ambiguous_header(self):
        with self.assertRaisesRegex(ValueError, "ambiguous NAV header"):
            extract_index_nav(make_html(header=["ファンド名", "基準価額", "基準価額",
                "前日比", "1ヶ月", "3ヶ月", "1年", "予想"]), NAME)

    def test_non_numeric_value(self):
        with self.assertRaisesRegex(ValueError, "invalid NAV"):
            extract_index_nav(make_html(values=[NAME, "—", "35,600", "-0.2%", "1%", "2%", "3%", "予想"]), NAME)

    def test_truncated_html(self):
        with self.assertRaisesRegex(ValueError, "incomplete table"):
            extract_index_nav(b"<table><thead><tr><th>fund", NAME)

    def test_cross_table_header_does_not_match(self):
        wrong = make_html(header=["ファンド名", "推定", "前日基準価額",
            "前日比", "1ヶ月", "3ヶ月", "1年", "予想"])
        with self.assertRaisesRegex(ValueError, "ambiguous NAV header"):
            extract_index_nav(wrong, NAME)

    def test_morning_estimate_is_not_final(self):
        header = ["ファンド", "前日基準価額", "推定基準価額", "前日比", "予想レンジ"]
        values = [NAME, "35,600円", "35,500円", "-0.2%", "35,400〜35,800"]
        self.assertEqual(extract_index_nav(make_html(header=header, values=values), NAME),
                         {"nav": 35500, "previous_nav": 35600, "stage": "推定"})

    def test_estimate_and_unqualified_current_header_are_ambiguous(self):
        header = ["ファンド", "前日基準価額", "推定基準価額", "基準価額"]
        with self.assertRaisesRegex(ValueError, "ambiguous NAV header"):
            extract_index_nav(make_html(header=header, values=[NAME, "3", "4", "5"]), NAME)
