# Numerical audit of Section 5 — September 6, 2026

The archived predictions reproduced the reported metrics. The review identified two rounding errors in the differences and several statements that needed correction.

An independent script recalculated 725,700 validation and test forecast rows, 10,440 site-level metric rows and 1,044 aggregate rows. All 276 checks passed. The script imported neither the experiment module nor the manuscript generator. The largest absolute difference across MAE, RMSE, nRMSE and R² was 3.55e-14, within the tolerance of 1e-8.

The audit used `resultados/avaliacao_multirresolucao_corrigida_v2/`, the derived files in `resultados/artigo_revista_unificado/artefatos_resultados_corrigidos_FINAL/` and the paper tables available on the audit date. The full inputs remain local. The audit verified the contracts, manifests, forecasts, metrics and 33 derived files. All four contract digests matched. These digests cover canonical JSON after excluding the `sha256_contrato` field. Hashing the raw file bytes produces a different value.

## TimesNet and DilatedRNN by cumulative horizon

The comparison uses macro-MAE within each task and horizon. Negative differences favor TimesNet. Positive differences favor DilatedRNN. Combining absolute errors across resolutions would impose an arbitrary weighting.

| Task | Horizon | Winner | Delta TimesNet − DilatedRNN (W/m²) | Sites TimesNet / DilatedRNN |
|---|---:|---|---:|---:|
| daily_30 | 1 | TimesNet | -0.074795 | 5 / 5 |
| daily_30 | 3 | TimesNet | -0.172237 | 5 / 5 |
| daily_30 | 7 | TimesNet | -0.127772 | 6 / 4 |
| daily_30 | 14 | TimesNet | -0.020002 | 6 / 4 |
| daily_30 | 30 | DilatedRNN | +0.225602 | 4 / 6 |
| hourly_72_extension | 24 | TimesNet | -1.346819 | 7 / 3 |
| hourly_72_extension | 48 | DilatedRNN | +0.015366 | 4 / 6 |
| hourly_72_extension | 72 | TimesNet | -0.478312 | 4 / 6 |
| monthly_1 | 1 | DilatedRNN | +0.886176 | 4 / 6 |
| monthly_6 | 1 | TimesNet | -0.027861 | 4 / 6 |
| monthly_6 | 3 | DilatedRNN | +0.163408 | 6 / 4 |
| monthly_6 | 6 | DilatedRNN | +0.089007 | 3 / 7 |

At the full horizon, DilatedRNN had the lower MAE at 30 days, one month and six months. TimesNet led at 72 hours. The three wins are a descriptive count. An overall ranking would require a predefined criterion or operational cost function.

| Full horizon | Seeds won by TimesNet | Seeds won by DilatedRNN |
|---|---|---|
| daily_30 (30) | 11, 89 | 23, 42, 67 |
| monthly_1 (1) | 42 | 11, 23, 67, 89 |
| monthly_6 (6) | 11 | 23, 42, 67, 89 |
| hourly_72_extension (72) | 42 | — |

## Corrections to the submitted draft

- Across the full benchmark, XGBoost led at 1, 3 and 14 days. LSTM led at 7 days (43.694639 W/m²) and DilatedRNN at 30 days (43.852006 W/m²). XGBoost led at all three hourly horizons. Climatology led at every monthly horizon.
- Subtract full-precision values before rounding. The 24-hour advantage of TimesNet was 1.346819 W/m², which rounds to 1.35. The 48-hour advantage of DilatedRNN was 0.015366 W/m², which rounds to 0.02. The draft reported 1.34 and 0.01.
- At 72 hours the mean favored TimesNet although DilatedRNN led at six of ten sites. At the three-month prefix of the six-month task the mean favored DilatedRNN although TimesNet led at six sites. Site counts and error magnitudes answer different questions.
- DilatedRNN led in 3/5 daily seeds and 4/5 seeds in each monthly task at the full horizon. The hourly run used only seed 42, which cannot measure variation across initializations.
- Exact hourly leads 24, 48 and 72 fall at night. Each model has zero MAE and RMSE at those exact leads. nRMSE and R² are undefined. Hourly performance statements refer to cumulative horizons.

## Case studies and limitations

The audit recalculated 28,070 comparisons across sites, origins and horizons. The largest 24-hour gain for TimesNet occurred at GM Factory Zero on March 31, 2024 (MAE 45.429023 vs. 109.902271 W/m², difference 64.473248). Its largest deficit occurred at Tesla Gigafactory Texas on March 28, 2024 (150.016122 vs. 73.915241 W/m², difference 76.100881).

The archived NASA POWER CSV confirmed the annotations. Cloud cover and precipitation were 99.64% and 0.80 mm in the first case and 2.14% and 0.06 mm in the second. The independent Hyundai Metaplant Georgia example on August 5, 2024 also matched (82.66 mm and 99.47% cloud cover).

Checks covered unique forecast keys, all ten sites, validation and test years, complete lead sequences, forecast origin counts, finite nonnegative predictions and ensemble membership. The audit assessed consistency among predictions, summaries and derived files. It involved no retraining and provides no evidence that the weather data came from on-site stations.

## Audit files

- `auditar_resultados.py` runs the independent audit from the project root with Python, NumPy and pandas.
- `auditoria_numerica.json` records checks by task.
- `comparacao_pareada_recalculada.csv` reports cumulative and exact leads, differences and site wins.
- `comparacao_por_semente.csv` compares seeds by horizon.
- `variabilidade_recalculada.csv` reports the mean, sample standard deviation and extremes across seeds.
- `vencedores_recalculados.csv` identifies the best method in the full benchmark by cumulative horizon.

## Final table checks

All 276 checks passed again after the layout revision. For `desempenho_macro.tex` the audit verified all 12 cumulative rows, task and horizon keys, headers, ordering of the seven models, MAE values, missing entries and seed counts. Changes to typography, horizon units, captions and LaTeX environments still require full numerical checks.

The 12 rows of `vencedores_por_horizonte.tex` matched the recalculated MAEs for TimesNet and DilatedRNN, full-precision differences, winners and boldface emphasis. The signed differences at 24 and 48 hours are −1.35 and +0.02 W/m², respectively.
