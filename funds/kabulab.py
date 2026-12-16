"""Normalize extracted card fields; raw HTML extraction is intentionally separate."""
import hashlib
import re
import unicodedata
from datetime import date
from funds.validation import Observation

NAMES = {
    "all_country": "eMAXIS Slim 全世界株式(オール・カントリー)",
    "innovation": "イノベーション・インサイト世界株式戦略ファンド(予想分配金提示型)",
}
STAGES = {"確定": "final", "確定値": "final", "暫定予想": "forecast", "最終予想": "forecast", "速報値": "forecast"}

def normalize(value):
    return unicodedata.normalize("NFKC", value).strip()

def yen(value):
    value = normalize(value)
    if not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)円", value):
        raise ValueError("invalid yen")
    return int(value[:-1].replace(",", ""))

def adapt(records, *, fund_id, expected_date, fetched_at, page_updated_at, source_url, body):
    if not body:
        raise ValueError("missing response evidence")
    matches = [r for r in records if normalize(r["name"]) == normalize(NAMES[fund_id])]
    if len(matches) != 1:
        raise ValueError("missing or duplicate fund")
    r = matches[0]
    basis = date.fromisoformat(r["basis_date"])
    if basis != expected_date:
        raise ValueError("wrong basis date")
    status = STAGES[normalize(r["stage"])]
    low = yen(r["low"]) if status == "forecast" else None
    high = yen(r["high"]) if status == "forecast" else None
    return Observation(fund_id, basis, fetched_at, page_updated_at, status,
                       yen(r["nav"]), yen(r["previous_nav"]), source_url,
                       hashlib.sha256(body).hexdigest(), low, high)
