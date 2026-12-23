#!/usr/bin/env python3
"""把抽取稿按小节边界切成 25k–40k 字符的翻译分片。"""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "work" / "src"
OUT = ROOT / "work" / "parts"
TARGET = 30000


def split_chapter(text: str, target: int = TARGET):
    lines = text.splitlines(keepends=True)
    heads = [i for i, l in enumerate(lines) if re.match(r"^#{2,4}\s", l)]
    if not heads:
        return [text]
    cuts = []
    start = 0
    while True:
        remaining = "".join(lines[start:])
        if len(remaining) <= target * 1.35:
            break
        acc = 0
        chosen = None
        for h in heads:
            if h <= start:
                continue
            # 累计到本标题前的正文长度
            partlen = len("".join(lines[start:h]))
            if partlen >= target:
                chosen = h
                break
        if chosen is None:
            break
        cuts.append(chosen)
        start = chosen
    bounds = [0] + cuts + [len(lines)]
    parts = []
    for a, b in zip(bounds, bounds[1:]):
        chunk = "".join(lines[a:b]).strip("\n")
        if chunk.strip():
            parts.append(chunk + "\n")
    return parts


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for f in sorted(SRC.glob("ch*.en.txt")):
        n = int(f.name[2:4])
        text = f.read_text(encoding="utf-8")
        parts = split_chapter(text)
        for i, part in enumerate(parts):
            letter = chr(ord("A") + i)
            name = f"ch{n:02d}.part{letter}.en.txt"
            (OUT / name).write_text(part, encoding="utf-8")
            heads = re.findall(r"^(#{2,4})\s+(.+)$", part, re.M)
            manifest.append({
                "id": f"ch{n:02d}.{letter}", "chapter": n, "part": letter,
                "file": name, "chars": len(part),
                "first": heads[0][1] if heads else part[:80],
                "last": heads[-1][1] if heads else "",
            })
        print(f"ch{n:02d}: {len(text)} chars -> {len(parts)} parts: "
              + ", ".join(str(len(p)) for p in parts))
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("total parts", len(manifest), "total chars", sum(m["chars"] for m in manifest))


if __name__ == "__main__":
    main()
