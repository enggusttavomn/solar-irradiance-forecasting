# Quantization across models and training history lengths

This document records the thesis experiment as of October 4, 2026.
The dated entries describe the state of the runs at those times.
For the separate undergraduate research paper, see the
[`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

## Scope approved on September 29, 2026

The plan extended the TimesNet comparison to the other models on four
tasks covering hourly, daily, one-month, and exploratory six-month
forecasts. Each task includes an unquantized control and variants with
64, 128, and 256 input levels. All variants retain min–max scaling. The
tables group models by quantization level and report metrics in physical
units alongside changes from each model's own control.

The first stage covers 2019–2024, with validation in 2023 and testing in
2024. The second stage uses records from 1998–2022 at the same ten sites,
subject to checks on coverage and compatibility. The short and long
training histories share the same test dates. Earlier results are preserved.

## Run history

### October 4, 19:33 local time

The 2019–2024 results and the 34-page PDF remained complete and intact.
The long-history runs had completed 44/44 selections and 6/44 refits.
The matched short-history runs were still at 0/44 selections and 0/44
refits. Across all three datasets, 138/264 selection and refit stages
were complete (52.3%). This count gives each stage equal weight regardless
of runtime and excludes audits and PDF generation.

Windows restarted at 18:14 and interrupted the queue. The audit verified
574 intact final caches (512 for selection and 62 for refitting), checked
3,451 files by SHA hash, and confirmed that the selections were fixed
across all 44 model–task pairs and 88 sources. It found no partial
checkpoints without a final manifest that needed archiving.

Only the historical runs resumed. Windows process identities and heartbeat
records confirmed that both the coordinator and the queue were active.
Before continuing the refits, the queue rechecked the fixed selections
without choosing new levels. Interrupted seeds restart from the beginning.
Completed caches are verified and reused. Final audits, the comparison
with the matched short history, and the historical PDF were still pending.

See the [October 4 restart records](../resultados/relatorios/quantizacao_todos_modelos_20260929/retomada_20261004)
and the [continuation log](../resultados/relatorios/quantizacao_todos_modelos_20260929/CONTINUACAO.md).

### October 3, 11:01 local time

The 2019–2024 dataset had completed its audit, with 44/44 selections and
44/44 refits. The delivered 34-page PDF remained intact. The October 2
restarts had interrupted the historical runs. The integrity audit confirmed
7/44 fixed selections and 97 intact final caches for the long history.
The corresponding refits and matched short-history runs were still pending.

Only the historical runs resumed. All 70 source files passed verification,
and the new queue was checking the caches before continuing training.
No failures had been recorded. The eight partial checkpoints for hourly
ARIMA at q256 were preserved. The original engine was scheduled to rerun
that variant. The full study and the historical PDF were still pending.

See the [final cache audit](../resultados/relatorios/quantizacao_todos_modelos_20260929/retomada_20261003/auditoria_caches_readonly_20261003T135303Z.json),
[partial checkpoint audit](../resultados/relatorios/quantizacao_todos_modelos_20260929/retomada_20261003/auditoria_caches_parciais_readonly_20261003T135445Z.json),
and [continuation log](../resultados/relatorios/quantizacao_todos_modelos_20260929/CONTINUACAO.md).

### October 2, 05:19

The 2019–2024 runs reached 44/44 selections and 44/44 refits. The full
audit, including inference replay, passed for 44 pairs and 1,056 metric
rows. All 34 pages of the 2024 PDF underwent visual review before delivery.
The delivery receipt is in `pdf_atual/entrega.json`.

The long-history queue was active at 6/44 selections and 0/44 refits.
The matched short history stood at 0/44 selections and 0/44 refits. The
overall study and historical PDF were still pending. Consult
`CONTINUACAO.md` before resuming any run to avoid duplicate queues.

Full training and audits for the neural networks, XGBoost, and statistical
baselines were complete for 2019–2024. The TimesNet results came directly
from the four completed and audited experiments, with no repeat training.
Compressing the ARIMA checkpoints preserved all 365,874 forecasts bit for
bit across 89 tested files.

Collection and independent verification of the 1998–2022 data were complete,
covering 2,191,440 hourly, 91,310 daily, and 3,000 monthly records. The
checks on all 32 historical contexts confirmed that both training histories
and all models shared the same validation and test observations. The
2019–2024 results and PDF had been delivered. Historical training was
still in progress.

### September 30

The queue resumed from its caches after a transient Windows error while
writing the progress file. The writer now retries transient locks for up
to ten seconds and preserves the previous file if the write fails. All
11 regression tests passed. The fix left the hyperparameters unchanged.
All 16 statistical model selections were complete, including hourly ARIMA
with 256 levels. Refits and the final audit were still pending.

Hourly and daily Transformer and Informer results varied across CUDA
training runs. Inference reproduced all 36 old and new checkpoints exactly.
A pilot repeated training twice for each of the four pairs, using eight
updates per repetition. Requiring deterministic algorithms produced
bitwise-identical curves, weights, and forecasts. The versioned adapter
preserves the architecture, data, and hyperparameters and records a new
unquantized control under the same strict policy as the quantized variants.
The pilot still required follow-up with full training runs and a final
audit. Monthly results and completed selections for the other models
remained intact.

The strict adapter passed its integration check on September 30. The
short run covered selection and refitting for all four pairs. Independent
inference replay of the 32 checkpoints showed a maximum difference of
2.274e-13 W/m². Both the 2019–2024 and historical coordinators resumed.
Selection was complete for 36 of the 44 pairs in the 2019–2024 study.
Final training and the PDFs were still pending. The historical study
was waiting for the audit of the 2019–2024 runs.

## Experimental protocol

- Fit a separate min–max scaler per site using only the training data
  available in each phase.
- Quantize uniformly on [0, 1] with 64, 128, or 256 levels using
  `rint(clip(x, 0, 1) * (N - 1)) / (N - 1)`.
- Apply neither rounding nor clipping to the control. The measured effect
  includes both operations, so record saturation separately.
- For neural networks and XGBoost, quantize GHI inputs during training
  and forecasting. Keep targets continuous and leave identifiers, network
  weights, and observations used for scoring unchanged.
- For ARIMA and simple baselines, document exactly which historical
  observations are quantized. ARIMA fits an endogenous series and lacks
  the input–target (X/y) split used by supervised networks.
- Keep configurations, seeds, and training rules fixed across levels.
  Select variants using validation scores only. Never use test errors
  for selection.
- Use the same origins, targets, and sites. Average predictions across
  seeds before postprocessing. Calculate metrics in W/m² after inverse
  scaling.
- Treat the 2019–2024 comparison as retrospective because earlier studies
  had already examined the 2024 test results.
- Exclude short test runs from published results. The final PDF requires
  full runs, verified metrics, integrity checks on the artifacts, and a
  visual review.

## Historical split fixed before training

The test period covers April 2019 through December 2022, the final 45
of 300 months (15%). Validation runs from April 2018 through March 2019.
Initial training on the long history covers January 1998 through March 2018.
The long-history refit includes data through March 2019. The matched short
history begins in April 2014 and uses the same validation and test dates.
Each window's full forecast horizon must fall within its assigned split.

The approved contracts recorded these dates and the hashes of all 70
source files before historical training began. The experiment retains
the project's ten sites, so it is only a partial replication of Luís's
study. The project had already defined the model configurations, which
also makes this historical analysis retrospective.

Forecast origins and cutoffs use a fixed local time offset. The historical
hourly test has 1,368 origins per site. The last origin is December 28,
2022, and its last target is December 30, 2022 at 23:00 local time.
The source ends on December 31, 2022 at 23:00 UTC. It falls short of
the full local horizon for the December 29 origin. Both histories
exclude that origin for every model. The study neither imputes missing
values nor adds data from 2023.

## Comparing training environments

The hourly and daily LSTM, GRU, and DilatedRNN runs use new GPU controls
to make repeated training feasible. Each model uses the same device at
all levels and retains its control's architecture, hyperparameters, and
training loop. A change in environment can affect the forecasts and
selected epoch counts. Measuring quantization against the new control
in the same environment avoids attributing those differences to
quantization. The earlier checkpoints remain available, and their
reproduction is documented separately.

A change in MAE across periods alone cannot establish an effect of climate
variability. Comparing short and long training histories on identical
test dates helps assess the effect of training data volume. It does
not establish a climatic cause.
