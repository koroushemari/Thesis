# Climate-Aware Capital Allocation

Note: this README describes the earlier R prototype. For the current Python workflow and the latest model changes, see [CHANGELOG.md](/Users/koroushemari/Documents/thesis/CHANGELOG.md) and [results_overview.md](/Users/koroushemari/Documents/thesis/outputs/python_allocation/results_overview.md).

This workspace now includes an R implementation of the report-style climate-aware capital allocation pipeline:

- input data from `ngfs/`
- synthetic 1,000-obligor portfolio
- scenario-adjusted drift construction for `DAPS`, `DiRe`, `HWTP`, and `SWUC`
- PCA-based systemic factor loadings built from the sector shock matrix
- Monte Carlo default probability estimation
- capital allocation with the requested formula `eta = r + a / b`
- plot and CSV output generation

## Run

```sh
Rscript /Users/koroushemari/Documents/thesis/R/run_climate_capital_allocation.R
```

## Outputs

The script writes outputs to:

- `/Users/koroushemari/Documents/thesis/outputs/figures`
- `/Users/koroushemari/Documents/thesis/outputs/tables`

Main files:

- `outputs/tables/obligor_results.csv`
- `outputs/tables/scenario_summary.csv`
- `outputs/tables/sector_allocation_summary.csv`
- `outputs/tables/scenario_sector_inputs.csv`
- `outputs/figures/pd_histograms.png`
- `outputs/figures/capital_allocations.png`
- `outputs/figures/scenario_shock_heatmap.png`
- `outputs/figures/drift_boxplot_DAPS.png`
- `outputs/figures/drift_boxplot_DiRe.png`
- `outputs/figures/drift_boxplot_HWTP.png`
- `outputs/figures/drift_boxplot_SWUC.png`

## Notes

- `DAPS` uses `DAPS_NAM` from the direct-impact workbook.
- `DiRe` North America rows in the direct-impact workbook are zero at the 2027 horizon, so the script falls back to global sector averages for that scenario and records that in the outputs.
- `HWTP` and `SWUC` use the `CLIMACRED` workbook with North America rows (`Canada - CAN`, `Mexico - MEX`).
- Extreme market adjustments in `CLIMACRED` are winsorized before being mapped into drift shocks so the simulation remains stable.
- The default barrier is calibrated from the baseline firm state and then stressed with scenario-adjusted drifts. This keeps the stress test scenario-sensitive instead of letting the barrier shift cancel the climate shock.
