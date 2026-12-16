# Feedback for Thales on quantization and the length of the historical record


> **Completed on 8 October 2026.** Each of the three datasets went through 44 selection runs and 44 final training runs. This completed **264/264 stages** across 132 model–task pairs. All three full audits passed, including independent metric recalculation and reproduction of forecasts from the new checkpoints. The audit of the matched historical datasets also passed. Both PDFs were checked and delivered after visual review. The files retain the audited content.

- [Report for the 2019–2024 dataset (34 pages)](tabela_resultados_ghi_2024.pdf).
- [Report for 1998–2022 and comparison with the matched shorter record (73 pages)](tabela_resultados_ghi_1998_2022.pdf).

The reports cover 11 models across four forecasting tasks. These include hourly and daily forecasts, one-month forecasts, and exploratory six-month forecasts. Separate tables present the unquantized min–max control and the variants with 64, 128, and 256 levels. Each table marks the choices made during validation. Both historical datasets use April 2019 through December 2022 for testing and April 2018 through March 2019 for validation. The longer record starts in January 1998 and the shorter one in April 2014.

## Draft message to accompany both PDFs

> Thales, I finished testing quantization for all 11 models across the four tasks. I kept min–max scaling and compared unquantized inputs with inputs quantized to 64, 128, and 256 levels. Both PDFs have separate tables for each level.
>
> On the 2019–2024 dataset, the variants selected during validation had lower test MAE than the unquantized control in 13 model–task pairs and higher MAE in 21. Validation selected the unquantized control in the other 10. There was no consistent improvement. Among the selected quantized variants, ARIMA showed the largest reduction, 2.63% for six-month forecasts.
>
> I also finished the 1998–2022 analysis and compared it with a shorter record starting in April 2014, keeping the same validation and test dates. For the unquantized controls, the longer record yielded lower MAE in 34 of the 44 model–task pairs, higher MAE in 2, and almost no difference in 8. The historical report also breaks down the results by quantization level.
>
> These results are descriptive. I did not test for statistical significance. The comparison helps assess how much the length of the historical record matters, but it cannot establish a climatic cause or fully replicate Luís’s study, which used different sites and a different protocol.

The full results are available in the summaries for the [original dataset](../resultados/relatorios/quantizacao_todos_modelos_20260929/feedback_resultados_atual.md) and the [matched historical datasets](../resultados/relatorios/quantizacao_todos_modelos_20260929/feedback_resultados_historicos.md). The historical comparison treats absolute MAE differences of at most 0.0000001 W/m² as numerical ties. The message above was drafted locally and has not been sent.

## Archived progress reports

The completion report dated 8 October supersedes the entries below. They document earlier stages of the project, including the original analysis of TimesNet alone.

---

