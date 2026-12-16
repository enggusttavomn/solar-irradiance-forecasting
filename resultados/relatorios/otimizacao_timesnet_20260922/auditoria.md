# Audit of monthly TimesNet optimization

The audit recalculated errors from archived CSVs and reproduced forecasts from ten checkpoints without retraining or modifying the source files.

| Horizon | Previous MAE | Optimized MAE | Reduction | Climatology |
|---|---:|---:|---:|---:|
| monthly_1 | 13.891528 | 13.236257 | 4.72% | 12.574705 |
| monthly_6 | 14.458230 | 13.167132 | 8.93% | 13.027174 |

MAE in W/m² is the average of the ten site-level mean absolute errors. The six-month score includes all six steps from each of seven origins per site.

## monthly_1

Validation selected `anomalia_mae_lr_0003`. It used a 12-month window, MAE loss, a learning rate of 0.0003, `d_model=8`, `d_ff=16` and one block. Validation MAE was 14.711143 W/m² for the residual model and 13.761380 W/m² for climatology. Climatology also led on the test set.

| Seed | Refit epochs | Test MAE | Maximum absolute checkpoint vs. NPZ difference |
|---:|---:|---:|---:|
| 11 | 3 | 13.676042 | 0 |
| 23 | 25 | 13.041721 | 0 |
| 42 | 7 | 13.424115 | 0 |
| 67 | 5 | 13.182372 | 0 |
| 89 | 23 | 13.383500 | 0 |

## monthly_6

Validation selected `anomalia_mae_dim16`. It used a 12-month window, MAE loss, a learning rate of 0.001, `d_model=16`, `d_ff=32` and one block. Validation MAE was 15.685734 W/m² for the residual model and 14.926675 W/m² for climatology. Climatology also led on the test set.

| Seed | Refit epochs | Test MAE | Maximum absolute checkpoint vs. NPZ difference |
|---:|---:|---:|---:|
| 11 | 1 | 13.114947 | 0 |
| 23 | 1 | 13.256693 | 0 |
| 42 | 3 | 13.330528 | 0 |
| 67 | 2 | 13.261856 | 0 |
| 89 | 1 | 13.186441 | 0 |

## Shared protocol and checks

For both tasks, TimesNet predicted deviations from monthly climatology fitted before the cutoff. The audit checked 167 artifact hashes and sizes and 10 input hashes per task. It evaluated 12 candidates over five seeds. Too few training origins remained for a 36-month window.

The historical checkpoints omit scaling and climatology parameters. The audit reconstructed these transformations from pre-2024 inputs and reproduced NPZ and CSV predictions. New checkpoints store preprocessing parameters. The older checkpoints remain unchanged.

## Provenance and limits

The four code hashes matched the historical contracts before changes to persistence and resumption. `auditoria_inicial_sha256.json` records this check. `auditoria.json` reports the later hashes separately.

The selected pipeline combines climatology and a TimesNet anomaly forecast. Its gains cannot be attributed solely to tuning the raw TimesNet architecture. The canonical implementation remained unchanged.

The search followed an initial review of 2024 results. Internal selection used 2023 and froze the winner before reevaluation on 2024. Independent confirmation requires a future or separate period. Using the same year for epoch and hyperparameter selection risks overfitting. Six-month origins overlap, so the comparisons are descriptive. Longer windows also change the size of the training set. The search retained the original historical coverage.

The historical command below refers to the directory layout at the time of the audit. The current module is `codigo_fonte.analises_e_relatorios.auditar_busca_timesnet_mensal`.

`.\.venv-baselines-gpu-20260912\Scripts\python.exe scripts/auditar_busca_timesnet_mensal.py --fonte resultados/busca_timesnet_mensal_v2_20260920 --saida relatorios/otimizacao_timesnet_20260922`
