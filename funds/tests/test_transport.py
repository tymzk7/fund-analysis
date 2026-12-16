import unittest
from unittest.mock import Mock
from urllib.error import URLError, HTTPError
from funds.transport import fetch

class TransportTests(unittest.TestCase):
    def test_gate(self):
        opener = Mock()
        with self.assertRaises(ValueError):
            fetch("https://example.com", opener=opener)
        opener.assert_not_called()

    def test_retry(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.geturl.return_value = "https://example.com"
        response.read.return_value = b"test"
        response.status = 200
        opener = Mock(side_effect=[URLError("temporary"), response])
        body, evidence = fetch("https://example.com", approved=True, opener=opener, sleep=Mock())
        self.assertEqual(body, b"test")
        self.assertEqual(len(evidence["attempts"]), 2)
        self.assertEqual(len(evidence["sha256"]), 64)

    def test_forbidden(self):
        opener = Mock(side_effect=HTTPError("https://example.com", 403, "forbidden", {}, None))
        body, evidence = fetch("https://example.com", approved=True, opener=opener)
        self.assertIsNone(body)
        self.assertEqual(len(evidence["attempts"]), 1)
