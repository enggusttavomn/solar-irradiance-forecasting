# TimesNet optimization across four GHI forecasting tasks

The September 23, 2026 revision of `tabela_resultados_ghi_2024.pdf`
compares the original and tuned TimesNet configurations across four tasks.
The revised thesis report excludes the hybrid model that combined
TimesNet with climatology. Climatology remains an independent baseline,
as in the original benchmark.

## 2024 test results

The table reports macro-MAE in W/m² across the full forecast horizon
for each task. Each score is the mean of the ten site-level MAEs.

| Task and horizon | Original TimesNet | Optimized TimesNet | MAE reduction |
|---|---:|---:|---:|
| Hourly, 72 h | 52.48 | 47.91 | 8.70% |
| Daily, 30 days | 44.08 | 42.17 | 4.33% |
| Monthly, 1 month | 13.89 | 13.86 | 0.25% |
| Monthly, 6 months | 14.46 | 14.20 | 1.80% |

The monthly gains were small. Climatology alone still achieved lower
full-horizon MAEs of 12.57 and 13.03 W/m² for the one- and six-month tasks,
respectively. Both monthly TimesNet scores remained above 13 W/m².

The search prioritized MAE, and some other metrics worsened. For daily
forecasts, RMSE rose from 55.16 to 56.02 W/m² and MSE from 3143.38 to
3247.65 (W/m²)². The PDF reports the other metrics and intermediate horizons.

[metricas_tabela.csv](../resultados/relatorios/tabela_resultados_ghi_pura_20260923/metricas_tabela.csv)
contains the unrounded values. The
[consolidated comparison](../resultados/relatorios/correcao_timesnet_pura_20260923/comparacao_final.json)
covers all four full horizons.

## Changes to the comparison

The revision retained the completed hourly and daily runs. For both monthly
tasks, it used the direct TimesNet forecasts from
`busca_timesnet_mensal_20260920`, with candidate selection based on 2023
validation data. A second check of the forecasts and checkpoints confirmed
that the comparison could be corrected without retraining.

The default monthly grid now contains only candidates that predict GHI
directly. The PDF generator rejects monthly searches that use a residual
target or combine the forecasts with climatology. The V2 hybrid search
artifacts remain in the archive and are excluded from the revised main
results. The previous PDF and documentation are in
[antes_correcao](../resultados/relatorios/correcao_timesnet_pura_20260923/antes_correcao/).

## Selected configurations

| Task | Loss | Input window | Model dimension | Learning rate | Batch size | Seeds |
|---|---|---|---:|---:|---:|---|
| Hourly | MAE | 336 hours | 16 | 0.0003 | 64 | 42 |
| Daily | Huber | 365 days | 8 | 0.001 | 128 | 11, 23, 42, 67, 89 |
| Monthly, 1 month | MAE | 12 months | 16 | 0.0003 | 32 | 11, 23, 42, 67, 89 |
| Monthly, 6 months | Huber | 12 months | 8 | 0.001 | 32 | 11, 23, 42, 67, 89 |

Selection used 2023 macro-MAE in physical units after inverse scaling and
postprocessing. The original configuration used normalized MSE for epoch
selection. Since both the selection criterion and the hyperparameters
changed, the gains cannot be attributed to any single change.

The search selected the following epoch counts for each task, in the seed
order shown above.

| Task | Epochs per seed |
|---|---|
| Hourly | 30 |
| Daily | 7, 6, 7, 7, 7 |
| Monthly, one month | 64, 45, 60, 65, 94 |
| Monthly, six months | 77, 20, 30, 52, 36 |

The hourly run reached the operational limit of 30 epochs and may not
have converged.

## Protocol and limitations

Each site had its own min–max scaler, fitted on observations before 2023
during selection and before 2024 during final training. Inputs were
unquantized and network outputs were continuous. For the daily and monthly
tasks, the forecast was the mean of five runs of the same TimesNet
configuration with different seeds. Climatology made no contribution to
that mean.

After selection on the 2023 validation set, each network was reinitialized
and trained on data through 2023 for its selected number of epochs. Final
evaluation used the same sites, forecast origins, and observations as the
2024 benchmark. Negative forecasts were set to zero. Hourly forecasts also
used the original solar elevation mask. The metrics include nighttime
observations.

The hourly and daily grids included the original configuration, candidates
with MAE and Huber losses, a model dimension of 16 with a learning rate of
0.0003, and shorter input windows of 168 hours or 182 days. The monthly
grid considered MSE, MAE, and Huber losses, learning rates of 0.001 and
0.0003, model dimensions of 8 and 16, one or two blocks, and windows of
12 and 24 months. The available records were too short for the 36-month
window. Changing the monthly window length also changes the number of
training examples, so this search cannot isolate the effect of window length.

Each metric is calculated per site and averaged across the ten sites.
MSE and RMSE are averaged separately. Intermediate horizons are cumulative.
Selection at the full horizon does not guarantee improvements at every
intermediate horizon.

The six-month task has seven test origins per site with overlapping targets.
It cannot be interpreted as a five-year forecast. The one-month task has
twelve origins and differs from the first lead of the six-month task.

The observed 2024 results motivated the optimization. Although internal
selection used 2023, the 2024 evaluation is retrospective and needs
confirmation on another period. The study used the existing 2019–2024
records and did not assess year-to-year variability. These results do
not establish superiority over the method in Luís's paper.

## Reproduction and audit

From the project root, run the following commands with
`.venv-baselines-gpu-20260912/Scripts/python.exe`.

```powershell
python resultados/relatorios/correcao_timesnet_pura_20260923/auditar_mensal_v1_pura.py
python -m codigo_fonte.analises_e_relatorios.gerar_tabela_resultados_ghi_otimizada --somente-validar
python -m codigo_fonte.analises_e_relatorios.gerar_tabela_resultados_ghi_otimizada
```

The hourly and daily runs are in `resultados/busca_timesnet_resolucoes_20260922`.
The direct monthly forecasts are in `resultados/busca_timesnet_mensal_20260920`.
The hourly and daily audit is in
`resultados/relatorios/otimizacao_timesnet_quatro_casos_20260922/auditoria_resolucoes.json`.
That earlier report also references the monthly hybrid model, which the
revision excluded. See the
[revised monthly audit](../resultados/relatorios/correcao_timesnet_pura_20260923/auditoria_mensal_v1_pura.json)
for the direct forecasts.

The checks in `resultados/relatorios/tabela_resultados_ghi_pura_20260923`
cover the PDF, its numerical values, hashes, and page renderings. The
original run contracts remain intact. Use a new search directory whenever
the code, configuration, or data change. Never alter hashes to force a
run to resume. For reproducible inference, preserve the device, batch size,
and batch order because TimesNet selects frequencies from each batch.

The [consolidated audit](../resultados/relatorios/correcao_timesnet_pura_20260923/auditoria_quatro_casos_puros.json)
covers only the four direct forecasting tasks and checks 328 artifacts.
All 81 tests covering the monthly search, checkpoints, locks, and table
generation passed.

One provenance issue remains. The reference monthly run contracts differ
from their earlier manifests, although the forecasts, checkpoints, and
54 other files for each task remain intact. The audit recorded the
discrepancy without modifying the contracts. It also checked the consolidated
benchmark forecasts against the reference forecasts. All ten monthly
checkpoints from the direct TimesNet search reproduced their forecasts
exactly on the CPU.
