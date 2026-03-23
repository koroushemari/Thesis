# Allocation Results

Current scope: global NGFS aggregation, 2027 snapshot, rescaled firm-level eta, 5,000-firm portfolio, and a nonlinear loss engine with regime-switch amplification.

## Scenario summary

| Scenario | Mean PD | Capital-weighted PD | Effective obligors | Top 20 capital share | Top allocated sector |
|---|---:|---:|---:|---:|---|
| DAPS | 0.325997 | 0.300300 | 988.2 | 4.8% | CCS coal |
| DiRe | 0.321378 | 0.301491 | 1011.1 | 4.7% | CCS coal |
| HWTP | 0.281124 | 0.211918 | 518.9 | 13.5% | PV |
| SWUC | 0.347978 | 0.312252 | 1019.7 | 4.7% | Construction |

## Allocation sanity

| Scenario | Budget OK | Cap OK | Score/allocation corr | PD/allocation corr |
|---|---|---|---:|---:|
| DAPS | True | True | 0.790 | -0.159 |
| DiRe | True | True | 0.800 | -0.150 |
| HWTP | True | True | 0.647 | -0.293 |
| SWUC | True | True | 0.792 | -0.174 |

## Loss Distribution

| Scenario | Mean loss | VaR 95% | VaR 99% | ES 95% | ES 99% |
|---|---:|---:|---:|---:|---:|
| DAPS | 14.28% | 34.13% | 43.47% | 39.93% | 48.93% |
| DiRe | 14.31% | 34.38% | 42.62% | 39.78% | 48.18% |
| HWTP | 10.26% | 27.94% | 37.02% | 33.51% | 40.34% |
| SWUC | 17.38% | 46.21% | 63.53% | 57.74% | 79.60% |

## Sensitivity To r

| r | Scenario | Capital-weighted PD | Mean loss | Effective obligors | Top 20 share | Top sector |
|---:|---|---:|---:|---:|---:|---|
| 0.0% | DAPS | 0.306301 | 14.60% | 999.7 | 4.49% | Transport equipment (excluding EV) |
| 0.0% | DiRe | 0.306341 | 14.52% | 1029.0 | 4.31% | Transport equipment (excluding EV) |
| 0.0% | HWTP | 0.229817 | 11.08% | 716.5 | 9.81% | PV |
| 0.0% | SWUC | 0.318310 | 17.84% | 979.5 | 4.52% | Construction |
| 1.0% | DAPS | 0.302940 | 14.46% | 987.4 | 4.68% | CCS coal |
| 1.0% | DiRe | 0.303660 | 14.40% | 1015.5 | 4.51% | CCS coal |
| 1.0% | HWTP | 0.220475 | 10.66% | 609.8 | 11.64% | PV |
| 1.0% | SWUC | 0.314770 | 17.64% | 988.9 | 4.63% | Construction |
| 2.0% | DAPS | 0.300300 | 14.35% | 988.2 | 4.81% | CCS coal |
| 2.0% | DiRe | 0.301491 | 14.30% | 1011.1 | 4.66% | CCS coal |
| 2.0% | HWTP | 0.211918 | 10.28% | 518.9 | 13.49% | PV |
| 2.0% | SWUC | 0.312252 | 17.50% | 1019.7 | 4.65% | Construction |
| 3.0% | DAPS | 0.298195 | 14.26% | 1001.0 | 4.88% | CCS coal |
| 3.0% | DiRe | 0.299708 | 14.23% | 1015.2 | 4.77% | CCS coal |
| 3.0% | HWTP | 0.204224 | 9.94% | 445.6 | 15.28% | PV |
| 3.0% | SWUC | 0.310406 | 17.41% | 1069.4 | 4.59% | Construction |
| 4.0% | DAPS | 0.296499 | 14.18% | 1024.7 | 4.90% | CCS coal |
| 4.0% | DiRe | 0.298227 | 14.16% | 1027.3 | 4.84% | CCS coal |
| 4.0% | HWTP | 0.197441 | 9.64% | 388.4 | 16.93% | PV |
| 4.0% | SWUC | 0.309017 | 17.34% | 1135.6 | 4.48% | Construction |
| 5.0% | DAPS | 0.295119 | 14.13% | 1058.3 | 4.86% | CCS coal |
| 5.0% | DiRe | 0.296986 | 14.11% | 1046.6 | 4.88% | CCS coal |
| 5.0% | HWTP | 0.191575 | 9.38% | 344.8 | 18.39% | PV |
| 5.0% | SWUC | 0.307948 | 17.28% | 1215.9 | 4.32% | Construction |

