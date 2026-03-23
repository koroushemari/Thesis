# Changelog

This file summarizes the major updates made in the current Python workflow relative to the earlier report-style prototype and the initial `main` version of this repository.

## Current Version

Branch checkpoint: `update-2`

Current model entry points:
- [climate_allocation.ipynb](/Users/koroushemari/Documents/thesis/climate_allocation.ipynb)
- [allocation_pipeline.py](/Users/koroushemari/Documents/thesis/allocation_pipeline.py)
- [render_allocation_results.py](/Users/koroushemari/Documents/thesis/render_allocation_results.py)

Current output folder:
- [outputs/python_allocation](/Users/koroushemari/Documents/thesis/outputs/python_allocation)

## High-Level Evolution

The project started from a report-style replication idea based on:
- [Climate_risk_assessment_on_a_credit_portfolio___Paper_2-2 (3).pdf](/Users/koroushemari/Documents/thesis/Climate_risk_assessment_on_a_credit_portfolio___Paper_2-2%20(3).pdf)
- [resprojreport (4).pdf](/Users/koroushemari/Documents/thesis/resprojreport%20(4).pdf)

The current version is no longer just a direct recreation of that setup. It is now a Python-based extension that keeps the same broad climate-credit framework but changes the allocation engine, expands the synthetic portfolio, adds tail-risk analysis, and introduces stronger nonlinear climate stress in the loss model.

## Main Updates Since The Initial Version

### 0. Added a region-aware portfolio layer

The latest version no longer treats firms as sector-only synthetic obligors.

It now builds a synthetic portfolio over shared `region x sector` entities that exist across all four scenarios. This was added mainly to address the earlier problem that `DAPS` and `DiRe` looked too similar when everything was compressed into a global sector-only portfolio.

The region-aware version now:
- assigns each synthetic firm both a region and a sector
- maps scenario shocks to `(region, sector)` instead of just `sector`
- keeps the allocation summaries by sector
- adds region allocation summaries through [top_region_allocations.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/top_region_allocations.csv)

### 1. Moved from the early R prototype to a Python workflow

The current working pipeline is Python-based and centered on:
- [allocation_pipeline.py](/Users/koroushemari/Documents/thesis/allocation_pipeline.py)
- [climate_allocation.ipynb](/Users/koroushemari/Documents/thesis/climate_allocation.ipynb)

This made the workflow easier to rerun, extend, and explain.

### 2. Rebuilt the model around real NGFS files in `ngfs/`

The scenario inputs now come directly from:
- [CLIMACRED_IIASA_2025_07_02.xlsx](/Users/koroushemari/Documents/thesis/ngfs/CLIMACRED_IIASA_2025_07_02.xlsx)
- [direct_impacts_daps_IIASA_2025_07_02.xlsx](/Users/koroushemari/Documents/thesis/ngfs/direct_impacts_daps_IIASA_2025_07_02.xlsx)
- [direct_impacts_dire_IIASA_2025_07_02.xlsx](/Users/koroushemari/Documents/thesis/ngfs/direct_impacts_dire_IIASA_2025_07_02.xlsx)

The current configuration uses:
- global scope
- 2027 snapshot
- four scenarios: `DAPS`, `DiRe`, `HWTP`, `SWUC`

### 3. Expanded the synthetic portfolio from 1,000 to 5,000 firms

The earlier setup used 1,000 firms. The current model uses:
- `n_obligors = 5000`

This makes the allocation smoother and reduces blocky results.

### 4. Reworked `eta`

The original report used a weaker index-style `eta` design.

The current version uses a firm-level, rescaled profitability term:
- `eta = r + eta_spread * minmax(winsorized(a / b))`

This keeps firm heterogeneity without letting `eta` dominate the whole allocation.

### 5. Changed the allocation rule

The earlier greedy cap-fill allocation produced very mechanical outputs such as:
- top firms funded at the cap
- sector totals appearing in hard blocks

The current version uses:
- capped softmax / capped proportional allocation

That means:
- all firms can receive some allocation
- higher-score firms still receive more capital
- allocation patterns are smoother and easier to interpret

### 6. Added concentration diagnostics

The model now reports:
- effective number of funded firms
- top-20 capital share
- score/allocation correlation
- PD/allocation correlation

