# Frontend Aesthetics, Visualization Standards & De-AI Guide

Synthesized from pixel-level & visual audit of **78 2024–2025 MCM/ICM
Outstanding Winner PDFs** and adapted engineering
patterns from `academic-poster-studio` — **stripped of poster-only chrome**.

---

## 1. Empirical O-Prize Paper Baseline (78-Paper Audit)

| Visual / Layout Metric | O-Prize Target Band | Anti-Pattern to Avoid |
| :--- | :---: | :--- |
| **Columns** | **100% single-column** | Full-paper two-column crowding |
| **Body font & size** | **12pt serif** (Palatino / NewTX / Termes) | 9–10pt crammed text or pure sans-serif body |
| **Page margins** | **~1.0 in (2.54 cm)** | Tiny 0.5 in margins to stuff extra words |
| **Body whitespace ratio** | **80% – 86%** (MAA extreme: 86–89%) | Dense "black wall of text" (<75% white) |
| **Chromatic ink coverage** | **0.5% – 3.0%** of page area | Rainbow prose, colored boxes around paragraphs |
| **Summary Sheet length** | **410 – 520 words** (~8–11 key numbers) | Half-empty abstract or wall spilling onto p.2 |
| **Figures per paper** | **14 – 18** (one every ~1.5 pages) | Bare equations for 5 pages straight |
| **Tables per paper** | **3 – 6** (`booktabs` three-line tables) | Excel gridlines with vertical borders |
| **Page count** | **≤ 25 main + Memo**; Refs & AI Report after | Overflowing body onto p.26 |

Two equally valid aesthetic archetypes:
- **Archetype 1 — Restrained Journal-Craft** *(most Chinese O-prize winners, e.g., `D2516219`, `A2511565`)*: pure white body, black text, **one subtle single-color thin accent bar/tinted title card on Page 1 only**, matching palette strictly inside Workflow + figures.
- **Archetype 2 — Pure Minimalist** *(US MAA Award winners, e.g., `D2429211`, `B2504448`, `C2522820`)*: virtually monochrome prose, maximum whitespace, generous vertical rhythm, content-first figures.

---

## 2. Sub-Domain Semantic Color Palettes (Nature-Compatible)

All hex values are print-safe, colorblind-friendlier, and low-saturation — no
default neon matplotlib red/green/cyan. `scripts/plot_theme_kit.py` implements
these directly under `PALETTES[domain]`.

| Key | `A1` Physics/Eng | `A2` Ecology | `D1` Control/OR | `D2` Urban GIS | `D3` Abstract Net |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `primary` (proposed/hero) | `#1B3B5C` | `#3A6C8C` | `#1E3A5F` | `#2B5B84` | `#356793` |
| `secondary` (variant) | `#3C7A9E` | `#4E8A6E` | `#2F828F` | `#3D7A6E` | `#5B8FA8` |
| `accent` (highlight/delta) | `#D4783A` | `#C96D59` | `#D17A47` | `#D07B45` | `#C25450` |
| `positive` (safe/gain) | `#4F9471` | `#6CA47A` | `#56997A` | `#4D9174` | `#4E8D6F` |
| `alert` (crisis/loss) | `#B64342` | `#B84C4B` | `#C44E52` | `#B84A49` | `#B84342` |
| `neutral_line` (baseline) | `#7A8694` | `#808B86` | `#7A848E` | `#7E868C` | `#7B828A` |
| `band_light` (bg tint) | `#E9F0F6` | `#EDF4EE` | `#E8F1F3` | `#EBF1EE` | `#EEF1F5` |

**Consistency rule**: Bind one entity to one color across *every* figure, legend,
bar, scatter marker, heatmap highlight, and Memo graphic.

---

## 3. High-Score Figure Craft (4 Signature Upgrades)

1. **Picture-in-Picture Workflow (`p.3–4`, 95% of O-prize papers)**:
   Never draw sterile empty boxes connected by arrows. Embed **tiny thumbnails**
   inside key nodes (mini distribution curve, key PDE/LP formula, tiny 3D wear
   patch or mini network graph, `Why NOT Other Models?` chip, Memo thumbnail),
   color-coded strictly to `Problem I–IV`.
