# Reference monthly evaluation

This directory records the **completed run of July 19, 2026** for the
global monthly mean GHI forecasting protocol. It supplies the numerical
results for the earlier IEEE and MCSM papers. For other studies, see the
[thesis results index](../README.md).

The [run status](status_execucao.json) records completion and the following
fields under `detalhes`.

```text
etapa: concluido
detalhes.protocolo_canonico: true
detalhes.fonte_artigos_atuais: true
detalhes.modelo_menor_macro_mae: Climatologia
```

Preserve the CSVs, models, samples, and JSON files exactly as generated.
The [run manifest](manifesto_execucao.json) records versions, hardware,
and SHA-256 hashes of the files used in the experiment. Write a reproduction
to a separate directory and compare it with these artifacts.

## Recorded protocol

- The dataset comprises ten related site series from the NSRDB GOES
  Aggregated PSM v4 product. The evaluation aggregates the preserved
  daily means for 2019–2024 by calendar month.
- The target is monthly mean global horizontal irradiance (GHI) in W/m².
  It measures irradiance, distinct from energy or photovoltaic generation.
- Each site contributes a 12-month input window, 48 training targets in
  2020–2023, and 12 test origins in 2024.
- The retrospective walk-forward evaluation predicts one month ahead
  with a model held fixed throughout the test period.
- Min–max scaling, clipping, and uniform quantization at 128 levels
  were configured without access to test targets.
- The global models trained across sites were XGBoost, MLP, RNN, LSTM,
  DilatedRNN, DeepAR, and DeepNPTS. The baselines were persistence,
  seasonal naïve, and monthly climatology.
- Each learned model used seeds 11, 23, 42, 67, and 89.
- DeepAR and DeepNPTS each generated 500 samples per seed and origin.
  The median of the 2,500 pooled samples gives the point forecast.
- The primary metric was macro-MAE, the unweighted mean of the ten
  site-level MAEs.

## DeepNPTS implementation

The experiment used the official discrete `DeepNPTSEstimator` from GluonTS
0.16.2. It trains across sites, places a distribution over values in the
input window, and uses the normalized ranked probability score (RPS).

A local fix registers the categorical embeddings as a `torch.nn.ModuleList`
so that the optimizer can update them and `state_dict` can persist them.
The architecture, forward pass, discrete distribution, and normalized RPS
remain unchanged. The manifest lists the patched file and its hash under
`solar_forecasting/registered_deepnpts_networks.py`. The [current implementation](../../solar_forecasting/models/probabilistic/registered_deepnpts_networks.py)
is under `solar_forecasting/models/probabilistic/`.

For this protocol, the run superseded the
[earlier run with unregistered embeddings](../legacy_monthly_evaluation_without_embeddings/)
and the [earlier monthly evaluation](../corrected_monthly_evaluation/),
which evaluated the weighted historical neighbor smoother (VHP) in place
of DeepNPTS.

## Ranking by macro-MAE

| Rank | Model | MAE (W/m²) | RMSE (W/m²) | Mean R² | nRMSE (%) |
|---:|---|---:|---:|---:|---:|
| 1 | Climatology | 12.071 | 15.320 | 0.931 | 7.640 |
| 2 | LSTM | 12.222 | 15.057 | 0.919 | 7.393 |
| 3 | RNN | 12.554 | 15.591 | 0.910 | 7.701 |
| 4 | DilatedRNN | 13.422 | 16.198 | 0.898 | 7.930 |
| 5 | DeepAR | 14.182 | 17.936 | 0.892 | 8.779 |
| 6 | XGBoost | 14.573 | 17.930 | 0.892 | 8.778 |
| 7 | MLP | 16.059 | 19.769 | 0.875 | 9.697 |
| 8 | Seasonal naïve | 16.943 | 21.373 | 0.829 | 10.376 |
| 9 | DeepNPTS | 17.701 | 22.808 | 0.847 | 11.330 |
| 10 | Persistence | 35.088 | 42.167 | 0.576 | 20.887 |

