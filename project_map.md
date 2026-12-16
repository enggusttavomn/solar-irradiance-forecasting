# Solar forecasting project map

The `main` branch contains the undergraduate thesis (TCC). For the current
undergraduate research study and its manuscripts in English and Portuguese,
see the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).
The [visual overview](results/reports/ghi_project_overview.html)
summarizes the thesis results.

| Directory | Purpose | Examples |
|---|---|---|
| [solar_forecasting/](solar_forecasting/) | Programs, models, and commands grouped by task | Data collection, TimesNet training, PDF generation |
| [data/](data/) | Research inputs | Irradiance series and weather data |
| [results/](results/) | Outputs from each run | Forecasts, trained models, metrics, figures, PDFs, and audits |
| [papers/](papers/) | Manuscripts and publication materials | Articles, tables, figures, and supplements |
| [docs/](docs/) | Instructions, protocols, and thesis materials | Run guides, work plans, references, and deliverables |
| [tests/](tests/) | Automated checks | Tests for models, metrics, file integrity, and recovery |
| `tmp/` | Local previews and recovery state | Drafts, short test runs, and files needed to resume work |

## Find code by task

```text
solar_forecasting/
  data_preparation/        Collect, clean, and assemble datasets
  models/                  Implement forecasting models
  experiments/             Train, evaluate, optimize, and quantize models
  reporting/               Calculate metrics, audit results, and generate figures and PDFs
  monitoring/              Monitor queues, track processes, and resume runs
  publishing/              Prepare manuscripts, presentations, and synchronization
  utils/                   Share settings and utility functions
```

Each directory groups commands with the functions they use. Look up the
module in the [command catalog](solar_forecasting/commands.md). For example, run
the following command from the repository root to view quantization options.

```powershell
.\.venv\Scripts\python.exe -m solar_forecasting.experiments.run_all_model_quantization --help
```

## Locate experiment outputs

```text
results/
  <experiment_name>/       Forecasts, metrics, settings, and manifests
  models/                  Archived trained models
  reports/                 Analyses, audits, and dashboards by topic and date
  pdf/                     Exported PDFs for reading and distribution
```

Keep each experiment's files together. For a PDF report, the generator
belongs in `solar_forecasting/reporting/`, the exported document in
`results/pdf/`, and the reproduction instructions in `docs/`.

The thesis manuscript draws on the local run in
`results/corrected_multiresolution_evaluation_v2/`. The public repository
omits the full set of individual forecasts for this run. The
[results index](results/README.md) identifies the source of the reported
numbers and distinguishes it from earlier runs.

## Research materials

- [Thesis manuscript and supplement](papers/unified_paper/)
- [EA019 thesis work plan](docs/work_plan/)
- [Dated packages for the supervisors](docs/advisor_submissions/)
- [Reference papers, images, and templates](docs/reference_materials/)
- [Guides and protocols for running and interpreting the study](docs/README.md)

Keep the hourly, daily, and monthly datasets in `data/raw/`. They cover
different time resolutions or periods and serve distinct purposes.

## Find a file from an earlier checkout

| Previous location | Current location |
|---|---|
| `codigo_fonte/` | [solar_forecasting/](solar_forecasting/) |
| `dados/brutos/` | [data/raw/](data/raw/) |
| `artigos/` | [papers/](papers/) |
| `documentacao/` | [docs/](docs/) |
| `resultados/relatorios/` | [results/reports/](results/reports/) |
| `testes/` | [tests/](tests/) |

For the active study, use the [research project map](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/docs/project_map.md).
It traces a comparison from the task definition to the published paper.

The [path resolver](solar_forecasting/utils/paths.py) uses a
[name lookup table](solar_forecasting/utils/legacy_paths.json) to locate archived
files. Historical run IDs, CSV headers, serialized model names and raw logs
retain their original spelling. Use the ID as recorded when joining tables.

The [migration record](docs/organization/code_migration_20261027.json)
records the earlier code reorganization. The
[archived source files](docs/organization/source_snapshot_20261027.zip)
preserve the exact bytes used in earlier audits. Historical manifests describe
the environment and paths in use at the time of each run.

The [historical directory inventory](docs/organization/folder_inventory.csv)
lists file counts and disk usage at the time of the snapshot. Parent directories include their
subdirectories, so summing all rows would count some files more than once.
The inventory excludes Git metadata, environments, tools, caches, and `tmp/`.

The `.venv/`, `.tools/`, and `.git/` directories hold the local environment,
tools, and version history. Inspect files in `tmp/` individually before
removing them. Some contain recovery state for unfinished runs.
