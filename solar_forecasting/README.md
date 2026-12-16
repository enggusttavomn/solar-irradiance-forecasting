# Source code

The project groups programs and commands by task under `solar_forecasting/`.

| Directory | Purpose |
| --- | --- |
| [`data_preparation/`](data_preparation/) | Query data sources, clean records, and build datasets |
| [`models/`](models/) | Implement forecasting models by family |
| [`experiments/`](experiments/) | Train, evaluate, tune, and quantize models |
| [`reporting/`](reporting/) | Calculate metrics, run audits, and generate charts and PDFs |
| [`monitoring/`](monitoring/) | Monitor queues, processes, dashboards, and resumed runs |
| [`publishing/`](publishing/) | Prepare papers and presentations and synchronize publications |
| [`utils/`](utils/) | Provide shared configuration and utility functions |

See the [command reference](commands.md) and run modules from the repository
root. For example, these commands list the options for a forecasting experiment
and the progress dashboard.

```bash
python -m solar_forecasting.experiments.multiresolution_experiment --help
python -m solar_forecasting.monitoring.quantization_progress_dashboard --help
```

## Key modules

- `data_preparation/monthly_dataset.py` builds the monthly dataset for all sites.
- `models/hourly_timesnet.py` implements the TimesNet components.
- `experiments/multiresolution_experiment.py` coordinates the hourly, daily, and monthly tasks.
- `reporting/metrics.py` computes and saves evaluation metrics.
- `publishing/unified_paper_artifacts.py` prepares the manuscript files.

See [`../data/`](../data/) for inputs, [`../results/`](../results/)
for outputs including PDFs and reports, and [`../docs/`](../docs/)
for instructions.

The [migration log](../docs/organization/code_migration_20261027.json)
identifies the ZIP archive of the source files as they stood before the
reorganization.
