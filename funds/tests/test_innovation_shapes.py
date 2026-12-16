import unittest
from funds.innovation_shapes import inspect

class InnovationShapesTests(unittest.TestCase):
    def test_only_structural_labels(self):
        html = """<html><body><div class='card'>
        <h2>イノベーション・インサイト世界株式戦略ファンド</h2>
        <div><span>基準価額</span><b>9,532円</b></div>
        <div><span>前日</span><b>9,520円</b></div>
        <div><span>最終予想</span><b>9,540円</b></div></div></body></html>"""
        result = inspect(html.encode())
        self.assertTrue(result["target_paths"])
        self.assertIn("基準価額", str(result["nearby_label_shapes"]))
        self.assertNotIn("9,532", str(result))
        self.assertNotIn("9,540", str(result))
    def test_empty(self):
        with self.assertRaises(ValueError):
            inspect(b"")
