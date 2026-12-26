---
name: mcm-icm-ad-studio
description: >-
  Specialized MCM/ICM Problem A (Continuous) and Problem D (Operations Research
  & Network Science) contest studio built from 2024-2025 Outstanding Winner
  analysis. Guides end-to-end work from prompt decomposition, hidden-task
  discovery, domain-specific modeling architecture, data/conservation validation,
  anti-template sensitivity analysis, real-data visual lookbook selection,
  journal-grade Matplotlib plotting, restrained LaTeX typesetting, and 450-word
  Summary/Memo drafting to Windows-native PDF frontend & 2.2x magnifier visual
  QA. Use whenever the user works on MCM Problem A or ICM Problem D contests,
  practice runs, paper blueprints, plots, LaTeX layout, or frontend aesthetic
  audits.
---

# MCM/ICM Problem A & D Studio

A zero-conflict, **evidence-first, ask-at-two-gates** studio specialized for
**MCM Problem A** (`A1` physics/mechanics/geometry & inverse problems, `A2`
ecology/population dynamics) and **ICM Problem D** (`D1` physical control
networks, `D2` urban GIS/multimodal networks, `D3` abstract causal/dependency
networks).

It synthesizes seven upstream/frontend capabilities into one cohesive workflow:
prompt decomposition, A/D modeling architecture, data/conservation validation,
anti-template sensitivity testing, real-data scientific visualization, Summary
Sheet/Memo drafting with restrained LaTeX templates, and automated PDF/visual QA.

## Non-Overlapping Skill Coordination

Delegate downstream tasks instead of duplicating installed skills:

- **`scientific-literature` plugin** (`literature-search-openalex`,
  `literature-search-arxiv`, `citation-checker`): Real literature retrieval,
  DOI lookup, and zero-hallucination bibliography verification.
- **`paper-polisher`**: Final English prose smoothing, hedging calibration,
  overclaim detection, tense consistency, and global symbol-table checking
  after sections are drafted.
- **`mathodology-award-gates`**: Contest phase gates, structured `handoff:`
  contracts, three-seat blind judge panel (`Seat A/B/C`), and `figqa.py`
  bbox-collision engine (which `scripts/plot_theme_kit.py` reuses directly).

## Core Principles (Hard Rules)

1. **Restrained O-prize paper aesthetic, never poster decoration.**
   Single-column layout, 12pt serif body (Palatino / NewTX), 1in margins,
   80–86% whitespace, pure black prose, and 0.5–3% chromatic ink concentrated
   inside Workflow diagrams and data figures.
2. **Single Source of Truth (`metrics_truth.json`).** Every number cited in the
   Summary Sheet, prose, captions, tables, and Memo must match this JSON file
   and the reproducible code output. Never invent data, constants, or citations.
3. **Never overwrite approved iterations.** Write major revisions into fresh
   versioned folders (`v1`, `v2`, `final` / `figures_v1`, `figures_v2`).
4. **Two lightweight contest gates (plus Fast-Track).**
   - **Gate 1 (Logic & Figure Storyboard):** Confirm sub-domain route,
     `prompt_rubric_map.md`, core upgrade/contrast arc, and the 12–16 figure
     plan before bulk coding or drafting.
   - **Gate 2 (Real-Data Lookbook):** Present a 3-option lookbook grid built
     from **actual run data** (never placeholders or Lorem Ipsum) via
     `scripts/make_lookbook_grid.py`, confirm palette + hero chart + header
     style, then batch-render figures.
   - **Fast-Track mode:** If the user says `fast-track` or is in final 24-hour
     sprint mode, lock the domain's proven O-prize default preset from
     [references/frontend-aesthetics-and-deai.md](./references/frontend-aesthetics-and-deai.md)
     directly, report the locked receipt in 3 lines, and proceed without pause.
5. **De-AI voice & compliance are mandatory.** Follow the De-AI rules and run
   `scripts/audit_paper_frontend.py --scan-cliches` before handoff to
   `paper-polisher` and `mathodology-award-gates`.

## 4-Phase End-to-End Workflow

Read only the reference file matching the current phase (progressive
disclosure keeps context lean).

### Phase A — Prompt Analysis & Domain Narrative Architecture
1. Classify the problem sub-domain and read its blueprint:
   - **Problem A (`A1` / `A2`)** → [references/track-a-blueprint.md](./references/track-a-blueprint.md)
   - **Problem D (`D1` / `D2` / `D3`)** → [references/track-d-blueprint.md](./references/track-d-blueprint.md)
2. Produce two planning artifacts in the project folder:
   - **`prompt_rubric_map.md`**: Sentence-by-sentence breakdown of explicit
     tasks, **hidden expectations** (e.g., inverse inference in A1, control vs.
     preference separation in D1, equity/Gini in D2), deliverables (Memo?
     page limit?), and 1:1 mapping from each task to a paper section.
   - **`storyboard.md`**: Modeling progression featuring at least one
     **baseline → diagnosis → upgrade** arc (or `Why NOT Other Models?`
     comparison), plus the full 12–16 figure plan (archetype, 3–5 data
     dimensions carried, exact section placement, takeaway caption draft).