These appear in:
- [allocation_sanity.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/allocation_sanity.csv)
- [allocation_concentration.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/allocation_concentration.png)

### 7. Added loss distribution analysis

This is one of the biggest extensions beyond the report.

The current version now simulates:
- portfolio loss distribution
- mean loss
- VaR 95%
- VaR 99%
- ES 95%
- ES 99%

Outputs:
- [loss_summary.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/loss_summary.csv)
- [loss_distribution.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/loss_distribution.png)
- [loss_tail_metrics.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/loss_tail_metrics.png)

### 8. Added sensitivity analysis with respect to `r`

The current version reruns the model across:
- `r = 0%, 1%, 2%, 3%, 4%, 5%`

Outputs:
- [r_sensitivity_summary.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/r_sensitivity_summary.csv)
- [r_sensitivity_overview.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/r_sensitivity_overview.png)

### 9. Fixed unrealistic loss assumptions

Earlier versions used a very stylized loss setup.

The current version improves this by:
- reducing `LGD` from `100%` to `45%`
- scaling losses with sector stress
- adding richer tail behavior in the loss simulation

### 10. Added nonlinear climate-stress amplification

This is the main modeling improvement in `update-2`.

The current version now includes:
- tail-aware sector aggregation for physical shocks
- nonzero physical expected-loss terms (`epl_fraction`)
- scenario-specific stress parameters
- nonlinear PD stress multipliers
- heavier-tailed common factors in the loss engine
- regime-switch style crisis jumps
- a simple cascade amplification layer when defaults cluster

The main implementation is in:
- [allocation_pipeline.py](/Users/koroushemari/Documents/thesis/allocation_pipeline.py)

## Current Findings

From:
- [scenario_summary.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/scenario_summary.csv)
- [loss_summary.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/loss_summary.csv)

### Scenario ranking

- `HWTP` is the strongest scenario in average terms.
- `SWUC` is the most severe scenario in tail-risk terms.
- `DAPS` and `DiRe` are still closer than ideal.

### Current headline results

- `DAPS`
  - capital-weighted PD: `0.3003`
  - mean loss: `14.28%`
  - VaR95: `34.13%`
  - ES95: `39.93%`

- `DiRe`
  - capital-weighted PD: `0.3015`
  - mean loss: `14.31%`
  - VaR95: `34.38%`
  - ES95: `39.78%`

- `HWTP`
  - capital-weighted PD: `0.2119`
  - mean loss: `10.26%`
  - VaR95: `27.94%`
  - ES95: `33.51%`

- `SWUC`
  - capital-weighted PD: `0.3123`
  - mean loss: `17.38%`
  - VaR95: `46.21%`
  - ES95: `57.74%`

### Sector interpretation

The updated allocation plots now look much more credible:
- `HWTP` tilts toward transition-aligned sectors such as `PV`, `Biofuels`, wind equipment, and EV transport
- `SWUC` behaves more like a stress / repricing scenario
- `DAPS` and `DiRe` still overlap too much, but they no longer collapse completely into the same tail behavior

## What Still Remains A Limitation

The main remaining weakness is:
- `DAPS` and `DiRe` are still too similar

The most likely reason is structural:
- the portfolio is synthetic
- firms currently have sectors but not explicit regions
- `DiRe` is fundamentally a regionally uneven scenario
- once mapped into a global sector-only synthetic portfolio, some of that distinctiveness is lost

So the next clean improvement would be:
- add a region dimension to the synthetic firms
- move from a sector-only portfolio to a sector-region portfolio

## Best Files To Read For The Current Version

If someone wants to understand the current version quickly, start with:
- [CHANGELOG.md](/Users/koroushemari/Documents/thesis/CHANGELOG.md)
- [climate_allocation.ipynb](/Users/koroushemari/Documents/thesis/climate_allocation.ipynb)
- [allocation_pipeline.py](/Users/koroushemari/Documents/thesis/allocation_pipeline.py)
- [results_overview.md](/Users/koroushemari/Documents/thesis/outputs/python_allocation/results_overview.md)

For figures:
- [loss_distribution.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/loss_distribution.png)
- [loss_tail_metrics.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/loss_tail_metrics.png)
- [r_sensitivity_overview.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/r_sensitivity_overview.png)
- [allocation_delta_heatmap.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/allocation_delta_heatmap.png)
