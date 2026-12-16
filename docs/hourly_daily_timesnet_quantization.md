# TimesNet input quantization for hourly and daily forecasts

## Objective and status

This experiment extends the quantization analysis to the two remaining tasks, hourly forecasts up to 72 hours ahead and daily forecasts up to 30 days ahead. All variants use min–max scaling. The experiment compares TimesNet inputs quantized to 64, 128, or 256 levels with an unquantized control.

**Status at the time of this report.** Full training runs for the hourly and daily tasks are complete, complementing the two monthly tasks. The results appear below. The [independent audit](../results/reports/four_task_timesnet_quantization_20260927/auditoria_quantizacao_resolucoes.json) verified 48 of 48 checkpoints. The audit also checked 788 existing files and confirmed that the historical results were intact. The PDF was the only file approved for revision. The [original six-page report](../results/reports/four_task_timesnet_quantization_20260927/fonte_6_paginas.pdf) remains available as a backup. The [updated eight-page report](ghi_results_2024.pdf) was delivered after a visual review. The monthly results come from a separate experiment and remain unchanged.

This run uses data from **2019–2024** for all ten sites. The longer historical record discussed in the feedback to Thales falls outside the scope of this run.

## Overview of the four tasks

The table reports macro-averaged MAE (macro-MAE) in W/m² across all forecast steps up to the full horizon for each task on the 2024 test set.

| Task | Unquantized | 64 levels | 128 levels | 256 levels | 2023 validation selection |
|---|---:|---:|---:|---:|---|
| Hourly — 72 hours | 47.9144620 | 47.9255831 | 47.9044259 | 47.9178679 | 256 levels |
| Daily — 30 days | 42.1707689 | 42.1655261 | 42.1674680 | 42.1742573 | 64 levels |
| Monthly — 1 month | 13.8561432 | 13.7922178 | 13.9435512 | 13.9215176 | 256 levels |
| Monthly — 6 months | 14.1974734 | 14.0761808 | 14.2175925 | 14.2058211 | 128 levels |

The 2023 validation results determined the choice of quantization level. The lowest test error observed in 2024 did not change that choice. Only the daily task retained a small advantage over the control on the test set. For the other tasks, the selected variants performed slightly worse than the control. There was no consistent improvement, and the study did not test for statistical significance. The [summary for Thales](thales_quantization_feedback.md) includes the differences in MAE, a draft message, and the original note on the length of the historical record.

## Hourly results

| Variant | 2023 validation MAE (W/m²) | 2024 test MAE (W/m²) | Test MAE change vs. control (W/m²) | Relative change |
|---|---:|---:|---:|---:|
| Unquantized | 48.9485072 | 47.9144620 | 0 | 0% |
| 64 levels | 48.9476248 | 47.9255831 | +0.0111211 | +0.02321% |
| 128 levels | 48.9521889 | 47.9044259 | −0.0100361 | −0.02095% |
| 256 levels (selected) | 48.9442952 | 47.9178679 | +0.0034058 | +0.00711% |

Validation in 2023 favored 256 levels. On the test set, this variant had an MAE 0.0034058 W/m² higher than the control. The 128-level variant had the lowest observed error in 2024, a reduction of only 0.02095% relative to the control. All four variants selected 30 epochs for seed 42, reaching the training limit. This does not establish whether training for more epochs would improve performance.

The hourly control reproduced the forecasts from the earlier optimization exactly. The maximum difference was zero on both the validation and test sets. For each quantized variant, clipping affected 14 of 1,219,680 input positions (approximately 0.001148%) in each of those sets. No inputs were clipped during initial training or refitting. These counts include positions in overlapping windows.

**Source files**

- [Full hourly comparison](../results/timesnet_resolution_quantization_20260927/hourly_72_extension/comparacao.csv)
- [Hourly validation ranking](../results/timesnet_resolution_quantization_20260927/hourly_72_extension/ranking_validacao.csv)
- [Frozen hourly selection and epoch counts](../results/timesnet_resolution_quantization_20260927/hourly_72_extension/selecao_congelada.json)
- [Hourly test diagnostics for 256 levels](../results/timesnet_resolution_quantization_20260927/hourly_72_extension/variants/q256/diagnostico_refit.json)
- [Reproduction of the hourly control on the test set](../results/timesnet_resolution_quantization_20260927/hourly_72_extension/variants/unquantized/reproducao_controle_refit.json)

## Daily results

