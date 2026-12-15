import unittest
from funds.html_rows import candidates

def row(name, count=8):
    return "<tr><td><a>" + name + "</a></td>" + "<td>123</td>" * (count-1) + "</tr>"

class RowTests(unittest.TestCase):
    def test_exact(self):
        body = ("<table>" + row("Fund A") + row("Fund AB") + row("Fund A", 7) + "</table>").encode()
        self.assertEqual(len(candidates(body, "Fund A")), 1)
    def test_preserve_duplicates(self):
        self.assertEqual(len(candidates((row("Fund A") * 4).encode(), "Fund A")), 4)
    def test_normalization(self):
        self.assertEqual(len(candidates(row("Ｆｕｎｄ A").encode(), "Fund A")), 1)
    def test_incomplete(self):
        with self.assertRaises(ValueError):
            candidates(b"<tr><td>Fund A", "Fund A")
