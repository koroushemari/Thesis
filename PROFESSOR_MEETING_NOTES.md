# Professor Meeting Notes

This note is meant to support a follow-up meeting on the current thesis version.

## 1. One-Sentence Thesis Description

The project implements a climate-aware capital allocation model using real NGFS scenario data, a synthetic firm portfolio, scenario-adjusted default risk, capped proportional capital allocation, portfolio loss distributions, and sensitivity analysis.

## 2. What Has Changed Since The Earlier Version

The current version is materially different from the earlier report-style prototype.

Main changes:
- moved from the earlier R-style prototype to a Python workflow
- expanded the synthetic portfolio from `1,000` to `5,000` firms
- changed the allocation rule from a hard top-k / cap-fill style to capped softmax allocation
- reworked `eta` so it is firm-specific and rescaled rather than arbitrary by index
- added loss distribution analysis with `VaR` and `Expected Shortfall`
- added sensitivity analysis with respect to `r`
- strengthened the scenario stress design with nonlinear amplification
- made the portfolio region-aware, so firms now have both a sector and a region

## 3. Why The Region-Aware Change Was Added

One persistent problem in the previous version was that `DAPS` and `DiRe` looked too similar.

The main reason was structural:
- the portfolio was synthetic but sector-only
- `DiRe` is fundamentally a regionally uneven scenario
- once everything was compressed into a global sector portfolio, much of `DiRe` lost its distinctiveness

The current version addresses this by building the synthetic portfolio on shared `region x sector` entities across all four scenarios.

## 4. Current Headline Results

### Scenario summary

- `DAPS`
  - capital-weighted PD: `0.3071`
  - mean loss: `14.60%`
  - VaR95: `34.96%`
  - ES95: `40.44%`
  - top sector: `Advanced Electric Appliances`
  - top region: `South Africa - ZAF`

- `DiRe`
  - capital-weighted PD: `0.2991`
  - mean loss: `14.10%`
  - VaR95: `32.85%`
  - ES95: `37.71%`
  - top sector: `Oil`
  - top region: `Hungary - HUN`

- `HWTP`
  - capital-weighted PD: `0.2085`
  - mean loss: `10.06%`
  - VaR95: `25.00%`
  - ES95: `29.14%`
  - top sector: `Biofuels`
  - top region: `Canada - CAN`

- `SWUC`
  - capital-weighted PD: `0.3120`
  - mean loss: `17.10%`
  - VaR95: `43.96%`
  - ES95: `54.45%`
  - top sector: `Biofuels`
  - top region: `Hungary - HUN`

## 5. Main Interpretation

The current model now tells a more coherent story:
- `HWTP` is the best scenario in both average-risk and tail-risk terms
- `SWUC` is the crisis scenario with the most severe tail losses
- `DAPS` and `DiRe` are no longer almost identical
- the region-aware version introduces meaningful differences between `DAPS` and `DiRe` in both allocation and loss outcomes

## 6. What Is Better About This Version

- loss levels are more realistic than before because `LGD` is now `45%` rather than `100%`
- tails are more distinct because the loss engine now includes heavy-tailed common factors, regime-style jumps, and cascade amplification
- `DAPS` now uses all global DAPS branches instead of only the North America branch
- regional allocation differences now appear explicitly rather than being washed out in global sector averages

## 7. What Is Still A Limitation

The model is still a synthetic portfolio, not a real bank portfolio.

So the current claims should be framed as:
- scenario-driven portfolio experimentation
- not empirical estimation of a real institution’s loan book

Other remaining limitations:
- some sector choices are still stylized because firms are simulated rather than calibrated to real balance sheets
- `DAPS` and `DiRe` are improved, but still not separated as strongly as a fully region-calibrated empirical portfolio would allow
- dependence is still modeled in a simplified factor structure rather than a full network contagion model

## 8. Best Things To Show In The Meeting

Open these first:
- [CHANGELOG.md](/Users/koroushemari/Documents/thesis/CHANGELOG.md)
- [results_overview.md](/Users/koroushemari/Documents/thesis/outputs/python_allocation/results_overview.md)
- [scenario_summary.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/scenario_summary.csv)
- [loss_summary.csv](/Users/koroushemari/Documents/thesis/outputs/python_allocation/loss_summary.csv)

Best figures:
- [loss_distribution.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/loss_distribution.png)
- [loss_tail_metrics.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/loss_tail_metrics.png)
- [top_region_allocations.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/top_region_allocations.png)
- [r_sensitivity_overview.png](/Users/koroushemari/Documents/thesis/outputs/python_allocation/charts/r_sensitivity_overview.png)

## 9. Good Short Verbal Summary

You can say:

"I started from the climate-aware capital allocation framework in the paper and report, but I extended it substantially. I rebuilt it in Python, expanded the portfolio to 5,000 firms, changed the allocation rule, added loss distributions and tail-risk metrics, and then introduced a region-aware portfolio structure to address the fact that DAPS and DiRe were looking too similar. In the current results, HWTP is clearly the best scenario, SWUC is clearly the worst in tail-risk terms, and DAPS and DiRe are now more meaningfully separated than before."

## 10. Questions Worth Asking The Professor

- Is the current level of separation between `DAPS` and `DiRe` now sufficient for an undergraduate thesis, or should that still be pushed further?
- Would it be stronger to keep the current synthetic setup and emphasize methodology, or to spend the remaining time calibrating the synthetic portfolio more tightly?
- Should the next improvement focus on better region calibration, or on making the synthetic firms more economically realistic?
- Is the current framing as an extension / evaluation of the original framework the right one for the final thesis?

## 11. If Asked Why The Portfolio Is Synthetic

A clean answer:

"I do not have access to a proprietary real bank portfolio, so I use a synthetic portfolio to study how real NGFS climate scenarios propagate through a climate-aware allocation framework. The contribution is in the scenario transmission, allocation design, and risk evaluation, not in claiming to estimate a real bank balance sheet."
