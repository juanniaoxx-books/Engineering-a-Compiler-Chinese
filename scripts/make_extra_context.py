#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""为每章的无编号插图生成对齐用的上下文简报。"""
from __future__ import annotations
import json, re
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
doc = pymupdf.open(ROOT / "2.Engineering a Compile.pdf")
items = json.load(open(ROOT / "work/extra_figures.json"))
out = ROOT / "work/extra_context"
out.mkdir(exist_ok=True)

def blocks_for(pno):
    p = doc[pno - 1]
    bs = []
    for b in p.get_text("blocks"):
        if b[6] != 0 or b[1] < 50 or b[3] > 615:
            continue
        t = re.sub(r"\s+", " ", b[4]).strip()
        if not t:
            continue
        # 只收主栏的文字块
        if pno % 2 == 1:
            if b[0] < 55 or b[0] >= 355: continue
        else:
            if b[0] < 180: continue
        bs.append((b[1], b[3], t))
    bs.sort()
    return bs

for n in range(1, 15):
    arr = [i for i in items if i["chapter"] == n]
    lines = [f"# 第 {n} 章无编号插图上下文", "", "以下插图不在 `[[FIGURE ...]]` 编号清单中。它们来自原书正文空档（body）与页边（margin）。", "依页码/纵坐标排序。请按下面的邻接文字定位并插图。", ""]
    for it in arr:
        pno = it["page"]; y0, y1 = it["bbox"][1], it["bbox"][3]
        bs = blocks_for(pno)
        before = [b for b in bs if b[1] <= y0 + 2]
        after = [b for b in bs if b[0] >= y1 - 2]
        ov = [b for b in bs if not (b[1] <= y0 or b[0] >= y1)]
        around = (ov or before[-1:])
        lines.append(f"## {it['id']} · 第 {pno} 页 · {'正文插图' if it['kind']=='body' else '页边插图'}")
        lines.append("")
        lines.append(f"- 文件：`{it['file']}`（{it['w']}×{it['h']}）")
        lines.append(f"- 类型：{it['kind']}；bbox: {it['bbox']}")
        if around:
            lines.append("- 相关正文片段：")
            lines.append("  > " + re.sub(r"\s+", " ", around[-1][2])[:400])
            if len(around[-1][2]) > 400: lines.append("  > …")
        if before:
            lines.append("- 前面最近的正文：")
            lines.append("  > " + before[-1][2][:240])
        if after:
            lines.append("- 后面最近的正文：")
            lines.append("  > " + after[0][2][:240])
        lines.append("")
    path = out / f"ch{n:02d}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(path, len(arr))
