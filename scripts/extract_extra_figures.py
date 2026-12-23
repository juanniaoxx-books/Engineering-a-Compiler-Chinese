#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""裁出不被编号的正文插图与页边插图（原书常见的 DFA、语法树、CFG 小图）。

编号图已由 extract_source.py 裁出。这里对「正文中的空档里出现的绘图」与
「页边中的绘图」两类再做一次裁切，分别存为 fig-N-uNN.png，供后续插入译文。
"""
from __future__ import annotations
import json, re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "2.Engineering a Compile.pdf"


def page_to_chapter():
    m = {}
    for n in range(1, 15):
        text = (ROOT / f"work/src/ch{n:02d}.en.txt").read_text(encoding="utf-8")
        for p in re.findall(r"<!-- p(\d+) -->", text):
            m[int(p)] = n
    return m


def main():
    doc = pymupdf.open(PDF)
    p2c = page_to_chapter()
    body = json.load(open(ROOT / "work/body_clusters.json"))
    margin = json.load(open(ROOT / "work/margin_clusters.json"))
    items = []
    for src, clusters in (("body", body), ("margin", margin)):
        for pno, x0, y0, x1, y1, n in clusters:
            ch = p2c.get(pno)
            if not ch:
                continue
            items.append({"page": pno, "chapter": ch, "kind": src, "bbox": [x0, y0, x1, y1], "shapes": n})
    items.sort(key=lambda d: (d["chapter"], d["page"], d["bbox"][1]))
    last = {}
    for it in items:
        ch = it["chapter"]
        last[ch] = last.get(ch, 0) + 1
        it["id"] = f"ch{ch:02d}-u{last[ch]:02d}"
        it["file"] = f"images/ch{ch:02d}/fig-{ch}-u{last[ch]:02d}.png"
        page = doc[it["page"] - 1]
        x0, y0, x1, y1 = it["bbox"]
        pad = 7
        clip = pymupdf.Rect(max(0, x0 - pad), max(0, y0 - pad), min(page.rect.width, x1 + pad), min(page.rect.height, y1 + pad))
        pix = page.get_pixmap(clip=clip, dpi=220)
        out = ROOT / it["file"]
        out.parent.mkdir(parents=True, exist_ok=True)
        pix.save(out)
        it["w"] = pix.width
        it["h"] = pix.height
    (ROOT / "work/extra_figures.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print("extra figures:", len(items), "body:", sum(1 for i in items if i["kind"] == "body"), "margin:", sum(1 for i in items if i["kind"] == "margin"))
    from collections import Counter
    print(Counter(i["chapter"] for i in items))


if __name__ == "__main__":
    main()
