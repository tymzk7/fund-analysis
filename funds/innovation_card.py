"""Offline parser for explicitly labelled, self-contained fund cards.

The accepted label schema is provisional until verified against the live DOM.
Never infer a basis date or stage from the caller's expected values.
"""
import re
from datetime import date
from funds.innovation_shapes import parse_tree, norm
from funds.kabulab import NAMES, STAGES, yen

LABELS = {
    "基準価額": "nav", "前日基準価額": "previous_nav",
    "基準日": "basis_date", "確定区分": "stage",
    "予想下限": "low", "予想上限": "high",
}

def extract_card(body, fund_id="innovation"):
    tree = parse_tree(body)
    name = norm(NAMES[fund_id])
    candidates = []
    for node in tree.nodes:
        if node["tag"] not in {"div", "article", "section"}:
            continue
        children = [tree.nodes[i] for i in node["children"]]
        if not any(c.get("joined") == name for c in children):
            continue
        fields = {}
        for child in children:
            parts = [tree.nodes[i].get("joined", "") for i in child["children"]]
            if len(parts) != 2 or parts[0] not in LABELS:
                continue
            key = LABELS[parts[0]]
            if key in fields:
                raise ValueError("duplicate card field")
            fields[key] = parts[1]
        if fields:
            candidates.append(fields)
    if len(candidates) != 1:
        raise ValueError("missing or duplicate card")
    fields = candidates[0]
    if not {"nav", "previous_nav", "basis_date", "stage"} <= fields.keys():
        raise ValueError("missing required card fields")
    raw_date = fields["basis_date"]
    match = re.fullmatch(r"(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})日?", raw_date)
    if not match:
        raise ValueError("invalid basis date")
    fields["basis_date"] = date(*map(int, match.groups())).isoformat()
    if fields["stage"] not in STAGES:
        raise ValueError("unknown stage")
    required = ["nav", "previous_nav"]
    if STAGES[fields["stage"]] == "forecast":
        required += ["low", "high"]
    for key in required:
        if key not in fields or yen(fields[key]) <= 0:
            raise ValueError("missing or invalid NAV")
    return dict(fields, name=NAMES[fund_id])

def extract_nested_final(body, fund_id="innovation"):
    """Extract observed final-card fields; year remains explicitly unresolved."""
    tree = parse_tree(body)
    nodes = tree.nodes
    def children(n):
        return [nodes[i] for i in n["children"]]
    def direct(n):
        return norm(" ".join(n["text"]))
    def descendants(n):
        for c in children(n):
            yield c
            yield from descendants(c)
    name = norm(NAMES[fund_id])
    matches = []
    for n in nodes:
        if n["tag"] != "div":
            continue
        cs = children(n)
        if not any(c["tag"] == "span" and c.get("joined") in ("確定", "確定値") for c in cs):
            continue
        if sum(direct(c) == name for c in descendants(n)) != 1:
            continue
        for d in descendants(n):
            if d["tag"] != "div":
                continue
            parts = children(d)
            if len(parts) < 5 or parts[1].get("joined") != "基準価額":
                continue
            if not direct(parts[4]).startswith("前日"):
                continue
            date_text = parts[0].get("joined", "")
            m = re.fullmatch(r"(\d{1,2})/(\d{1,2})\s*\([^()]+\)", date_text)
            if not m:
                continue
            month, day = map(int, m.groups())
            date(2000, month, day)
            nav = re.sub(r"\s+", "", parts[2].get("joined", ""))
            previous = [c.get("joined", "") for c in children(parts[4]) if c["tag"] == "b"]
            if len(previous) != 1 or yen(nav) <= 0 or yen(previous[0]) <= 0:
                continue
            matches.append(dict(name=NAMES[fund_id], stage="確定値", nav=nav,
                                previous_nav=previous[0], basis_month_day=(month, day), basis_date_raw=date_text))
    if len(matches) != 1:
        raise ValueError("missing or duplicate nested final card")
    return matches[0]
