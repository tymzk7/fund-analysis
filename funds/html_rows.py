"""Extract candidate rows; never select latest NAV by position alone."""
from html.parser import HTMLParser
import unicodedata

def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())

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
