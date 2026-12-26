"""crop_visual_qa.py -- Multi-page 2.2x visual QA magnifier sheet for MCM/ICM PDFs.

Automatically finds key review surfaces in a compiled 25+ page contest PDF
(Summary Sheet, Workflow page, densest Figure page with 2.2x zoomed crop,
first Table page, Sensitivity/Evaluation page, Memo page, Last page) and
stitches them into one crisp labeled PNG for visual inspection.

Usage:
  python crop_visual_qa.py solution.pdf --out qa_magnifier.png
  python crop_visual_qa.py solution.pdf --out zoom.png --zone "Fig4Zoom:11:0.08,0.18,0.92,0.58"
  python crop_visual_qa.py --self-test
"""
from __future__ import annotations

import argparse
import io
import math
import re
import tempfile
from pathlib import Path

from PIL import Image
import pymupdf as fitz

FONT_BOLD_CANDIDATES = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def pick_font() -> str:
    for p in FONT_BOLD_CANDIDATES:
        if Path(p).exists():
            return p
    raise FileNotFoundError("No usable label font found.")


def parse_zone(raw: str) -> tuple[str, int, tuple[float, float, float, float]]:
    # Format: Label:page_1idx:x0,y0,x1,y1
    parts = raw.split(":", 2)
    if len(parts) != 3:
        raise ValueError(f"Invalid --zone (expected Label:page:x0,y0,x1,y1): {raw}")
    name = parts[0].strip()
    pno = int(parts[1].strip())
    vals = [float(v.strip()) for v in parts[2].split(",")]
    if len(vals) != 4:
        raise ValueError(f"Zone requires 4 normalized floats x0,y0,x1,y1: {raw}")
    return name, pno, (vals[0], vals[1], vals[2], vals[3])


def auto_zones(doc: fitz.Document) -> list[tuple[str, int, tuple[float, float, float, float]]]:
    n = len(doc)
    zones: list[tuple[str, int, tuple[float, float, float, float]]] = [
        ("Summary Sheet (p.1)", 1, (0.04, 0.03, 0.96, 0.97)),
    ]

    wf_p = min(4, n)
    wf_found = False
    tab_p = None
    sens_p = None
    memo_p = None
    fig_best = (min(10, n), -1)

    for i, page in enumerate(doc):
        pno = i + 1
        txt = page.get_text("text")
        is_toc = (pno in (2, 3)) and bool(re.search(r"(\.{3,}|\.\s\.\s\.|^\s*(table of )?contents\s*$)", txt, re.I | re.M))
        if (not wf_found) and (not is_toc) and pno in (2, 3, 4, 5, 6) and re.search(r"\b(workflow|framework|roadmap|flowchart|our work)\b", txt, re.I):
            wf_p = pno
            wf_found = True
        if tab_p is None and pno >= 4 and (not is_toc) and re.search(r"\bTable\s*\d+\s*[:\.\-–]", txt, re.I):
            tab_p = pno
        if sens_p is None and pno >= 12 and re.search(r"\bsensitivity\s+analysis\b", txt, re.I):
            sens_p = pno
        if memo_p is None and pno >= 15 and re.search(r"\b(memorandum|memo\b|dear (mayor|commission|board|director))", txt, re.I):
            memo_p = pno
        if 6 <= pno <= max(6, n - 4):
            score = len(page.get_images(full=False)) * 5 + len(re.findall(r"\b(Figure|Fig\.?)\s*\d+", txt))
            if score > fig_best[1]:
                fig_best = (pno, score)

    if wf_p != 1:
        zones.append((f"Workflow/Intro (p.{wf_p})", wf_p, (0.04, 0.04, 0.96, 0.96)))

    fp = fig_best[0]
    if fp > 1 and fp != wf_p:
        zones.append((f"Densest Fig Page (p.{fp})", fp, (0.04, 0.04, 0.96, 0.96)))
        # 2.2x zoomed middle-band crop to expose label/badge collisions
        zones.append((f"2.2x Figure Zoom (p.{fp})", fp, (0.07, 0.14, 0.93, 0.62)))

    if tab_p and tab_p not in (1, wf_p):
        zones.append((f"Table Zone (p.{tab_p})", tab_p, (0.05, 0.08, 0.95, 0.72)))

    if sens_p and sens_p not in (1, wf_p, fp):
        zones.append((f"Sensitivity (p.{sens_p})", sens_p, (0.04, 0.05, 0.96, 0.95)))

    if memo_p:
        zones.append((f"Memo / Letter (p.{memo_p})", memo_p, (0.04, 0.04, 0.96, 0.96)))

    if n not in (1, wf_p, fp, sens_p or -1, memo_p or -1):
        zones.append((f"Final Page (p.{n})", n, (0.04, 0.04, 0.96, 0.96)))

    return zones[:8]


