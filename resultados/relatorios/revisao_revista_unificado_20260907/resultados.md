# Results audit for the unified paper — 2026-09-07

## Findings

The abstract, Sections 07–09 and the tables in the main paper and supplement agreed with the archived reference forecasts. An independent rerun of the audit passed all **276 checks** across 725,700 validation and test forecast rows, 10,440 site-level metric rows and 1,044 aggregate rows. The largest absolute difference in MAE, RMSE, nRMSE or R² was `3.552713678800501e-14`, below the tolerance of `1e-8`. The audit required no model training.

The review corrected 29 outdated TimesNet MAE values in the hourly and monthly columns of `artigos/revista_unificado/tables/terminal_location_comparison.tex`. A second check covered both architectures and the winner for all 40 site–task combinations. The winners and table layout stayed the same. None of `main.tex`, `main_ieee.tex` or `supplementary_material.tex` included this table, so the correction did not affect the results in those documents.

## Benchmark and paired comparisons

In the full benchmark, **XGBoost** had the lowest cumulative MAE at 24, 48 and 72 hours and at 1, 3 and 14 days. **LSTM** ranked first at 7 days, **DilatedRNN** at 30 days and **climatology** at every monthly checkpoint. The manuscript described these rankings accurately.

The comparison below covers only TimesNet and DilatedRNN at the final horizon of each task. Each entry is the mean of the site-level cumulative MAEs across all ten sites.

| Horizon | TimesNet MAE (W/m²) | DilatedRNN MAE (W/m²) | Lower MAE |
|---|---:|---:|---|
| 72 hours | 52.48 | 52.96 | TimesNet |
| 30 days | 44.08 | 43.85 | DilatedRNN |
| 1 month | 13.89 | 13.01 | DilatedRNN |
| 6 months | 14.46 | 14.37 | DilatedRNN |

- **Rounding.** The one-month reduction in MAE was 6.379256543527569%, reported correctly as 6.38%. The hourly differences (TimesNet minus DilatedRNN) at 24 and 48 hours were calculated before rounding and correctly reported as −1.35 and +0.02 W/m².
- **Metrics.** MAE and RMSE use W/m². The CSV files express nRMSE as a ratio, and the final-horizon table expresses it as a percentage. Each aggregate metric averages the values computed separately for each site.
- **Random seeds.** Daily and monthly runs used 11, 23, 42, 67 and 89. Hourly runs used 42. The manuscript distinguished individual seeds from ensembles. In the paired comparisons at the final horizon, DilatedRNN had lower MAE for 3 of 5 seeds in the daily task and 4 of 5 seeds in each monthly task.
- **Forecast horizons.** The main results are cumulative. The individual leads of 24, 48 and 72 hours all select 23:00. At those exact leads, MAE and RMSE are zero and nRMSE and R² are undefined, as the manuscript explains.
- **Forecast origins and coverage.** The counts for initial training, validation, refitting and testing in `study_design.tex` matched the protocols. The primary monthly task used 48 refit origins per site. The exploratory monthly task used 7 test origins per site. The experimental setup recorded the hourly end date as 2024-12-30.

## Selected cases and seven-day profiles

The gains, deficits, dates, sites and weather variables matched the archived records. The largest gain occurred at GM Factory Zero on 2024-03-31 and the largest deficit at Tesla Gigafactory Texas on 2024-03-28, both at 24 hours. The independent weather event occurred at Hyundai Georgia on 2024-08-05.

The audit reconstructed each seven-day profile directly from hourly forecasts. Taking the first 24 hours from each of seven forecast origins yielded 168 unique targets per site. All published MAEs agreed with the recalculation.

| Site | TimesNet MAE (W/m²) | DilatedRNN MAE (W/m²) |
|---|---:|---:|
| GM Factory Zero | 99.73360268 | 115.06636838 |
| Tesla Gigafactory Texas | 91.90038715 | 89.19018693 |
| Hyundai Georgia | 109.42394245 | 122.97647813 |

The supporting tables `metricas_terminais`, `comparacao_timesnet_dilatedrnn_resumo`, `desempenho_macro`, `variabilidade_sementes`, `configuracao_treinamento` and `caso_*` matched the audited outputs. Every input and output hash matched `revisao_20260907/manifesto_revisao.json`. The published profile images in PNG and SVG were identical to the recorded outputs.

## Audit files and scope

- [Numerical audit](../../artigo_revista_unificado/auditoria_resultados_20260907/auditoria_numerica.json) records all 276 checks. The [same directory](../../artigo_revista_unificado/auditoria_resultados_20260907/) contains the recalculated winners, paired and per-seed comparisons, and variability estimates.
- [Correction log](../../artigo_revista_unificado/auditoria_resultados_20260907/terminal_location_corrections.json) records all 29 original and corrected values. Task codes are `0` for daily, `1` for hourly, `2` for primary monthly and `3` for exploratory monthly.
- The [audit script](../../artigo_revista_unificado/auditoria_topico5_20260906/auditar_resultados.py) ran locally under Python 3.14. Only the output directory changed in memory to preserve the previous audit.

The audit checked consistency among the saved forecasts, aggregation, reported numbers and interpretation. Reconstructing training runs and reviewing the bibliography and pseudocode were separate tasks.

## Additional check of trainable parameter counts

The reviewers instantiated LSTM, TimesNet and DilatedRNN with the frozen configuration and counted trainable parameters without training or inference. All 12 counts checked in `model_capacity.tex` matched the [verification record](../../artigo_revista_unificado/auditoria_resultados_20260907/model_capacity_verification.json).

| Task | LSTM | TimesNet | DilatedRNN |
|---|---:|---:|---:|
| Hourly | 7,512 | 27,009 | 3,096 |
| Daily | 5,790 | 13,725 | 2,382 |
| Primary monthly | 4,601 | 2,758 | 1,889 |
| Exploratory monthly | 4,806 | 2,823 | 1,974 |