> **Progress dashboard.** The [local monitor](http://127.0.0.1:8767) refreshes every 10 seconds. It displays progress bars for each stage, active models, and estimated completion time ranges. Each estimate specifies which training runs it covers. An estimate for the entire study still depends on measurements from later stages. After restarting the computer, open `Abrir painel de progresso.cmd` in the project folder to start the monitor. This shortcut opens only the dashboard. Resume training separately.

> **4 October at 19:33.** The 2019–2024 runs and the 34-page PDF are complete and intact. The longer historical dataset has completed **44/44 selection runs and 6/44 final training runs**. After Windows restarted at 18:14, we verified 574 intact final training caches and resumed only the historical runs. The active queue rechecks the frozen selections before continuing the refits, keeping the previously selected levels. Overall progress stands at **138/264 selection and refit stages (52.3%)**. This percentage measures completed stages only. It gives no estimate of elapsed time or progress on the PDFs. The matched shorter record, final audits, and historical PDF are still pending. [Run log](../resultados/relatorios/quantizacao_todos_modelos_20260929/CONTINUACAO.md).

> **3 October at 11:01.** The 2019–2024 runs are complete and audited. The 34-page PDF has been delivered and remains intact. Computer restarts on 2 October interrupted the historical runs. Checks on the longer record found **7/44 completed selection runs and 97 intact final training caches**. Refits for that dataset and runs for the matched shorter record are still pending. We resumed only the historical runs. All 70 source files passed verification. The new queue is rechecking the caches before continuing training, with no reported failures. We preserved eight partial checkpoints for hourly ARIMA with 256 levels before resuming. The full study and historical PDF are still pending. [Run log](../resultados/relatorios/quantizacao_todos_modelos_20260929/CONTINUACAO.md).

> **2 October at 05:19.** The current dataset is complete, with **44/44 selection runs and 44/44 final training runs**. The full audit passed. The [updated 34-page PDF](tabela_resultados_ghi_2024.pdf) was delivered after a visual review of every page. The tables cover all 11 models by quantization level across the four tasks. Training continues on the longer historical dataset (6/44 selection runs, 0/44 refits). The matched shorter dataset is still pending (0/44 selection runs, 0/44 refits). The full study and historical PDF are unfinished. [Run log](../resultados/relatorios/quantizacao_todos_modelos_20260929/CONTINUACAO.md).

> **30 September 2026.** The results below come from the earlier **TimesNet** study. Training is underway to extend the analysis to all 11 models at 64, 128, and 256 levels across the four tasks. Data collection and auditing for 1998–2022 are complete. Historical training runs will begin once the current dataset is complete. The overall summary and new PDFs are still pending. [Progress on the extended study](QUANTIZACAO_TODOS_MODELOS.en.md).

## Earlier feedback on all models for 2019–2024

All 44 model–task pairs passed the full audit. The audit independently recalculated all 1,056 rows of validation and test metrics and reproduced forecasts from the new checkpoints. This extension reused the four previously audited TimesNet tasks and completed the 40 pairs for the other models. The PDF has a separate table for each quantization level and the unquantized control. It marks the variants selected during validation.

> Good morning, Thales. I finished testing all models on the 2019–2024 dataset. I kept min–max scaling and compared 64, 128, and 256 levels. The updated PDF has separate tables for each level.
>
> Compared with the unquantized control, the validation choices gave lower test MAE for 13 model–task pairs and higher MAE for 21. Validation retained the unquantized option in the other 10. I found no consistent improvement. Among the selected quantized variants, ARIMA had the largest reduction, 2.63% for six-month forecasts. These are descriptive results. I did not test for statistical significance.
>
> Training on the 1998–2022 dataset and the comparison with the shorter record are still underway. I’ll send those results once the runs are complete.

The [full audited summary](../resultados/relatorios/quantizacao_todos_modelos_20260929/feedback_resultados_atual.md) lists all 44 pairs, their MAEs, and the differences from the controls. For hourly XGBoost, the control was refitted from scratch and audited. The discrepancy with the earlier run remains documented and unexplained. The analysis does not attribute differences between environments or earlier controls to quantization.

The remaining entries describe the earlier TimesNet analysis alone. The findings apply only to TimesNet and do not cover all 11 models.

## Original note on the length of the historical record

The project uses data from 2019–2024. During model selection, training uses observations before 2023 and validation uses 2023. Final training then uses data through 2023, with 2024 reserved for testing. The earliest observations also provide context for the input windows.

In the earlier TimesNet analysis, the available data determined this date range. Data collection and auditing for 1998–2022 followed later, and training on the extended dataset was underway at the time of this note. We found no technical reason for TimesNet to start in 2019. At monthly resolution, six years provide about 72 values per site before allocating observations to training, validation, testing, and input history.

Luís’s paper, shared as `1692342.pdf`, covers 1998–2022, a total of 25 years, for 16 stadiums. It uses a chronological 85%/15% split. Our dataset covers ten different sites. The paper reports an average MAE of 12.76 W/m² and describes min–max scaling. It does not specify whether the authors used quantization or how many levels they used. The PDF also provides insufficient detail to confirm a direct 60-month forecast.

A short historical record may limit how well a model learns year-to-year variation. At the time of this note, that hypothesis remained untested. Training for more epochs or quantizing the inputs adds no years of observations. Assessing the effect of record length requires checking the coverage and compatibility of earlier data, extending the dataset, and designing a separate experiment. Matching the time periods alone would still leave differences in sites and protocols. Without this experiment, we cannot attribute the MAE difference to record length or guarantee that a longer record would improve performance.

## Completion of all four TimesNet tasks

The hourly (up to 72 hours) and daily (up to 30 days) quantization runs are complete, complementing the one-month and six-month runs. The [independent audit](../resultados/relatorios/quantizacao_timesnet_quatro_casos_20260927/auditoria_quantizacao_resolucoes.json) verified 48 of 48 new hourly and daily checkpoints. Each reproduced its forecasts exactly on CUDA, even with the targets replaced by NaN. The audit checked 788 existing files and confirmed that the historical results were intact. The only authorized change to that set was the PDF update. The [original six-page version](../resultados/relatorios/quantizacao_timesnet_quatro_casos_20260927/fonte_6_paginas.pdf) remains available as a backup. The [updated eight-page report](tabela_resultados_ghi_2024.pdf) was delivered after a visual review.

Each task compared unquantized inputs with inputs quantized to 64, 128, and 256 levels. All variants retained min–max scaling and the previously selected standard TimesNet configurations. Only X was quantized, after min–max scaling, during both training and inference. Targets, weights, and predictions remained continuous. Epoch counts were selected again on the 2023 validation set.

The hourly task retained a single seed, 42. The daily and monthly tasks used five seeds (11/23/42/67/89) and averaged raw predictions before applying a zero floor. The hourly task also retained the solar elevation mask during postprocessing. The hourly and daily controls reproduced earlier forecasts exactly, with a maximum difference of zero on both the validation and test sets.

Validation on 2023 data determined the quantization levels before the new refits and the 2024 evaluation. This comparison uses the 2019–2024 dataset. The longer historical record was the subject of a later investigation.

## Quantization results

The table reports macro-MAE in W/m² on the 2024 test set across all forecast steps up to the full horizon for each task.

| Task | Unquantized | 64 levels | 128 levels | 256 levels | 2023 validation selection |
|---|---:|---:|---:|---:|---|
| Hourly — 72 hours | 47.9144620 | 47.9255831 | 47.9044259 | 47.9178679 | 256 levels |
| Daily — 30 days | 42.1707689 | 42.1655261 | 42.1674680 | 42.1742573 | 64 levels |
| Monthly — 1 month | 13.8561432 | 13.7922178 | 13.9435512 | 13.9215176 | 256 levels |
| Monthly — 6 months | 14.1974734 | 14.0761808 | 14.2175925 | 14.2058211 | 128 levels |

The extra decimal places make small differences visible without implying statistical precision. The differences below use the full-precision values from the source files.

| Task | Change in 2024 test MAE for the 2023 selection | Lowest observed MAE in 2024 (W/m²) | Reduction vs. control at the observed minimum |
|---|---:|---|---:|
| Hourly | +0.0034058 W/m² (+0.00711%) | 47.9044259 (128 levels) | 0.0100361 W/m² (0.02095%) |
| Daily | −0.0052427 W/m² (−0.01243%) | 42.1655261 (64 levels) | 0.0052427 W/m² (0.01243%) |
| Monthly (1 month) | +0.0653744 W/m² (+0.47181%) | 13.7922178 (64 levels) | 0.0639254 W/m² (0.46135%) |
| Monthly (6 months) | +0.0201191 W/m² (+0.14171%) | 14.0761808 (64 levels) | 0.1212926 W/m² (0.85433%) |

A positive change means the error increased. The lowest observed test MAE is descriptive and does not override the 2023 selection. Only the daily task had the same best variant in validation and testing. For the other three tasks, the selected variant performed slightly worse than the control in 2024.

Quantization had little effect on hourly and daily forecasts. Even the best monthly variants identified retrospectively reduced MAE by less than 1%. Improvements on the validation set did not consistently carry over to the test set. The study did not test for statistical significance. These results do not establish that quantization removed noise or that the short historical record caused the differences.

## Clipping and other limitations

Quantized inputs are clipped to `[0, 1]`. The unquantized control preserves values outside this range. The comparison therefore includes the effects of both rounding and clipping. The number of clipped input positions was identical across the three quantization settings.

| Task | Clipped inputs during validation | Clipped inputs during testing |
|---|---:|---:|
| Hourly | 14/1,219,680 (0.001148%) | 14/1,219,680 (0.001148%) |
| Daily | 0/1,226,400 | 328/1,230,050 (0.026666%) |
| Monthly (1 month) | 24/1,440 (1.666667%) | 0/1,440 |
| Monthly (6 months) | 9/840 (1.071429%) | 0/840 |

Diagnostics showed no clipping during initial training or refitting for any of the four tasks. The counts refer to positions in overlapping windows, so they include repeated observations. Without an additional variant that applies only clipping, the evaluation cannot fully separate its effects from those of rounding.

The 2024 results had already been examined before these experiments, making this a retrospective analysis. Luís’s paper uses different sites and protocols, so its MAE does not provide a benchmark under identical conditions. The paper neither documents quantization nor confirms a direct 60-month forecast horizon.

## Earlier draft message about TimesNet (unsent)

> Thales, I finished the TimesNet quantization tests for all four tasks. I kept min–max scaling and tested 64, 128, and 256 levels. Overall, MAE changed very little.
>
> On the 2024 test set, the lowest hourly MAE came from 128 levels, down from 47.9145 to 47.9044. For daily forecasts, 64 levels gave the lowest MAE, down from 42.1708 to 42.1655. For monthly forecasts, 64 levels also gave the lowest errors, 13.7922 at one month and 14.0762 at six months, reductions of 0.46% and 0.85%, respectively.
>
> Those are the best results observed on the test set. I selected the levels using the 2023 validation set. Only the daily selection also performed best in 2024. For the other three tasks, the selected configuration performed slightly worse than the unquantized control. I found no consistent improvement.
>
> I also checked the date ranges. Our dataset covers 2019 to 2024, with 2024 reserved for testing. Luís’s paper covers 1998–2022. That difference is worth investigating, but the sites and the data split also differ. We can’t yet say whether the shorter record explains the difference in MAE.

## Local references

- Luís’s paper, `Downloads/1692342.pdf`, pages 2–4 (methods, data, and metrics).
- Earlier optimization without quantization in `documentacao/OTIMIZACAO_TIMESNET_QUATRO_CASOS.md`.
- Monthly quantization results in `documentacao/QUANTIZACAO_TIMESNET_MENSAL.md`.
- Default collection period in `codigo_fonte/coleta_e_preparacao/coletar_dados_horarios_nsrdb.py`.
- [Hourly and daily protocol and results](QUANTIZACAO_TIMESNET_HORARIO_DIARIO.md).
- [Hourly comparison](../resultados/quantizacao_timesnet_resolucoes_20260927/hourly_72_extension/comparacao.csv).
- [Daily comparison](../resultados/quantizacao_timesnet_resolucoes_20260927/daily_30/comparacao.csv).
- [One-month comparison](../resultados/quantizacao_timesnet_mensal_20260923/monthly_1/comparacao.csv).
- [Six-month comparison](../resultados/quantizacao_timesnet_mensal_20260923/monthly_6/comparacao.csv).
- Each results directory above stores rankings, epoch counts, and selections in `selecao_congelada.json`. The diagnostic files are `variantes/q64/diagnostico_selecao.json` and `diagnostico_refit.json`, with corresponding files under `q128` and `q256`.
