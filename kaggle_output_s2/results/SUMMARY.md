# PM-05 results summary (auto-generated; numbers to be checked against analysis/*.csv)

Runs found: 840 of 840 jobs. Smoke mode: False.

## Map: mean AUC over sections (seed-averaged), per target domain × condition
|                          |    AE |   CLF-OE |   STAT-kNN |   PANNs-kNN |   AST-kNN |   CLAP-kNN |
|:-------------------------|------:|---------:|-----------:|------------:|----------:|-----------:|
| ('DG-bearing', 'IN')     | 0.523 |    0.57  |      0.514 |       0.62  |     0.584 |      0.513 |
| ('DG-bearing', 'LOTO')   | 0.451 |    0.503 |      0.532 |       0.549 |     0.483 |      0.479 |
| ('DG-fan', 'CC')         | 0.551 |    0.487 |      0.563 |       0.543 |     0.561 |      0.552 |
| ('DG-fan', 'IN')         | 0.612 |    0.566 |      0.613 |       0.582 |     0.614 |      0.608 |
| ('DG-fan', 'LOTO')       | 0.606 |    0.506 |      0.614 |       0.538 |     0.557 |      0.549 |
| ('DG-gearbox', 'IN')     | 0.633 |    0.684 |      0.604 |       0.567 |     0.596 |      0.646 |
| ('DG-gearbox', 'LOTO')   | 0.536 |    0.529 |      0.471 |       0.555 |     0.557 |      0.609 |
| ('DG-slider', 'CC')      | 0.5   |    0.472 |      0.503 |       0.521 |     0.556 |      0.596 |
| ('DG-slider', 'IN')      | 0.615 |    0.751 |      0.63  |       0.699 |     0.729 |      0.758 |
| ('DG-slider', 'LOTO')    | 0.474 |    0.526 |      0.39  |       0.439 |     0.439 |      0.416 |
| ('DG-valve', 'CC')       | 0.487 |    0.712 |      0.425 |       0.593 |     0.607 |      0.664 |
| ('DG-valve', 'IN')       | 0.504 |    0.696 |      0.469 |       0.531 |     0.566 |      0.543 |
| ('DG-valve', 'LOTO')     | 0.434 |    0.472 |      0.452 |       0.33  |     0.361 |      0.336 |
| ('MIMII-fan', 'CC')      | 0.487 |    0.497 |      0.386 |       0.318 |     0.367 |      0.402 |
| ('MIMII-fan', 'IN')      | 0.949 |    0.975 |      0.896 |       0.71  |     0.844 |      0.831 |
| ('MIMII-fan', 'LOTO')    | 0.481 |    0.452 |      0.437 |       0.376 |     0.394 |      0.437 |
| ('MIMII-pump', 'IN')     | 0.896 |    0.967 |      0.947 |       0.959 |     0.982 |      0.981 |
| ('MIMII-pump', 'LOTO')   | 0.432 |    0.547 |      0.241 |       0.426 |     0.494 |      0.516 |
| ('MIMII-slider', 'CC')   | 0.61  |    0.291 |      0.587 |       0.627 |     0.695 |      0.473 |
| ('MIMII-slider', 'IN')   | 0.97  |    0.981 |      0.953 |       0.864 |     0.938 |      0.921 |
| ('MIMII-slider', 'LOTO') | 0.74  |    0.536 |      0.486 |       0.698 |     0.748 |      0.625 |
| ('MIMII-valve', 'CC')    | 0.462 |    0.501 |      0.59  |       0.424 |     0.385 |      0.4   |
| ('MIMII-valve', 'IN')    | 0.787 |    0.992 |      0.834 |       0.838 |     0.776 |      0.861 |
| ('MIMII-valve', 'LOTO')  | 0.424 |    0.487 |      0.519 |       0.534 |     0.417 |      0.36  |
| ('TOY-ToyCar', 'IN')     | 0.615 |    0.64  |      0.533 |       0.563 |     0.605 |      0.544 |
| ('TOY-ToyCar', 'LOTO')   | 0.462 |    0.518 |      0.428 |       0.462 |     0.482 |      0.503 |
| ('TOY-ToyTrain', 'IN')   | 0.513 |    0.568 |      0.552 |       0.556 |     0.642 |      0.57  |
| ('TOY-ToyTrain', 'LOTO') | 0.469 |    0.486 |      0.482 |       0.505 |     0.502 |      0.492 |