Macro-MAE across the full 30-day horizon changed very little. The 64-level variant selected on the 2023 validation set also had the lowest MAE among the four variants evaluated in 2024. The reduction relative to the control was only **0.0052427 W/m² (0.01243%)**.

| Variant | 2023 validation MAE (W/m²) | 2024 test MAE (W/m²) | Test MAE change vs. control (W/m²) | Relative change |
|---|---:|---:|---:|---:|
| Unquantized | 43.9469711 | 42.1707689 | 0 | 0% |
| 64 levels (selected) | 43.9375182 | 42.1655261 | −0.0052427 | −0.01243% |
| 128 levels | 43.9501466 | 42.1674680 | −0.0033009 | −0.00783% |
| 256 levels | 43.9507062 | 42.1742573 | +0.0034884 | +0.00827% |

A negative change indicates a lower MAE. Differences were calculated from the full-precision values in the source files before rounding. All variants have an MAE of 42.17 to two decimal places. The extra digits show the size of the differences without implying practical significance.

For seeds 11/23/42/67/89, the selected epoch counts were `7/6/7/7/7` for the control and the 256-level variant, and `7/8/7/7/7` for the 64- and 128-level variants. The control exactly reproduced the saved forecasts from the previous optimization. The maximum difference was zero on both the validation and test sets.

The daily diagnostics show no clipping during initial training, validation, or refitting. On the test set, each of the three quantized variants clipped 328 of 1,230,050 input positions (approximately **0.026666%**). All fell below the training minimum. These positions occur in overlapping windows, so the count does not represent 328 independent days. The mean error from clipping alone was `9.145009180771752e-7` on the normalized scale.

Quantization had very little effect on the daily forecasts in this experiment. The study did not test for statistical significance, and the results cannot isolate a single cause for the small difference.

**Source files**

- [Full daily comparison](../results/timesnet_resolution_quantization_20260927/daily_30/comparacao.csv)
- [Daily validation ranking](../results/timesnet_resolution_quantization_20260927/daily_30/ranking_validacao.csv)
- [Frozen daily selection and epoch counts](../results/timesnet_resolution_quantization_20260927/daily_30/selecao_congelada.json)
- [Daily test diagnostics for quantization and clipping at 64 levels](../results/timesnet_resolution_quantization_20260927/daily_30/variants/q64/diagnostico_refit.json)
- [Reproduction of the daily control on the test set](../results/timesnet_resolution_quantization_20260927/daily_30/variants/unquantized/reproducao_controle_refit.json)

## Settings retained from the previous optimization

The hyperparameters come from the earlier standard TimesNet runs in `results/timesnet_resolution_search_20260922`. This experiment varies only the quantization level and selects the epoch count again for each variant. The architecture and learning rate remain fixed.

| Setting | Hourly | Daily |
|---|---|---|
| Task ID | `hourly_72_extension` | `daily_30` |
| Sampling interval | One hour | One day |
| Input history | 336 hours (14 days) | 365 days |
| Output per window | 72 hourly values | 30 daily values |
| Forecast horizons evaluated | 24, 48, and 72 hours | 1, 3, 7, 14, and 30 days |
| Forecast frequency | One origin per day per site | One origin per day per site |
| Previously selected configuration | `mae_dim16_lr0003` | `huber` |
| Training loss | MAE on the normalized scale | Huber loss on the normalized scale, delta = 0.1 |
| Learning rate | 0.0003 | 0.001 |
| Hidden dimension / feedforward dimension | 16 / 32 | 8 / 16 |
| Batch size | 64 | 128 |
| Seeds used | 42 | 11, 23, 42, 67, and 89 |
| Maximum epochs per selection run | 30 | 30 |
| Early stopping patience | 5 epochs without improvement | 5 epochs without improvement |
| Training device | CUDA | CUDA |

Both tasks use one TimesNet block, `top_k=3`, two kernels, a dropout rate of 0.1, the Adam optimizer, and a weight decay of 0.00001. PyTorch uses a single CPU thread.

As in the original comparison, the hourly task uses **one seed**. Only the daily task uses a five-seed ensemble, averaging the raw forecasts of five networks. For each quantized variant, validation on 2023 data determines the best epoch for each seed independently of the epoch counts from the previous optimization.

## Input quantization

Each site has its own min–max scaler fitted only to observations before the cutoff for that phase. The following equations define the transformation of the inputs.

```text
x_minmax = (GHI - training_minimum) / training_range
x_quantized = rint(clip(x_minmax, 0, 1) * (N - 1)) / (N - 1)
```

