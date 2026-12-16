# Progress audit for the learned models

The observation window ran from `2026-09-30T10:39:26.613415+00:00` to
`2026-09-30T10:40:30.328721+00:00`.

This read-only audit checked files and hashes without starting training
or replay. Training processes could advance during the observation window.
The tables record the state seen at the time of each check.

## Selection and refitting

| Task | Model | Selection verified | Variants ready | Seed caches | Refits |
|---|---|---:|---:|---:|---:|
| hourly_72_extension | XGBoost | True | 4/4 | 4/4 | 0/4 |
| hourly_72_extension | LSTM | False | 0/4 | 1/4 | 0/4 |
| hourly_72_extension | DilatedRNN | False | 0/4 | 1/4 | 0/4 |
| hourly_72_extension | GRU | False | 0/4 | 1/4 | 0/4 |
| hourly_72_extension | Transformer | False | 0/4 | 1/4 | 0/4 |
| hourly_72_extension | Informer | False | 0/4 | 1/4 | 0/4 |
| daily_30 | XGBoost | True | 4/4 | 20/20 | 0/4 |
| daily_30 | LSTM | True | 4/4 | 20/20 | 0/4 |
| daily_30 | DilatedRNN | False | 0/4 | 5/20 | 0/4 |
| daily_30 | GRU | True | 4/4 | 20/20 | 0/4 |
| daily_30 | Transformer | False | 0/4 | 5/20 | 0/4 |
| daily_30 | Informer | False | 0/4 | 5/20 | 0/4 |
| monthly_1 | XGBoost | True | 4/4 | 20/20 | 0/4 |
| monthly_1 | LSTM | True | 4/4 | 20/20 | 0/4 |
| monthly_1 | DilatedRNN | True | 4/4 | 20/20 | 0/4 |
| monthly_1 | GRU | True | 4/4 | 20/20 | 0/4 |
| monthly_1 | Transformer | True | 4/4 | 20/20 | 0/4 |
| monthly_1 | Informer | True | 4/4 | 20/20 | 0/4 |
| monthly_6 | XGBoost | True | 4/4 | 20/20 | 0/4 |
| monthly_6 | LSTM | True | 4/4 | 20/20 | 0/4 |
| monthly_6 | DilatedRNN | True | 4/4 | 20/20 | 0/4 |
| monthly_6 | GRU | True | 4/4 | 20/20 | 0/4 |
| monthly_6 | Transformer | True | 4/4 | 20/20 | 0/4 |
| monthly_6 | Informer | True | 4/4 | 20/20 | 0/4 |

## Outstanding work

For every model–task pair below, aggregation was still pending
(`False`) for all four variants. The counts show available seed caches
over expected caches. The last two flags distinguish approval of the
control from the presence of a GPU acceptance record.

| Task | Model | `sem_quantizacao` | `q64` | `q128` | `q256` | Control approved | GPU acceptance present | Source |
|---|---|---:|---:|---:|---:|---|---|---|
| hourly_72_extension | LSTM | 1/1 | 0/1 | 0/1 | 0/1 | False | False | `resultados/quantizacao_todos_modelos_20260929/atual/hourly_72_extension/lstm/status.json` |
| hourly_72_extension | DilatedRNN | 1/1 | 0/1 | 0/1 | 0/1 | False | False | `resultados/quantizacao_todos_modelos_20260929/atual/hourly_72_extension/dilatedrnn/status.json` |
| hourly_72_extension | GRU | 1/1 | 0/1 | 0/1 | 0/1 | False | False | `resultados/quantizacao_todos_modelos_20260929/atual/hourly_72_extension/gru/status.json` |
| hourly_72_extension | Transformer | 1/1 | 0/1 | 0/1 | 0/1 | False | False | `resultados/quantizacao_todos_modelos_20260929/atual/hourly_72_extension/transformer/status.json` |
| hourly_72_extension | Informer | 1/1 | 0/1 | 0/1 | 0/1 | False | False | `resultados/quantizacao_todos_modelos_20260929/atual/hourly_72_extension/informer/status.json` |
| daily_30 | DilatedRNN | 5/5 | 0/5 | 0/5 | 0/5 | False | True | `resultados/quantizacao_todos_modelos_20260929/atual/daily_30/dilatedrnn/status.json` |
| daily_30 | Transformer | 5/5 | 0/5 | 0/5 | 0/5 | False | False | `resultados/quantizacao_todos_modelos_20260929/atual/daily_30/transformer/status.json` |
| daily_30 | Informer | 5/5 | 0/5 | 0/5 | 0/5 | False | False | `resultados/quantizacao_todos_modelos_20260929/atual/daily_30/informer/status.json` |

Refits for the new models depended on completing and freezing the global
selections. A variant also required the approved control and aggregated
tables before it could be marked ready.

## Imported TimesNet results

For each task, all four validation and test variants had already been
imported. The audit verified their integrity without replaying any
checkpoints. Each artifact manifest is in the same directory as its
corresponding contract.

| Task | Integrity verified | Contract | Manifest |
|---|---|---|---|
| hourly_72_extension | True | `resultados/quantizacao_todos_modelos_20260929/atual/hourly_72_extension/timesnet/contrato.json` | `manifesto_artefatos.json` |
| daily_30 | True | `resultados/quantizacao_todos_modelos_20260929/atual/daily_30/timesnet/contrato.json` | `manifesto_artefatos.json` |
| monthly_1 | True | `resultados/quantizacao_todos_modelos_20260929/atual/monthly_1/timesnet/contrato.json` | `manifesto_artefatos.json` |
| monthly_6 | True | `resultados/quantizacao_todos_modelos_20260929/atual/monthly_6/timesnet/contrato.json` | `manifesto_artefatos.json` |

The [full audit record](auditoria_progresso_aprendidos_20260930_103926.json)
lists the evidence, variants, seeds, and hashes.
