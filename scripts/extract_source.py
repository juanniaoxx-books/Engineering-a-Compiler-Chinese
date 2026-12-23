#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Engineering a Compiler 专用抽取：保留旁注标记、剥离习题、裁出插图。

与通用 extract_pdf.py 相比，这里按双栏版面的实际几何位置分离主栏与页边旁注，
并把页边旁注写成 [[MARGIN ...]] 标记，供译者转换为随文注释块。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "2.Engineering a Compile.pdf"
SRC = ROOT / "work" / "src"
IMG = ROOT / "images"

# 少数插图出现在页面中段，图前还有正文。记录插图区上边界（PDF 坐标）。
FIG_TOP = {243: 421, 762: 399}


def toc_chapters(doc):
    chapters = []
    toc = doc.get_toc()
    for i, (lvl, title, page) in enumerate(toc):
        m = re.match(r"^(\d+)\s+(.*)$", title.strip())
        if lvl == 1 and m:
            chapters.append({"num": int(m.group(1)), "en": m.group(2).strip(), "page": page})
    return chapters


def exercise_page(doc, start_page, end_page):
    """返回本章 Exercises 的起始页（1 基）；没有则 return end_page+1。"""
    for lvl, title, page in doc.get_toc():
        if lvl == 2 and title.strip() == "Exercises" and start_page <= page <= end_page:
            return page
    return end_page + 1


def line_records(page):
    out = []
    d = page.get_text("dict")
    for bi, block in enumerate(d["blocks"]):
        if block.get("type") != 0:
            continue
        for li, line in enumerate(block["lines"]):
            text = "".join(s["text"] for s in line["spans"]).strip()
            if not text:
                continue
            spans = line["spans"]
            out.append({
                "text": text,
                "x0": line["bbox"][0], "y0": line["bbox"][1],
                "x1": line["bbox"][2], "y1": line["bbox"][3],
                "size": round(max(s["size"] for s in spans), 2),
                "font": spans[0]["font"],
                "block": bi, "line": li,
            })
    return out


def is_margin(rec, page_no):
    if page_no % 2 == 1:  # 奇数页：旁注在右
        return rec["x0"] >= 355
    return rec["x1"] <= 180 and rec["x0"] <= 90  # 偶数页：旁注在左


def drop_header_footer(recs):
    out = []
    for r in recs:
        t = r["text"].strip()
        # 页眉：y < 50
        if r["y1"] < 50:
            continue
        # 页脚版权行
        if "doi.org" in t or t.startswith("Copyright ©"):
            continue
        if r["y0"] > 615 and (r["size"] < 7 or re.fullmatch(r"\d{1,3}", t)):
            continue
        out.append(r)
    return out


def merge_text(lines):
    """把同一段的若干行合并；保留断行处的连字符，交给译者判断。"""
    s = ""
    for ln in lines:
        if not s:
            s = ln
        elif s.endswith("-"):
            s = s + ln
        else:
            s += " " + ln
    return s


