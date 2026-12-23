"""Reconstruct a diagnostic HTML fixture from allowlisted tokens only."""
from html.parser import HTMLParser
from html import escape
import re
from funds.kabulab import NAMES

TAGS = set("html body main section article div span h1 h2 h3 p b strong small table thead tbody tr th td a details summary br ul li dl dt dd time".split())
HIDDEN = set("head script style template noscript svg iframe object textarea".split())
LABELS = sorted(set(NAMES.values()) | set("基準価額 前営業日 前日比 前日 確定値 確定 暫定予想 最終予想 速報値 速報 予想 推定 レンジ 上限 下限 分配金 ファンド 基準日 更新日時 更新 日付 当日 今日 昨日 最新 実績 実績値 実測 実測値 確報 実値 円 年 月 日 火 水 木 金 土 曜".split()), key=len, reverse=True)
TOKEN = re.compile("|".join(map(re.escape, LABELS)) + r"|[0-9０-９]+|[\s,，.．%％+＋−－:/：年月日()（）~〜～-]+|.", re.S)

class Fixture(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.hidden = []
    def handle_starttag(self, tag, attrs):
        if tag in HIDDEN:
            self.hidden.append(tag)
        elif not self.hidden and tag in TAGS:
            self.out.append("<" + tag + ">")
    def handle_endtag(self, tag):
        if self.hidden:
            if tag == self.hidden[-1]:
                self.hidden.pop()
        elif tag in TAGS and tag != "br":
            self.out.append("</" + tag + ">")
    def handle_data(self, data):
        if self.hidden:
            return
        for m in TOKEN.finditer(data):
            t = m.group()
            if t in LABELS:
                self.out.append(escape(t))
            elif re.fullmatch(r"[0-9０-９]+", t):
                self.out.append("1" * len(t))
            elif re.fullmatch(r"[\s,，.．%％+＋−－:/：年月日()（）~〜～-]+", t):
                self.out.append(escape(t))
            else:
                if not self.out or self.out[-1] != "X":
                    self.out.append("X")

def sanitize(body):
    if not body or len(body) > 8_000_000:
        raise ValueError("invalid fixture input")
    p = Fixture()
    p.feed(body.decode("utf-8-sig"))
    p.close()
    if p.hidden:
        raise ValueError("unclosed hidden element")
    return "".join(p.out)
