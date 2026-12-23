#!/usr/bin/env python3
"""裁掉插图四周的纯白留边（保留少量 padding），减小页面上的空白。"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PAD = 14
changed = 0
for f in sorted((ROOT / "images").glob("ch*/fig-*.png")):
    im = Image.open(f).convert("RGB")
    gray = im.convert("L")
    mask = gray.point(lambda p: 255 if p < 245 else 0)
    box = mask.getbbox()
    if not box:
        continue
    x0, y0, x1, y1 = box
    x0 = max(0, x0 - PAD); y0 = max(0, y0 - PAD)
    x1 = min(im.width, x1 + PAD); y1 = min(im.height, y1 + PAD)
    if (x1 - x0) * (y1 - y0) < im.width * im.height * 0.985:
        im.crop((x0, y0, x1, y1)).save(f)
        changed += 1
print("trimmed", changed, "figures")
