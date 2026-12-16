# Audit of monthly TimesNet forecasts without a climatology component (V1)

The audit reproduced ten checkpoints on the CPU without retraining. Residual climatology functions were disabled during inference and ranking.

| Task | Original validation | Optimized validation | Original test | Optimized test | Test reduction |
|---|---:|---:|---:|---:|---:|
| monthly_1 | 15.890690 | 15.436941 | 13.891528 | 13.856143 | 0.25% |
| monthly_6 | 17.272139 | 17.053964 | 14.458230 | 14.197473 | 1.80% |

The table reports macro-MAE in W/m². Lower values indicate smaller errors. The selection used 2023 data and the test used 2024. Both configurations improved on the original TimesNet during validation as well as testing.

## monthly_1

The selected configuration `mae_dim16_lr_0003` predicted raw GHI from 12 months of history. It used MAE loss, a learning rate of 0.0003, `d_model=16`, `d_ff=32`, one block and dropout of 0.1.

| Seed | Refit epochs | Test MAE | Maximum absolute checkpoint vs. NPZ difference |
|---:|---:|---:|---:|
| 11 | 64 | 14.309490 | 0 |
| 23 | 45 | 16.052050 | 0 |
| 42 | 60 | 14.874740 | 0 |
| 67 | 65 | 14.662376 | 0 |
| 89 | 94 | 13.777333 | 0 |

## monthly_6

The selected configuration `huber` predicted raw GHI from 12 months of history. It used Huber loss, a learning rate of 0.001, `d_model=8`, `d_ff=16`, one block and dropout of 0.1.

| Seed | Refit epochs | Test MAE | Maximum absolute checkpoint vs. NPZ difference |
|---:|---:|---:|---:|
| 11 | 77 | 13.457487 | 0 |
| 23 | 20 | 15.323471 | 0 |
| 42 | 30 | 16.071247 | 0 |
| 67 | 52 | 14.678077 | 0 |
| 89 | 36 | 14.843083 | 0 |

## Checks for each task

- The audit checked 119 artifact hashes and sizes, 10 inputs, eight candidates and 40 selection histories or caches. Saved epochs matched the 2023 MAE minima. Recomputing the rankings confirmed the selected configurations. Too few training origins remained with a 36-month window.
- The pipeline inverted min–max scaling, averaged predictions across five seeds and applied a zero lower bound. The CSVs include climatology only as an independent benchmark.

## Limitations

The audit checked weights, inputs, scales and outputs. Changes to code can make current module hashes differ from the historical contracts. The audit cannot reconstruct training or independently establish the original write order. Older checkpoints lack scale parameters and require the original inputs verified by hash.

Canonical run contracts differ from their historical manifests. The audit records both expected and current hashes. Forecast and checkpoint hashes still match the manifests. The review left all source checkpoints, contracts, manifests, CSVs and caches untouched.

The original TimesNet selected epochs by normalized MSE. The search used macro-MAE in physical units. The observed differences therefore combine the effects of epoch selection, hyperparameters and training loss.

Preliminary 2024 results motivated the search, making the comparison retrospective. Selecting epochs and hyperparameters on the same 2023 data can overfit validation. Six-month forecasts have seven overlapping origins per site. The gains are descriptive.
