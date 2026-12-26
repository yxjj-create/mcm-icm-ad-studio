# Problem D Blueprint (Operations Research & Network Science)

Derived from visual and structural audit of 2024–2025 ICM Problem D O-prize
papers (`D2417004`, `D2417831`, `D2419588`, `D2429211`, `D2504188`, `D2507692`,
`D2516219`, `D2519935`).

---

## 1. Sub-Domain Routing

Classify the prompt into one (or hybrid) sub-domain before designing models:

### Sub-Domain D1 — Physical Infrastructure Network & Dynamic Control
*(Example: 2024 Great Lakes water-level regulation via Soo Locks & Moses-Saunders Dam)*

- **Signature traits**: Directed mass/energy/flow graph with physical buffers
  (reservoirs, tanks, power buses), human-controllable valves/gates, external
  uncontrolled forcing (rainfall, runoff, snowmelt, ice jams, wind), and
  competing stakeholder utilities.
- **Hidden tasks judges reward**:
  1. **Strictly separate physical feasibility from subjective preferences**
     (`D2417004`): mass balance, river capacity, and ramping limits are *hard
     constraints*; shipping, shoreline property, hydropower, wetlands, and
     recreation are *objectives/utilities*.
  2. **Time-scale decoupling / closed-loop control**: macro monthly/seasonal
     target planning + micro daily/weekly tracking (`D2429211`), or embedding a
     short-term forecaster inside an optimized feedback controller (`D2417831`).
  3. **Historical anomaly backtest**: replay real extreme years (e.g., 2017/2019
     floods or droughts) against the historical plan (e.g., Plan 2014).
  4. **Directional sensitivity**: explicitly prove whether control performance
     is robust to forecast noise yet sensitive to physical outflow/decay terms.
- **D1 computing pitfalls**:
  - Confusing flow rate (`m³/s`), volume (`m³`), and water level (`m`) over
    varying month lengths (28/30/31 days).
  - Silent solver infeasibility or unrealistic oscillating bang-bang gate
    decisions (add ramping/smoothing penalty constraints).
  - Violated mass conservation: assert `|ΔStorage - (In - Out)| < 1e-6` every
    time step.

### Sub-Domain D2 — Urban Spatial / Multimodal GIS Transportation Network
*(Example: 2025 Baltimore post-bridge-collapse network & transit equity)*

- **Signature traits**: Large GeoJSON/CSV/road/transit tables (nodes, edges,
  bus stops, routes, AADT traffic counts); physical disruption (collapsed bridge
  or outage); multiple urban stakeholders; policy memo to a Mayor/DOT.
- **Hidden tasks judges reward**:
  1. **Network-flow rigor over naive shortest paths**: distinguish commute vs.
     non-commute flow (`D2519935`: AADT vs. weekday variance), incorporate
     congestion/waiting/walking-safety generalized cost (`D2516219`), and check
     river/geographic barriers rather than naive straight-line radii
     (`D2504188`).
  2. **Multi-stakeholder impact chain**: explicitly trace winners/losers across
     urban/suburban commuters, small businesses, logistics freight, and transit
     riders (`D2507692`).
  3. **Equity elevation (classic ICM D O-prize differentiator!)**: move beyond
     aggregate travel-time efficiency by adding **accessibility equity** (Gini
     coefficient, Lorenz curve, low-access neighborhood improvement, `D2516219`).
  4. **Node-level actionable landing**: turn centrality/clustering/optimization
     outputs into **named stops/corridors/bridges** classified by build-new vs.
     upgrade-shelter vs. reroute-bus, with staged budget/priority ranking.
- **D2 computing pitfalls**:
  - Unprojected lat/lon Euclidean distance errors (always project to local UTM
    or compute Haversine/network shortest-path distances).
  - Broken node ID joins between `nodes`, `edges`, `Bus_Stops`, and AADT tables
    (audit match rates and orphan components before running centrality).
  - Plotting straight lines across water bodies to claim "coverage".

### Sub-Domain D3 — Abstract Causal / Synergy-Trade-off Dependency Network
*(Example: 2023 UN 17 SDGs prioritization under global crises)*

- **Signature traits**: No GIS map; nodes are goals, policies, risks, or
  institutions; signed weighted directed edges encode **positive synergies** and
  **negative trade-offs**.