`N` is 64, 128, or 256. The levels are uniformly spaced and include 0 and 1. The `numpy.rint` function rounds ties to the nearest even integer. The shared quantization module sets the precision for this calculation. The network receives float32 inputs.

The experiment always evaluates the four variants in the following order.

1. `unquantized` applies min–max scaling without quantization or clipping.
2. `q64` applies min–max scaling followed by quantization to 64 levels.
3. `q128` applies min–max scaling followed by quantization to 128 levels.
4. `q256` applies min–max scaling followed by quantization to 256 levels.

The transformation of X is the same during initial training, validation, refitting, and test inference. Training targets are normalized but **never quantized**. The network weights and outputs remain continuous. Forecasts are converted back to W/m² before computing metrics. The experiment does not quantize the weights to INT8.

Future observations outside the training range can yield min–max scaled inputs outside `[0, 1]`. Quantized variants clip these values to the nearest endpoint. The control retains the original out-of-range values. The comparison therefore captures the combined effects of rounding and clipping (also called saturation). The diagnostics report the frequency of clipping and the distortion due to clipping alone separately. There is no fifth variant that applies only clipping.

## Temporal split and model selection

The selection phase excludes all 2024 observations before constructing windows. The min–max scalers use data from before 1 January 2023. Networks train on targets through 2022, with 2023 reserved exclusively for validation.

| Phase | Hourly origins per site | Daily origins per site | Target dates |
|---|---:|---:|---|
| Initial training | 1,445 | 1,067 | Through 31 December 2022 |
| Validation | 363 | 336 | Within 2023 |
| Refit | 1,810 | 1,432 | Through 31 December 2023 |
| Test | 363 | 337 | Within 2024 |

Forecast origins and targets must match the earlier comparison. Each window requires observations before its forecast origin, so the raw data begin before the first forecast. For daily forecasts, the 2019 observations provide context for the first origins in 2020. The first hourly training origin is 15 January 2019. Overlapping forecast windows are retained as in the original experiment.

For each variant and seed, the selected epoch minimizes validation macro-MAE in physical units. For daily forecasts, the raw predictions of the five selected networks are then averaged. Selection minimizes the macro-MAE of the resulting forecast across the full horizon of 72 hours or 30 days. Ties favor the first variant in the predefined order of unquantized, 64, 128, then 256 levels.

Selection for **both tasks** must finish and the results must be recorded in `selecao_global_congelada.json` before constructing new refit or test windows. The program checks this condition before reading the refit configuration and data.

Once the selections are frozen, each network is reinitialized with the same seed and trained on data through 2023 for the selected number of epochs. The min–max scalers are refitted on data from before 1 January 2024. All four predefined variants are evaluated in 2024 for completeness. The lowest 2024 error does not override the 2023 selection.

## Forecasts and metrics

The evaluation first computes raw forecasts for each seed, then averages them, applies physical constraints, and calculates the metrics. Applying a zero floor before averaging would change the result.

- For both tasks, negative forecasts are set to zero.
- Hourly forecasts are also set to zero when solar elevation is at or below zero. All observations remain in the evaluation. Solar elevation is calculated at the midpoint of each hourly interval, using a 30-minute offset.
- MAE is calculated in W/m² for each site and then averaged with equal weight for each site.
- The metric files also report MSE, RMSE, nRMSE, and R² both cumulatively through each horizon and at the exact lead time.
- Inference uses only X, the site ID, and the saved scaling parameters. It does not read future observations to generate forecasts.

The unquantized control is rerun and compared with the raw forecasts from the original optimized TimesNet on the validation and test sets. If the maximum difference exceeds `0.000001 W/m²`, the full run stops that phase for investigation.

## Running and resuming the experiment

Run these commands from the project root in an environment with the required dependencies and CUDA.

```powershell
.\.venv-baselines-gpu-20260912\Scripts\python.exe -X utf8 solar_forecasting/experiments/run_multiresolution_quantization.py --smoke
.\.venv-baselines-gpu-20260912\Scripts\python.exe -X utf8 solar_forecasting/experiments/run_multiresolution_quantization.py
```

The first command runs a small integration test using two sites, three forecast origins per site, one seed per task, and one epoch. Its output is for testing only. The second command runs the full sample. The runner processes the hourly and daily tasks in parallel, with one worker per task. It completes and freezes both selections before starting either refit.

