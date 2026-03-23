# Allocation Results

Current scope: global NGFS aggregation, 2027 snapshot, rescaled firm-level eta, 5,000-firm portfolio, and a nonlinear loss engine with regime-switch amplification.

## Scenario summary

| Scenario | Mean PD | Capital-weighted PD | Effective obligors | Top 20 capital share | Top allocated sector | Top allocated region |
|---|---:|---:|---:|---:|---|---|
| DAPS | 0.325679 | 0.307062 | 1020.8 | 4.8% | Advanced Electric Appliances | South Africa - ZAF |
| DiRe | 0.312059 | 0.299058 | 1050.7 | 4.7% | Oil | Hungary - HUN |
| HWTP | 0.287845 | 0.208483 | 395.3 | 18.0% | Biofuels | Canada - CAN |
| SWUC | 0.342765 | 0.311957 | 1062.0 | 4.7% | Biofuels | Hungary - HUN |

## Allocation sanity

| Scenario | Budget OK | Cap OK | Score/allocation corr | PD/allocation corr |
|---|---|---|---:|---:|
| DAPS | True | True | 0.798 | -0.141 |
| DiRe | True | True | 0.806 | -0.132 |
| HWTP | True | True | 0.565 | -0.248 |
| SWUC | True | True | 0.785 | -0.152 |

## Loss Distribution

| Scenario | Mean loss | VaR 95% | VaR 99% | ES 95% | ES 99% |
|---|---:|---:|---:|---:|---:|
| DAPS | 14.60% | 34.96% | 43.52% | 40.44% | 49.68% |
| DiRe | 14.10% | 32.85% | 40.81% | 37.71% | 45.31% |
| HWTP | 10.06% | 25.00% | 31.64% | 29.14% | 35.32% |
| SWUC | 17.10% | 43.96% | 58.66% | 54.45% | 73.65% |

## Sensitivity To r

| r | Scenario | Capital-weighted PD | Mean loss | Effective obligors | Top 20 share | Top sector |
|---:|---|---:|---:|---:|---:|---|
| 0.0% | DAPS | 0.312139 | 14.63% | 1040.0 | 4.40% | Oil |
| 0.0% | DiRe | 0.302451 | 14.13% | 1073.9 | 4.25% | Oil |
| 0.0% | HWTP | 0.234041 | 11.28% | 637.5 | 12.12% | Biofuels |
| 0.0% | SWUC | 0.316849 | 17.38% | 1011.7 | 4.57% | Hydrogen |
| 1.0% | DAPS | 0.309361 | 14.51% | 1026.1 | 4.62% | Oil |
| 1.0% | DiRe | 0.300656 | 14.06% | 1060.5 | 4.48% | Oil |
| 1.0% | HWTP | 0.221042 | 10.69% | 501.1 | 15.04% | Biofuels |
| 1.0% | SWUC | 0.313998 | 17.24% | 1026.5 | 4.70% | Biofuels |
| 2.0% | DAPS | 0.307062 | 14.41% | 1020.8 | 4.79% | Advanced Electric Appliances |
| 2.0% | DiRe | 0.299058 | 13.99% | 1050.7 | 4.70% | Oil |
| 2.0% | HWTP | 0.208483 | 10.12% | 395.3 | 17.99% | Biofuels |
| 2.0% | SWUC | 0.311957 | 17.13% | 1062.0 | 4.74% | Biofuels |
| 3.0% | DAPS | 0.305134 | 14.32% | 1023.9 | 4.92% | Advanced Electric Appliances |
| 3.0% | DiRe | 0.297631 | 13.94% | 1044.8 | 4.90% | Agriculture |
| 3.0% | HWTP | 0.196781 | 9.59% | 319.7 | 20.75% | Biofuels |
| 3.0% | SWUC | 0.310444 | 17.06% | 1116.4 | 4.70% | Biofuels |
| 4.0% | DAPS | 0.303503 | 14.25% | 1034.9 | 5.01% | Advanced Electric Appliances |
| 4.0% | DiRe | 0.296354 | 13.89% | 1042.9 | 5.08% | Agriculture |
| 4.0% | HWTP | 0.186263 | 9.11% | 268.0 | 23.18% | Biofuels |
| 4.0% | SWUC | 0.309296 | 17.01% | 1187.6 | 4.59% | Biofuels |
| 5.0% | DAPS | 0.302114 | 14.19% | 1053.2 | 5.05% | Advanced Electric Appliances |
| 5.0% | DiRe | 0.295211 | 13.84% | 1044.9 | 5.23% | Agriculture |
| 5.0% | HWTP | 0.177098 | 8.69% | 233.2 | 25.17% | Biofuels |
| 5.0% | SWUC | 0.308411 | 16.97% | 1273.3 | 4.44% | Biofuels |

## Top sectors: DAPS

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Advanced Electric Appliances | 3.001 | 0.305871 | 0.027083 |
| Oil | 2.985 | 0.306997 | 0.027825 |
| Hydrogen | 2.776 | 0.315851 | 0.027353 |
| Equipment for CCS power technology | 2.750 | 0.310829 | 0.027246 |
| Oil Fired | 2.674 | 0.315359 | 0.028383 |
| Power Supply | 2.649 | 0.309328 | 0.026297 |
| Other Equipment Goods | 2.601 | 0.300532 | 0.027109 |
| EV Transport Equipment | 2.583 | 0.309286 | 0.026895 |
| Gas Fired | 2.558 | 0.318087 | 0.027485 |
| Coal fired | 2.526 | 0.318735 | 0.027559 |

