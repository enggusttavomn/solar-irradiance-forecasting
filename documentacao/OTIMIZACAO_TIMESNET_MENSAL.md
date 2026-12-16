# Monthly TimesNet optimization

The September 23, 2026 revision of the thesis report compares TimesNet
configurations that forecast global horizontal irradiance (GHI) directly.
The main PDF no longer includes the variant that combines climatology with
TimesNet residual forecasts. That variant introduced a separate forecasting
method beyond the scope of the hyperparameter search.

## Results for direct GHI forecasts

The table reports the 2024 test macro-MAE in W/m², averaged over ten sites.
The results come from `resultados/busca_timesnet_mensal_20260920/`.

| Configuration | 1 month | Cumulative through 6 months |
|---|---:|---:|
| Original TimesNet | 13.8915 | 14.4582 |
| Optimized TimesNet | 13.8561 | 14.1975 |
| Climatology (independent baseline) | 12.5747 | 13.0272 |

Tuning reduced TimesNet's MAE by 0.25% and 1.80%, respectively. Both gains
were small. Climatology alone still had a lower MAE on both tasks, and both
TimesNet scores remained above 13 W/m².

| Task | Candidate | Loss | Model dimension | Learning rate | Input window |
|---|---|---|---:|---:|---|
| 1 month | mae_dim16_lr_0003 | MAE | 16 | 0.0003 | 12 months |
| 6 months | huber | Huber | 8 | 0.001 | 12 months |

Both configurations used one block, a dropout rate of 0.1, and a batch
size of 32. For seeds 11, 23, 42, 67, and 89, the final epoch counts were
64/45/60/65/94 for the one-month task and 77/20/30/52/36 for the six-month task.

## Search and validation

The default grid in `codigo_fonte/experimentos/otimizacao_timesnet_mensal.py`
includes only candidates that forecast GHI directly. It covers MSE, MAE,
and Huber losses (Huber delta of 0.1 on the normalized scale), learning
rates of 0.001 and 0.0003, model dimensions of 8 and 16, one or two blocks,
and input windows of 12, 24, or 36 months. Training runs for up to 300
epochs with an early stopping patience of 30 epochs. With the available
2019–2024 records, the 36-month window leaves fewer than the required
18 training origins per site and is therefore excluded.

The search uses 2023 macro-MAE in physical units to select both the epoch
count and the candidate. The original configuration selected epochs by
normalized MSE, so the optimization also changed the selection criterion.
To rank candidates, the procedure first averages the predictions from five
seeds before applying the zero floor. It scores this mean forecast instead
of averaging the errors from individual runs. All five runs use the same
TimesNet configuration. Climatology plays no part in this average.

Each phase fits a separate min–max scaler for each site using only data
before that phase's cutoff. Outputs are continuous, and the inputs are
unquantized. Once selection is complete, training restarts from a fresh
initialization of the winning configuration and runs for the selected
number of epochs on data through 2023. Evaluation on the 2024 test set
follows this final fit.

The [September 23, 2026 audit](../resultados/relatorios/correcao_timesnet_pura_20260923/auditoria_mensal_v1_pura.json)
checked the rankings, validation caches, selected epoch counts, and forecasts.
It reproduced forecasts from all ten monthly checkpoints on the CPU.
This allowed the existing direct-forecast experiments to be reused without
retraining.

## Limits of interpretation

The 24-month window reduces the number of training examples, so the grid
cannot isolate the effect of input window length. The revision used the
same historical records. The six-month task has seven test origins per
site with overlapping targets. The one-month task has twelve. Neither
task represents a five-year forecast.

The proposal to tune TimesNet came after the 2024 results had been examined.
The evaluation is therefore retrospective and needs confirmation on a
different period. It cannot establish superiority over the method in Luís's
paper, which used different data and a different historical period.

## Running a new search

From the project root, activate `.venv-baselines-gpu-20260912` and run the
following commands in sequence.

```powershell
# Select the candidate using only 2023 validation data in a new output directory.
python -m codigo_fonte.experimentos.otimizacao_timesnet_mensal --pasta-saida resultados/timesnet_pura_nova_busca

# Keep the configuration fixed. Refit and test only the selected candidate.
python -m codigo_fonte.experimentos.otimizacao_timesnet_mensal --pasta-saida resultados/timesnet_pura_nova_busca --avaliar-teste
```

The default search uses only TimesNet for direct GHI prediction. Use
`--candidatos`, `--sementes`, `--max-epocas`, `--paciencia`, and
`--minimo-origens` to limit the search. Set `--pasta-csv` to a directory
with longer daily records and `--inicio-ajuste` to the first training
origin. Use a new output directory whenever the data, code, or configuration
change. Preserve previous run contracts and their hashes. Monthly training
uses one CPU thread.

To use the same training origins for 12- and 24-month windows, set
`--inicio-ajuste 2021-01-31`. To retain training origins from January 2020
onward, the 24-month window requires data from January 2018 and the
36-month window requires data from January 2017. This revision involved
no new data collection.

## Archived residual model

`resultados/busca_timesnet_mensal_v2_20260920` contains a separate experiment
in which TimesNet predicted deviations from climatology. Its MAEs of 13.2363
and 13.1671 belong to that procedure. Keep them separate from the direct
TimesNet results above. The artifacts and the earlier audit in
`resultados/relatorios/otimizacao_timesnet_20260922` remain available for
traceability. The checkpoint readers still support these runs. The default
grid excludes residual candidates, and the main PDF generator rejects
the hybrid search.

The previous documentation and PDF are in
`resultados/relatorios/correcao_timesnet_pura_20260923/antes_correcao/`.
The [four-task protocol](OTIMIZACAO_TIMESNET_QUATRO_CASOS.md) summarizes
the corrected results.
