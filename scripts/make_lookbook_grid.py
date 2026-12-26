"""make_lookbook_grid.py -- Stitch 2-6 real-data visual options into a labeled comparison grid.

Adapted from academic-poster-studio for MCM/ICM Gate 2 real-data lookbook selection.
Uses PyMuPDF with Windows CJK-capable system fonts so Chinese + English labels render crisply.

Usage:
  python make_lookbook_grid.py --out lookbook.png --title "Real-Data Chart Lookbook" \
    --item "S1|Deep Navy + Amber|Sub-domain default|s1.png" \
    --item "S2|Sage + Slate|Calm Nature Cities feel|s2.png" \
    --item "S3|MAA Minimal|Pure monochrome restraint|s3.png"
  python make_lookbook_grid.py --self-test
"""
from __future__ import annotations

import argparse
import io
import math
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
import pymupdf as fitz

FONT_BOLD_CANDIDATES = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
FONT_REG_CANDIDATES = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def pick_font(candidates: list[str]) -> str:
    for p in candidates:
        if Path(p).exists():
            return p
    raise FileNotFoundError(f"No usable font found in {candidates}")


def build_grid(
    items_raw: list[str],
    out_path: Path,
    cols: int = 0,
    cell_width: int = 580,
    title: str = "",
) -> tuple[int, int]:
    items = []
    for raw in items_raw:
        parts = raw.split("|", 2)
        if len(parts) != 3:
            raise ValueError(f"Invalid --item format (expected Title|Subtitle|path): {raw}")
        ttl, sub, img_p = parts[0].strip(), parts[1].strip(), Path(parts[2].strip())
        if not img_p.exists():
            raise FileNotFoundError(f"Preview image not found: {img_p}")
        im = Image.open(img_p).convert("RGB")
        scale = cell_width / max(im.width, 1)
        im_rs = im.resize((cell_width, max(1, int(im.height * scale))), Image.Resampling.LANCZOS)
        items.append((ttl, sub, im_rs))

    n = len(items)
    n_cols = cols if cols > 0 else (n if n <= 3 else 2)
    n_rows = math.ceil(n / n_cols)

    pad = 28
    gap_x = 24
    gap_y = 26
    label_h = 56
    board_header_h = 48 if title else 0

    cell_w = max(im.width for _, _, im in items)
    cell_h = max(im.height for _, _, im in items)

    W = pad * 2 + n_cols * cell_w + (n_cols - 1) * gap_x
    H = pad * 2 + board_header_h + n_rows * (cell_h + label_h) + (n_rows - 1) * gap_y

    f_bold = pick_font(FONT_BOLD_CANDIDATES)
    f_reg = pick_font(FONT_REG_CANDIDATES)

    doc = fitz.open()
    page = doc.new_page(width=W, height=H)
    page.draw_rect(fitz.Rect(0, 0, W, H), color=None, fill=(0.957, 0.969, 0.980))

    if title:
        page.insert_text(
            (pad, pad + 26), title,
            fontname="FB_HDR", fontfile=f_bold,
            fontsize=22, color=(0.08, 0.19, 0.30),
        )

    for idx, (ttl, sub, im) in enumerate(items):
        r = idx // n_cols
        c = idx % n_cols
        x = pad + c * (cell_w + gap_x)
        y = pad + board_header_h + r * (cell_h + label_h + gap_y)

        page.insert_text(
            (x, y + 20), ttl,
            fontname=f"FB{idx}", fontfile=f_bold,
            fontsize=17, color=(0.09, 0.21, 0.34),
        )
        if sub:
            page.insert_text(
                (x, y + 41), sub,
                fontname=f"FR{idx}", fontfile=f_reg,
                fontsize=12.5, color=(0.30, 0.39, 0.47),
            )

        iy = y + label_h
        page.draw_rect(
            fitz.Rect(x - 1, iy - 1, x + im.width + 1, iy + im.height + 1),
            color=(0.76, 0.82, 0.87), fill=(1, 1, 1), width=1.0,
        )
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        page.insert_image(fitz.Rect(x, iy, x + im.width, iy + im.height), stream=buf.getvalue())

    out_path.parent.mkdir(parents=True, exist_ok=True)
    page.get_pixmap(matrix=fitz.Matrix(1.0, 1.0)).save(str(out_path))
    doc.close()
    return W, H


def _self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        specs = [
            ("S1 深蓝暖橙", "A1/D1 工程推荐色板", (27, 59, 92)),
            ("S2 鼠尾草绿", "D2/A2 自然顶刊感", (61, 122, 110)),
            ("S3 极简黑白", "MAA 纯素学术风", (70, 78, 86)),
        ]
        items = []
        for i, (ttl, sub, rgb) in enumerate(specs):
            im = Image.new("RGB", (420, 260), (255, 255, 255))
            d = ImageDraw.Draw(im)
            d.rectangle([28, 30, 392, 62], fill=rgb)
            d.rectangle([28, 90, 180, 220], fill=(235, 240, 244))
            d.line([40, 200, 140, 140, 260, 165, 380, 105], fill=rgb, width=4)
            fp = td_p / f"s{i+1}.png"
            im.save(fp)
            items.append(f"{ttl}|{sub}|{fp}")
        out = td_p / "lookbook_test.png"
        W, H = build_grid(items, out, cols=3, cell_width=360, title="Lookbook Self-Test 视觉选型板")
        assert out.exists() and out.stat().st_size > 2000
        print(f"make_lookbook_grid self-test: OK ({W}x{H}, {out.stat().st_size} bytes)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Stitch real-data visual previews into a labeled lookbook grid.")
    ap.add_argument("--out", help="Output PNG path")
    ap.add_argument("--item", action="append", default=[], help='Format: "Title|Subtitle|image_path"')
    ap.add_argument("--cols", type=int, default=0, help="Grid columns (0 = auto)")
    ap.add_argument("--cell-width", type=int, default=580, help="Max width per preview image (px)")
    ap.add_argument("--title", default="", help="Top board banner title")
    ap.add_argument("--self-test", action="store_true", help="Run smoke test")
    args = ap.parse_args()

    if args.self_test:
        return _self_test()
    if not args.out or not args.item:
        ap.error("--out and at least one --item are required (or pass --self-test).")

    W, H = build_grid(args.item, Path(args.out), cols=args.cols, cell_width=args.cell_width, title=args.title)
    print(f"Saved lookbook grid ({W}x{H}): {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