3. **Gate 1:** Present the concise route + rubric map + storyboard and ask 1–2
   focused questions to confirm before heavy modeling (skip pause in
   `fast-track`).

### Phase B — Validation, Conservation Checks & Anti-Template Sensitivity
Read [references/validation-and-sensitivity.md](./references/validation-and-sensitivity.md).
1. Run domain-appropriate integrity checks before plotting final figures:
   - **Data & leak checks**: temporal/split leakage, outliers, missingness,
     CRS/projection alignment (D2), unit harmonization (`m^3/s` vs `mm`, SI).
   - **Physical & solver checks**: dimensional consistency, CFL/step-size
     convergence (A1/A2), mass/flow conservation residual (D1/D2), feasibility
     and non-degenerate Pareto solutions (D1–D3).
2. Write/update **`metrics_truth.json`** with every headline number, CI/IQR,
   baseline delta, and source script/command.
3. Execute the **3-layer sensitivity protocol** (never generic `±5% => <2%`):
   - Layer 1: Local parameter elasticity / tornado ranking (identify what the
     model is **robust to** vs. **sensitive to**).
   - Layer 2: Global uncertainty propagation (Monte Carlo / Sobol / CI bands).
   - Layer 3: Structural shock / abnormal-crisis stress test (food crash,
     extreme flood, bridge closure, war/pandemic, etc.) tied directly to
     actionable recommendations.

### Phase C — Real-Data Lookbook & Publication-Grade Figures
Read [references/frontend-aesthetics-and-deai.md](./references/frontend-aesthetics-and-deai.md).
1. Render 3 style previews (`Style 1–3`) using **one real project chart** and
   stitch them with [scripts/make_lookbook_grid.py](./scripts/make_lookbook_grid.py)
   (run commands from the skill root directory, or replace `./scripts/` with your
   installed skill path):
   ```powershell
   python ./scripts/make_lookbook_grid.py --out lookbook_board.png --title "Real-Data Visual Lookbook" --item "S1: Deep Navy + Amber|Sub-domain default|s1.png" --item "S2: Sage + Slate|Calm journal feel|s2.png" --item "S3: Minimal Monochrome+|High-restraint MAA style|s3.png"
   ```
2. **Gate 2:** Show the lookbook grid and lock `Palette + Chart Density +
   Header Accent` (skip pause in `fast-track`).
3. Build all figures by importing
   [scripts/plot_theme_kit.py](./scripts/plot_theme_kit.py) so every figure
   shares the corrected **English sans-serif font stack**, domain semantic
   palette, helper layers (`add_phase_bands`, `add_risk_zones`, `plot_ci_band`,
   `add_delta_arrow`), vector PDF + 300 DPI PNG export, and automatic
   `figqa.assert_no_overlap(fig)` collision gating.

### Phase D — Drafting, LaTeX Assembly & Windows-Native QA
Read [references/summary-and-memo-craft.md](./references/summary-and-memo-craft.md).
1. Assemble paper using the restrained templates in:
   - [assets/o_prize_preamble.tex](./assets/o_prize_preamble.tex) (single-column
     12pt Palatino/NewTX, optional restrained header strip toggle, `booktabs`,
     `algorithm2e`, `wrapfigure`).
   - [assets/o_prize_snippets.tex](./assets/o_prize_snippets.tex) (Summary
     Sheet layout, dual-header bold-best three-line table,
     `Assumption + Justification` block, Algorithm box, Memo letterhead, AI Use
     Report block).
2. Enforce **25-page dual-zone budgeting**: Summary + TOC + Main Body + Memo
   fit tightly within **25 pages**; keep **References** and **Report on Use of
   AI** cleanly placed after page 25 (verify current-year COMAP rules first).
3. Run the automated frontend PDF auditor (Windows-native PyMuPDF):
   ```powershell
   python ./scripts/audit_paper_frontend.py <solution.pdf> --max-body-pages 25 --anonymous --scan-cliches
   ```
4. Generate the high-resolution **2.2× visual QA magnifier sheet** and visually
   inspect it with `read_file`:
   ```powershell
   python ./scripts/crop_visual_qa.py <solution.pdf> --out qa_magnifier.png
   ```
   Fix every overlapping badge, clipped axis, missing glyph, CJK residue, or
   crowded block before passing the manuscript to **`paper-polisher`** and
   **`mathodology-award-gates`**.

## Script Self-Tests

Verify all four shipped scripts anytime from the skill root directory with:
```powershell
python ./scripts/plot_theme_kit.py --self-test
python ./scripts/make_lookbook_grid.py --self-test
python ./scripts/audit_paper_frontend.py --self-test
python ./scripts/crop_visual_qa.py --self-test
```