## Top sectors: DAPS

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| CCS coal | 3.051 | 0.283482 | 0.027185 |
| Transport equipment (excluding EV) | 2.973 | 0.297295 | 0.027684 |
| Paper products, publishing | 2.950 | 0.291063 | 0.026506 |
| CO2 Capture | 2.934 | 0.303845 | 0.026908 |
| Fabricated Metal products | 2.846 | 0.286701 | 0.028439 |
| R&D | 2.807 | 0.309359 | 0.028132 |
| Clean Gas | 2.800 | 0.292754 | 0.026773 |
| Biomass | 2.773 | 0.300594 | 0.026945 |
| CSS Gas | 2.761 | 0.283734 | 0.027730 |
| PV | 2.737 | 0.307433 | 0.027707 |

## Top sectors: DiRe

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| CCS coal | 2.929 | 0.288313 | 0.027009 |
| Paper products, publishing | 2.824 | 0.296122 | 0.026323 |
| Transport equipment (excluding EV) | 2.817 | 0.302876 | 0.027466 |
| CO2 Capture | 2.792 | 0.309268 | 0.026706 |
| Fabricated Metal products | 2.745 | 0.291576 | 0.028256 |
| Clean Gas | 2.693 | 0.297480 | 0.026600 |
| CSS Gas | 2.655 | 0.288369 | 0.027556 |
| Biomass | 2.649 | 0.305720 | 0.026749 |
| PV | 2.621 | 0.312587 | 0.027510 |
| R&D | 2.620 | 0.316572 | 0.027838 |

## Top sectors: HWTP

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| PV | 6.273 | 0.188603 | 0.032840 |
| Biofuels | 5.561 | 0.152277 | 0.033221 |
| Equipment for wind power technology | 5.216 | 0.175772 | 0.030532 |
| Equipment for PV panels | 5.024 | 0.180325 | 0.032100 |
| Biomass | 4.094 | 0.204195 | 0.030686 |
| EV Transport Equipment | 3.986 | 0.215254 | 0.029723 |
| Wind | 3.625 | 0.188290 | 0.030171 |
| Hydrogen | 3.403 | 0.205728 | 0.030254 |
| R&D | 3.038 | 0.247979 | 0.030790 |
| Geothermal | 2.846 | 0.236880 | 0.029590 |

## Top sectors: SWUC

| Sector | Total capital | Avg PD | Avg score |
|---|---:|---:|---:|
| Construction | 3.176 | 0.299885 | 0.028021 |
| CCS coal | 3.078 | 0.295566 | 0.026735 |
| CO2 Capture | 2.928 | 0.316772 | 0.026418 |
| Clean Gas | 2.831 | 0.304843 | 0.026321 |
| CSS Gas | 2.800 | 0.295614 | 0.027275 |
| Biomass | 2.783 | 0.313196 | 0.026462 |
| PV | 2.747 | 0.320135 | 0.027207 |
| Paper products, publishing | 2.723 | 0.311216 | 0.025732 |
| Fabricated Metal products | 2.700 | 0.303620 | 0.027752 |
| Advanced Electric Appliances | 2.681 | 0.305942 | 0.027853 |
