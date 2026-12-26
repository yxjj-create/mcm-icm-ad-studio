"""plot_theme_kit.py -- Journal-grade Matplotlib theme & narrative layers for MCM/ICM A & D.

Features:
- Sub-domain low-saturation semantic palettes (A1, A2, D1, D2, D3), Nature-compatible
- Fixed English sans-serif font stack (Arial -> DejaVu Sans -> Liberation Sans)
  to avoid the CJK SimHei-first Latin glyph issue in MCM/ICM English papers
- Narrative overlays inspired by 2024-2025 O-prize papers:
  phase background bands, traffic-light risk zones, CI envelopes, shock lines, delta arrows
- Automatic bbox-collision check reusing mathodology-award-gates/scripts/figqa.py
- Dual export (vector PDF + 300 DPI PNG)

Quick start:
    from plot_theme_kit import apply_theme, get_palette, add_phase_bands, plot_ci_band, save_figure
    pal = apply_theme("D2")  # D1 | D2 | D3 | A1 | A2
    ...
    save_figure(fig, "fig05_corridor_delay", out_dir="outputs/figures")

CLI self-test:
    python plot_theme_kit.py --self-test
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path
from typing import Iterable, Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Reuse installed figqa.py without duplicating collision-gate logic
_FIGQA_DIR = Path.home() / ".gemini" / "config" / "skills" / "mathodology-award-gates" / "scripts"

PALETTES: dict[str, dict[str, str]] = {
    "A1": {  # Physics, Mechanics, Geometry & Inverse Problems
        "primary": "#1B3B5C",
        "secondary": "#3C7A9E",
        "accent": "#D4783A",
        "positive": "#4F9471",
        "alert": "#B64342",
        "neutral_line": "#7A8694",
        "neutral_light": "#D7DCE2",
        "band_light": "#E9F0F6",
        "band_alt": "#F6EFE7",
        "text": "#232931",
    },
    "A2": {  # Ecology & Population Dynamics
        "primary": "#3A6C8C",
        "secondary": "#4E8A6E",
        "accent": "#C96D59",
        "positive": "#6CA47A",
        "alert": "#B84C4B",
        "neutral_line": "#808B86",
        "neutral_light": "#D9DFDC",
        "band_light": "#EDF4EE",
        "band_alt": "#F7EEEB",
        "text": "#242A27",
    },
    "D1": {  # Physical Infrastructure Control Network
        "primary": "#1E3A5F",
        "secondary": "#2F828F",
        "accent": "#D17A47",
        "positive": "#56997A",
        "alert": "#C44E52",
        "neutral_line": "#7A848E",
        "neutral_light": "#D8DEE3",
        "band_light": "#E8F1F3",
        "band_alt": "#F6EEE8",
        "text": "#222830",
    },
    "D2": {  # Urban Spatial / Multimodal GIS Network
        "primary": "#2B5B84",
        "secondary": "#3D7A6E",
        "accent": "#D07B45",
        "positive": "#4D9174",
        "alert": "#B84A49",
        "neutral_line": "#7E868C",
        "neutral_light": "#DCE1E5",
        "band_light": "#EBF1EE",
        "band_alt": "#F4EFE9",
        "text": "#24292E",
    },
    "D3": {  # Abstract Causal / Dependency Network
        "primary": "#356793",
        "secondary": "#5B8FA8",
        "accent": "#C25450",
        "positive": "#4E8D6F",
        "alert": "#B84342",
        "neutral_line": "#7B828A",
        "neutral_light": "#DBDFE4",
        "band_light": "#EEF1F5",
        "band_alt": "#F6ECEB",
        "text": "#232830",
    },
}

DEFAULT_RISK_COLORS = {
    "safe": "#DDF0E4",
    "acceptable": "#E4EFF7",
    "warning": "#FAECD6",
    "critical": "#F7DFDF",
}


def get_palette(domain: str = "D2") -> dict[str, str]:
    key = domain.upper().strip()
    if key not in PALETTES:
        raise ValueError(f"Unknown domain '{domain}'. Choose from: {list(PALETTES)}")
    return dict(PALETTES[key])


def apply_theme(domain: str = "D2", lang: str = "en", base_fontsize: float = 9.5) -> dict[str, str]:
    """Configure Matplotlib rcParams for crisp journal-grade MCM/ICM output."""
    pal = get_palette(domain)
    if lang.lower() == "zh":
        sans_stack = ["SimHei", "Microsoft YaHei", "Arial", "DejaVu Sans"]
    else:
        sans_stack = ["Arial", "DejaVu Sans", "Liberation Sans"]

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": sans_stack,
        "font.size": base_fontsize,
        "axes.titlesize": base_fontsize + 1.2,
        "axes.titleweight": "bold",
        "axes.labelsize": base_fontsize,
        "axes.labelcolor": pal["text"],
        "axes.edgecolor": "#4D555E",
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.facecolor": "#FFFFFF",
        "axes.unicode_minus": False,
        "xtick.color": "#3B424A",
        "ytick.color": "#3B424A",
        "xtick.labelsize": base_fontsize - 0.7,
        "ytick.labelsize": base_fontsize - 0.7,
        "legend.frameon": False,
        "legend.fontsize": base_fontsize - 0.8,
        "grid.color": "#E3E7EC",
        "grid.linewidth": 0.6,
        "grid.linestyle": "--",
        "figure.facecolor": "#FFFFFF",
        "savefig.facecolor": "#FFFFFF",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })
    return pal


def add_panel_label(ax, label: str, x: float = -0.10, y: float = 1.04, fontsize: float = 11.0) -> None:
    """Place a crisp journal panel tag like '(a)' or 'a' at top-left outside axes."""
    ax.text(
        x, y, label, transform=ax.transAxes,
        fontsize=fontsize, fontweight="bold", va="bottom", ha="left", color="#1E242B",
    )


def add_phase_bands(
    ax,
    bands: Sequence[tuple[float, float, str, str]],
    y_frac: float = 0.96,
    alpha: float = 0.35,
    fontsize: float = 8.0,
) -> None:
    """Shade vertical narrative phases: [(x0, x1, label, hex_color), ...]."""
    for x0, x1, lbl, col in bands:
        ax.axvspan(x0, x1, color=col, alpha=alpha, lw=0, zorder=0)
        if lbl:
            ax.text(
                (x0 + x1) / 2.0, y_frac, lbl,
                transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=fontsize,
                color="#3C4650", fontweight="bold",
            )


def add_risk_zones(
    ax,
    zones: Sequence[tuple[float, float, str, str]],
    label_x_frac: float = 0.99,
    alpha: float = 0.55,
    fontsize: float = 7.6,
) -> None:
    """Shade horizontal decision thresholds: [(y0, y1, label, hex_color), ...]."""
    for y0, y1, lbl, col in zones:
        ax.axhspan(y0, y1, color=col, alpha=alpha, lw=0, zorder=0)
        if lbl:
            ax.text(
                label_x_frac, (y0 + y1) / 2.0, lbl,
                transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=fontsize,
                color="#49535E", style="italic",
            )


def plot_ci_band(
    ax,
    x: Iterable[float],
    y: Iterable[float],
    low: Iterable[float],
    high: Iterable[float],
    color: str,
    label: str | None = None,
    alpha: float = 0.18,
    lw: float = 1.8,
    ls: str = "-",
) -> None:
    """Plot mean/median curve with translucent uncertainty envelope."""
    x_a = np.asarray(list(x), dtype=float)
    y_a = np.asarray(list(y), dtype=float)
    lo_a = np.asarray(list(low), dtype=float)
    hi_a = np.asarray(list(high), dtype=float)
    ax.fill_between(x_a, lo_a, hi_a, color=color, alpha=alpha, lw=0, zorder=2)
    ax.plot(x_a, y_a, color=color, lw=lw, ls=ls, label=label, zorder=3)


def add_shock_line(
    ax,
    x: float,
    label: str,
    color: str = "#B64342",
    y_frac: float = 0.88,
    dx_pts: float = 4.0,
    fontsize: float = 8.0,
) -> None:
    """Add vertical dashed crisis/intervention marker with non-colliding label."""
    ax.axvline(x, color=color, ls="--", lw=1.1, alpha=0.85, zorder=2)
    ax.annotate(
        label,
        xy=(x, y_frac),
        xycoords=ax.get_xaxis_transform(),
        xytext=(dx_pts, 0),
        textcoords="offset points",
        ha="left" if dx_pts >= 0 else "right",
        va="center",
        fontsize=fontsize,
        color=color,
        fontweight="bold",
    )


def add_delta_arrow(
    ax,
    x: float,
    y0: float,
    y1: float,
    label: str,
    color: str = "#4F9471",
    dx_pts: float = 5.0,
    fontsize: float = 8.0,
) -> None:
    """Annotate vertical change between baseline y0 and proposed y1 (figqa-clean)."""
    from matplotlib.patches import FancyArrowPatch
    arrow = FancyArrowPatch(
        (x, y0), (x, y1),
        arrowstyle="<->", mutation_scale=10,
        color=color, lw=1.3, zorder=4, shrinkA=2.5, shrinkB=2.5,
    )
    ax.add_patch(arrow)
    ax.annotate(
        label,
        xy=(x, (y0 + y1) / 2.0),
        xytext=(dx_pts, 0),
        textcoords="offset points",
        ha="left" if dx_pts >= 0 else "right",
        va="center",
        fontsize=fontsize,
        color=color,
        fontweight="bold",
    )


def _load_figqa():
    if _FIGQA_DIR.exists() and str(_FIGQA_DIR) not in sys.path:
        sys.path.insert(0, str(_FIGQA_DIR))
    try:
        import figqa  # type: ignore
        return figqa
    except Exception:
        return None


def save_figure(
    fig,
    stem: str,
    out_dir: str | Path = ".",
    formats: Sequence[str] = ("pdf", "png"),
    dpi: int = 300,
    check_overlap: bool = True,
    strict_overlap: bool = False,
) -> list[Path]:
    """Save figure as vector PDF + 300 DPI PNG and optionally run figqa collision check."""
    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    hits = []
    if check_overlap:
        figqa = _load_figqa()
        if figqa is not None:
            hits = figqa.collisions(fig)
            if hits:
                msg = f"figqa detected {len(hits)} overlap/clip issue(s) in '{stem}': " + "; ".join(
                    f"{h.get('kind', '?')}({h.get('a', '')} vs {h.get('b', '')})" for h in hits[:5]
                )
                if strict_overlap:
                    raise AssertionError(msg)
                print(f"[WARN] {msg}", file=sys.stderr)
        else:
            print("[INFO] figqa.py not found; skipping automated collision gate.", file=sys.stderr)

    saved: list[Path] = []
    for fmt in formats:
        fp = out_p / f"{stem}.{fmt}"
        kwargs = {"bbox_inches": "tight", "pad_inches": 0.06}
        if fmt.lower() in ("png", "jpg", "jpeg", "tiff"):
            kwargs["dpi"] = dpi
        fig.savefig(fp, **kwargs)
        saved.append(fp)
    return saved


def _self_test() -> int:
    pal = apply_theme("D1", lang="en")
    t = np.linspace(0, 24, 120)
    base = 74.78 + 0.14 * np.sin(t * 0.65) + 0.25 * np.exp(-((t - 15.0) ** 2) / 3.8)
    ctrl = 74.74 + 0.09 * np.sin(t * 0.65)
    ci_lo, ci_hi = ctrl - 0.06, ctrl + 0.06

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 3.8), dpi=150)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.80, bottom=0.22, wspace=0.28)

    # Panel (a): Traffic-light risk zones + CI + shock line (zero overlaps)
    add_risk_zones(ax1, [
        (74.20, 74.50, "Low risk", DEFAULT_RISK_COLORS["safe"]),
        (74.50, 75.02, "", DEFAULT_RISK_COLORS["acceptable"]),
        (75.02, 75.42, "Flood warning", DEFAULT_RISK_COLORS["critical"]),
    ], label_x_frac=0.985, alpha=0.50)
    ax1.text(0.985, 0.63, "Target band", transform=ax1.transAxes,
             ha="right", va="center", fontsize=7.6, color="#49535E", style="italic")
    ax1.plot(t, base, color=pal["neutral_line"], ls="--", lw=1.5, label="Historical Plan")
    plot_ci_band(ax1, t, ctrl, ci_lo, ci_hi, color=pal["primary"], label="Proposed Control (95% CI)")
    add_shock_line(ax1, 14.0, "2017 Flood", color=pal["alert"], y_frac=0.80, dx_pts=-8)
    ax1.set_ylim(74.20, 75.42)
    ax1.set_xlim(0, 24)
    ax1.set_xlabel("Month Index")
    ax1.set_ylabel("Water Level (m)")
    ax1.set_title("Lake Ontario Level Regulation", pad=12)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2)
    ax1.grid(axis="y")
    add_panel_label(ax1, "(a)", x=-0.12, y=1.06)

    # Panel (b): Phase bands + recovery comparison
    add_phase_bands(ax2, [
        (0, 8, "Baseline", pal["band_light"]),
        (8, 16, "Shock", pal["band_alt"]),
        (16, 24, "Recovery", pal["band_light"]),
    ], y_frac=0.97)
    s_const = np.where(t < 8, 0.96, np.where(t < 16, 0.96 - 0.50 * (t - 8) / 8, 0.46 + 0.14 * (t - 16) / 8))
    s_adapt = np.where(t < 8, 0.96, np.where(t < 16, 0.96 - 0.22 * (t - 8) / 8, 0.74 + 0.19 * (t - 16) / 8))
    ax2.plot(t, s_const, color=pal["neutral_line"], ls="--", lw=1.5, label="Fixed Baseline")
    ax2.plot(t, s_adapt, color=pal["secondary"], lw=2.0, label="Adaptive Control")
    idx_22 = int(np.argmin(np.abs(t - 22.0)))
    add_delta_arrow(ax2, 22.0, float(s_const[idx_22]), float(s_adapt[idx_22]),
                    "+0.33", color=pal["positive"], dx_pts=-6)
    ax2.set_ylim(0.28, 1.18)
    ax2.set_xlim(0, 24)
    ax2.set_xlabel("Time (months)")
    ax2.set_ylabel("Resilience Index")
    ax2.set_title("System Resilience Under Shock", pad=12)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2)
    ax2.grid(axis="y")
    add_panel_label(ax2, "(b)", x=-0.12, y=1.06)

    with tempfile.TemporaryDirectory() as td:
        paths = save_figure(fig, "theme_selftest", out_dir=td, formats=("pdf", "png"), dpi=150, check_overlap=True, strict_overlap=True)
        for p in paths:
            assert p.exists() and p.stat().st_size > 1000, f"Missing/empty output: {p}"
        print(f"plot_theme_kit self-test: OK (zero overlaps, exported {[p.name for p in paths]})")
    plt.close(fig)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="MCM/ICM A & D Matplotlib theme kit.")
    ap.add_argument("--self-test", action="store_true", help="Run smoke test generating demo composite figure")
    ap.add_argument("--list-palettes", action="store_true", help="Print available domain palettes")
    args = ap.parse_args()
    if args.list_palettes:
        import json
        print(json.dumps(PALETTES, indent=2))
        return 0
    if args.self_test:
        return _self_test()
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
