# Evaluation protocol and provenance

Within each task, all five models use the same input precision, forecast
origins, and targets. The control uses unquantized inputs (`sem_quantizacao`).
The sensitivity analysis uses 64, 128, or 256 uniformly spaced levels
(`q64`, `q128`, and `q256`). Quantization applies only to the inputs. The
targets retain their original precision.

| Task | Neural network input window | Cumulative horizons | Test origins per site |
|---|---:|---|---:|
| `hourly_72_extension` | 336 hours | 24, 48, and 72 hours | 363 |
| `daily_30` | 365 days | 1, 3, 7, 14, and 30 days | 337 |
| `monthly_1` | 12 months | 1 month | 12 |
| `monthly_6` | 12 months | 1, 3, and 6 months | 7 |

The one-month forecast and the first step of the six-month forecast belong
to separate tasks. The [task configurations](tarefas.json) record dates,
input windows, random seeds, trainable parameter counts, and epoch counts
selected for the control. The networks receive past GHI and the site ID.

## Model selection and testing

1. **Initial training and validation.** Initial training uses targets through
   December 2022. The 2023 validation set determines the epoch count for each
   run. TimesNet minimizes macro-MAE in W/m². Transformer and LSTM minimize
   normalized MSE.
2. **Final fit.** Each network starts again with the same seed and trains for
   the selected number of epochs on data through December 2023. The
   [scaling files](escalas/) record the bounds and observation counts at
   each site. The exclusive cutoffs are January 1, 2023 for model selection
   and January 1, 2024 for the final fit.
3. **Test.** Weights and scales stay fixed throughout 2024. The hourly task
   uses seed 42. The daily and monthly tasks average the forecasts from seeds
   11, 23, 42, 67, and 89. Post-processing clips negative forecasts to zero
   and sets nighttime forecasts to zero in the hourly task.
4. **Comparison.** Cumulative MAE includes every step through the specified
   horizon. The percentage reduction is `100 × (1 − model MAE / comparator MAE)`.
   The [results summary](../resultados/resumo.md) distinguishes the runner-up
   from the best deterministic baseline.

Preliminary 2024 results informed further tuning of TimesNet. The comparison
therefore describes the configurations evaluated retrospectively. The six-month
task has only seven forecast origins per site, so its results are exploratory.

Table 10 uses an earlier protocol. Both training histories, one spanning five
years and the other 21 years and three months, share a test period from
April 2019 through December 2022. The main study uses that period for training.

## Source records

| Material | Provenance |
|---|---|
| Time series, external data, and scientific code | The copies match the archive transfer inventory dated November 12, 2026. The [43 original modules](../codigo_fonte/) retain their original line endings. |
| Comparison metrics | The September 29, 2026 quantization audit uses the `atual` regime. The [source index](../dados/evidencias/origens.csv) maps each combination to the file that supplied its site-level metrics. |
| Five-model selection | The two metrics tables in [resultados/](../resultados/) reproduce `metricas_macro_cinco_modelos.csv` and `metricas_locais_cinco_modelos.csv` from the November 19, 2026 revision. |
| Training configurations | The [24 source hashes](fontes_metodo.json) identify the training specifications and model selection records for three networks across four tasks. The keys retain the archive identifiers. [tarefas.json](tarefas.json) summarizes the relevant settings without machine-specific paths. The full records remain in the archive. |
| Scaling | Each task and stage had five identical copies of its scaling file. This distribution keeps one copy for each pair, for a total of eight files. |
| Manuscripts and figures | The December 12, 2026 bilingual revision includes source files, figures, and five PDFs. LaTeX draws Figures 2 and 3 during compilation. |

The [SHA-256 manifest](../SHA256SUMS) covers the reference data, protocol,
results in CSV format, PDFs, and original scientific code. The verification
command compares these files against the manifest and leaves it unchanged.
The [experiment guide](../docs/experimentos.md) explains how to recalculate
the deterministic baselines and audit the archived neural network metrics.
