# Problem A Blueprint (Continuous Modeling)

Derived from visual and structural audit of 2024–2025 MCM Problem A O-prize
papers (`A2400996`, `A2405424`, `A2407093`, `A2424371`, `A2425397`, `A2500836`,
`A2501567`, `A2501909`, `A2504218`, `A2511565`).

---

## 1. Sub-Domain Routing

Classify the prompt into one (or hybrid) sub-domain before designing models:

### Sub-Domain A1 — Physics, Mechanics, Geometry & Inverse Problems
*(Example: 2025 Staircase Wear archaeology; heat/fluid/material/trajectory)*

- **Signature traits**: Almost no dataset given; 3D/2D continuous geometry;
  coupled physical laws + **inverse problem** (infer hidden history/parameters
  from observable shape or state).
- **Hidden tasks judges reward**:
  1. Explicitly formulate BOTH the **forward physical model** (usage/force →
     wear/field/state) and the **inverse inference model** (observable profile →
     direction, frequency, age, material, single-vs-double behavior).
  2. Quantify **non-identifiability / equivalence** (e.g., can soft stone +
     light traffic mimic hard stone + heavy traffic? What additional evidence
     breaks the tie?).
  3. Calibrate against **real-world photos, published material constants, or
     historical/archaeological measurements** — never purely synthetic plots.
- **Core model stack patterns**:
  - First-principles law (Archard wear, Navier-Stokes/diffusion, energy/momentum
    conservation, contact pressure Hertz/Gaussian footfall KDE)
  - Spatial-temporal PDE / ODE discretization (FDM, FVM, `solve_ivp` / `ode15s`)
  - Inverse estimation (bounded nonlinear least squares, Bayesian MCMC/MAP,
    regularized deconvolution)
  - Optional CV/depth-estimation pipeline *only* when transparently disclosed
    in the AI Use Report (as in `A2511565`).
- **A1 computing pitfalls to guard against**:
  - Sign errors or mismatched units (`N`, `Pa`, `mm`, `yr`, `steps/day`).
  - Unverified numerical stability: always check grid/time-step refinement
    (halve $\Delta x, \Delta t$ and report max relative difference).
  - Unbounded/unphysical wear depths or negative concentrations.

### Sub-Domain A2 — Ecology & Population Dynamics
*(Example: 2024 Sea Lamprey adaptive sex ratio)*

- **Signature traits**: Feedback-coupled biological stages (larva/adult, age
  groups, sex ratio, predator/prey/host/parasite); requires evaluating system
  consequences, stability, and trade-offs.
- **Hidden tasks judges reward**:
  1. Build a **strict control experiment**: `Constant / Ideal Baseline` vs.
     `Adaptive / Variable Mechanism` under identical initial conditions
     (`A2407093` pp.11–14; `A2424371` p.13).
  2. Compress raw oscillation curves into **domain-meaningful high-level
     indices** (e.g., `3-R Stability`: Resistance, Resilience, Recovery time as
     in `A2424371`; Shannon-Wiener / Simpson diversity as in `A2407093`).
  3. Explicitly model **role reversal or multi-trophic interactions** (lamprey
     as predator, host, prey, parasite, and abiotic substrate modifier).
  4. Apply **named structural crises** (food crash, harvesting/culling shock,
     reproduction collapse) rather than flat parameter jitter.
- **Core model stack patterns**:
  - Coupled ODE/PDE or age-structured discrete Leslie/difference systems
  - Lotka-Volterra (predation/competition) + Nicholson-Bailey (host-parasite)
  - Resource-dependent sex-determination logistic/threshold feedback
  - Finite Volume Method (FVM) or stiff RK45/BDF solvers
  - Ecological metrics: Equilibrium variance, Lyapunov/eigenvalue stability,
    3-R indices, extinction probability, Shannon/Simpson diversity.

---

## 2. Winning Narrative Spine (A-Track)

```text
1. Introduction & Physical/Ecological Anchoring
   └─ Concrete entity photo/schematic + Restatement + Picture-in-Picture Workflow
2. Assumptions & Justifications (paired!) + Global Nomenclature Table
3. Baseline / Forward Mechanism Model (First Principles + Dimensional Check)
   └─ Explicitly verify governing laws and units immediately after equations
4. Core Innovation / Coupled or Inverse Extension
   └─ Control-group comparison (Constant vs Variable) OR Inverse reconstruction
5. Higher-Order System Evaluation & Validation
   └─ Compress trajectories into stability/diversity/fit metrics; compare vs real data
6. Structural Crisis & 3-Layer Sensitivity Analysis
   └─ Local elasticity + Global CI/uncertainty + Sudden shock recovery
7. Strengths, Weaknesses & Generalizability (e.g., transfer to other sites/species)
8. Non-Technical Brief / Recommendation (if requested)
9. References + Report on Use of AI (post-page 25)
```

---

## 3. Must-Have Figure Archetypes (Target: 14–18 Figures)

| Slot | Archetype | Sub-domain | Key Visual Standard |
| :---: | :--- | :---: | :--- |
| Intro | Reality anchor / lifecycle diagram | A1 / A2 | Clean vector diagram of geometry/force or multi-stage trophic loop; zero clip-art clutter |
| p.3–4 | Picture-in-picture Workflow | A1 / A2 | Thumbnail equation, tiny 3D/mesh or curve preview, task-aligned colored lanes |
| Model I | Parameterized geometric cross-section | A1 | Annotated dimensions ($L, W, h, \theta$), coordinate axes, force/pressure arrows |
| Core | **3D surface / wear contour / spatiotemporal heatmap** | A1 | Perceptually uniform colormap (`viridis`/`cividis`/muted blue-amber), colorbar with units |
| Core | **Side-by-side control panel (`(a) Constant` vs `(b) Variable`)** | A2 | Shared y-axis scale whenever directly comparing amplitudes, clean panel tags |
| Eval | **Phase-banded trajectory + vertical crisis markers** | A2 | Soft pastel background phases (`Adjustment / Stabilization / Recovery`) + dashed shock line + delta annotation |
| Valid | **Real-vs-predicted profile overlay / residual band** | A1 / A2 | Measured points/profile overlaid with theoretical curve + shaded uncertainty band + RMSE/R² box |
| Sens | Tornado / heatmap + 3-crisis recovery matrix | A1 / A2 | Clearly distinguish robust parameters from critical tipping parameters |

---

## 4. A-Track Frontend Aesthetic Defaults

- **A1 (Physics/Engineering)**: Crisp deep slate-navy (`#1B3B5C`), steel cyan
  (`#3C7A9E`), warm copper/amber (`#D4783A`) accent on pure white background.
  Precision CAD-clean vector schematics and matte-colored 3D surfaces.
- **A2 (Ecology/Biology)**: Muted natural palette — sage green (`#4E8A6E`),
  slate blue (`#3A6C8C`), dusty coral/terracotta (`#C96D59`), soft sand
  (`#E6C48D`) phase tints. Keep lines calm and thin (`1.2–1.8 pt`).
- **Math typography rule**: Every major ODE/PDE equation is followed by a
  compact `where ... denotes ...` block and, for key physical laws, an inline
  unit/dimensional sanity note (`[m³/s]`, `[mm/yr]`).
