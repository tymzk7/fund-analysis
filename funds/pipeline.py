"""Independent collection and public-data-only JSON output."""
from dataclasses import asdict
from datetime import datetime, timezone
import json
from funds.validation import validate

def collect(jobs, *, expected_date, expected_status, max_age):
    results = []
    for fund_id, adapter in jobs.items():
        row = {"fund_id": fund_id, "status": "failed", "observation": None}
        try:
            observation = adapter()
            errors = validate(observation, expected_fund=fund_id,
                              expected_date=expected_date, expected_status=expected_status,
                              max_age=max_age)
            row["errors"] = errors
            if not errors:
                row["status"] = "validated"
                row["observation"] = asdict(observation)
        except Exception as exc:
            row["errors"] = [type(exc).__name__]
        results.append(row)
    return {"schema_version": 1, "generated_at": datetime.now(timezone.utc),
            "expected_date": expected_date, "expected_status": expected_status,
            "status": "validated" if results and all(r["status"] == "validated" for r in results) else "failed",
            "funds": results}

def to_json(report):
    return json.dumps(report, default=lambda value: value.isoformat(), ensure_ascii=False, indent=2, allow_nan=False)