## MIMII DG / ToyADMOS2: AUC on official source- vs target-domain test clips
|                    |    AE |   AST-kNN |   CLAP-kNN |   CLF-OE |   PANNs-kNN |   STAT-kNN |
|:-------------------|------:|----------:|-----------:|---------:|------------:|-----------:|
| ('CC', 'source')   | 0.543 |     0.615 |      0.614 |    0.559 |       0.585 |      0.522 |
| ('CC', 'target')   | 0.48  |     0.533 |      0.585 |    0.557 |       0.514 |      0.462 |
| ('IN', 'source')   | 0.649 |     0.706 |      0.653 |    0.722 |       0.653 |      0.625 |
| ('IN', 'target')   | 0.538 |     0.57  |      0.55  |    0.589 |       0.54  |      0.509 |
| ('LOTO', 'source') | 0.496 |     0.467 |      0.481 |    0.515 |       0.493 |      0.488 |
| ('LOTO', 'target') | 0.479 |     0.501 |      0.485 |    0.498 |       0.468 |      0.47  |

Friedman (IN): chi2 = 30.78, p = 1.04e-05; Nemenyi CD (α = 0.05) = 1.24 ranks, N = 37.

Friedman (CC): chi2 = 2.47, p = 0.781; Nemenyi CD (α = 0.05) = 1.65 ranks, N = 21.

Friedman (LOTO): chi2 = 4.98, p = 0.418; Nemenyi CD (α = 0.05) = 1.24 ranks, N = 37.

## AUC by condition (mean over target sections, 95 % bootstrap CI; mean rank, 1 = best)
| cond   | method    |   n_sections |   auc |   ci_lo |   ci_hi |   mean_rank |
|:-------|:----------|-------------:|------:|--------:|--------:|------------:|
| IN     | AE        |           37 | 0.715 |   0.66  |   0.775 |       3.703 |
| IN     | CLF-OE    |           37 | 0.786 |   0.73  |   0.849 |       2.108 |
| IN     | STAT-kNN  |           37 | 0.71  |   0.651 |   0.77  |       4.189 |
| IN     | PANNs-kNN |           37 | 0.698 |   0.647 |   0.751 |       4.108 |
| IN     | AST-kNN   |           37 | 0.734 |   0.683 |   0.788 |       3.243 |
| IN     | CLAP-kNN  |           37 | 0.728 |   0.671 |   0.785 |       3.649 |
| CC     | AE        |           21 | 0.517 |   0.473 |   0.566 |       3.381 |
| CC     | CLF-OE    |           21 | 0.484 |   0.398 |   0.569 |       3.952 |
| CC     | STAT-kNN  |           21 | 0.511 |   0.451 |   0.57  |       3.429 |
| CC     | PANNs-kNN |           21 | 0.497 |   0.425 |   0.569 |       3.714 |
| CC     | AST-kNN   |           21 | 0.522 |   0.452 |   0.595 |       3.381 |
| CC     | CLAP-kNN  |           21 | 0.502 |   0.417 |   0.577 |       3.143 |
| LOTO   | AE        |           37 | 0.503 |   0.45  |   0.557 |       3.351 |
| LOTO   | CLF-OE    |           37 | 0.506 |   0.486 |   0.526 |       3.162 |
| LOTO   | STAT-kNN  |           37 | 0.455 |   0.41  |   0.501 |       3.811 |
| LOTO   | PANNs-kNN |           37 | 0.494 |   0.437 |   0.552 |       3.892 |
| LOTO   | AST-kNN   |           37 | 0.496 |   0.444 |   0.556 |       3.216 |
| LOTO   | CLAP-kNN  |           37 | 0.484 |   0.432 |   0.535 |       3.568 |

## Hypotheses: primary (metric auc, test clips: all, kNN k1)

**H1** (drop IN → transfer; Bayesian signed-rank, ROPE 0.01, credible if P > 0.95)
| cond   | method    |   n |   mean_drop |   ci_lo |   ci_hi |   P_IN_better |   P_rope |   P_transfer_better | credible_drop   |
|:-------|:----------|----:|------------:|--------:|--------:|--------------:|---------:|--------------------:|:----------------|
| CC     | AE        |  21 |       0.246 |   0.169 |   0.329 |             1 |        0 |                   0 | True            |
| CC     | CLF-OE    |  21 |       0.365 |   0.24  |   0.489 |             1 |        0 |                   0 | True            |
| CC     | STAT-kNN  |  21 |       0.245 |   0.155 |   0.34  |             1 |        0 |                   0 | True            |
| CC     | PANNs-kNN |  21 |       0.221 |   0.124 |   0.31  |             1 |        0 |                   0 | True            |
| CC     | AST-kNN   |  21 |       0.238 |   0.145 |   0.336 |             1 |        0 |                   0 | True            |
| CC     | CLAP-kNN  |  21 |       0.269 |   0.147 |   0.397 |             1 |        0 |                   0 | True            |
| LOTO   | AE        |  37 |       0.212 |   0.141 |   0.288 |             1 |        0 |                   0 | True            |
| LOTO   | CLF-OE    |  37 |       0.28  |   0.216 |   0.344 |             1 |        0 |                   0 | True            |
| LOTO   | STAT-kNN  |  37 |       0.255 |   0.175 |   0.34  |             1 |        0 |                   0 | True            |
| LOTO   | PANNs-kNN |  37 |       0.205 |   0.137 |   0.278 |             1 |        0 |                   0 | True            |
| LOTO   | AST-kNN   |  37 |       0.238 |   0.163 |   0.313 |             1 |        0 |                   0 | True            |
| LOTO   | CLAP-kNN  |  37 |       0.244 |   0.165 |   0.321 |             1 |        0 |                   0 | True            |