2. **Never Post a Naked Line Chart** — layer 3–5 informative dimensions cleanly:
   - Soft pastel **phase background bands** (`Adjustment / Stabilization / Recovery`, `A2424371` pp.14–15).
   - **Traffic-light risk/target threshold bands** (`Acceptable → Unacceptable` or optimal lake-level zone).
   - **Vertical dashed crisis markers** + concise callout arrows (`+18.4%`, `Recovery: 18 yr`).
   - **95% CI / Monte Carlo shaded envelopes**.
   - Paired **before/after** or **`(a) Constant` vs. `(b) Variable`** panels sharing identical axis limits.
3. **Self-Contained Caption Formula**:
   Every core caption should pass the *"judge only reads the figure + caption"*
   test: `[Short bold title]. [Visual encoding key if multi-layer: solid/dashed/
   shaded/bars]. [One-sentence headline takeaway with key number].`
4. **Hard Ban on AI-Generated Fake Data Maps & Language Residue**:
   - Use Python (`matplotlib`, `geopandas`, `osmnx`, `seaborn`) / MATLAB / QGIS
     for every data plot and map — never image-gen AI (avoids garbled map labels).
   - Zero Chinese/non-English characters in axis labels, legends, or scale bars.
   - Always pass **2.2× zoomed inspection** via `scripts/crop_visual_qa.py`.

---

## 4. Font Stack Fix (English Contest Charts!)

> **Critical fix vs. CUMCM config**: `mathodology-award-gates/nature-figure-guide.md`
> puts `SimHei` first for Chinese papers. For **English MCM/ICM** figures,
> putting `SimHei` first produces ugly monospace-looking Latin digits.
> `plot_theme_kit.py` switches to **`['Arial', 'DejaVu Sans', 'Liberation Sans']`**
> (with optional `mode='zh'` only when explicitly plotting Chinese practice drafts).

---

## 5. De-AI Prose Rules (Adapted for MCM/ICM)

Keep academic prose sharp, direct, and grounded in tested math — never like a
LLM press release.

### Punctuation & Structural Hygiene
- **Eliminate em-dash `—` overuse** (use comma, colon, parentheses, or split
  sentence; max 0 in Summary Sheet).
- **Eliminate middle-dot `·` SaaS separators** (`Step 1 · Model I` → `Step 1: Model I`).
- **Avoid stacked transition spam** (`Moreover,`, `Furthermore,`, `Additionally,`
  opening consecutive sentences).
- **Prefer active `We / Our` + concrete verbs** (`formulate`, `calibrate`,
  `decouple`, `quantify`, `outperform`, `mitigate`).
- **Bold lead-ins** for multi-point paragraphs so skimming judges decode a page
  in 15 seconds. Keep paragraphs ≤ 5–6 lines / ≤ 120 words.

### High-Risk AI Clichés to Strip (`audit_paper_frontend.py --scan-cliches`)

| Avoid (AI Tell) | Replace With (Sharp Academic Voice) |
| :--- | :--- |
| `delve into` | `analyze`, `test`, `formulate`, `measure` |
| `pivotal` / `crucial` / `paramount` | `key`, `dominant`, `binding`, or cite the exact number |
| `tapestry` / `intricate landscape` | Name the actual system/network |
| `seamlessly` / `holistic` / `synergy` | State the exact coupling equation or variable |
| `it is worth noting that` | Delete and state the finding directly |
| `leverage` / `utilize` | `use`, `apply`, `solve with` |
| `underscore` / `testament to` | `show`, `indicate` (calibrated to evidence) |
| `in today's rapidly evolving world` | Open with a concrete fact, date, or physical number |
| `robust, scalable, and innovative` | Replace with 1–2 quantitative proofs |

### Before → After Example
- **Before (AI filler)**: *"Furthermore, it is worth noting that our holistic
  framework seamlessly leverages multi-objective optimization to yield
  paramount improvements in transportation efficiency."*
- **After (O-prize voice)**: *"By coupling user-equilibrium flow assignment
  with an equity constraint, our transit redesign cuts peak corridor delay by
  18.4% while lowering the accessibility Gini coefficient from 0.41 to 0.33."*
