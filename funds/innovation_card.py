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
