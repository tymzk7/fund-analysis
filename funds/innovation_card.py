"""Offline parser for explicitly labelled, self-contained fund cards.

The accepted label schema is provisional until verified against the live DOM.
Never infer a basis date or stage from the caller's expected values.
"""
import re
from datetime import date
from funds.innovation_shapes import parse_tree, norm
from funds.kabulab import NAMES, STAGES, yen

# The final badge, exact fund name, date and previous NAV remain required.
# Do not accept arbitrary parenthetical labels (e.g. estimates or previous NAV).
FINAL_NAV_LABELS = {"基準価額"} | {
    f"基準価額({suffix})"
    for suffix in ("実績", "実績値", "実測", "実測値", "確報", "確定", "確定値", "実値")
}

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
    if not candidates:
        raise ValueError("missing explicit card")
    if len(candidates) != 1:
        raise ValueError("duplicate explicit card")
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
    if STAGES[fields["stage"]] == "forecast":
        nav, low, high = (yen(fields[key]) for key in ("nav", "low", "high"))
        if low > high:
            raise ValueError("nonpositive NAV or inverted range")
        if not low <= nav <= high:
            raise ValueError("forecast NAV outside range")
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
            if len(parts) < 5 or not parts[1].get("joined", "").startswith("基準価額"):
                continue
            if not direct(parts[4]).startswith("前日"):
                continue
            date_text = parts[0].get("joined", "")
            m = re.fullmatch(r"(\d{1,2})/(\d{1,2})\s*\([^()]+\)", date_text)
            if not m:
                continue
            if parts[1].get("joined") not in FINAL_NAV_LABELS:
                raise ValueError("unsupported final NAV label")
            month, day = map(int, m.groups())
            try:
                date(2000, month, day)
            except ValueError:
                raise ValueError("invalid card month/day") from None
            nav = re.sub(r"\s+", "", parts[2].get("joined", ""))
            previous = [c.get("joined", "") for c in children(parts[4]) if c["tag"] == "b"]
            if len(previous) != 1:
                raise ValueError("invalid previous NAV")
            if yen(nav) <= 0 or yen(previous[0]) <= 0:
                raise ValueError("nonpositive NAV")
            matches.append(dict(name=NAMES[fund_id], stage="確定値", nav=nav,
                                previous_nav=previous[0], basis_month_day=(month, day), basis_date_raw=date_text))
    if not matches:
        raise ValueError("missing nested final card")
    if len(matches) != 1:
        raise ValueError("duplicate nested final card")
    return matches[0]


def extract_nested_forecast(body, fund_id="innovation"):
    """Extract an observed forecast card, without resolving its basis year."""
    nodes = parse_tree(body).nodes

    def children(node):
        return [nodes[i] for i in node["children"]]

    def joined(node):
        return node.get("joined", "")

    def direct(node):
        return norm(" ".join(node["text"]))

    def descendants(node):
        for child in children(node):
            yield child
            yield from descendants(child)

    def amount(text):
        return yen(re.sub(r"\s+", "", text))

    def bounds(node):
        # The observed range uses <b> for the separator; it may be empty in
        # sanitized diagnostics. Preserve the order of the two surrounding text nodes.
        parts = [norm(part) for part in node["text"] if norm(part)]
        sep = children(node)
        if (len(parts) != 2 or len(sep) != 1 or sep[0]["tag"] != "b"
                or joined(sep[0]) not in {"", "~", "〜", "–", "−", "-"}):
            raise ValueError("invalid forecast range")
        return tuple(amount(part.removesuffix("円") + "円") for part in parts)

    cards = []
    name = norm(NAMES[fund_id])
    stages = set(STAGES)
    for node in nodes:
        if node["tag"] != "div":
            continue
        badges = [joined(c) for c in children(node) if c["tag"] == "span" and joined(c) in stages]
        if len(badges) != 1 or badges[0] not in {"暫定予想", "最終予想"}:
            continue
        inner = list(descendants(node))
        if sum(direct(c) == name for c in inner) != 1:
            continue
        for block in inner:
            parts = children(block)
            if (block["tag"] != "div" or len(parts) < 6
                    or joined(parts[1]) != "推定基準価額"):
                continue
            date_text = joined(parts[0])
            m = re.fullmatch(r"(\d{1,2})/(\d{1,2})\s*\(([^()]+)\)", date_text)
            if not m:
                continue
            month, day = map(int, m.groups()[:2])
            try:
                date(2000, month, day)
            except ValueError:
                raise ValueError("invalid card month/day") from None
            fields = parts[4:]
            ranges = [children(c) for c in fields
                      if children(c) and joined(children(c)[0]) == "予想レンジ"]
            previous = [c for c in fields if direct(c).startswith("前日") and "基準価額" in direct(c)]
            if len(ranges) != 1 or len(ranges[0]) != 2 or len(previous) != 1:
                raise ValueError("invalid forecast fields")
            previous_values = [joined(c) for c in children(previous[0]) if c["tag"] == "b"]
            if len(previous_values) != 1:
                raise ValueError("invalid previous NAV")
            nav, previous_nav = amount(joined(parts[2])), amount(previous_values[0])
            low, high = bounds(ranges[0][1])
            if not (0 < nav and 0 < previous_nav and 0 < low <= high):
                raise ValueError("nonpositive NAV or inverted range")
            if not low <= nav <= high:
                raise ValueError("forecast NAV outside range")
            cards.append(dict(name=NAMES[fund_id], stage=badges[0], nav=nav,
                              previous_nav=previous_nav, low=low, high=high,
                              basis_month_day=(month, day), basis_date_raw=date_text))
    if not cards:
        raise ValueError("missing nested forecast card")
    if len(cards) != 1:
        raise ValueError("duplicate nested forecast card")
    return cards[0]
