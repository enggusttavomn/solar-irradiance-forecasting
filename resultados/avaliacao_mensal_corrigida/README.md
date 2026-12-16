# Corrected monthly evaluation

This directory preserves the monthly protocol used at an earlier stage
of the thesis. At that stage it was the sole approved monthly source.
The [reference monthly evaluation](../avaliacao_mensal_canonica/) later
superseded it for the IEEE and MCSM papers. See the [results index](../README.md)
for the sources used in the multiresolution thesis manuscript.

Keep the earlier `todas_localidades_mensal/` and
`experimentos_redes_avancadas/` directories as historical records.
Do not use them for numerical results or conclusions in a publication.

## Protocol

| Item | Specification |
|---|---|
| Target | Monthly mean GHI in W/m², including all 24 hours of the day |
| Initial feature history | January through December 2019 |
| Training | 48 targets from January 2020 through December 2023 |
| Testing | 12 targets from January through December 2024 |
| Horizon | One month ahead |
| Evaluation | Walk-forward forecasts with a fixed model and an observed value for the previous month |
| Scaling | Continuous target with min–max scaling fitted on the available data through December 2023, including the 2019 input history |
| Features | 12 consecutive lags, means over 3, 6, and 12 months, and a cyclical encoding of the target month |
| Primary baseline | Monthly climatology fitted on 2020–2023 data only |
| Primary metric | MAE in W/m² per site |

Each forecast uses the latest observation available at its origin. The
12 forecasts therefore differ from a recursive forecast for the entire
year issued in December 2023. The analysis is retrospective and exploratory
because the 2024 results had already been examined during development.

MLP, RNN, and LSTM each used seeds 42, 43, and 44. The main forecast is
the mean of those three forecasts. XGBoost and the weighted historical
neighbor method (Vizinhos Históricos Ponderados, VHP) each used a single
deterministic configuration. VHP is a local smoother, distinct from DeepNPTS.

## Main results

| Model | MAE (W/m²) | RMSE (W/m²) | R² | nRMSE (%) |
|---|---:|---:|---:|---:|
| Climatology | 12.071 | 15.320 | 0.931 | 7.640 |
| MLP | 12.832 | 15.757 | 0.908 | 7.738 |
| XGBoost | 13.833 | 17.194 | 0.908 | 8.549 |
| VHP | 15.494 | 18.712 | 0.903 | 9.280 |
| Seasonal naïve | 16.943 | 21.373 | 0.829 | 10.376 |
| Persistence | 35.088 | 42.167 | 0.576 | 20.887 |
| RNN | 43.130 | 50.790 | 0.438 | 25.155 |
| LSTM | 59.079 | 66.939 | 0.077 | 33.483 |

Climatology had the lowest mean MAE. The mean difference between MLP and
climatology was +0.760 W/m² (95% bootstrap CI from −0.737 to 2.378 W/m²,
Holm-adjusted Wilcoxon `p=0.4922`). This comparison was inconclusive.
VHP exceeded climatology's MAE by 3.423 W/m² (95% CI from 1.753 to
5.083 W/m², Holm-adjusted `p=0.0234`). These results do not support a
general claim that a neural network or VHP outperformed climatology.

MLP had the lowest MAE at four sites, climatology at three, XGBoost at
two, and VHP at one (BYD Camaçari). These counts are descriptive. They
do not justify selecting a model retrospectively for each site.

## Audit files

| Path | Contents |
|---|---|
| `metricas_geral.csv` | Metrics on the normalized scale and in physical units |
| `resumo_modelos_mae.csv` | Mean MAE and bootstrap confidence intervals across sites |
| `comparacao_climatologia.csv` | Paired differences, Wilcoxon tests, and Holm adjustment |
| `metricas_por_seed.csv` and `variabilidade_sementes.csv` | Sensitivity to random seeds |
| `protocolo_temporal.csv` | Dates, sample sizes, transformation, and features |
| `previsoes/` | Observations and forecasts for each site |
| `previsoes_seeds/` | Forecasts reproduced from each saved model |
| `manifesto_execucao.json` | Versions, configuration, and SHA-256 hashes of inputs |
| `estatisticas_horarias.csv` | Record of missing raw hourly series |

Only the daily aggregates and their metadata were preserved for this
evaluation. Do not publish intraday statistics from these files.

## Reproduction

Use the environment specified in `requirements.txt`. Run the commands from
the root of a separate working copy because these legacy programs write to
fixed output directories. The module names below reflect the
[repository reorganization](../../documentacao/organizacao/reorganizacao_codigo_20261027.json).

Run the full monthly evaluation with `treinar_todas_localidades.py`.

```bash
python -m codigo_fonte.experimentos.treinar_todas_localidades \
  --frequencia mensal \
  --repeticoes-redes 3 \
  --seed 42 \
  --sem-figuras
```

Use `reavaliar_modelos_salvos.py` to verify that the saved models reproduce
the reported forecasts.

```bash
python -m codigo_fonte.experimentos.reavaliar_modelos_salvos --repeticoes 3 --seed 42
```

To revalidate the results and rebuild the tables from saved forecasts
without refitting, use the consolidation option.

```bash
python -m codigo_fonte.experimentos.treinar_todas_localidades \
  --frequencia mensal \
  --repeticoes-redes 3 \
  --seed 42 \
  --somente-consolidar
```

The original study also referenced
`cadernos_jupyter/04_avaliacao_mensal_corrigida.ipynb`. That notebook is
absent from this checkout.
