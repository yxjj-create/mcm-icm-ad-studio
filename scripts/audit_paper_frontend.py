"""audit_paper_frontend.py -- Windows-native PyMuPDF frontend & compliance auditor for MCM/ICM PDFs.

Replaces Linux-only pdf_qa.sh AND audits against the 78-paper O-prize empirical baseline:
- Page budget: separates main body (<=25p) from post-body References / Report on Use of AI
- Anonymity scan (emails, advisor/author metadata, CJK institution/name keywords on p.1; ignores bare 7-digit team #)
- Single-column check & primary body font size / serif family check
- Body whitespace % (O-prize target: 80-86%) & chromatic ink coverage % (target: 0.5-3.5%)
- Summary Sheet word count (target: 410-520) & quantitative numeric anchor count (target: >=6)
- Duplicate or out-of-order Figure/Table caption detection
- Blank page heuristic
- Embedded font & variable-font warnings
- De-AI scan (--scan-cliches): em-dash (—), middot (·), high-risk LLM clichés
- CJK residue detection in English papers (catches stray untranslated labels like '规模Scale')

Usage:
  python audit_paper_frontend.py path/to/solution.pdf --max-body-pages 25 --anonymous --scan-cliches
  python audit_paper_frontend.py solution.pdf --json
  python audit_paper_frontend.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np
import pymupdf as fitz

AI_CLICHES = [
    r"\bdelve(?:s|d|ing)?\s+into\b",
    r"\bpivotal\b",
    r"\bparamount\b",
    r"\bseamlessly\b",
    r"\bit is worth noting\b",
    r"\bwhen it comes to\b",
    r"\bin order to\b",
    r"\bleverage(?:s|d|ing)?\b",
    r"\butilize(?:s|d|ing)?\b",
    r"\bunderscore(?:s|d|ing)?\b",
    r"\btestament to\b",
    r"\bholistic\b",
    r"\bsynerg(?:y|istic)\b",
    r"\btapestry\b",
    r"\brapidly evolving\b",
    r"\bintricate landscape\b",
    r"\brobust,\s*scalable,\s*and\s*innovative\b",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
CJK_RE = re.compile(r"[\u4e00-\u9fff]+")
ANON_LABEL_RE = re.compile(r"(姓名|指导教师|指导老师|学院|大学|学校|advisor|professor|university of|college of|school of)", re.I)


def _page_metrics(page: fitz.Page, dpi: int = 48) -> tuple[float, float]:
    pix = page.get_pixmap(dpi=dpi)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    white = (arr[:, :, 0] > 240) & (arr[:, :, 1] > 240) & (arr[:, :, 2] > 240)
    mx = arr.max(axis=2).astype(np.int16)
    mn = arr.min(axis=2).astype(np.int16)
    colorful = ((mx - mn) > 35) & (mx > 40) & (mn < 225)
    return float(white.mean() * 100.0), float(colorful.mean() * 100.0)


def audit_pdf(
    pdf_path: Path,
    max_body_pages: int = 25,
    anonymous: bool = False,
    scan_cliches: bool = False,
    allow_cjk: bool = False,
) -> dict:
    doc = fitz.open(str(pdf_path))
    n_pages = len(doc)
    errors: list[str] = []
    warnings: list[str] = []

    texts: list[str] = []
    blank_pages: list[int] = []
    two_col_votes = 0
    font_counter: Counter[str] = Counter()
    body_sizes: Counter[float] = Counter()
    fig_caps: list[tuple[int, int, str]] = []
    tab_caps: list[tuple[int, int, str]] = []

    ref_page: int | None = None
    ai_page: int | None = None

    for idx, page in enumerate(doc):
        pno = idx + 1
        txt = page.get_text("text")
        texts.append(txt)
        stripped = txt.strip()
        imgs = page.get_images(full=False)
        drws = page.get_drawings()
        if len(stripped) < 15 and not imgs and len(drws) < 3:
            blank_pages.append(pno)

        if ref_page is None and pno >= 4 and re.search(r"(^|\n)\s*(\d+\.?\s*)?(References|Bibliography)\s*($|\n)", txt, re.I):
            # Exclude TOC lines with dotted leaders or trailing page numbers
            for ln in txt.splitlines():
                ls = ln.strip()
                if re.match(r"^(\d+\.?\s*)?(References|Bibliography)$", ls, re.I):
                    ref_page = pno
                    break
        if ai_page is None and pno >= 4 and re.search(r"(^|\n)\s*(\d+\.?\s*)?(Report on Use of AI|AI Use Report)\s*($|\n)", txt, re.I):
            for ln in txt.splitlines():
                ls = ln.strip()
                if re.match(r"^(\d+\.?\s*)?(Report on Use of AI|AI Use Report)\b", ls, re.I) and "...." not in ls and ". . ." not in ls:
                    ai_page = pno
                    break

        # Single vs two-column heuristic on body pages
        pw = page.rect.width
        mid_x = pw * 0.5
        left_b = right_b = wide_b = 0
        d = page.get_text("dict", flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)
        for b in d.get("blocks", []):
            if b.get("type") != 0:
                continue
            bx0, _, bx1, _ = b.get("bbox", (0, 0, 0, 0))
            bw = bx1 - bx0
            if 2 <= idx < min(n_pages - 2, 20) and bw > 45:
                if bx1 < mid_x + 15 and bw < pw * 0.46:
                    left_b += 1
                elif bx0 > mid_x - 15 and bw < pw * 0.46:
                    right_b += 1
                elif bw > pw * 0.62:
                    wide_b += 1
            for l in b.get("lines", []):
                for s in l.get("spans", []):
                    st = s.get("text", "").strip()
                    if not st:
                        continue
                    fn = s.get("font", "")
                    if "+" in fn:
                        fn = fn.split("+", 1)[1]
                    font_counter[fn] += len(st)
                    sz = round(s.get("size", 0.0), 1)
                    if 8.0 <= sz <= 13.5:
                        body_sizes[sz] += len(st)
        if left_b >= 4 and right_b >= 4 and (left_b + right_b) > wide_b * 2:
            two_col_votes += 1

        # Caption extraction (exclude dotted TOC lines)
        for line in txt.splitlines():
            ls = line.strip()
            if "...." in ls or ". . ." in ls:
                continue
            mf = re.match(r"^(?:Figure|Fig\.?)\s*(\d+)\s*[:\.\-–—]", ls, re.I)
            if mf:
                fig_caps.append((pno, int(mf.group(1)), ls[:90]))
            mt = re.match(r"^(?:Table|Tab\.?)\s*(\d+)\s*[:\.\-–—]", ls, re.I)
            if mt:
                tab_caps.append((pno, int(mt.group(1)), ls[:90]))

    # Determine estimated body page count (before post-page-25 References / AI Report)
    post_markers = [p for p in (ref_page, ai_page) if p is not None and p > 1]
    first_post = min(post_markers) if post_markers else None
    est_body_pages = (first_post - 1) if (first_post and first_post >= 18) else n_pages
    if n_pages > max_body_pages and first_post is None:
        errors.append(f"Total pages ({n_pages}) exceed {max_body_pages} with no post-body References/AI Report marker found.")
    elif est_body_pages > max_body_pages:
        errors.append(f"Main body pages before References/AI Report ({est_body_pages}) exceed {max_body_pages}.")

    if blank_pages:
        warnings.append(f"Possible blank page(s): {blank_pages}")

    # Visual whitespace & chromatic ink coverage (sample up to 6 spread pages)
    sample_idxs = sorted(set([0, min(1, n_pages - 1), min(4, n_pages - 1),
                              min(9, n_pages - 1), min(14, n_pages - 1), min(19, n_pages - 1)]))
    ws_vals, col_vals = [], []
    for i in sample_idxs:
        ws, col = _page_metrics(doc[i])
        ws_vals.append(ws)
        col_vals.append(col)
    p1_ws = ws_vals[0]
    body_ws = float(np.mean(ws_vals[1:])) if len(ws_vals) > 1 else p1_ws
    avg_col = float(np.mean(col_vals))
    if body_ws < 76.0:
        warnings.append(f"Body whitespace looks dense ({body_ws:.1f}%; O-prize band ~80-86%).")
    elif body_ws > 92.0:
        warnings.append(f"Body whitespace unusually sparse ({body_ws:.1f}%).")
    if avg_col > 6.0:
        warnings.append(f"High chromatic ink coverage ({avg_col:.2f}%; O-prize typical 0.5-3.5%).")

    # Summary sheet checks (page 1)
    p1_txt = texts[0] if texts else ""
    p1_words = len(re.findall(r"\b[A-Za-z]+\b", p1_txt))
    p1_nums = len(re.findall(r"\b\d+(?:\.\d+)?%?", p1_txt))
    if p1_words < 300:
        warnings.append(f"Summary Sheet seems short ({p1_words} words; O-prize IQR 414-517).")
    elif p1_words > 620:
        warnings.append(f"Summary Sheet may be crowded ({p1_words} words; O-prize IQR 414-517).")
    if p1_nums < 6:
        warnings.append(f"Summary Sheet has few numeric tokens ({p1_nums}; consider adding quantified findings & CIs).")

    # Font checks
    primary_font = font_counter.most_common(1)[0][0] if font_counter else "None"
    body_size = body_sizes.most_common(1)[0][0] if body_sizes else None
    is_two_col = two_col_votes >= 3
    if is_two_col:
        warnings.append(f"Detected multi-column body layout ({two_col_votes} pages); 100% of audited O-prize papers are single-column.")
    if body_size is not None and body_size < 10.5:
        warnings.append(f"Primary body font size ({body_size} pt) is small; 95% of audited O-prize papers use ~12 pt.")

    unembedded = []
    variable_fonts = []
    seen_fonts = set()
    for i in range(min(n_pages, 5)):
        for ft in doc.get_page_fonts(i):
            xref, ext, ftype, basefont, _, _ = ft
            if basefont in seen_fonts:
                continue
            seen_fonts.add(basefont)
            if ext in ("n/a", "") or not xref:
                unembedded.append(basefont)
            if any(k in basefont.lower() for k in ("vf", "variable", "bahnschrift")):
                variable_fonts.append(basefont)
    if unembedded:
        warnings.append(f"Potentially unembedded font(s) in first 5 pages: {unembedded[:5]}")
    if variable_fonts:
        warnings.append(f"Variable/print-risky font(s): {variable_fonts[:4]}")

    # Caption duplicate & ordering checks
    fig_nums = [x[1] for x in fig_caps]
    tab_nums = [x[1] for x in tab_caps]
    dup_figs = sorted([k for k, v in Counter(fig_nums).items() if v > 1])
    dup_tabs = sorted([k for k, v in Counter(tab_nums).items() if v > 1])
    if dup_figs:
        errors.append(f"Duplicate Figure caption number(s): {dup_figs}")
    if dup_tabs:
        errors.append(f"Duplicate Table caption number(s): {dup_tabs}")
    if fig_nums and fig_nums != sorted(fig_nums):
        warnings.append(f"Figure caption numbers may be out of order: {fig_nums[:12]}")

    # Anonymity check
    anon_hits = []
    if anonymous:
        meta = doc.metadata or {}
        for k in ("author", "subject"):
            val = (meta.get(k) or "").strip()
            if val:
                anon_hits.append(f"metadata.{k}='{val[:40]}'")
        for m in EMAIL_RE.findall(p1_txt):
            anon_hits.append(f"p1.email='{m}'")
        for m in ANON_LABEL_RE.findall(p1_txt):
            warnings.append(f"Review potential identity term on page 1: '{m}'")
        if anon_hits:
            errors.append(f"Anonymity flag(s): {anon_hits}")

    # Full text de-AI & CJK residue scan
    full_txt = "\n".join(texts)
    em_dash = full_txt.count("—")
    # Distinguish SaaS middot separators ('Word · Word') from math \cdot ('a · b')
    middot = len(re.findall(r"[A-Za-z]{3,}\s*·\s*[A-Za-z]{3,}", full_txt))
    p1_em = p1_txt.count("—")
    if p1_em > 0:
        warnings.append(f"Summary Sheet contains {p1_em} em-dash(es) (—); prefer colon/comma.")
    if em_dash >= 8:
        warnings.append(f"High em-dash count across paper ({em_dash}); may read LLM-heavy.")
    if middot >= 4:
        warnings.append(f"Prose middot separator count ({middot}); avoid SaaS 'Word · Word' tags.")

    cliche_hits = []
    if scan_cliches:
        for pat in AI_CLICHES:
            hits = re.findall(pat, full_txt, flags=re.I)
            if hits:
                cliche_hits.append((hits[0], len(hits)))
        if cliche_hits:
            warnings.append("AI cliché hits: " + ", ".join(f"'{w}'×{c}" for w, c in cliche_hits[:10]))

    cjk_hits = []
    if not allow_cjk:
        for pno_i, t in enumerate(texts, start=1):
            ms = CJK_RE.findall(t)
            if ms:
                cjk_hits.append((pno_i, ms[0][:12]))
        if cjk_hits:
            errors.append(f"CJK residue found in English PDF on page(s): {cjk_hits[:6]}")

    doc.close()
    return {
        "file": str(pdf_path),
        "total_pages": n_pages,
        "est_body_pages": est_body_pages,
        "references_start_page": ref_page,
        "ai_report_start_page": ai_page,
        "layout": "Two-Column" if is_two_col else "Single-Column",
        "primary_font": primary_font,
        "body_font_size_pt": body_size,
        "p1_whitespace_pct": round(p1_ws, 1),
        "body_whitespace_pct": round(body_ws, 1),
        "avg_chromatic_pct": round(avg_col, 2),
        "summary_words": p1_words,
        "summary_num_tokens": p1_nums,
        "figure_caption_count": len(fig_caps),
        "table_caption_count": len(tab_caps),
        "em_dash_total": em_dash,
        "middot_total": middot,
        "cliche_hits": [{"phrase": w, "count": c} for w, c in cliche_hits],
        "cjk_residue_pages": cjk_hits,
        "blank_pages": blank_pages,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


def _print_report(rep: dict) -> None:
    status = "PASS" if rep["passed"] else "FAIL"
    print(f"=== Frontend Audit [{status}]: {Path(rep['file']).name} ===")
    print(f"  Pages       : total={rep['total_pages']}, est_body={rep['est_body_pages']}, refs_p={rep['references_start_page']}, ai_p={rep['ai_report_start_page']}")
    print(f"  Typography  : {rep['layout']} | font={rep['primary_font']} | size={rep['body_font_size_pt']} pt")
    print(f"  Visual      : p1_white={rep['p1_whitespace_pct']}% | body_white={rep['body_whitespace_pct']}% | color_ink={rep['avg_chromatic_pct']}%")
    print(f"  Summary     : {rep['summary_words']} words | {rep['summary_num_tokens']} numeric tokens | em-dash={rep['em_dash_total']} | middot={rep['middot_total']}")
    print(f"  Captions    : {rep['figure_caption_count']} figures | {rep['table_caption_count']} tables")
    if rep["errors"]:
        print("  ERRORS:")
        for e in rep["errors"]:
            print(f"    [X] {e}")
    if rep["warnings"]:
        print("  WARNINGS:")
        for w in rep["warnings"]:
            print(f"    [!] {w}")


def _self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        # 1. Clean 2-page synthetic English PDF
        clean = td_p / "clean.pdf"
        doc = fitz.open()
        p1 = doc.new_page(width=612, height=792)
        words = " ".join(["Our model cuts delay by 18.4% and lowers Gini from 0.41 to 0.33 across 12 corridors."] * 18)
        p1.insert_textbox(fitz.Rect(72, 72, 540, 720), "Summary Sheet\n\n" + words, fontsize=12, fontname="tiro")
        p2 = doc.new_page(width=612, height=792)
        p2.insert_textbox(fitz.Rect(72, 72, 540, 720), "1 Introduction\n\nFigure 1: System workflow.\n\nTable 1: Model comparison.", fontsize=12, fontname="tiro")
        doc.save(str(clean))
        doc.close()

        r_clean = audit_pdf(clean, max_body_pages=25, anonymous=True, scan_cliches=True)
        assert r_clean["passed"], f"Clean PDF unexpectedly failed: {r_clean['errors']}"

        # 2. Dirty PDF (email + duplicate Fig 1 + AI cliché + CJK residue)
        dirty = td_p / "dirty.pdf"
        doc2 = fitz.open()
        d1 = doc2.new_page(width=612, height=792)
        d1.insert_textbox(
            fitz.Rect(72, 72, 540, 720),
            "Contact: test@example.edu\nWe delve into a holistic tapestry seamlessly.\nFigure 1: A.\nFigure 1: B.",
            fontsize=11, fontname="tiro",
        )
        doc2.save(str(dirty))
        doc2.close()

        r_dirty = audit_pdf(dirty, max_body_pages=25, anonymous=True, scan_cliches=True)
        assert not r_dirty["passed"], "Dirty PDF should fail anonymity/duplicate caption checks"
        assert len(r_dirty["cliche_hits"]) >= 2, f"Expected cliché hits, got {r_dirty['cliche_hits']}"
        print("audit_paper_frontend self-test: OK (clean PASS, dirty FAIL + clichés caught)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Windows-native MCM/ICM PDF frontend & compliance auditor.")
    ap.add_argument("pdf", nargs="?", help="Path to compiled PDF")
    ap.add_argument("--max-body-pages", type=int, default=25, help="Max main-body pages (default 25)")
    ap.add_argument("--anonymous", action="store_true", help="Check PDF metadata & p.1 for identity leaks")
    ap.add_argument("--scan-cliches", action="store_true", help="Scan for LLM cliché phrases")
    ap.add_argument("--allow-cjk", action="store_true", help="Do not error on Chinese text (for practice drafts)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--self-test", action="store_true", help="Run smoke test")
    args = ap.parse_args()

    if args.self_test:
        return _self_test()
    if not args.pdf:
        ap.error("pdf path is required (or pass --self-test).")

    rep = audit_pdf(
        Path(args.pdf),
        max_body_pages=args.max_body_pages,
        anonymous=args.anonymous,
        scan_cliches=args.scan_cliches,
        allow_cjk=args.allow_cjk,
    )
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        _print_report(rep)
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
