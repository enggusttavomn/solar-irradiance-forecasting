# Thesis repository layout

Use the [project map](../project_map.md) to navigate the `main` branch
and the [command catalog](../solar_forecasting/commands.md) to run a task.

## Main directories

| Directory | Contents |
|---|---|
| `solar_forecasting/` | Source code and commands grouped by task |
| `data/` | Raw, external, and processed inputs |
| `results/` | Forecasts, trained models, metrics, and manifests |
| `results/reports/` | Generated audits, analyses, and dashboards |
| `results/pdf/` | PDFs exported for review and delivery |
| `papers/` | Manuscripts and publication materials |
| `docs/` | Guides, protocols, work plan, references, and deliverables |
| `tests/` | Automated tests |
| `tmp/` | Temporary work and local recovery files |

## Source code by task

```text
solar_forecasting/
  data_preparation/     Data collection, cleaning, and assembly
  models/                 Forecasting models by family
  experiments/            Training, evaluation, optimization, and quantization
  reporting/   Metrics, audits, figures, and PDFs
  monitoring/          Queues, processes, dashboards, and recovery
  publishing/             Papers, presentations, and synchronization
  utils/             Configuration and shared functions
```

Keep reusable functions and the commands that call them in the same area.
Give each new command a descriptive name and make it runnable as a Python
module. These examples display the available options.

```bash
python -m solar_forecasting.experiments.run_all_model_quantization --help
python -m solar_forecasting.reporting.audit_all_model_quantization --help
python -m solar_forecasting.monitoring.quantization_progress_dashboard --help
```

## Where to put new files

| File type | Destination |
|---|---|
| Program, function, or command | `solar_forecasting/<tarefa>/` |
| Automated test | `tests/` for general tests or `tests/operations/` for local operations |
| Original input | `data/raw/` or `data/external/` |
| Processed dataset | `data/processed/` |
| Evidence from a run | `results/<assunto>_<AAAAMMDD>/` |
| Generated analysis or audit | `results/reports/<assunto>_<AAAAMMDD>/` |
| Exported PDF | `results/pdf/` |
| Manuscript and publication figures | `papers/<publicacao>/` |
| Instructions or protocol | `docs/` |
| Delivered package | `docs/advisor_submissions/<assunto>_<AAAAMMDD>/` |
| Disposable preview | `tmp/<assunto>_<AAAAMMDD>/` |

Use descriptive names for the task (`tarefa`), topic (`assunto`), or
publication (`publicacao`). Dates follow the year-month-day order
(`AAAAMMDD`, equivalent to `YYYYMMDD`). Give each run its own directory to
preserve earlier evidence.

## Historical sources and audits

The [migration record](organization/code_migration_20261027.json)
maps the old paths. The [original source archive](organization/source_snapshot_20261027.zip)
preserves the code used for earlier runs. Historical manifests retain the
layout that existed when those runs took place.

Record paths, settings, seeds, and hashes for each new run. Run
`python -m pytest -q` from the repository root before committing changes.
Keep configuration files, dependency lists, and tool metadata at the root.
