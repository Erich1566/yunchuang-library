#!/usr/bin/env python3
"""Charset statistics for 首期字集: 四书章句集注 ∪ 500常用字."""
import json, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "charset" / "raw"
HAN = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf\U00020000-\U0002a6df]")

def han_chars(text):
    return [c for c in text if HAN.match(c)]

def load(pattern):
    files = sorted(RAW.glob(pattern))
    return {f.stem: f.read_text(encoding="utf-8") for f in files}

dianjiao = load("dianjiao-*.txt")
# 正文四书 (含序说/读法) 与仅四书本体分开统计
core_keys = [k for k in dianjiao if not any(s in k for s in ["序", "讀論語孟子法"])]
all_text = "".join(dianjiao.values())
core_text = "".join(dianjiao[k] for k in core_keys)
daxue_text = dianjiao["dianjiao-大學章句"] + dianjiao["dianjiao-大學章句序"]
daxue_body = dianjiao["dianjiao-大學章句"]

targets = han_chars((ROOT / "tools/kangxi-extract/targets.txt").read_text(encoding="utf-8"))
target_set = set(targets)

sets = {
    "四书章句集注全部(含序说)": set(han_chars(all_text)),
    "四书本体(大学/中庸/论语/孟子章句集注)": set(han_chars(core_text)),
    "大学章句集注(含序)": set(han_chars(daxue_text)),
    "大学章句(不含序)": set(han_chars(daxue_body)),
    "500常用字表": target_set,
}
for name, s in sets.items():
    print(name, len(s))
sishu = sets["四书章句集注全部(含序说)"]
print("四书∩500", len(sishu & target_set))
print("四书∪500 首期目标字集", len(sishu | target_set))
print("500中四书未覆盖", len(target_set - sishu), "".join(sorted(target_set - sishu)))
print("总字数(汉字) 四书全部", len(han_chars(all_text)), "大学含序", len(han_chars(daxue_text)))

# per-book
for book, keys in [("大学", ["大學"]), ("中庸", ["中庸"]),
                   ("论语", ["論語"]), ("孟子", ["孟子"])]:
    t = "".join(v for k, v in dianjiao.items() if any(x in k for x in keys))
    print(book, "汉字数", len(han_chars(t)), "单字", len(set(han_chars(t))))

# frequency + charset file sorted by freq
freq = Counter(han_chars(all_text))
charset = sorted(sishu | target_set, key=lambda c: (-freq.get(c, 0), c))
(ROOT / "charset" / "首期字集.txt").write_text(
    "\n".join("".join(charset[i:i+25]) for i in range(0, len(charset), 25)) + "\n",
    encoding="utf-8")
(ROOT / "charset" / "四书单字频次.json").write_text(
    json.dumps(freq.most_common(), ensure_ascii=False), encoding="utf-8")
# rare chars (freq<=2) - extraction priority low /异体嫌疑
rare = [c for c, n in freq.items() if n <= 2]
print("低频字(≤2次)", len(rare))
(ROOT / "charset" / "低频字.txt").write_text("".join(sorted(rare)) + "\n", encoding="utf-8")
