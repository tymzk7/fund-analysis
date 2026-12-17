import unittest
from funds.fixture_html import sanitize

class FixtureTests(unittest.TestCase):
    def test_allowlist(self):
        result = sanitize('<div id="secret"><script>secret123</script><a href="https://secret.test">基準価額 39,019円</a><p>private text</p></div>'.encode())
        self.assertEqual(result, '<div><a>基準価額 11,111円</a><p>X X</p></div>')
    def test_hidden(self):
        self.assertEqual(sanitize(b'<head><title>secret</title></head><body><!-- secret --><svg><text>secret</text></svg></body>'), '<body></body>')
    def test_unclosed_hidden(self):
        with self.assertRaises(ValueError):
            sanitize(b'<script>secret')