For DeepNPTS, the standard deviation of MAE across five seeds was
9.223 W/m². Its mean paired MAE difference from climatology was
+5.630 W/m² (95% CI [3.762, 7.546], Holm-adjusted `p=0.0176`).
DeepNPTS did not achieve the lowest MAE at any site.

## Probabilistic forecasts

| Model | CRPS (W/m²) | PICP 90% (%) | MPIW (W/m²) |
|---|---:|---:|---:|
| DeepAR | 10.830 | 61.67 | 35.496 |
| DeepNPTS | 15.904 | 90.83 | 145.556 |

DeepNPTS achieved coverage close to the nominal level, but its prediction
intervals were much wider than those of DeepAR.

## Files and directories

| Path | Contents |
|---|---|
| `status_execucao.json` | Final status and lowest macro-MAE |
| `configuracao_execucao.json` | Seeds, epoch counts, batch sizes, input window, and quantization |
| `contrato_retomada.json` | Checks that prevent resuming with incompatible code or configuration |
| `manifesto_execucao.json` | Environment, hardware, metadata, and input hashes |
| `auditoria_dados.csv` | Series coverage, gaps, duplicates, sign checks, and metadata |
| `hiperparametros_executados.csv` | Effective model complexity by model and seed |
| `previsoes_por_modelo_seed.csv` | Individual forecasts for each of the five seeds |
| `previsoes_consolidadas.csv` | Final forecasts used to compute the metrics |
| `metricas_por_localidade_seed.csv` | Point forecast metrics by seed and site |
| `metricas_por_localidade.csv` | Consolidated point forecast metrics by site |
| `metricas_medias_modelos.csv` | Final ranking by macro-averaged metrics |
| `intervalos_bootstrap_mae.csv` | 95% bootstrap confidence intervals across sites |
| `comparacoes_mae_climatologia.csv` | Paired differences, Wilcoxon tests, and Holm adjustment |
| `vencedores_por_localidade.csv` | Lowest observed MAE at each site |
| `amostras_probabilisticas.npz` | DeepAR and DeepNPTS samples |
| `metricas_probabilisticas_*.csv` | Overall and site-level CRPS, PICP, and MPIW |
| `models/` | Saved models and metadata by architecture and seed |
| `figures/` | PNG and PDF figures derived from the run |

## Reproduction

Install the dependencies in `requirements.txt` and run the tests. From the
repository root, start a full run with a new output directory. The module
below replaces the original `executar_avaliacao_mensal_canonica.py` script.

```bash
python -m solar_forecasting.experiments.reference_monthly_experiment \
  --confirmar-execucao-longa \
  --modo completa \
  --sementes 11,23,42,67,89 \
  --saida results/avaliacao_mensal_canonica_reproducao
```

To resume an interrupted run, append `--retomar` and keep the code,
dependencies, configuration, and data files unchanged. The run contract
rejects incompatible attempts to resume. Use `smoke` mode only to check
the pipeline. Its outputs cannot serve as scientific evidence.

To regenerate figures in the new output directory, use the current module
for `generate_reference_evaluation_figures.py`.

```bash
python -m solar_forecasting.reporting.generate_reference_evaluation_figures \
  --resultados results/avaliacao_mensal_canonica_reproducao
```

The original monthly figures belong to `results/canonical_monthly_evaluation`.
The IEEE and MCSM manuscripts retain only the figures each paper uses in
`papers/ieee/figures/` and `papers/mcsm/figures/`, respectively.

## Limits of interpretation

- Only six years of records were available, with four annual cycles of
  training targets and one test year.
- The 2024 test window was inspected during development, making the
  analysis retrospective and exploratory.
- The ten sites were not randomly sampled across climates and may be
  spatially dependent.
- The NSRDB provides modeled estimates. The raw hourly responses for
  this evaluation and ground measurements at the factories are
  unavailable in this repository.
- A monthly mean does not capture intraday extremes, monthly irradiation,
  or photovoltaic energy production.
- The evaluation used no exogenous weather variables.
- DeepNPTS varied substantially across seeds. Its performance here should
  not be generalized to other datasets or configurations.