def render_sheet(
    pdf_path: Path,
    out_path: Path,
    zones: list[tuple[str, int, tuple[float, float, float, float]]],
    target_width: int = 720,
    cols: int = 2,
) -> tuple[int, int]:
    doc = fitz.open(str(pdf_path))
    n = len(doc)
    tiles = []
    for label, pno, (x0, y0, x1, y1) in zones:
        idx = max(0, min(n - 1, pno - 1))
        page = doc[idx]
        pw, ph = page.rect.width, page.rect.height
        clip = fitz.Rect(x0 * pw, y0 * ph, x1 * pw, y1 * ph)
        zoom = target_width / max(clip.width, 1.0)
        # Boost sharpness slightly for small zoom crops
        if (x1 - x0) * (y1 - y0) < 0.5:
            zoom = min(zoom, 3.2)
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        if im.width != target_width:
            im = im.resize((target_width, max(1, int(im.height * target_width / im.width))), Image.Resampling.LANCZOS)
        tiles.append((label, im))
    doc.close()

    pad = 24
    gap = 20
    lbl_h = 28
    top_banner_h = 44
    n_cols = max(1, cols)
    n_rows = math.ceil(len(tiles) / n_cols)

    W = pad * 2 + n_cols * target_width + (n_cols - 1) * gap
    row_h = []
    for r in range(n_rows):
        chunk = tiles[r * n_cols:(r + 1) * n_cols]
        row_h.append(max(im.height for _, im in chunk) + lbl_h)
    H = pad * 2 + top_banner_h + sum(row_h) + max(0, n_rows - 1) * gap

    f_bold = pick_font()
    out_doc = fitz.open()
    out_page = out_doc.new_page(width=W, height=H)
    out_page.draw_rect(fitz.Rect(0, 0, W, H), color=None, fill=(0.945, 0.960, 0.976))
    out_page.insert_text(
        (pad, pad + 24),
        f"Visual QA Magnifier Sheet: {pdf_path.name} ({n} pages)",
        fontname="FB_TOP", fontfile=f_bold, fontsize=20, color=(0.07, 0.19, 0.31),
    )

    cur_y = pad + top_banner_h
    for r in range(n_rows):
        chunk = tiles[r * n_cols:(r + 1) * n_cols]
        for c, (label, im) in enumerate(chunk):
            x = pad + c * (target_width + gap)
            out_page.insert_text(
                (x, cur_y + 18), label,
                fontname=f"F{r}_{c}", fontfile=f_bold, fontsize=14, color=(0.12, 0.28, 0.44),
            )
            iy = cur_y + lbl_h
            out_page.draw_rect(
                fitz.Rect(x - 1, iy - 1, x + im.width + 1, iy + im.height + 1),
                color=(0.74, 0.81, 0.88), fill=(1, 1, 1), width=1.0,
            )
            buf = io.BytesIO()
            im.save(buf, format="PNG")
            out_page.insert_image(fitz.Rect(x, iy, x + im.width, iy + im.height), stream=buf.getvalue())
        cur_y += row_h[r] + gap

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_page.get_pixmap(matrix=fitz.Matrix(1.0, 1.0)).save(str(out_path))
    out_doc.close()
    return W, H


def _self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        pdf_p = td_p / "sample.pdf"
        doc = fitz.open()
        for i in range(1, 5):
            pg = doc.new_page(width=612, height=792)
            label = {
                1: "Summary Sheet\nWe reduce delay by 18.4%.",
                2: "Contents",
                3: "Our workflow diagram overview",
                4: "Table 1: Benchmark results\nFigure 2: Error band",
            }[i]
            pg.insert_textbox(fitz.Rect(72, 72, 540, 300), label, fontsize=14, fontname="tiro")
            pg.draw_rect(fitz.Rect(90, 320, 520, 580), color=(0.1, 0.3, 0.5), fill=(0.9, 0.94, 0.97), width=1.5)
        doc.save(str(pdf_p))
        doc.close()

        out_p = td_p / "qa_test.png"
        zs = auto_zones(fitz.open(str(pdf_p)))
        W, H = render_sheet(pdf_p, out_p, zs, target_width=480, cols=2)
        assert out_p.exists() and out_p.stat().st_size > 2000
        print(f"crop_visual_qa self-test: OK ({len(zs)} tiles, {W}x{H})")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Build multi-page 2.2x visual QA magnifier sheet for MCM/ICM PDFs.")
    ap.add_argument("pdf", nargs="?", help="Input compiled PDF")
    ap.add_argument("--out", help="Output PNG path")
    ap.add_argument("--zone", action="append", default=[], help='Custom zone "Label:page:x0,y0,x1,y1"')
    ap.add_argument("--target-width", type=int, default=720, help="Tile width in px (default 720)")
    ap.add_argument("--cols", type=int, default=2, help="Grid columns (default 2)")
    ap.add_argument("--self-test", action="store_true", help="Run smoke test")
    args = ap.parse_args()

    if args.self_test:
        return _self_test()
    if not args.pdf or not args.out:
        ap.error("pdf and --out are required (or pass --self-test).")

    pdf_p = Path(args.pdf)
    if args.zone:
        zones = [parse_zone(z) for z in args.zone]
    else:
        doc = fitz.open(str(pdf_p))
        zones = auto_zones(doc)
        doc.close()

    W, H = render_sheet(pdf_p, Path(args.out), zones, target_width=args.target_width, cols=args.cols)
    print(f"Saved visual QA sheet ({len(zones)} tiles, {W}x{H}): {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
