# Command reference

Run modules from the repository root using the virtual environment's
Python interpreter. The general syntax is `python -m solar_forecasting.<area>.<module>`.
In PowerShell, replace `python` with `.\.venv\Scripts\python.exe`.

## Command-line help

Append `--help` to any module in this table to review its options before
you run it.

| Task | Module after `python -m` |
| --- | --- |
| Collect hourly NSRDB data | `solar_forecasting.data_preparation.collect_hourly_nsrdb` |
| Collect meteorological context data | `solar_forecasting.data_preparation.collect_weather_context` |
| Evaluate all four forecasting tasks | `solar_forecasting.experiments.multiresolution_experiment` |
| Evaluate the monthly protocol | `solar_forecasting.experiments.reference_monthly_experiment` |
| Evaluate hourly TimesNet forecasts | `solar_forecasting.experiments.hourly_timesnet_experiment` |
| Tune monthly hyperparameters | `solar_forecasting.experiments.monthly_timesnet_optimization` |
| Quantize hourly and daily inputs | `solar_forecasting.experiments.run_multiresolution_quantization` |
| Run quantization experiments for the comparison models | `solar_forecasting.experiments.run_all_model_quantization` |
| Audit monthly quantization | `solar_forecasting.reporting.audit_timesnet_quantization` |
| Audit hourly and daily quantization | `solar_forecasting.reporting.audit_multiresolution_quantization` |
| Audit the comparison models | `solar_forecasting.reporting.audit_all_model_quantization` |
| Check whether input histories match across runs | `solar_forecasting.reporting.audit_matched_histories` |
| Generate figures for the monthly evaluation | `solar_forecasting.reporting.generate_reference_evaluation_figures` |
| Build the PDF for all four tasks | `solar_forecasting.reporting.generate_four_task_quantization_pdf` |
| Build the PDF for the comparison models | `solar_forecasting.reporting.generate_all_model_quantization_pdf` |
| Generate manuscript files | `solar_forecasting.publishing.generate_unified_paper_artifacts` |
| Open the progress dashboard | `solar_forecasting.monitoring.quantization_progress_dashboard` |
| Fix images in a presentation | `solar_forecasting.publishing.fix_slide_images` |

For example, inspect the options for the model comparison.

```powershell
.\.venv\Scripts\python.exe -m solar_forecasting.experiments.run_all_model_quantization --help
```

## Specialized tools

Review the arguments and paths in each script before running it. Some tools
start immediately and do not support `--help`.

| Module or file | Purpose or requirement |
| --- | --- |
| [`data_preparation/prepare_nsrdb_history_1998_2022.py`](data_preparation/prepare_nsrdb_history_1998_2022.py) | Prepare historical NSRDB data |
| [`monitoring/finish_recovery_sequence.py`](monitoring/finish_recovery_sequence.py) | Finish local recovery and check queues. Runs immediately, even with `--help` |
| [`publishing/generate_ml_model_slides.py`](publishing/generate_ml_model_slides.py) | Generate the model presentation |
| [`publishing/generate_btsym_dilatedrnn_figure.py`](publishing/generate_btsym_dilatedrnn_figure.py) | Recreate the monthly BTSym figure from the reference CSV files |
| [`publishing/generate_sidi_ml_model_slides.py`](publishing/generate_sidi_ml_model_slides.py) | Requires a configured SiDi template |
| [`publishing/fix_share_knowledge_slides.py`](publishing/fix_share_knowledge_slides.py) | Requires the configured original presentation |
| [`publishing/render_pptx_preview.py`](publishing/render_pptx_preview.py) | Takes a PPTX file as a positional argument |

Some original presentation files are absent from the checkout. The PPTX
generators use `python-pptx` and rely on Pillow for image processing.

## Dashboard and synchronization

- [`open_progress_dashboard.cmd`](../open_progress_dashboard.cmd)
  starts the local dashboard using an available Python environment.
  [`monitoring/open_progress_dashboard.ps1`](monitoring/open_progress_dashboard.ps1)
  implements the shortcut.
- [`publishing/configure_auto_sync.ps1`](publishing/configure_auto_sync.ps1)
  installs a Windows task that commits and pushes saved changes to GitHub
  every minute. The [automatic sync guide](../docs/automatic_sync.md)
  explains how to check its status, disable it, or configure another computer.
- [`publishing/sync_project.cmd`](publishing/sync_project.cmd)
  and [`publishing/sync_project.sh`](publishing/sync_project.sh)
  synchronize the current branch after you review, test, and commit the changes.
- [`publishing/sync_overleaf.cmd`](publishing/sync_overleaf.cmd)
  synchronizes the configured manuscript with Overleaf.
- [`publishing/configure_overleaf_monitor.ps1`](publishing/configure_overleaf_monitor.ps1)
  configures the publication monitor on Windows.

The monitor and synchronization scripts use existing local settings and
credentials. Review each script before changing the publication workflow.

## Outputs

[`../results/`](../results/) holds PDFs in `pdf/`, audits and dashboards
in `reports/`, and experiments in their respective directories. The
[project map](../project_map.md) lists all output locations.
