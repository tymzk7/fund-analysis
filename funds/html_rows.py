"""Fail-closed extraction of an exact fund row with header-driven NAV columns.

The index table has no independent, per-fund basis date or confirmation status.
This module intentionally does not invent either one.
"""
from html.parser import HTMLParser
import re
import unicodedata


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).split())


class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.rows = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        elif tag == "tr":
            self.stack.append({"cells": [], "cell": None})
        elif tag in ("td", "th") and self.stack:
            row = self.stack[-1]
            if row["cell"] is not None:
                raise ValueError("unclosed cell")
            row["cell"] = []

    def handle_data(self, data):
        if not self.hidden and self.stack and self.stack[-1]["cell"] is not None:
            self.stack[-1]["cell"].append(data)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = max(0, self.hidden - 1)
        elif tag in ("td", "th") and self.stack:
            row = self.stack[-1]
            if row["cell"] is not None:
                row["cells"].append(normalize("".join(row["cell"])))
                row["cell"] = None
        elif tag == "tr" and self.stack:
            row = self.stack.pop()
            if row["cell"] is not None:
                raise ValueError("unclosed cell")
            self.rows.append(row["cells"])


def candidates(body, name, *, columns=8):
    if not body or len(body) > 8_000_000:
        raise ValueError("invalid HTML size")
    parser = Rows()
    parser.feed(body.decode("utf-8-sig"))
    parser.close()
    if parser.stack:
        raise ValueError("unclosed row")
    return [row for row in parser.rows if len(row) == columns and normalize(name) in row]


class Tables(HTMLParser):
    """Capture each table's own header and rows without pairing unrelated tables."""
    def __init__(self):
        super().__init__()
        self.tables = []
        self.current = None
        self.row = None
        self.cell = None
        self.hidden = 0
        self.section = None
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        if tag == "table":
            if self.current is not None:
                raise ValueError("nested table")
            self.current = {"headers": [], "rows": []}
            self.depth = 1
        elif self.current is not None:
            if tag == "thead":
                self.section = "headers"
            elif tag == "tbody":
                self.section = "rows"
            elif tag == "tr":
                self.row = []
            elif tag in ("th", "td") and self.row is not None:
                if self.cell is not None:
                    raise ValueError("unclosed cell")
                self.cell = []

    def handle_data(self, data):
        if self.hidden == 0 and self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = max(0, self.hidden - 1)
        if self.current is None:
            return
        if tag in ("th", "td") and self.cell is not None:
            self.row.append(normalize("".join(self.cell)))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            dest = self.current["headers"] if self.section == "headers" else self.current["rows"]
            dest.append(self.row)
            self.row = None
        elif tag in ("thead", "tbody"):
            self.section = None
        elif tag == "table":
            if self.cell is not None or self.row is not None:
                raise ValueError("incomplete table")
            self.tables.append(self.current)
            self.current = None
            self.section = None


def extract_index_nav(body, name):
    """Return NAV and previous NAV as integers, with no claimed date or finality.

    Reject ambiguous rows, missing headers, duplicate columns and schema drift.
    """
    if not body or len(body) > 8_000_000:
        raise ValueError("invalid HTML size")
    parser = Tables()
    parser.feed(body.decode("utf-8-sig"))
    parser.close()
    if parser.current is not None:
        raise ValueError("incomplete table")
    matches = []
    for table in parser.tables:
        for row in table["rows"]:
            if row and normalize(row[0]) == normalize(name):
                matches.append((table, row))
    if len(matches) != 1:
        raise ValueError("missing or duplicate fund row")
    table, row = matches[0]
    if len(table["headers"]) != 1 or len(row) != len(table["headers"][0]):
        raise ValueError("ambiguous header layout")
    headers = table["headers"][0]
    nav_indices = [
        i for i, label in enumerate(headers)
        if label == "推定基準価額" or (
            "基準価額" in label and not any(x in label for x in ("前日", "前営業日", "予想", "推定", "速報"))
        )
    ]
    previous_indices = [
        i for i, label in enumerate(headers)
        if "基準価額" in label and any(x in label for x in ("前日", "前営業日"))
    ]
    if len(nav_indices) != 1 or len(previous_indices) != 1:
        raise ValueError("ambiguous NAV header")
    def number(value):
        normalized = normalize(value).replace(",", "")
        if normalized.endswith("円"):
            normalized = normalized[:-1]
        if not re.fullmatch(r"[0-9]+", normalized):
            raise ValueError("invalid NAV")
        result = int(normalized)
        if result <= 0:
            raise ValueError("invalid NAV")
        return result
    result = {"nav": number(row[nav_indices[0]]),
              "previous_nav": number(row[previous_indices[0]])}
    if headers[nav_indices[0]] == "推定基準価額":
        result["stage"] = "推定"
    return result
