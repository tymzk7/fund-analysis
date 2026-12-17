"""Resolve year from a recent source date, never from expected date alone."""
from datetime import date, timedelta
import re

WEEKDAYS = "月火水木金土日"

def resolve_basis_date(raw, fetched_jst, *, expected_date, business_days):
    if fetched_jst.utcoffset() != timedelta(hours=9):
        raise ValueError("JST timestamp required")
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})\s*\(([月火水木金土日])(?:曜(?:日)?)?\)", raw)
    if not m:
        raise ValueError("invalid source date")
    month, day = map(int, m.groups()[:2])
    today = fetched_jst.date()
    candidates = []
    for year in (today.year - 1, today.year):
        try:
            d = date(year, month, day)
        except ValueError:
            continue
        if 0 <= (today-d).days <= 7 and WEEKDAYS[d.weekday()] == m[3]:
            candidates.append(d)
    if len(candidates) != 1:
        raise ValueError("unresolved source year")
    d = candidates[0]
    if d not in business_days or d != expected_date:
        raise ValueError("unexpected business date")
    return d
