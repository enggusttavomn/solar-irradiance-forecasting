# Monthly TimesNet forecasts with min–max scaling and input quantization

This experiment compares continuous inputs with uniform quantization at
64, 128, and 256 levels. All variants use site-specific min–max scaling.
Only the normalized inputs are quantized. Training targets, model outputs,
and observations used to calculate the metrics remain continuous. The
network weights are unchanged by quantization.

## Protocol fixed before testing

Both the one-month task and the exploratory six-month task use the same
ten sites. Each input window contains 12 months of observations from
one site. Each monthly value is the mean of the daily GHI values.

| Task | Loss | Model dimension | Inner dimension | Learning rate |
|---|---|---:|---:|---:|
| One month | MAE | 16 | 32 | 0.0003 |
| Six months | Huber (delta of 0.1 on the normalized scale) | 8 | 16 | 0.001 |

Both tasks use one block, a dropout rate of 0.1, a batch size of 32,
seeds 11/23/42/67/89, and one CPU thread per process. Training runs for
up to 300 epochs with an early stopping patience of 30 epochs. The
unquantized control was retrained with the same configurations and seeds.
Only the input processing differs in the 64-, 128-, and 256-level variants.

Selection uses training data from before 2023 and validation data from
2023. For each seed, the epoch count is selected using macro-MAE in
physical units. The procedure then averages the forecasts from the five
seeds and selects the variant with the lowest full-horizon macro-MAE.
Ties favor the control, followed by 64, 128, and 256 levels in that order.

The procedure fixes the choices for both tasks together before constructing
the new 2024 test windows. All four variants are then reinitialized and
trained on data through 2023 for their selected epoch counts. For
transparency, the report shows all four prespecified variants. The
2024 test results play no role in selecting the level.

## Transformation and saturation

For N levels, the transformation of normalized input x is
`rint(clip(x, 0, 1) * (N - 1)) / (N - 1)`. As in `numpy.rint`, ties round
to the nearest even integer. The transformation runs in float64 and passes
float32 values to the network. Inference applies the same transformation
without accessing the targets.

Each site's min–max scaler is fitted on observations before 2023 during
selection and before 2024 during final training. New observations can fall
outside [0, 1]. Quantized variants clip them to the nearest endpoint.
The control retains the original values outside this range. The comparison
therefore measures the combined effect of rounding and clipping. It cannot
isolate rounding alone.

Diagnostics record inputs below zero and above one, the number of clipped
inputs, and the input errors introduced by preprocessing. The denominators
count positions in the input windows. A month can appear at multiple
forecast origins, so these counts do not represent independent months.

After inverse min–max scaling, the five raw forecasts are averaged before
negative values are set to zero. Each metric compares the forecast with
observed GHI in W/m² at each site. The reported value is the mean across
the ten sites.

## Running and tracing the experiment

The implementation is in `solar_forecasting/experiments/timesnet_quantization.py`
and `solar_forecasting/experiments/timesnet_quantization_experiment.py`. The
earlier training modules and results are preserved. The experiment stores
artifacts in `results/monthly_timesnet_quantization_20260923`.

From the project root, run these commands with
`.venv-baselines-gpu-20260912/Scripts/python.exe`.

```powershell
python -m solar_forecasting.experiments.timesnet_quantization_experiment --tarefa monthly_1 --fase selecao --workers 2
python -m solar_forecasting.experiments.timesnet_quantization_experiment --tarefa monthly_6 --fase selecao --workers 2
python -m solar_forecasting.experiments.timesnet_quantization_experiment --fase congelar
python -m solar_forecasting.experiments.timesnet_quantization_experiment --tarefa monthly_1 --fase refit --workers 2
python -m solar_forecasting.experiments.timesnet_quantization_experiment --tarefa monthly_6 --fase refit --workers 2
```

Each checkpoint records the quantization level, scaling parameters,
site IDs, network parameters, seed, and references to the fixed selections.
The experiment also records epoch history, forecasts, and elapsed time per
seed. Run contracts identify the code, data, and configuration by hash.
The runner rejects incompatible attempts to resume. Use a new output
directory for any change to the configuration.

The revised PDF retains the four original pages and adds two pages
comparing the monthly results. The report and a copy of the previous PDF
are in `results/reports/timesnet_quantization_20260923`.

## 2023 validation results

The table reports full-horizon MAE in W/m². Bold values mark the
validation choices for each task.

| Input | One month | Six months |
|---|---:|---:|
| Unquantized | 15.4369 | 17.0540 |
| 64 levels | 15.4543 | 16.9798 |
| 128 levels | 15.4269 | **16.9724** |
| 256 levels | **15.3957** | 17.0350 |

Validation selected 256 levels for the one-month task and 128 for the
six-month task. Both choices were fixed before testing.

## 2024 test results

The table reports MAE in W/m² for all prespecified variants.

| Input | One month | Six months |
|---|---:|---:|
| Unquantized | 13.8561 | 14.1975 |
| 64 levels | 13.7922 | 14.0762 |
| 128 levels | 13.9436 | 14.2176 |
| 256 levels | 13.9215 | 14.2058 |

The 64-level variant had the lowest observed test MAE on both tasks.
Relative to the control, MAE fell by 0.0639 W/m² (0.46%) at one month and
0.1213 W/m² (0.85%) over six months. However, this variant did not win
the 2023 validation comparison. The selected variants (256 and 128 levels,
respectively) both had slightly higher MAEs than the control in 2024.
The selection protocol therefore showed no consistent benefit from
quantization. The test results did not change the selection to 64 levels.

The controls exactly reproduced the forecasts from the earlier direct
TimesNet experiment for each of the five seeds and for their mean. The
PDF shows all four variants, identifies the 2023 selections, and retains
the results for the four original tasks.

The implementation and report generator passed 84 automated tests.
`results/reports/timesnet_quantization_20260923` contains the
test records, control reproduction checks, model audit, and PDF verification.

## Limits of comparison

The 2024 results had already been examined when this experiment was
proposed. Although epoch counts and levels were selected on 2023 data,
the evaluation is retrospective and needs confirmation on another period.
The spread across five seeds does not provide a confidence interval for
other years.

The six-month task uses seven test origins per site with overlapping
targets. Scores at 1, 3, and 6 months are cumulative. The one-month task
uses twelve origins and differs from the first lead of the six-month
task. The experiment used the existing historical records and did not
evaluate a five-year forecast.
