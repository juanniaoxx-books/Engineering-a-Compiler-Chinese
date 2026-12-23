#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把分片译文合并为 cN.md，并加上统一的章首题头。"""
from __future__ import annotations
import re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "work" / "drafts"


def main():
    want = [int(x) for x in sys.argv[1:] if x.isdigit()]
    book = yaml.safe_load((ROOT / "book.yml").read_text(encoding="utf-8"))
    for ch in book["chapters"]:
        n = ch["num"]
        if want and n not in want:
            continue
        files = sorted(PARTS.glob(f"ch{n:02d}.part*.md"))
        if not files:
            print("ch%02d: no drafts" % n); continue
        letters = sorted(re.search(r"part([A-Z])\.md$", f.name).group(1) for f in files)
        top = ord(max(letters)) - ord("A") + 1
        missing = [chr(ord("A") + i) for i in range(top) if chr(ord("A") + i) not in letters]
        parts = [f.read_text(encoding="utf-8").strip() for f in files]
        head = (
            f"# 第{n}章　{ch['zh']}\n\n"
            f"> 原书章节：第 {n} 章 {ch['en']}（Engineering a Compiler，第三版，2023）\n"
            f"> 术语约定：专业术语首次出现时以「中文（English）」标注，其后按附录术语表统一；ILOC 指令、变量名与代码片段保留原文。\n\n"
        )
        body = head + "\n\n".join(parts) + "\n"
        (ROOT / f"c{n}.md").write_text(body, encoding="utf-8")
        cjk = len(re.findall(r"[\u4e00-\u9fff]", body))
        print(f"c{n}.md  parts={len(parts)}  cjk={cjk}  {', '.join(f.name for f in files)}" + (f"  MISSING {missing}" if missing else ""))


if __name__ == "__main__":
    main()
