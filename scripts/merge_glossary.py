#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 data/glossary.tsv 的种子术语与 work/drafts/*.terms.tsv 的译者回执合并。

冲突处理：先采用种子；否则采用「出现次数最多的译法」，频数相同则取最早出现。
少数已知多义词/冲突在下方的 PREFER 中指定基准译法，并在正文中统一。
"""
from __future__ import annotations
import collections, glob, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "data" / "glossary.tsv"
PREFER = {
    "syntactic category": "语法范畴",
    "microsyntax": "微语法",
    "alternation": "选择",
    "complement": "补运算",
    "sentential form": "句型",
    "worklist": "工作链表",
    "name space": "名字空间",
    "name resolution": "名字解析",
    "inheritance hierarchy": "继承层次结构",
    "lifetime": "生存期",
}
SKIP = {"union"}  # 多义（集合的并 / C 的联合体），不硬塞进术语表


def read_seed():
    rows = {}
    for i, line in enumerate(SEED.read_text(encoding="utf-8").splitlines()):
        if i == 0 or not line.strip():
            continue
        p = line.split("\t")
        if len(p) >= 4 and p[0].strip():
            rows[p[0].strip().lower()] = {"en": p[0].strip(), "zh": p[1].strip(),
                                          "note": p[2].strip() if len(p) > 2 else "", "ch": p[3] or "1"}
    return rows


def main():
    seed = read_seed()
    vals = collections.defaultdict(list)   # en -> [(zh, note, chapter)]
    for f in sorted(glob.glob(str(ROOT / "work" / "drafts" / "*.terms.tsv"))):
        m = re.search(r"ch(\d+)", os.path.basename(f))
        ch = int(m.group(1)) if m else 0
        for line in open(f, encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if len(p) < 2 or not p[0].strip() or p[0].strip().lower() == "en":
                continue
            en = p[0].strip().lower()
            if en in SKIP:
                continue
            zh = p[1].strip().strip("*")
            note = p[2].strip() if len(p) > 2 else ""
            if not zh or not en:
                continue
            vals[en].append((zh, note, ch))
    out = {}
    for en, items in vals.items():
        if en in seed:
            out[en] = seed[en]
            continue
        if en in PREFER:
            zh = PREFER[en]
        else:
            c = collections.Counter(z for z, _, _ in items)
            # 次数最高；并列时取最早出现（items 已按文件名/章序）
            best = max(c.values())
            zh = next(z for z, _, _ in items if c[z] == best)
        note = next((n for _, n, _ in items if n), "")
        ch = min(ch for _, _, ch in items)
        out[en] = {"en": items[0][0] if False else en, "zh": zh, "note": note, "ch": ch}
    # seed 里已有但 en 名称大小写保留
    for en, row in seed.items():
        if en not in out:
            out[en] = row
    lines = ["en\tzh\tnote\tchapter"]
    for en, row in sorted(out.items()):
        e = row["en"] if row.get("en") else en
        # 使条目 en 以正常大小写显示（种子可能是小写/缩写）
        if not row.get("en"):
            e = en
        lines.append("%s\t%s\t%s\t%s" % (e, row["zh"], row["note"], row["ch"]))
    (ROOT / "data" / "glossary.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("glossary rows:", len(out))


if __name__ == "__main__":
    main()
