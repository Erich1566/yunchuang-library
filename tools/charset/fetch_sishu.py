#!/usr/bin/env python3
"""Fetch 《四书章句集注》 public-domain texts from zh.wikisource via MediaWiki API.

Sources:
- 点校本 (complete: 大学/中庸/论语10卷/孟子14卷 + 序说): punctuation added by
  Wikisource contributors (CC BY-SA); the underlying text is public domain.
  Used for charset statistics (characters themselves are not copyrightable).
- 四库全书本/大学 (unpunctuated): base text for 《大学章句》 typesetting draft,
  so our own punctuation layer can be CC BY.
"""
import json, re, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "charset" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

def api(params):
    url = "https://zh.wikisource.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "YunchuangLibrary/0.1 (open-source font project)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def fetch(title):
    d = api({"action": "query", "prop": "revisions", "rvprop": "content|ids",
             "rvslots": "main", "titles": title, "format": "json", "formatversion": "2"})
    page = d["query"]["pages"][0]
    rev = page["revisions"][0]
    return rev["slots"]["main"]["content"], rev["revid"]

def clean(wikitext):
    t = wikitext
    t = re.sub(r"-\{([^{}]*)\}-", r"\1", t)
    t = re.sub(r"\{\{header.*?\n\}\}", "", t, flags=re.S)
    # annotate template carries 朱熹注文 -> keep as 〈注〉
    t = re.sub(r"\{\{annotate\|([^{}]*)\}\}", r"〈\1〉", t)
    t = re.sub(r"\{\{gap[^}]*\}\}", "", t)
    t = re.sub(r"\{\{left-right\s*\|([^|{}]*)\|([^{}]*)\}\}", r"\1 \2", t)
    t = re.sub(r"\{\{[^}]*\}\}", "", t)          # other templates
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)  # links
    t = re.sub(r"<[^>]+>", "", t)                # html tags
    t = re.sub(r"-\{([^{}]*)\}-", r"\1", t)       # zh conversion markup
    t = re.sub(r"\[\[Category:[^\]]*\]\]", "", t, flags=re.I)
    t = re.sub(r"^category:.*$", "", t, flags=re.M)
    t = t.replace("'''", "").replace("''", "")
    t = re.sub(r"^=+\s*(.*?)\s*=+$", r"\1", t, flags=re.M)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()

# 点校本 page list (verified via allpages API 2026-12-23)
DIANJIAO = (
    ["大學章句序", "大學章句", "中庸章句序", "中庸章句", "論語序說", "讀論語孟子法"]
    + [f"論語集注卷{c}" for c in "一二三四五六七八九十"]
    + ["孟子序說"]
    + [f"孟子集注卷{c}" for c in ["一","二","三","四","五","六","七","八","九","十","十一","十二","十三","十四"]]
)
meta = {}
for name in DIANJIAO:
    title = f"四書章句集註 (維基文庫點校本)/{name}"
    text, revid = fetch(title)
    (RAW / f"dianjiao-{name}.txt").write_text(clean(text), encoding="utf-8")
    meta[title] = revid
    print(name, len(clean(text)), "rev", revid)

# 四库全书本 大学章句序+大学: djvu Page transclusion, OCR level=1 (未校对)
# 文淵閣四庫全書_0197冊.djvu p8-16 (葉12a-44b)
parts = []
for i in range(8, 17):
    title = f"Page:文淵閣四庫全書_0197冊.djvu/{i}"
    text, revid = fetch(title)
    text = re.sub(r"<noinclude>.*?</noinclude>", "", text, flags=re.S)
    text = re.sub(r"\{\{DL\|([^{}|]*)\|([^{}]*)\}\}", r"\1〈\2〉", text)  # 双行注
    parts.append(clean(text))
    meta[title] = revid
(RAW / "siku-大學.txt").write_text("\n".join(parts), encoding="utf-8")
print("siku 大學", sum(len(p) for p in parts))

(RAW / "source-revisions.json").write_text(
    json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print("done", len(meta), "pages")
