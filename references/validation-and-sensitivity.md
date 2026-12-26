# Data Validation, Conservation Checks & Anti-Template Sensitivity Protocol

Consolidates the high-value checks from `data-validation`, `scientific-computing`
(A/D guardrails), and `sensitivity-analysis` without duplicating generic theory.

---

## 1. Single Source of Truth (`metrics_truth.json`)

Create `metrics_truth.json` right after Phase B simulations stabilize. Every
script, figure label, table cell, Summary Sheet sentence, and Memo claim must
read from or cross-check against this file.

```json
{
  "project": "2024_ICM_D_Practice",
  "updated_at": "2026-12-26",
  "units_verified": true,
  "conservation_max_residual": 4.2e-9,
  "headline_metrics": [
    {
      "id": "M1_flood_peak_drop",
      "label": "Peak Lake Ontario flood exceedance reduction (2017)",
      "value": -34.2,
      "unit": "%",
      "ci_or_range": "[-38.1, -29.6]",
      "baseline": "Plan 2014 historical replay",
      "source_script": "src/run_control_replay.py",
      "cited_in": ["Summary", "Sec 5.3", "Fig 9", "Memo"]
    }
  ],
  "model_comparison": [
    {
      "model": "Macro-Micro LP (Proposed)",
      "metric_a_rmse": 0.082,
      "metric_b_violations": 0,
      "is_best": true
    }
  ]
}
```

---

## 2. Pre-Modeling & Post-Solver Validation Checklist (A & D)

Run and log PASS/FAIL inside your analysis notes before drafting results:

### Data Integrity & Leakage Checks (All Tracks)
- [ ] **No temporal or target leakage**: scalers, PCA, clustering, imputers, and
      hyperparameter selection fit on training/past windows only.
- [ ] **Missingness & outliers audited**: report exact count/percentage removed
      or interpolated, plus rationale (IQR/physical bound/domain rule) — never
      silently drop rows.
- [ ] **Duplicate & join integrity (D2/D3)**: verify unique node/edge/stop IDs,
      report `% matched` after table joins, and list disconnected components.
- [ ] **CRS & distance units (D2)**: project lat/lon to local metric CRS (or
      Haversine) before computing lengths, radii, or buffer coverage.
- [ ] **Unit harmonization (A/D)**: verify consistent SI/metric units across
      every coefficient and table column (`m³/s × seconds/month → m³`,
      `Δh = ΔV / A_lake`).

### Numerical, Physical & Solver Sanity Checks
- [ ] **Dimensional analysis (A1/A2)**: confirm LHS and RHS dimensions match on
      every governing ODE/PDE/algebraic law.
- [ ] **Discretization convergence (A1/A2)**: compare baseline grid/step $(\Delta x, \Delta t)$
      against refined $(\Delta x/2, \Delta t/2)$; confirm stable trend and bounded
      discrepancy (<1–2% target on key summary quantities).
- [ ] **Physical bound & conservation residual (A/D)**:
      - A1: wear depth $\ge 0$, symmetry/boundary conditions satisfied.
      - A2: populations $\ge 0$, sex ratio $\in [0, 1]$, carrying capacity respected.
      - D1/D2: flow conservation `|Σin - Σout - ΔS| ≈ 0`, capacity $0 \le f_e \le u_e$,
        no unpenalized teleportation or crossing rivers without bridge edges.
- [ ] **Solver health (D1–D3)**: confirm termination status (`OPTIMAL`, zero
      relaxation hacks left undisclosed), check sensitivity to random seeds across
      stochastic metaheuristics (e.g., 10–30 NSGA-II runs), and inspect knee
      points visually to rule out degenerate boundary solutions.

---

## 3. Anti-Template 3-Layer Sensitivity Protocol

**Banned cliché**: *"When we perturb parameters by ±5%, outputs change by less
than 2%, which proves our model is extremely robust."*
That sentence tells judges nothing and screams template filler.

Replace it with all **three complementary layers**:

### Layer 1 — Local Elasticity & Directional Ranking (Tornado / One-at-a-Time)
- Sweep each key parameter across a **plausible physical/data range** (e.g.,
  ±10%, ±20%, or empirical IQR — justify *why* that range!).
- Compute normalized sensitivity elasticity:
  $$S_k = \frac{\Delta Y / Y_0}{\Delta p_k / p_{k,0}}$$
- Plot a **sorted horizontal tornado chart** or multi-parameter contour map and
  explicitly state the **contrast**:
  - *"Our optimal schedule is **highly robust** to [parameter X] (|S| < 0.15)..."*
  - *"...yet **critically sensitive** to [parameter Y] (|S| = 1.42), which dictates
    where agencies should prioritize monitoring/calibration."*

### Layer 2 — Global Uncertainty Propagation (Joint Perturbation)
- Run Monte Carlo (e.g., $N = 500$–$2000$ draws via Latin Hypercube or empirical
  bootstrap) or Sobol variance-based indices across correlated parameters.
- Report **95% prediction/confidence bands** or **rank-stability rate** (e.g.,
  top-3 prioritized nodes remain unchanged in 91% of draws) rather than a single
  deterministic number.

### Layer 3 — Structural Shock / Abnormal-Crisis Stress Test
- Test **1–3 discrete regime-breaking scenarios** grounded in the prompt:
  - **A1**: sudden shift in traffic pattern (2× crowd surge, directional closure,
    material heterogeneity patch).
  - **A2**: food supply collapse, abrupt harvesting/culling pulse, reproduction
    failure (`A2424371` pp.14–15).
  - **D1**: historic flood/drought decade, multi-year climate trend shift, winter
    ice jam blockage.
  - **D2**: secondary bridge/arterial failure, 25% transit budget cut, surge
    in extreme weather ridership demand.
  - **D3**: global pandemic, regional conflict, rapid AI/tech disruption.
- Measure **time-to-recovery, peak degradation, and strategy-switch threshold**
  — then feed the finding straight into the Recommendations/Memo!

---

## 4. Model Justification Arc (`Why NOT Other Models?`)

Every A/D paper should include at least one explicit comparative table or short
subsection answering:
1. Why the **obvious simpler baseline** fails (e.g., static shortest path misses
   congestion feedback; constant sex ratio collapses under disturbance; pure
   Tobit fails heteroscedasticity).
2. Why the **hyped black-box alternative** is suboptimal here (e.g., pure LSTM/
   XGBoost violates mass conservation, lacks physical parameters for inverse
   inference, or overfits scarce samples).
3. Quantitative benchmark proof (table with bold best values + direction arrows
   `↓` / `↑`).
