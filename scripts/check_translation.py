#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查译文与英文抽取稿的结构一致性（标题、图、旁注、引用、数字）。"""
from __future__ import annotations
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(path):
    return Path(path).read_text(encoding="utf-8") if Path(path).exists() else ""


def outside_fences(text):
    out, f = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            f = not f
            continue
        if not f:
            out.append(line)
    return "\n".join(out)


def chapter_report(n: int, draft_only=False):
    src = read(ROOT / f"work/src/ch{n:02d}.en.txt")
    tgt = read(ROOT / f"c{n}.md")
    problems = []
    if not tgt:
        return [f"c{n}.md 不存在"], {}
    s = outside_fences(src); t = outside_fences(tgt)
    # 编号标题
    sn = re.findall(r"^#{2,4} (\d+(?:\.\d+)+)", s, re.M)
    tn = re.findall(r"^#{2,4} (\d+(?:\.\d+)+)", t, re.M)
    if sn != tn:
        problems.append(f"编号标题不一致：源 {len(sn)} 条，译 {len(tn)} 条；缺失 {sorted(set(sn)-set(tn))[:10]}；多出 {sorted(set(tn)-set(sn))[:10]}")
    # 标题总数
    for lv in (2,3,4,5):
        a = len(re.findall(r"^" + "#"*lv + r" ", s, re.M)); b = len(re.findall(r"^" + "#"*lv + r" ", t, re.M))
        if a != b:
            problems.append(f"h{lv} 标题数：源 {a}，译 {b}")
    # 图片
    sf = re.findall(r"\[\[FIGURE (\d+\.\d+):", s)
    tf = re.findall(r"!\[图\s*(\d+\.\d+)", t)
    if sorted(sf) != sorted(tf):
        problems.append(f"图号不一致：源 {sorted(sf)}，译 {sorted(tf)}")
    for f in sf:
        p = ROOT / f"images/ch{n:02d}/fig-{f.replace('.', '-')}.png"
        if not p.exists(): problems.append(f"缺图 {p.relative_to(ROOT)}")
    # 旁注
    sm = len(re.findall(r"^\[\[MARGIN(?: [^]]*)?\]\]", s, re.M))
    tm = len(re.findall(r'^!!! note "旁注', t, re.M))
    if sm != tm:
        problems.append(f"旁注数：源 {sm}，译 {tm}")
    # 残留标记
    if "[[" in t: problems.append("残留 [[ 标记")
    # 公式/引用数字块数（粗略：所有数字编号）
    snum = set(re.findall(r"\b\d+(?:\.\d+)+\b", s))
    tnum = set(re.findall(r"\b\d+(?:\.\d+)+\b", t))
    lost = sorted(snum - tnum)
    if lost:
        problems.append(f"译文中消失的编号（前20）：{lost[:20]}")
    # 文献引用
    sc = re.findall(r"\[[0-9][0-9, ]*\]", s); tc = re.findall(r"\[[0-9][0-9, ]*\]", t)
    if len(tc) < len(sc) * 0.9:
        problems.append(f"文献引用可能缺失：源 {len(sc)}，译 {len(tc)}")
    # 长度比
    cjk = len(re.findall(r"[\u4e00-\u9fff]", t))
    ratio = cjk / max(1, len(re.sub(r"\s", "", s)))
    info = {"src_chars": len(s), "cjk": cjk, "ratio": round(ratio, 3),
            "headings": len(sn), "figs": len(sf), "margins": sm}
    if ratio < 0.38:
        problems.append(f"译文可能偏短：CJK/源字符比 {ratio:.2f}")
    return problems, info


def part_report():
    """检查 work/drafts 里每个分片是否覆盖源分片的标题与图号。"""
    probs = []
    for f in sorted((ROOT / "work/parts").glob("ch*.en.txt")):
        base = f.name.replace(".en.txt", "")
        tgt = ROOT / "work/drafts" / (base + ".md")
        src = f.read_text(encoding="utf-8")
        if not tgt.exists():
            probs.append(f"缺译文 {tgt.name}"); continue
        t = tgt.read_text(encoding="utf-8")
        ssh = re.findall(r"^(#{2,4}) (\d+(?:\.\d+)+)", src, re.M)
        tsh = re.findall(r"^(#{2,4}) (\d+(?:\.\d+)+)", t, re.M)
        if ssh != tsh:
            probs.append(f"{base}: 编号标题不一致 {len(ssh)} vs {len(tsh)}")
        sf = re.findall(r"\[\[FIGURE (\d+\.\d+)", src); tf = re.findall(r"!\[图\s*(\d+\.\d+)", t)
        if sorted(sf) != sorted(tf): probs.append(f"{base}: 图号不一致 {sf} vs {tf}")
        sm = len(re.findall(r"^\[\[MARGIN(?: [^]]*)?\]\]", src, re.M)); tm = len(re.findall(r'^!!! note "旁注', t, re.M))
        if sm != tm: probs.append(f"{base}: 旁注数 {sm} vs {tm}")
        if "[[" in t: probs.append(f"{base}: 残留标记")
        if re.search(r"本章导读", t): probs.append(f"{base}: 出现自拟本章导读")
    return probs


def main():
    if "--parts" in sys.argv:
        problems = part_report()
        print("\n".join(problems) or "parts OK")
        return 1 if problems else 0
    total = 0
    for n in range(1, 15):
        probs, info = chapter_report(n)
        print(f"== ch{n:02d}", info)
        for p in probs: print("  !", p)
        total += len(probs)
    print("problems:", total)
    return 1 if total else 0

if __name__ == "__main__":
    raise SystemExit(main())
