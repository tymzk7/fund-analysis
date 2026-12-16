"""Inspect a locally supplied, lawfully obtained HTML file; never fetch or print text."""
import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path

class Structure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = Counter()
        self.classes = Counter()
    def handle_starttag(self, tag, attrs):
        self.tags[tag] += 1
        for key, value in attrs:
            if key == "class" and value:
                self.classes.update((tag, token) for token in value.split())

def inspect(path):
    with Path(path).open("rb") as stream:
        body = stream.read(2_000_001)
    if not body or len(body) > 2_000_000:
        raise ValueError("invalid HTML size")
    parser = Structure()
    parser.feed(body.decode("utf-8-sig"))
    return {"tags": dict(parser.tags),
            "classes": [{"tag": tag, "class": cls, "count": count}
                        for (tag, cls), count in parser.classes.most_common()]}

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("html", help="Local HTML file; keep outside public repository")
    args = cli.parse_args()
    print(json.dumps(inspect(args.html), ensure_ascii=False, indent=2))
