# Allocation Results

Current scope: global NGFS aggregation, 2027 snapshot, rescaled firm-level eta, 5,000-firm portfolio.

## Scenario summary

| Scenario | Mean PD | Capital-weighted PD | Effective obligors | Top 20 capital share | Top allocated sector |
|---|---:|---:|---:|---:|---|
| DAPS | 0.276879 | 0.268718 | 1097.8 | 4.0% | CCS coal |
| DiRe | 0.276317 | 0.267986 | 1097.4 | 4.0% | CCS coal |
| HWTP | 0.264679 | 0.211044 | 590.1 | 12.2% | PV |
| SWUC | 0.285887 | 0.275581 | 1062.1 | 4.4% | CCS coal |

## Allocation sanity

| Scenario | Budget OK | Cap OK | Score/allocation corr | PD/allocation corr |
|---|---|---|---:|---:|
| DAPS | True | True | 0.814 | -0.115 |
| DiRe | True | True | 0.814 | -0.118 |
| HWTP | True | True | 0.666 | -0.323 |
| SWUC | True | True | 0.804 | -0.118 |

## Loss Distribution

| Scenario | Mean loss | VaR 95% | VaR 99% | ES 95% | ES 99% |
|---|---:|---:|---:|---:|---:|
| DAPS | 26.95% | 49.76% | 55.94% | 53.53% | 57.47% |
| DiRe | 26.81% | 49.71% | 55.82% | 53.42% | 57.37% |
| HWTP | 21.22% | 47.86% | 60.37% | 55.32% | 63.62% |
| SWUC | 27.50% | 53.03% | 59.51% | 56.98% | 61.13% |

## Sensitivity To r

| r | Scenario | Capital-weighted PD | Mean loss | Effective obligors | Top 20 share | Top sector |
|---:|---|---:|---:|---:|---:|---|
| 0.0% | DAPS | 0.271248 | 27.17% | 1121.0 | 3.75% | Construction |
| 0.0% | DiRe | 0.270483 | 27.13% | 1120.5 | 3.76% | Construction |
| 0.0% | HWTP | 0.226338 | 22.80% | 805.3 | 8.78% | PV |
| 0.0% | SWUC | 0.279411 | 27.95% | 1096.3 | 4.00% | Construction |
| 1.0% | DAPS | 0.269931 | 27.04% | 1108.6 | 3.90% | CCS coal |
| 1.0% | DiRe | 0.269183 | 27.00% | 1108.1 | 3.91% | CCS coal |
| 1.0% | HWTP | 0.218604 | 22.04% | 693.6 | 10.44% | PV |
| 1.0% | SWUC | 0.277393 | 27.75% | 1077.6 | 4.19% | CCS coal |
| 2.0% | DAPS | 0.268718 | 26.91% | 1097.8 | 4.04% | CCS coal |
| 2.0% | DiRe | 0.267986 | 26.88% | 1097.4 | 4.05% | CCS coal |
| 2.0% | HWTP | 0.211044 | 21.29% | 590.1 | 12.23% | PV |
| 2.0% | SWUC | 0.275581 | 27.57% | 1062.1 | 4.37% | CCS coal |
| 3.0% | DAPS | 0.267602 | 26.80% | 1089.0 | 4.18% | CCS coal |
| 3.0% | DiRe | 0.266884 | 26.77% | 1088.6 | 4.18% | CCS coal |
| 3.0% | HWTP | 0.203768 | 20.57% | 500.0 | 14.09% | PV |
| 3.0% | SWUC | 0.273957 | 27.41% | 1050.1 | 4.53% | CCS coal |
| 4.0% | DAPS | 0.266578 | 26.70% | 1082.3 | 4.30% | CCS coal |
| 4.0% | DiRe | 0.265874 | 26.66% | 1081.9 | 4.30% | CCS coal |
| 4.0% | HWTP | 0.196878 | 19.89% | 425.0 | 15.97% | PV |
| 4.0% | SWUC | 0.272502 | 27.27% | 1041.7 | 4.67% | CCS coal |
| 5.0% | DAPS | 0.265641 | 26.61% | 1078.0 | 4.40% | CCS coal |
| 5.0% | DiRe | 0.264949 | 26.57% | 1077.4 | 4.41% | CCS coal |
| 5.0% | HWTP | 0.190456 | 19.25% | 364.3 | 17.82% | PV |
| 5.0% | SWUC | 0.271199 | 27.14% | 1037.2 | 4.79% | CCS coal |

## Top sectors: DAPS

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| CCS coal | 2.666 | 0.259096 | 0.028112 |
| Construction | 2.581 | 0.271852 | 0.029145 |
| Paper products, publishing | 2.535 | 0.269571 | 0.027320 |
| Fabricated Metal products | 2.498 | 0.262386 | 0.029418 |
| CO2 Capture | 2.485 | 0.282744 | 0.027721 |
| Computer, electronic and optical products | 2.479 | 0.282773 | 0.029086 |
| Clean Gas | 2.477 | 0.267905 | 0.027720 |
| Biomass | 2.436 | 0.275606 | 0.027906 |
| CSS Gas | 2.424 | 0.259256 | 0.028683 |
| PV | 2.417 | 0.282615 | 0.028710 |

## Top sectors: DiRe

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| CCS coal | 2.662 | 0.258637 | 0.028131 |
| Construction | 2.583 | 0.271163 | 0.029174 |
| Paper products, publishing | 2.531 | 0.269147 | 0.027337 |
| Fabricated Metal products | 2.498 | 0.261929 | 0.029439 |
| Computer, electronic and optical products | 2.486 | 0.282089 | 0.029117 |
| CO2 Capture | 2.478 | 0.282364 | 0.027736 |
| Clean Gas | 2.476 | 0.267395 | 0.027741 |
| Biomass | 2.431 | 0.275161 | 0.027924 |
| CSS Gas | 2.422 | 0.258754 | 0.028704 |
| PV | 2.414 | 0.282159 | 0.028730 |

## Top sectors: HWTP

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| PV | 6.227 | 0.178873 | 0.033222 |
| Biofuels | 4.621 | 0.167205 | 0.032630 |
| Equipment for wind power technology | 4.501 | 0.181806 | 0.030295 |
| Equipment for PV panels | 4.374 | 0.185306 | 0.031873 |
| Biomass | 4.112 | 0.193744 | 0.031086 |
| EV Transport Equipment | 3.772 | 0.211264 | 0.029865 |
| Wind | 3.543 | 0.179922 | 0.030469 |
| Hydrogen | 3.399 | 0.195150 | 0.030647 |
| R&D | 2.939 | 0.243440 | 0.030971 |
| Geothermal | 2.896 | 0.226075 | 0.030006 |

## Top sectors: SWUC

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| CCS coal | 2.897 | 0.258637 | 0.028131 |
| Construction | 2.819 | 0.270721 | 0.029194 |
| CO2 Capture | 2.696 | 0.282364 | 0.027736 |
| Clean Gas | 2.691 | 0.267395 | 0.027741 |
| Biomass | 2.643 | 0.275161 | 0.027924 |
| CSS Gas | 2.630 | 0.258754 | 0.028704 |
| PV | 2.625 | 0.282159 | 0.028730 |
| Fabricated Metal products | 2.572 | 0.265840 | 0.029262 |
| Paper products, publishing | 2.565 | 0.275045 | 0.027094 |
| Computer, electronic and optical products | 2.476 | 0.288188 | 0.028842 |
