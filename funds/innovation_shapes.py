"""Inspect structural signatures of an individual fund's nearby card, not values.

A signature is safe to print publicly: it contains only ancestor tags and
allowlisted labels. It does not assert that any given value is current/final.
"""
from html.parser import HTMLParser
import unicodedata

LABELS = ("基準価額", "前日", "基準日", "更新日", "更新日時", "確定", "速報", "暫定", "最終予想", "予想", "上限", "下限", "レンジ", "分配金", "円")
TARGET = "イノベーション・インサイト世界株式戦略ファンド"

def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())

class CardShapes(HTMLParser):
    def __init__(self):
        super().__init__()
        self.nodes = []
        self.stack = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        node = {"tag": tag, "parent": self.stack[-1] if self.stack else None,
                "text": [], "children": []}
        i = len(self.nodes)
        self.nodes.append(node)
        if self.stack:
            self.nodes[self.stack[-1]]["children"].append(i)
        if tag not in {"br", "hr", "img", "input", "meta", "link", "source", "wbr", "area", "base"}:
            self.stack.append(i)
        if tag in ("script", "style"):
            self.hidden += 1
    def handle_data(self, data):
        if not self.hidden and self.stack:
            self.nodes[self.stack[-1]]["text"].append(data)
    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = max(0, self.hidden-1)
        if self.stack:
            for p in range(len(self.stack)-1,-1,-1):
                if self.nodes[self.stack[p]]["tag"] == tag:
                    self.stack = self.stack[:p]
                    break

def parse_tree(body):
    if not body or len(body)>8_000_000:
        raise ValueError("invalid HTML size")
    tree=CardShapes()
    tree.feed(body.decode("utf-8-sig"))
    tree.close()
    def propagate(index):
        node = tree.nodes[index]
        if node["tag"] in {"head", "script", "style", "template", "noscript"}:
            node["joined"] = ""
            return ""
        parts = list(node["text"])
        for child in node["children"]:
            parts.append(propagate(child))
        node["joined"] = norm(" ".join(parts))
        return node["joined"]
    for index, node in enumerate(tree.nodes):
        if node["parent"] is None:
            propagate(index)
    return tree

def inspect(body):
    tree = parse_tree(body)
    target_nodes=[i for i,n in enumerate(tree.nodes)
                  if TARGET in n.get("joined", "") and n["tag"] not in {"head","title","script","style","template","noscript"}]
    if not target_nodes:
        raise ValueError("fund not found in visible DOM")
    paths={}
    for i in target_nodes:
        ancestors=[]
        p=i
        while p is not None:
            ancestors.append(tree.nodes[p]["tag"])
            p=tree.nodes[p]["parent"]
        key="/".join(reversed(ancestors[-9:]))
        paths[key]=paths.get(key,0)+1
    hints={}
    for i in target_nodes:
        ancestor=tree.nodes[i]["parent"]
        for _ in range(2):
            if ancestor is None:
                break
            node=tree.nodes[ancestor]
            for child in node["children"]:
                sub=tree.nodes[child]
                text=sub.get("joined", "")
                labels=[label for label in LABELS if label != "円" and label in text]
                if labels:
                    key=node["tag"]+">"+sub["tag"]+":"+("|".join(labels))
                    hints[key]=hints.get(key,0)+1
            ancestor=node["parent"]
    if not hints:
        raise ValueError("fund card label context not found")
    return {"target_paths":paths,"nearby_label_shapes":hints}