## Top sectors: DiRe

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Oil | 2.808 | 0.305659 | 0.027939 |
| Agriculture | 2.799 | 0.320821 | 0.027237 |
| Hydrogen | 2.692 | 0.309177 | 0.027634 |
| Advanced Electric Appliances | 2.614 | 0.309646 | 0.026927 |
| Oil Fired | 2.512 | 0.306215 | 0.028754 |
| Gas Fired | 2.509 | 0.310683 | 0.027809 |
| Hydro electric | 2.478 | 0.304660 | 0.027365 |
| Biofuels | 2.410 | 0.319615 | 0.026066 |
| Equipment for CCS power technology | 2.402 | 0.313900 | 0.027135 |
| Power Supply | 2.371 | 0.307136 | 0.026346 |

## Top sectors: HWTP

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Biofuels | 6.705 | 0.190460 | 0.031452 |
| Equipment for wind power technology | 4.552 | 0.198853 | 0.030703 |
| EV Transport Equipment | 4.247 | 0.233819 | 0.030000 |
| Equipment for PV panels | 4.237 | 0.222419 | 0.028928 |
| Wind | 4.226 | 0.204915 | 0.029479 |
| Biomass | 4.103 | 0.235736 | 0.028500 |
| Hydrogen | 3.438 | 0.256166 | 0.029642 |
| PV | 3.162 | 0.221373 | 0.027947 |
| Batteries | 3.004 | 0.272567 | 0.028003 |
| Geothermal | 2.902 | 0.273115 | 0.027840 |

## Top sectors: SWUC

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Biofuels | 2.984 | 0.299641 | 0.027015 |
| Hydrogen | 2.877 | 0.320019 | 0.027214 |
| Agriculture | 2.811 | 0.323820 | 0.027079 |
| Advanced Electric Appliances | 2.788 | 0.319997 | 0.026536 |
| Hydro electric | 2.762 | 0.311431 | 0.027101 |
| Oil Fired | 2.704 | 0.316719 | 0.028311 |
| Equipment for CCS power technology | 2.580 | 0.322850 | 0.026778 |
| Power Supply | 2.564 | 0.313007 | 0.026122 |
| EV Transport Equipment | 2.425 | 0.322675 | 0.026376 |
| Wind | 2.370 | 0.319668 | 0.025095 |

## Top regions: DAPS

| Region | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| South Africa - ZAF | 3.456 | 0.301550 | 0.027152 |
| Canada - CAN | 3.207 | 0.306825 | 0.028714 |
| Greece - GRC | 3.149 | 0.316188 | 0.027323 |
| Portugal - PRT | 2.754 | 0.316889 | 0.025170 |
| Slovenia - SVN | 2.724 | 0.303370 | 0.026649 |
| Japan - JPN | 2.718 | 0.320610 | 0.026772 |
| France - FRA | 2.618 | 0.332415 | 0.025137 |
| Belgium - BEL | 2.608 | 0.303052 | 0.027439 |
| Brazil - BRA | 2.554 | 0.320899 | 0.025850 |
| Saudi Arabia - SAU | 2.548 | 0.314658 | 0.026520 |

## Top regions: DiRe

| Region | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Hungary - HUN | 3.720 | 0.286724 | 0.028746 |
| Greece - GRC | 3.067 | 0.311796 | 0.027542 |
| Canada - CAN | 2.836 | 0.311723 | 0.028535 |
| South Africa - ZAF | 2.802 | 0.328020 | 0.026226 |
| Czechia - CZE | 2.798 | 0.304242 | 0.026494 |
| Russia - RUS | 2.623 | 0.308451 | 0.026964 |
| Portugal - PRT | 2.592 | 0.306288 | 0.025645 |
| France - FRA | 2.547 | 0.313916 | 0.025762 |
| Denmark - DNK | 2.533 | 0.310152 | 0.026338 |
| Saudi Arabia - SAU | 2.445 | 0.307467 | 0.026883 |

## Top regions: HWTP

| Region | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Canada - CAN | 5.562 | 0.278040 | 0.030228 |
| Rest of Energy Producing Countries | 4.968 | 0.269747 | 0.027731 |
| Japan - JPN | 4.428 | 0.265255 | 0.029102 |
| Argentina - ARG | 4.193 | 0.344579 | 0.025971 |
| Turkey - TUR | 3.391 | 0.288165 | 0.027523 |
| Hungary - HUN | 3.365 | 0.263533 | 0.029744 |
| Brazil - BRA | 3.010 | 0.306245 | 0.026257 |
| Spain - ESP | 2.892 | 0.278121 | 0.028276 |
| South Korea - KOR | 2.648 | 0.282148 | 0.028214 |
| Saudi Arabia - SAU | 2.605 | 0.279633 | 0.027968 |

## Top regions: SWUC

| Region | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Hungary - HUN | 3.651 | 0.311103 | 0.027737 |
| Greece - GRC | 3.303 | 0.322072 | 0.027139 |
| Canada - CAN | 2.926 | 0.357670 | 0.026827 |
| Czechia - CZE | 2.916 | 0.322854 | 0.025848 |
| Denmark - DNK | 2.664 | 0.326147 | 0.025729 |
| France - FRA | 2.622 | 0.333163 | 0.025008 |
| Portugal - PRT | 2.600 | 0.318562 | 0.025161 |
| Japan - JPN | 2.549 | 0.332117 | 0.026405 |
| Lithuania - LTU | 2.510 | 0.320380 | 0.026821 |
| Slovenia - SVN | 2.475 | 0.324043 | 0.025892 |