**H2** (primary): Spearman ρ(MMD², ΔAUC) over (condition, target section) cells; 95 % CI by cluster bootstrap over target domains

| space   | method    |   n_cells |   rho |   ci_lo |   ci_hi |
|:--------|:----------|----------:|------:|--------:|--------:|
| ast     | pooled    |       348 | 0.31  |   0.015 |   0.515 |
| ast     | AE        |        58 | 0.402 |   0.152 |   0.555 |
| ast     | CLF-OE    |        58 | 0.267 |  -0.075 |   0.52  |
| ast     | STAT-kNN  |        58 | 0.351 |   0.046 |   0.555 |
| ast     | PANNs-kNN |        58 | 0.265 |  -0.061 |   0.57  |
| ast     | AST-kNN   |        58 | 0.336 |   0.028 |   0.601 |
| ast     | CLAP-kNN  |        58 | 0.274 |  -0.067 |   0.533 |
| clap    | pooled    |       348 | 0.387 |   0.084 |   0.594 |
| clap    | AE        |        58 | 0.389 |   0.049 |   0.617 |
| clap    | CLF-OE    |        58 | 0.336 |  -0.129 |   0.656 |
| clap    | STAT-kNN  |        58 | 0.462 |   0.193 |   0.656 |
| clap    | PANNs-kNN |        58 | 0.376 |   0.059 |   0.639 |
| clap    | AST-kNN   |        58 | 0.349 |   0.065 |   0.595 |
| clap    | CLAP-kNN  |        58 | 0.405 |   0.048 |   0.673 |
| panns   | pooled    |       348 | 0.39  |   0.047 |   0.601 |
| panns   | AE        |        58 | 0.453 |   0.088 |   0.682 |
| panns   | CLF-OE    |        58 | 0.393 |  -0.031 |   0.693 |
| panns   | STAT-kNN  |        58 | 0.394 |   0.136 |   0.575 |
| panns   | PANNs-kNN |        58 | 0.403 |   0.045 |   0.668 |
| panns   | AST-kNN   |        58 | 0.36  |   0.003 |   0.62  |
| panns   | CLAP-kNN  |        58 | 0.366 |  -0.021 |   0.62  |
| stat    | pooled    |       348 | 0.075 |  -0.253 |   0.325 |
| stat    | AE        |        58 | 0.19  |  -0.089 |   0.465 |
| stat    | CLF-OE    |        58 | 0.216 |  -0.133 |   0.493 |
| stat    | STAT-kNN  |        58 | 0.008 |  -0.38  |   0.32  |
| stat    | PANNs-kNN |        58 | 0.027 |  -0.395 |   0.378 |
| stat    | AST-kNN   |        58 | 0.039 |  -0.301 |   0.376 |
| stat    | CLAP-kNN  |        58 | 0.02  |  -0.347 |   0.352 |

- H2 supported: False (STAT-space CI > 0: False; pretrained spaces with CI > 0: 3/3)

