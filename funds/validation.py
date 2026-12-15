"""Offline validation primitives for daily fund observations."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

@dataclass(frozen=True)
class Observation:
    fund_id: str
    basis_date: date
    fetched_at: datetime
    page_updated_at: datetime
    status: str
    nav: int
    previous_nav: int
    source_url: str
    evidence_sha256: str
    low: int | None = None
    high: int | None = None

def validate(o: Observation, *, expected_fund: str, expected_date: date,
             expected_status: str, max_age: timedelta) -> list[str]:
    errors = []
    if o.fund_id != expected_fund:
        errors.append("wrong_fund")
    if o.basis_date != expected_date:
        errors.append("wrong_basis_date")
    if o.status != expected_status or o.status not in {"forecast", "final"}:
        errors.append("wrong_status")
    if o.fetched_at.utcoffset() is None or o.page_updated_at.utcoffset() is None:
        errors.append("missing_timezone")
    elif not timedelta(0) <= o.fetched_at - o.page_updated_at <= max_age:
        errors.append("stale_or_future_update")
    if o.nav <= 0 or o.previous_nav <= 0:
        errors.append("invalid_nav")
    if o.status == "forecast" and (o.low is None or o.high is None or not 0 < o.low <= o.nav <= o.high):
        errors.append("invalid_range")
    if not o.source_url.startswith("https://"):
        errors.append("invalid_source")
    if len(o.evidence_sha256) != 64 or any(c not in "0123456789abcdef" for c in o.evidence_sha256):
        errors.append("missing_evidence")
    return errors

def valuation(units: int, nav: int) -> int:
    if units < 0 or nav < 0:
        raise ValueError("negative units or NAV")
    return int((Decimal(units) * nav / 10000).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def price_change(units: int, nav: int, previous_nav: int) -> int:
    if units < 0 or min(nav, previous_nav) < 0:
        raise ValueError("negative units or NAV")
    return int((Decimal(units) * (nav - previous_nav) / 10000).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