The runner logs progress and keeps the computer awake. It restores the normal sleep settings on completion or error. Logs are stored in `results/reports/four_task_timesnet_quantization_20260927/` alongside `runner_smoke.json` or `runner_completo.json`.

You can also run the phases individually.

```powershell
.\.venv-baselines-gpu-20260912\Scripts\python.exe -m solar_forecasting.experiments.multiresolution_quantization_experiment --tarefa hourly_72_extension --fase selecao --workers 1
.\.venv-baselines-gpu-20260912\Scripts\python.exe -m solar_forecasting.experiments.multiresolution_quantization_experiment --tarefa daily_30 --fase selecao --workers 1
.\.venv-baselines-gpu-20260912\Scripts\python.exe -m solar_forecasting.experiments.multiresolution_quantization_experiment --fase congelar
.\.venv-baselines-gpu-20260912\Scripts\python.exe -m solar_forecasting.experiments.multiresolution_quantization_experiment --tarefa hourly_72_extension --fase refit --workers 1
.\.venv-baselines-gpu-20260912\Scripts\python.exe -m solar_forecasting.experiments.multiresolution_quantization_experiment --tarefa daily_30 --fase refit --workers 1
```

To resume after an interruption, use the same command, environment, output directory, and worker count. The program reuses completed per-seed caches only when the run contract, phase, level, variant, seed, epoch count, and hashes match. If a run stops before saving all artifacts for a seed, training for that seed starts over. Training never resumes in the middle of an epoch.

A lock file prevents two processes from running the same task in the same output directory. If a crash leaves a lock behind, verify that the process recorded in the file has exited before removing that lock alone. If the code, data, or configuration changes, review the run contract and start a separate run to preserve earlier results.

## Artifacts and integrity checks

Full runs write to `results/timesnet_resolution_quantization_20260927/`.

Smoke tests write to `tmp/quantizacao_resolucoes_smoke_20260927/`.

Each task records its run contract, selection and refit scaling parameters, frozen selection, validation ranking, final comparison, status, and file manifest. Each variant records per-seed checkpoints, forecasts, training history, site-level metrics, macro-averaged metrics, and quantization diagnostics. Checkpoints store scaling parameters, quantization levels, site names, device, and batch size so that inference can be reproduced.

Run contracts identify the code, data, and configuration versions by their hashes. Before freezing the selections, the program checks both tasks for four distinct variants, complete seed coverage, correct quantization levels, valid epoch counts, and the winner determined by validation. The program preserves the historical files.

All 38 new unit tests for the trainer and 53 for the orchestrator passed. They cover exact agreement between the control and the previous trainer in small CPU runs, preservation of targets, quantization levels during training and inference, postprocessing, independence of forecasts from target values, freezing of selections, and rejection of modified contracts or caches. In the full CUDA run, both hourly and daily controls reproduced the previous forecasts with zero maximum difference in the validation and test CSVs. All 48 checkpoints passed the independent audit by reproducing their forecasts exactly on CUDA, even with targets replaced by NaN. The audit checked 788 existing files and confirmed that the historical results were intact. The only authorized change to that set was the PDF update. The previous six-page version remains available as a backup.

## Limitations

- The historical record covers 2019–2024. At the time of this experiment, extending the dataset was still open for discussion with Thales.
- Earlier experiments had already examined the 2024 results. This evaluation is retrospective even though the new selections used only 2023 validation data.
- The hourly task uses a single seed, so it provides no estimate of variability across initializations.
- Quantized variants include clipping. The control does not.
- Hyperparameters come from the previous search. Quantization adds no observations and does not extend the historical record.
- Overlapping windows introduce dependence between observations in the evaluation. A small difference in MAE does not establish statistical significance. This protocol includes no significance test.
- Report the 2023 selection alongside all four 2024 test results. Clearly distinguish the lowest observed test error from the choice made during validation.

## Reference implementation

- [Experiment orchestrator](../solar_forecasting/experiments/multiresolution_quantization_experiment.py)
- [Trainer with input quantization](../solar_forecasting/experiments/quantized_multiresolution_timesnet_training.py)
- [Shared quantization implementation](../solar_forecasting/experiments/timesnet_quantization.py)
- [Runner for both tasks](../solar_forecasting/experiments/run_multiresolution_quantization.py)
- [Trainer tests](../tests/test_quantized_multiresolution_timesnet_training.py)
- [Orchestrator tests](../tests/test_multiresolution_quantization_experiment.py)
- [Monthly quantization documentation](monthly_timesnet_quantization.md)
