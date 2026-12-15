import json
import unittest
from datetime import date, datetime, timedelta, timezone
from dataclasses import replace
from funds.validation import Observation
from funds.pipeline import collect, to_json

class PipelineTests(unittest.TestCase):
    def setUp(self):
        now = datetime.now(timezone.utc)
        self.obs = Observation("a", now.date(), now, now, "final", 10000, 9900, "https://example.com", "a"*64)
    def run_jobs(self, jobs):
        return collect(jobs, expected_date=self.obs.basis_date, expected_status="final", max_age=timedelta(hours=3))
    def test_isolation(self):
        def fail():
            raise TimeoutError()
        result = self.run_jobs({"b": fail, "a": lambda: self.obs})
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["funds"][0]["errors"], ["TimeoutError"])
        self.assertEqual(result["funds"][1]["status"], "validated")
        self.assertEqual(json.loads(to_json(result))["schema_version"], 1)
    def test_wrong_fund(self):
        result = self.run_jobs({"b": lambda: self.obs})
        self.assertIsNone(result["funds"][0]["observation"])
        self.assertIn("wrong_fund", result["funds"][0]["errors"])
    def test_success(self):
        result = self.run_jobs({"a": lambda: self.obs, "b": lambda: replace(self.obs, fund_id="b")})
        self.assertEqual(result["status"], "validated")
    def test_empty(self):
        self.assertEqual(self.run_jobs({})["status"], "failed")
