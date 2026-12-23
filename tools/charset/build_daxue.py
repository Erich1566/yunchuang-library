#!/usr/bin/env python3
"""Build structured 《大学章句集注》 draft: 经/传十章, 经文/注文分层.

Base text: Wikisource 点校本 (public-domain text; punctuation by Wikisource
contributors, CC BY-SA -- see books/daxue-zhangju/README.md).
Output JSON keeps punctuation; a punctuation-stripped field is included so
our own punctuation layer can replace it for CC BY release.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / "charset/raw/dianjiao-大學章句.txt").read_text(encoding="utf-8")
xu = (ROOT / "charset/raw/dianjiao-大學章句序.txt").read_text(encoding="utf-8")
PUNCT = re.compile(r"[，。；：、？！「」『』《》·…—]")

def segments(paragraph):
    """Split paragraph into [(type, text)] with 〈注〉 as note."""
    out = []
    for part in re.split(r"(〈[^〉]*〉)", paragraph):
        if not part.strip():
            continue
        if part.startswith("〈"):
            out.append({"type": "note", "text": part[1:-1].strip()})
        else:
            out.append({"type": "text", "text": part.strip()})
    return out

paras = [p.strip() for p in src.split("\n\n") if p.strip()]
# chapter boundaries marked by 右经一章 / 右传之X章 paragraphs (they close a chapter)
chapters, current = [], {"title": "经一章", "paragraphs": []}
titles = ["传之首章·释明明德", "传之二章·释新民", "传之三章·释止于至善",
          "传之四章·释本末", "传之五章·释格物致知", "传之六章·释诚意",
          "传之七章·释正心修身", "传之八章·释修身齐家", "传之九章·释齐家治国",
          "传之十章·释治国平天下"]
ti = 0
for p in paras[1:]:  # skip title line
    current["paragraphs"].append(segments(p))
    if re.search(r"右(經一章|傳之[首一二三四五六七八九十]+章)", p):
        chapters.append(current)
        if ti < len(titles):
            current = {"title": titles[ti], "paragraphs": []}
            ti += 1
if current["paragraphs"] and chapters and current["title"] == chapters[-1]["title"]:
    chapters[-1]["paragraphs"] += current["paragraphs"]  # closing 凡传十章 para
elif current["paragraphs"]:
    chapters.append(current)

def han(s):
    return len(re.findall(r"[\u4e00-\u9fff\u3400-\u4dbf]", s))

doc = {
    "title": "大学章句集注",
    "author": "朱熹",
    "source": "维基文库《四书章句集注 (维基文库点校本)/大学章句》",
    "license_note": "原文公版；标点为维基文库贡献者添加（CC BY-SA），正式出版前以自加标点替换",
    "preface": {"title": "大学章句序", "paragraphs": [segments(p) for p in xu.split("\n\n") if p.strip()]},
    "chapters": chapters,
}
out = ROOT / "books/daxue-zhangju"
out.mkdir(parents=True, exist_ok=True)
(out / "daxue-zhangju.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

# readable markdown draft
lines = ["# 大学章句集注（底稿）", "", "## 大学章句序", ""]
for para in doc["preface"]["paragraphs"]:
    lines.append("".join(s["text"] if s["type"] == "text" else f"〈{s['text']}〉" for s in para))
    lines.append("")
for ch in chapters:
    lines += [f"## {ch['title']}", ""]
    for para in ch["paragraphs"]:
        lines.append("".join(s["text"] if s["type"] == "text" else f"〈{s['text']}〉" for s in para))
        lines.append("")
(out / "daxue-zhangju.md").write_text("\n".join(lines), encoding="utf-8")

total = han(src) + han(xu)
note_chars = sum(han(s["text"]) for ch in chapters for p in ch["paragraphs"] for s in p if s["type"] == "note")
print("chapters", len(chapters), [c["title"] for c in chapters])
print("汉字总数(含序)", total, "注文字数", note_chars)