def extract_chapter(doc, ch, do_images=True):
    n = ch["num"]
    start = ch["page"] - 1
    end_all = ch["page"]  # 下一章（或卷末）的起点
    # 找到下一章起点
    allp = [c["page"] for c in toc_chapters(doc)]
    allp.append(doc.page_count + 1)
    for p in allp:
        if p > ch["page"]:
            end_all = p - 1
            break
    ex = exercise_page(doc, ch["page"], end_all)
    # 与习题同页的 Chapter Notes 也要保留：最后一页只取到 EXERCISES 标题之前
    stop = ex  # 1 基最后一页（含）
    out_lines = []
    figures = []
    summary = {"num": n, "en": ch["en"], "start": ch["page"], "stop": stop,
               "pages": stop - ch["page"] + 1, "figures": 0, "margin_notes": 0}
    for page_no in range(ch["page"], stop + 1):
        page = doc[page_no - 1]
        recs = drop_header_footer(line_records(page))
        # 习题页：从 EXERCISES 标题处截断（该页可能还有 Chapter Notes）
        if page_no == ex:
            cut = None
            for j, r in enumerate(recs):
                if r["text"].strip().upper() == "EXERCISES":
                    cut = j
                    break
            if cut is not None:
                recs = recs[:cut]
            else:
                recs = []
        # 第一章首页：丢掉 ABSTRACT 之前的章题
        if page_no == ch["page"]:
            for j, r in enumerate(recs):
                if r["text"].strip() == "ABSTRACT":
                    recs = recs[j:]
                    break
        # 图题：■FIGURE n.m caption
        cap = [r for r in recs if re.match(r"^■?\s*FIGURE\s+\d+\.\d+", r["text"].strip())]
        captions = []
        for r in cap:
            m = re.match(r"^■?\s*FIGURE\s+(\d+)\.(\d+)\s*(.*)$", r["text"].strip())
            if not m:
                continue
            fig_no = "%s.%s" % (m.group(1), m.group(2))
            captions.append((r, fig_no, m.group(3).strip()))
        # 图区（图注之上，页首之下）
        if captions:
            cap_line = min(c[0]["y0"] for c in captions)
            top = FIG_TOP.get(page_no, 50)
            for r, fig_no, caption in captions:
                # 找出本章图题
                figures.append({"no": fig_no, "caption": caption, "page": page_no})
                if do_images:
                    d = IMG / ("ch%02d" % n)
                    d.mkdir(parents=True, exist_ok=True)
                    clip = pymupdf.Rect(36, top, 506, r["y0"] - 1.5)
                    pix = page.get_pixmap(clip=clip, dpi=220)
                    pix.save(d / ("fig-%s-%s.png" % (n, fig_no.split(".")[1])))
            # 去掉图区内的所有行（包括图题和图内文字），图题后面以 [[FIGURE]] 标记补回
            cap_y_set = {round(r["y0"], 1) for r, _, _ in captions}
            recs = [r for r in recs
                    if not (top - 1 <= r["y0"] < cap_line - 0.5)
                    and round(r["y0"], 1) not in cap_y_set]
        # 标出图题位置（放回图题行原位置）
        cap_by_y = {round(c[0]["y0"], 1): c for c in captions}
        body, margins = [], []
        for r in recs:
            if r["text"].strip() in ("", "■"):
                continue
            if is_margin(r, page_no):
                margins.append(r)
            else:
                body.append(r)
        # 图题行重新插入（作为 body 标记）
        for y, c in cap_by_y.items():
            body.append({"text": "[[FIGURE %s: %s]]" % (c[1], c[2]), "x0": 70, "y0": y,
                         "x1": 200, "y1": y + 10, "size": 8, "font": "", "block": -1, "line": -1})
        body.sort(key=lambda r: (round(r["y0"], 1), r["x0"]))

        # -------- 主栏：按 y 分组 ----------
        def flush(par):
            if not par:
                return
            txt = merge_text([x["text"] for x in par])
            sz = par[0]["size"]
            raw0 = par[0]["text"].strip()
            mm = re.match(r"^(\d+(?:\.\d+)+)\s+(.*)$", raw0)
            if sz >= 11.0 and mm:
                level = 1 + raw0.split()[0].count(".")
                out_lines.append(("#" * min(level, 5)) + " " + txt)
            elif sz >= 10.9 and txt.strip():
                out_lines.append("### " + txt)
            elif txt.strip():
                out_lines.append(txt)
            out_lines.append("")

        def flush_margin(mg):
            if not mg:
                return
            head = mg[0]["text"].strip()
            # 页边注的小标题使用 Formata 系列字体
            title = head if "formata" in mg[0]["font"].lower() else ""
            rest = mg[1:] if title else mg
            txt = merge_text([x["text"] for x in rest])
            if title:
                out_lines.append("[[MARGIN %s]]" % title)
            else:
                out_lines.append("[[MARGIN]]")
            if txt.strip():
                out_lines.append(txt)
            out_lines.append("[[/MARGIN]]")
            out_lines.append("")
            summary["margin_notes"] += 1

        # body paragraphs
        par = []
        last_y1 = None
        for r in body:
            if par:
                gap = r["y0"] - last_y1
                if gap > 6.0 or re.match(r"^#+ ", out_lines[-1] if out_lines else ""):
                    flush(par); par = []
            par.append(r)
            last_y1 = r["y1"]
        flush(par)

        # margins grouped by vertical gap
        margins.sort(key=lambda r: r["y0"])
        mg = []
        for r in margins:
            new_note = bool(mg) and (
                r["y0"] - mg[-1]["y1"] > 8.0
                or "formata" in r["font"].lower()
            )
            if new_note:
                flush_margin(mg); mg = []
            mg.append(r)
        flush_margin(mg)
        out_lines.append("<!-- p%d -->" % page_no)
        out_lines.append("")
    summary["figures"] = len(figures)
    # 排序 out_lines 中，标记在页末。为了可读，把页码注释提前？先保持。
    text = "\n".join(out_lines)
    # 清理过多空行
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    (SRC / ("ch%02d.en.txt" % n)).write_text(text, encoding="utf-8")
    (SRC / ("ch%02d.figures.json" % n)).write_text(json.dumps(figures, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter", type=int, action="append")
    ap.add_argument("--pdf", default=str(PDF))
    ap.add_argument("--no-images", action="store_true")
    args = ap.parse_args()
    doc = pymupdf.open(args.pdf)
    chapters = toc_chapters(doc)
    wanted = set(args.chapter or [c["num"] for c in chapters])
    SRC.mkdir(parents=True, exist_ok=True)
    for c in chapters:
        if c["num"] not in wanted:
            continue
        s = extract_chapter(doc, c, do_images=not args.no_images)
        print("ch%(num)02d  %(pages)d pp  %(figures)d figs  %(margin_notes)d margin notes" % s)
    print("done")


if __name__ == "__main__":
    main()
