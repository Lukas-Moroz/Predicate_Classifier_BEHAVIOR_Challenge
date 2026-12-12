# Exploratory review numbers (analysis.py, 2026-12-11). Frozen inputs only; not part of numbers.tex.

## Q14 K-curve with 95% bootstrap bands (kcurve_v2.pdf / kcurve_v2.csv)
max |mean difference| vs frozen KCURVE_so400m.csv: 1.11e-16

| task | k | scenes | random | classifier | perfect | diff | diff_lo | diff_hi |
|---|---|---|---|---|---|---|---|---|
| preparing_lunch_box | 1 | 20 | 0.275 | 0.275 | 0.275 | 0.000 | 0.000 | 0.000 |
| preparing_lunch_box | 2 | 20 | 0.275 | 0.356 | 0.392 | 0.081 | 0.057 | 0.104 |
| preparing_lunch_box | 3 | 20 | 0.275 | 0.386 | 0.450 | 0.111 | 0.070 | 0.152 |
| preparing_lunch_box | 4 | 20 | 0.275 | 0.403 | 0.492 | 0.128 | 0.065 | 0.190 |
| picking_up_toys | 1 | 20 | 0.292 | 0.292 | 0.292 | 0.000 | 0.000 | 0.000 |
| picking_up_toys | 2 | 20 | 0.292 | 0.401 | 0.422 | 0.110 | 0.065 | 0.153 |
| picking_up_toys | 3 | 20 | 0.292 | 0.467 | 0.500 | 0.175 | 0.097 | 0.258 |
| picking_up_trash | 1 | 20 | 0.163 | 0.163 | 0.163 | 0.000 | 0.000 | 0.000 |
| picking_up_trash | 2 | 20 | 0.163 | 0.254 | 0.261 | 0.092 | 0.053 | 0.132 |
| picking_up_trash | 3 | 20 | 0.163 | 0.311 | 0.321 | 0.149 | 0.086 | 0.215 |
| picking_up_trash | 4 | 20 | 0.163 | 0.350 | 0.367 | 0.187 | 0.108 | 0.271 |
| sorting_vegetables | 1 | 10 | 0.190 | 0.190 | 0.190 | 0.000 | 0.000 | 0.000 |
| sorting_vegetables | 2 | 10 | 0.190 | 0.258 | 0.264 | 0.068 | 0.035 | 0.101 |
| sorting_vegetables | 3 | 10 | 0.190 | 0.308 | 0.315 | 0.118 | 0.058 | 0.190 |
| collecting_childrens_toys | 1 | 10 | 0.486 | 0.486 | 0.486 | 0.000 | 0.000 | 0.000 |
| collecting_childrens_toys | 2 | 10 | 0.486 | 0.583 | 0.590 | 0.098 | 0.064 | 0.131 |
| collecting_childrens_toys | 3 | 10 | 0.486 | 0.621 | 0.643 | 0.136 | 0.083 | 0.190 |