**H3** (is family C's drop smaller than AE's and CLF-OE's?)
| cond   | pretrained   | vs     |   n |   drop_diff_other_minus_C |   ci_lo |   ci_hi |   P_C_more_robust |   P_rope |   P_C_less_robust |
|:-------|:-------------|:-------|----:|--------------------------:|--------:|--------:|------------------:|---------:|------------------:|
| CC     | PANNs-kNN    | AE     |  21 |                     0.025 |  -0.029 |   0.078 |             0.751 |        0 |             0.249 |
| CC     | PANNs-kNN    | CLF-OE |  21 |                     0.144 |   0.03  |   0.264 |             0.98  |        0 |             0.02  |
| CC     | AST-kNN      | AE     |  21 |                     0.008 |  -0.043 |   0.06  |             0.618 |        0 |             0.382 |
| CC     | AST-kNN      | CLF-OE |  21 |                     0.127 |   0.012 |   0.243 |             0.988 |        0 |             0.012 |
| CC     | CLAP-kNN     | AE     |  21 |                    -0.022 |  -0.101 |   0.046 |             0.489 |        0 |             0.511 |
| CC     | CLAP-kNN     | CLF-OE |  21 |                     0.096 |  -0.039 |   0.215 |             0.972 |        0 |             0.028 |
| LOTO   | PANNs-kNN    | AE     |  37 |                     0.008 |  -0.075 |   0.09  |             0.363 |        0 |             0.637 |
| LOTO   | PANNs-kNN    | CLF-OE |  37 |                     0.076 |   0.01  |   0.144 |             0.996 |        0 |             0.004 |
| LOTO   | AST-kNN      | AE     |  37 |                    -0.026 |  -0.103 |   0.056 |             0.147 |        0 |             0.853 |
| LOTO   | AST-kNN      | CLF-OE |  37 |                     0.042 |  -0.02  |   0.106 |             0.884 |        0 |             0.116 |
| LOTO   | CLAP-kNN     | AE     |  37 |                    -0.032 |  -0.109 |   0.046 |             0.174 |        0 |             0.826 |
| LOTO   | CLAP-kNN     | CLF-OE |  37 |                     0.037 |  -0.021 |   0.096 |             0.913 |        0 |             0.087 |

- CC: 0/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

- LOTO: 0/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

## Hypotheses: r1 pAUC (metric pauc, test clips: all, kNN k1)

**H1** (drop IN → transfer; Bayesian signed-rank, ROPE 0.01, credible if P > 0.95)
| cond   | method    |   n |   mean_drop |   ci_lo |   ci_hi |   P_IN_better |   P_rope |   P_transfer_better | credible_drop   |
|:-------|:----------|----:|------------:|--------:|--------:|--------------:|---------:|--------------------:|:----------------|
| CC     | AE        |  21 |       0.152 |   0.089 |   0.217 |         1     |    0     |               0     | True            |
| CC     | CLF-OE    |  21 |       0.227 |   0.147 |   0.308 |         1     |    0     |               0     | True            |
| CC     | STAT-kNN  |  21 |       0.118 |   0.053 |   0.185 |         1     |    0     |               0     | True            |
| CC     | PANNs-kNN |  21 |       0.073 |   0.039 |   0.112 |         1     |    0     |               0     | True            |
| CC     | AST-kNN   |  21 |       0.043 |   0.01  |   0.08  |         0.994 |    0.001 |               0.006 | True            |
| CC     | CLAP-kNN  |  21 |       0.108 |   0.044 |   0.181 |         0.999 |    0     |               0.001 | True            |
| LOTO   | AE        |  37 |       0.12  |   0.073 |   0.173 |         1     |    0     |               0     | True            |
| LOTO   | CLF-OE    |  37 |       0.194 |   0.133 |   0.256 |         1     |    0     |               0     | True            |
| LOTO   | STAT-kNN  |  37 |       0.116 |   0.067 |   0.17  |         1     |    0     |               0     | True            |
| LOTO   | PANNs-kNN |  37 |       0.073 |   0.033 |   0.116 |         1     |    0     |               0     | True            |
| LOTO   | AST-kNN   |  37 |       0.05  |   0.016 |   0.088 |         0.998 |    0     |               0.002 | True            |
| LOTO   | CLAP-kNN  |  37 |       0.095 |   0.046 |   0.143 |         1     |    0     |               0     | True            |

**H2** (r1 pAUC): Spearman ρ(MMD², ΔAUC) over (condition, target section) cells; 95 % CI by cluster bootstrap over target domains

| space   | method    |   n_cells |    rho |   ci_lo |   ci_hi |
|:--------|:----------|----------:|-------:|--------:|--------:|
| ast     | pooled    |       348 |  0.218 |  -0.06  |   0.427 |
| ast     | AE        |        58 |  0.342 |  -0.007 |   0.58  |
| ast     | CLF-OE    |        58 |  0.271 |  -0.021 |   0.474 |
| ast     | STAT-kNN  |        58 |  0.345 |  -0.064 |   0.551 |
| ast     | PANNs-kNN |        58 |  0.051 |  -0.224 |   0.335 |
| ast     | AST-kNN   |        58 |  0.182 |  -0.18  |   0.479 |
| ast     | CLAP-kNN  |        58 |  0.166 |  -0.179 |   0.466 |
| clap    | pooled    |       348 |  0.31  |   0.037 |   0.494 |
| clap    | AE        |        58 |  0.32  |  -0.03  |   0.575 |
| clap    | CLF-OE    |        58 |  0.382 |  -0.058 |   0.644 |
| clap    | STAT-kNN  |        58 |  0.414 |   0.052 |   0.643 |
| clap    | PANNs-kNN |        58 |  0.251 |  -0.086 |   0.545 |
| clap    | AST-kNN   |        58 |  0.242 |  -0.059 |   0.529 |
| clap    | CLAP-kNN  |        58 |  0.308 |  -0.05  |   0.586 |
| panns   | pooled    |       348 |  0.313 |   0.038 |   0.496 |
| panns   | AE        |        58 |  0.341 |   0.018 |   0.575 |
| panns   | CLF-OE    |        58 |  0.462 |   0.057 |   0.718 |
| panns   | STAT-kNN  |        58 |  0.371 |   0.081 |   0.537 |
| panns   | PANNs-kNN |        58 |  0.284 |   0.033 |   0.475 |
| panns   | AST-kNN   |        58 |  0.222 |  -0.092 |   0.498 |
| panns   | CLAP-kNN  |        58 |  0.255 |  -0.046 |   0.497 |
| stat    | pooled    |       348 |  0.038 |  -0.301 |   0.289 |
| stat    | AE        |        58 |  0.114 |  -0.272 |   0.434 |
| stat    | CLF-OE    |        58 |  0.079 |  -0.314 |   0.391 |
| stat    | STAT-kNN  |        58 |  0.049 |  -0.291 |   0.313 |
| stat    | PANNs-kNN |        58 |  0.002 |  -0.377 |   0.304 |
| stat    | AST-kNN   |        58 | -0.03  |  -0.421 |   0.291 |
| stat    | CLAP-kNN  |        58 |  0.014 |  -0.389 |   0.302 |

- H2 supported: False (STAT-space CI > 0: False; pretrained spaces with CI > 0: 2/3)

**H3** (is family C's drop smaller than AE's and CLF-OE's?)
| cond   | pretrained   | vs     |   n |   drop_diff_other_minus_C |   ci_lo |   ci_hi |   P_C_more_robust |   P_rope |   P_C_less_robust |
|:-------|:-------------|:-------|----:|--------------------------:|--------:|--------:|------------------:|---------:|------------------:|
| CC     | PANNs-kNN    | AE     |  21 |                     0.079 |   0.022 |   0.136 |             0.994 |        0 |             0.006 |
| CC     | PANNs-kNN    | CLF-OE |  21 |                     0.153 |   0.092 |   0.217 |             1     |        0 |             0     |
| CC     | AST-kNN      | AE     |  21 |                     0.11  |   0.059 |   0.167 |             1     |        0 |             0     |
| CC     | AST-kNN      | CLF-OE |  21 |                     0.184 |   0.118 |   0.253 |             1     |        0 |             0     |
| CC     | CLAP-kNN     | AE     |  21 |                     0.044 |  -0.014 |   0.096 |             0.94  |        0 |             0.06  |
| CC     | CLAP-kNN     | CLF-OE |  21 |                     0.119 |   0.067 |   0.177 |             1     |        0 |             0     |
| LOTO   | PANNs-kNN    | AE     |  37 |                     0.047 |   0.005 |   0.096 |             0.983 |        0 |             0.017 |
| LOTO   | PANNs-kNN    | CLF-OE |  37 |                     0.121 |   0.065 |   0.176 |             1     |        0 |             0     |
| LOTO   | AST-kNN      | AE     |  37 |                     0.07  |   0.03  |   0.111 |             1     |        0 |             0     |
| LOTO   | AST-kNN      | CLF-OE |  37 |                     0.144 |   0.092 |   0.202 |             1     |        0 |             0     |
| LOTO   | CLAP-kNN     | AE     |  37 |                     0.025 |  -0.014 |   0.065 |             0.966 |        0 |             0.034 |
| LOTO   | CLAP-kNN     | CLF-OE |  37 |                     0.098 |   0.06  |   0.143 |             1     |        0 |             0     |

- CC: 2/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

- LOTO: 3/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

## Hypotheses: r2 DG source-domain test only (metric auc, test clips: source, kNN k1)

**H1** (drop IN → transfer; Bayesian signed-rank, ROPE 0.01, credible if P > 0.95)
| cond   | method    |   n |   mean_drop |   ci_lo |   ci_hi |   P_IN_better |   P_rope |   P_transfer_better | credible_drop   |
|:-------|:----------|----:|------------:|--------:|--------:|--------------:|---------:|--------------------:|:----------------|
| CC     | AE        |   9 |       0.088 |   0.034 |   0.14  |         0.997 |        0 |               0.002 | True            |
| CC     | CLF-OE    |   9 |       0.187 |   0.09  |   0.294 |         1     |        0 |               0     | True            |
| CC     | STAT-kNN  |   9 |       0.113 |   0.02  |   0.217 |         0.981 |        0 |               0.019 | True            |
| CC     | PANNs-kNN |   9 |       0.069 |  -0.058 |   0.18  |         0.887 |        0 |               0.113 | False           |
| CC     | AST-kNN   |   9 |       0.088 |  -0.017 |   0.185 |         0.942 |        0 |               0.058 | False           |
| CC     | CLAP-kNN  |   9 |       0.088 |  -0.004 |   0.177 |         0.969 |        0 |               0.031 | True            |
| LOTO   | AE        |  21 |       0.153 |   0.103 |   0.209 |         1     |        0 |               0     | True            |
| LOTO   | CLF-OE    |  21 |       0.207 |   0.144 |   0.274 |         1     |        0 |               0     | True            |
| LOTO   | STAT-kNN  |  21 |       0.137 |   0.079 |   0.195 |         1     |        0 |               0     | True            |
| LOTO   | PANNs-kNN |  21 |       0.159 |   0.109 |   0.21  |         1     |        0 |               0     | True            |
| LOTO   | AST-kNN   |  21 |       0.239 |   0.182 |   0.301 |         1     |        0 |               0     | True            |
| LOTO   | CLAP-kNN  |  21 |       0.172 |   0.094 |   0.253 |         1     |        0 |               0     | True            |

**H2** (r2 DG source-domain test only): Spearman ρ(MMD², ΔAUC) over (condition, target section) cells; 95 % CI by cluster bootstrap over target domains

| space   | method    |   n_cells |    rho |   ci_lo |   ci_hi |
|:--------|:----------|----------:|-------:|--------:|--------:|
| ast     | pooled    |       180 |  0.247 |  -0.288 |   0.588 |
| ast     | AE        |        30 |  0.368 |  -0.126 |   0.759 |
| ast     | CLF-OE    |        30 |  0.231 |  -0.317 |   0.61  |
| ast     | STAT-kNN  |        30 | -0.039 |  -0.434 |   0.377 |
| ast     | PANNs-kNN |        30 |  0.344 |  -0.33  |   0.895 |
| ast     | AST-kNN   |        30 |  0.388 |  -0.204 |   0.741 |
| ast     | CLAP-kNN  |        30 |  0.168 |  -0.539 |   0.689 |
| clap    | pooled    |       180 |  0.269 |  -0.076 |   0.59  |
| clap    | AE        |        30 |  0.295 |  -0.132 |   0.719 |
| clap    | CLF-OE    |        30 |  0.228 |  -0.189 |   0.649 |
| clap    | STAT-kNN  |        30 |  0.238 |  -0.171 |   0.521 |
| clap    | PANNs-kNN |        30 |  0.324 |  -0.174 |   0.795 |
| clap    | AST-kNN   |        30 |  0.323 |  -0.197 |   0.804 |
| clap    | CLAP-kNN  |        30 |  0.221 |  -0.129 |   0.641 |
| panns   | pooled    |       180 |  0.05  |  -0.275 |   0.422 |
| panns   | AE        |        30 |  0.079 |  -0.258 |   0.599 |
| panns   | CLF-OE    |        30 |  0.075 |  -0.312 |   0.554 |
| panns   | STAT-kNN  |        30 | -0.118 |  -0.317 |   0.193 |
| panns   | PANNs-kNN |        30 |  0.187 |  -0.251 |   0.717 |
| panns   | AST-kNN   |        30 |  0.069 |  -0.377 |   0.555 |
| panns   | CLAP-kNN  |        30 | -0.013 |  -0.389 |   0.481 |
| stat    | pooled    |       180 |  0.022 |  -0.251 |   0.362 |
| stat    | AE        |        30 |  0.232 |  -0.107 |   0.468 |
| stat    | CLF-OE    |        30 |  0.151 |  -0.337 |   0.629 |
| stat    | STAT-kNN  |        30 |  0.002 |  -0.286 |   0.224 |
| stat    | PANNs-kNN |        30 | -0.038 |  -0.517 |   0.554 |
| stat    | AST-kNN   |        30 | -0.135 |  -0.521 |   0.385 |
| stat    | CLAP-kNN  |        30 | -0.05  |  -0.472 |   0.511 |

- H2 supported: False (STAT-space CI > 0: False; pretrained spaces with CI > 0: 0/3)

**H3** (is family C's drop smaller than AE's and CLF-OE's?)
| cond   | pretrained   | vs     |   n |   drop_diff_other_minus_C |   ci_lo |   ci_hi |   P_C_more_robust |   P_rope |   P_C_less_robust |
|:-------|:-------------|:-------|----:|--------------------------:|--------:|--------:|------------------:|---------:|------------------:|
| CC     | PANNs-kNN    | AE     |   9 |                     0.019 |  -0.063 |   0.118 |             0.581 |    0     |             0.418 |
| CC     | PANNs-kNN    | CLF-OE |   9 |                     0.118 |   0.06  |   0.198 |             1     |    0     |             0     |
| CC     | AST-kNN      | AE     |   9 |                     0     |  -0.081 |   0.088 |             0.45  |    0     |             0.55  |
| CC     | AST-kNN      | CLF-OE |   9 |                     0.099 |   0.044 |   0.156 |             0.994 |    0.006 |             0     |
| CC     | CLAP-kNN     | AE     |   9 |                     0     |  -0.06  |   0.066 |             0.384 |    0     |             0.616 |
| CC     | CLAP-kNN     | CLF-OE |   9 |                     0.099 |   0.05  |   0.156 |             0.999 |    0.001 |             0     |
| LOTO   | PANNs-kNN    | AE     |  21 |                    -0.006 |  -0.065 |   0.052 |             0.406 |    0     |             0.594 |
| LOTO   | PANNs-kNN    | CLF-OE |  21 |                     0.048 |  -0.004 |   0.096 |             0.97  |    0     |             0.03  |
| LOTO   | AST-kNN      | AE     |  21 |                    -0.086 |  -0.147 |  -0.022 |             0.009 |    0     |             0.991 |
| LOTO   | AST-kNN      | CLF-OE |  21 |                    -0.032 |  -0.08  |   0.012 |             0.232 |    0     |             0.768 |
| LOTO   | CLAP-kNN     | AE     |  21 |                    -0.019 |  -0.112 |   0.07  |             0.359 |    0     |             0.641 |
| LOTO   | CLAP-kNN     | CLF-OE |  21 |                     0.035 |  -0.03  |   0.106 |             0.816 |    0     |             0.184 |

- CC: 0/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

- LOTO: 0/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

## Hypotheses: r3 k = 5 (metric auc, test clips: all, kNN k5)

**H1** (drop IN → transfer; Bayesian signed-rank, ROPE 0.01, credible if P > 0.95)
| cond   | method    |   n |   mean_drop |   ci_lo |   ci_hi |   P_IN_better |   P_rope |   P_transfer_better | credible_drop   |
|:-------|:----------|----:|------------:|--------:|--------:|--------------:|---------:|--------------------:|:----------------|
| CC     | CLF-OE    |  21 |       0.363 |   0.241 |   0.49  |             1 |        0 |                   0 | True            |
| CC     | STAT-kNN  |  21 |       0.216 |   0.125 |   0.314 |             1 |        0 |                   0 | True            |
| CC     | PANNs-kNN |  21 |       0.205 |   0.118 |   0.294 |             1 |        0 |                   0 | True            |
| CC     | AST-kNN   |  21 |       0.226 |   0.135 |   0.323 |             1 |        0 |                   0 | True            |
| CC     | CLAP-kNN  |  21 |       0.263 |   0.145 |   0.396 |             1 |        0 |                   0 | True            |
| LOTO   | CLF-OE    |  37 |       0.278 |   0.214 |   0.342 |             1 |        0 |                   0 | True            |
| LOTO   | STAT-kNN  |  37 |       0.237 |   0.156 |   0.325 |             1 |        0 |                   0 | True            |
| LOTO   | PANNs-kNN |  37 |       0.188 |   0.119 |   0.263 |             1 |        0 |                   0 | True            |
| LOTO   | AST-kNN   |  37 |       0.227 |   0.155 |   0.302 |             1 |        0 |                   0 | True            |
| LOTO   | CLAP-kNN  |  37 |       0.233 |   0.156 |   0.328 |             1 |        0 |                   0 | True            |

**H2** (r3 k = 5): Spearman ρ(MMD², ΔAUC) over (condition, target section) cells; 95 % CI by cluster bootstrap over target domains

| space   | method    |   n_cells |    rho |   ci_lo |   ci_hi |
|:--------|:----------|----------:|-------:|--------:|--------:|
| ast     | pooled    |       290 |  0.286 |  -0.02  |   0.499 |
| ast     | CLF-OE    |        58 |  0.253 |  -0.072 |   0.502 |
| ast     | STAT-kNN  |        58 |  0.357 |   0.084 |   0.561 |
| ast     | PANNs-kNN |        58 |  0.254 |  -0.104 |   0.545 |
| ast     | AST-kNN   |        58 |  0.342 |   0.026 |   0.597 |
| ast     | CLAP-kNN  |        58 |  0.264 |  -0.077 |   0.542 |
| clap    | pooled    |       290 |  0.373 |   0.078 |   0.593 |
| clap    | CLF-OE    |        58 |  0.344 |  -0.115 |   0.656 |
| clap    | STAT-kNN  |        58 |  0.44  |   0.179 |   0.644 |
| clap    | PANNs-kNN |        58 |  0.365 |   0.019 |   0.635 |
| clap    | AST-kNN   |        58 |  0.332 |   0.043 |   0.589 |
| clap    | CLAP-kNN  |        58 |  0.391 |   0.033 |   0.654 |
| panns   | pooled    |       290 |  0.369 |   0.05  |   0.584 |
| panns   | CLF-OE    |        58 |  0.402 |  -0.026 |   0.712 |
| panns   | STAT-kNN  |        58 |  0.385 |   0.144 |   0.575 |
| panns   | PANNs-kNN |        58 |  0.381 |  -0.015 |   0.661 |
| panns   | AST-kNN   |        58 |  0.332 |  -0.012 |   0.581 |
| panns   | CLAP-kNN  |        58 |  0.363 |  -0.035 |   0.615 |
| stat    | pooled    |       290 |  0.048 |  -0.304 |   0.316 |
| stat    | CLF-OE    |        58 |  0.227 |  -0.119 |   0.496 |
| stat    | STAT-kNN  |        58 | -0.027 |  -0.404 |   0.266 |
| stat    | PANNs-kNN |        58 |  0.01  |  -0.384 |   0.391 |
| stat    | AST-kNN   |        58 |  0.03  |  -0.329 |   0.355 |
| stat    | CLAP-kNN  |        58 |  0.037 |  -0.369 |   0.367 |

- H2 supported: False (STAT-space CI > 0: False; pretrained spaces with CI > 0: 2/3)

**H3** (is family C's drop smaller than AE's and CLF-OE's?)
| cond   | pretrained   | vs     |   n |   drop_diff_other_minus_C |   ci_lo |   ci_hi |   P_C_more_robust |   P_rope |   P_C_less_robust |
|:-------|:-------------|:-------|----:|--------------------------:|--------:|--------:|------------------:|---------:|------------------:|
| CC     | PANNs-kNN    | CLF-OE |  21 |                     0.158 |   0.043 |   0.279 |             0.992 |        0 |             0.008 |
| CC     | AST-kNN      | CLF-OE |  21 |                     0.137 |   0.022 |   0.245 |             0.992 |        0 |             0.008 |
| CC     | CLAP-kNN     | CLF-OE |  21 |                     0.1   |  -0.028 |   0.225 |             0.97  |        0 |             0.03  |
| LOTO   | PANNs-kNN    | CLF-OE |  37 |                     0.089 |   0.014 |   0.161 |             0.999 |        0 |             0.001 |
| LOTO   | AST-kNN      | CLF-OE |  37 |                     0.051 |  -0.015 |   0.12  |             0.911 |        0 |             0.089 |
| LOTO   | CLAP-kNN     | CLF-OE |  37 |                     0.044 |  -0.021 |   0.106 |             0.94  |        0 |             0.06  |

- CC: 3/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

- LOTO: 1/3 pretrained models credibly more robust than both A and B (H3 supported if ≥ 2); 0/3 credibly less robust than both.

**H2** (r4 H2 without ToyADMOS2): Spearman ρ(MMD², ΔAUC) over (condition, target section) cells; 95 % CI by cluster bootstrap over target domains

| space   | method    |   n_cells |   rho |   ci_lo |   ci_hi |
|:--------|:----------|----------:|------:|--------:|--------:|
| ast     | pooled    |       312 | 0.383 |   0.128 |   0.556 |
| ast     | AE        |        52 | 0.473 |   0.245 |   0.61  |
| ast     | CLF-OE    |        52 | 0.338 |  -0.013 |   0.571 |
| ast     | STAT-kNN  |        52 | 0.426 |   0.148 |   0.629 |
| ast     | PANNs-kNN |        52 | 0.314 |  -0.01  |   0.597 |
| ast     | AST-kNN   |        52 | 0.399 |   0.086 |   0.64  |
| ast     | CLAP-kNN  |        52 | 0.364 |   0.061 |   0.618 |
| clap    | pooled    |       312 | 0.432 |   0.152 |   0.629 |
| clap    | AE        |        52 | 0.42  |   0.057 |   0.649 |
| clap    | CLF-OE    |        52 | 0.376 |  -0.111 |   0.699 |
| clap    | STAT-kNN  |        52 | 0.5   |   0.233 |   0.697 |
| clap    | PANNs-kNN |        52 | 0.416 |   0.093 |   0.681 |
| clap    | AST-kNN   |        52 | 0.393 |   0.102 |   0.636 |
| clap    | CLAP-kNN  |        52 | 0.471 |   0.124 |   0.733 |
| panns   | pooled    |       312 | 0.387 |   0.057 |   0.609 |
| panns   | AE        |        52 | 0.444 |   0.07  |   0.703 |
| panns   | CLF-OE    |        52 | 0.372 |  -0.085 |   0.692 |
| panns   | STAT-kNN  |        52 | 0.394 |   0.127 |   0.602 |
| panns   | PANNs-kNN |        52 | 0.388 |  -0.015 |   0.627 |
| panns   | AST-kNN   |        52 | 0.366 |  -0.012 |   0.652 |
| panns   | CLAP-kNN  |        52 | 0.367 |  -0.05  |   0.639 |
| stat    | pooled    |       312 | 0.085 |  -0.247 |   0.343 |
| stat    | AE        |        52 | 0.21  |  -0.063 |   0.468 |
| stat    | CLF-OE    |        52 | 0.249 |  -0.093 |   0.511 |
| stat    | STAT-kNN  |        52 | 0.012 |  -0.397 |   0.332 |
| stat    | PANNs-kNN |        52 | 0.023 |  -0.392 |   0.363 |
| stat    | AST-kNN   |        52 | 0.034 |  -0.357 |   0.357 |
| stat    | CLAP-kNN  |        52 | 0.019 |  -0.376 |   0.32  |

- H2 supported: False (STAT-space CI > 0: False; pretrained spaces with CI > 0: 3/3)
