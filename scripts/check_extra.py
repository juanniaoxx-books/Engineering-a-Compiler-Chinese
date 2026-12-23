#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查无编号插图是否全部插入且在 cN.md 中各出现一次。"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
items = json.load(open(ROOT / "work/extra_figures.json"))
by = {}
for it in items:
    by.setdefault(it["chapter"], set()).add(Path(it["file"]).name)
total = 0
for n in range(1, 15):
    f = ROOT / f"c{n}.md"
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    ok, miss, dup = 0, [], []
    for name in sorted(by.get(n, [])):
        c = text.count(name)
        if c == 0: miss.append(name)
        elif c > 1: dup.append((name, c))
        else: ok += 1
    total += ok
    print(f"c{n}: inserted {ok}/{len(by.get(n, []))}  missing={miss}  dup={dup}")
print("total inserted", total)
