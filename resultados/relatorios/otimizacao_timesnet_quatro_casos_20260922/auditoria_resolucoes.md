# Consolidated TimesNet audit across four tasks

The daily and hourly experiments passed integrity, selection, metric and replay checks.

| Task | Winner | Validation MAE (W/m2) | Test MAE (W/m2) | Artifacts | Checkpoints reproduced |
|---|---|---:|---:|---:|---:|
| daily_30 | huber | 43.946971131149 | 42.170768863742 | 67 | 5 |
| hourly_72_extension | mae_dim16_lr0003 | 48.948507181347 | 47.914462038846 | 23 | 1 |

Replaying six checkpoints on the GPU produced a maximum forecast difference of 0.0 W/m². The largest numerical difference in all checks was 3.637978807091713e-12, below the absolute tolerance of 1e-7. The audit checked alignment, scaling, postprocessing, metrics and artifact chronology.

## Archived monthly evidence

The audit revalidated 334 monthly artifacts. The [previous monthly audit](../otimizacao_timesnet_20260922/auditoria.md) documents the replay of ten checkpoints. This step was not repeated.

| Task | Method | Test MAE (W/m2) |
|---|---|---:|
| monthly_1 | TimesNet + climatology | 13.236257093299 |
| monthly_6 | TimesNet + climatology | 13.167131839566 |

Both partial reports reference the same monthly evidence. The SHA-256 of `relatorios/otimizacao_timesnet_20260922/auditoria.json` was `fa9778fc6fe4f76af2857a58f12a5af2495fe9033455100d38c239485ed1f352`. The earlier audit records the historical divergence in `otimizacao_timesnet_mensal.py`. Monthly artifacts and preserved inputs passed verification.

## Report provenance

- daily_30: `relatorios/otimizacao_timesnet_quatro_casos_20260922/auditoria_diaria/auditoria_resolucoes.json` generated on 2026-09-23T02:32:29.740852+00:00. SHA-256 `9b8a04b8078e2ab82c1340df57e48c044ccceaf8d3a03ff66f44c0d5ade8f63c`.
- hourly_72_extension: `relatorios/otimizacao_timesnet_quatro_casos_20260922/auditoria_horaria/auditoria_resolucoes.json` generated on 2026-09-23T02:40:15.785765+00:00. SHA-256 `d2715d178beee2e57553f5f9cdebe463594ad732679b0b6be62d618510df91ff`.

The partial reports retain their original Markdown, hashes and timestamps. The consolidated JSON records the absolute source paths and hashes. The search followed inspection of 2024 results and requires independent confirmation. The hourly task used one seed and the daily task used five. The JSON records additional limitations.