- **Hidden tasks judges reward**:
  1. Justify edge construction quantitatively (partial correlation, Granger/lag
     cross-correlation, mutual information, literature-coded scores) — never
     purely arbitrary hand-filled adjacency matrices.
  2. Model **dynamic topology mutation**: remove/freeze a fully achieved node
     and re-rank remaining priorities; justify adding/removing a node mathematically.
  3. Quantify **cascading shocks** (pandemic, war, climate, tech leap) via
     percolation, shock propagation, or control-node shift.
  4. Provide a concrete **transferability protocol** showing how a firm or NGO
     swaps nodes/weights to reuse the framework.

---

## 2. Winning Narrative Spine (D-Track)

```text
1. Introduction & System Context
   └─ Satellite/schematic anchor + Stakeholder conflict matrix + Picture-in-Picture Workflow
2. Assumptions & Justifications (paired!) + Nomenclature + Data Audit Summary
3. Network Formulation (Graph G=(V,E,W), Hard Physical Constraints, Calibration)
   └─ Separate Feasible Region (physics/capacity) from Preference Objectives
4. Disruption / Baseline Diagnosis & Stakeholder Impact Breakdown
5. Core Optimization / Control / Upgrade Model (Decoupled or Multi-Objective)
   └─ Efficiency + Fairness/Equity dual-dimension scoring + Node-level Action List
6. Historical Backtest, Crisis Stress Test & Directional Sensitivity Analysis
   └─ Distinguish forecast-noise robustness from topology/parameter fragility
7. Strengths, Weaknesses & Cross-City / Cross-Org Transferability
8. Executive Decision Memo / Letter (Mayor, IJC, UN — plain-language visuals)
9. References + Report on Use of AI (post-page 25)
```

---

## 3. Must-Have Figure Archetypes (Target: 13–17 Figures)

| Slot | Archetype | Sub-domain | Key Visual Standard |
| :---: | :--- | :---: | :--- |
| Intro | Real satellite map + incident zoom inset / basin schematic | D1 / D2 | Real GIS base layer or crisp vector abstraction; zero AI-garbled map text |
| p.3–4 | Picture-in-picture Workflow | D1–D3 | Explicit lanes linking `Topology -> Constraints -> Objectives -> Memo` |
| Model I | **Abstracted directed flow / closed-loop control block diagram** | D1 / D3 | Clean rounded blocks, feedback arrows, separate controlled vs. exogenous inputs |
| Core | **Before vs. After GIS network heatmaps (paired)** | D2 | Identical color scale & extent on both panels, zoom box on disrupted bridge/corridor |
| Core | **Multi-node time series with optimal/safe band shading** | D1 | Horizontal green/soft-slate target zone + historical baseline vs. proposed control |
| Core | **Pareto frontier + stakeholder trade-off radar/matrix** | D1–D3 | Highlight chosen knee point + show who wins and who sacrifices under different weights |
| Equity | **Lorenz curve + Gini annotation / community bar comparison** | D2 | Diagonal equality line, shaded inequality gap, before vs. after ΔGini callout |
| Policy | **Action-priority scatter / tiered node map** | D2 / D3 | Quadrants (`Build New / Upgrade / Maintain / Monitor`) directly tied to Memo |

---

## 4. D-Track Frontend Aesthetic Defaults

- **D1 (Water/Control/OR — ultra-clean engineering)**: Minimalist slate/navy
  (`#1E3A5F`), hydro teal (`#2F828F`), soft sage safe-band (`#CFE4D8`), coral
  violation/flood alert (`#C44E52`). Generous 82–89% whitespace (`D2429211` vibe).
- **D2 (Urban GIS — *Nature Cities* restraint)**: Sage green (`#3D7A6E`) or
  steel blue (`#2B5B84`) restrained header accent; muted neutral gray base map
  (`#E9EDF0` land, `#DCE6EE` water) so **only active corridor flows pop**.
- **D3 (Abstract Network)**: Signed-edge encoding — slate-blue (`#356793`) for
  synergies, muted terracotta/crimson (`#C25450`) for trade-offs, node size =
  weighted centrality/k-shell, translucent curved edges to avoid hairballs.
