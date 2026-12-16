# Solar irradiance forecasting

**[Active research study (`ic`)](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic)** · [English paper](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/papers/pdf/paper_en.pdf) · [Portuguese paper](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/papers/pdf/paper_pt.pdf) · [All 16 comparisons](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/results/summary.md) · [How to verify the paper](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic#how-to-verify-the-paper)

The [research project map](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/docs/project_map.md) traces a published score back to its inputs and code.

The `ic` branch has a separate Git history from `main`, which preserves the
undergraduate thesis (TCC). The two studies use different models and evaluation
protocols. Both examine global horizontal irradiance (GHI) at ten electric
vehicle manufacturing sites in Brazil, Mexico and the United States.

The active study compares TimesNet, Transformer, LSTM, persistence and the
annual seasonal naïve method. Review its [data](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic/data),
[protocol](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic/protocol)
and [experiments](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/docs/experiments.md).
To explore site-level results offline, [download the study ZIP](https://github.com/enggusttavomn/solar-irradiance-forecasting/archive/refs/heads/ic.zip),
extract it in full and open `index.html` in a browser.

## Undergraduate thesis (`main`)

[![Thesis tests](https://github.com/enggusttavomn/solar-irradiance-forecasting/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/enggusttavomn/solar-irradiance-forecasting/actions/workflows/tests.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)

The [thesis manuscript](papers/unified_paper/README.md) compares TimesNet,
DilatedRNN, LSTM, XGBoost, persistence, seasonal naïve forecasting and
climatology. Within each task, the models share forecast origins. Training
uses chronological splits and excludes test targets. We compute metrics for
each site before averaging them with equal weight.

| Resolution | Forecast horizon | Role | Random seeds |
|---|---|---|---|
| Hourly | Up to 72 hours | Extension | One (`42`) |
| Daily | Up to 30 days | Primary analysis | Five |
| Monthly | One month | Primary analysis | Five |
| Monthly | Up to six months | Exploratory analysis | Five |

**Reproducibility limit.** The four tasks draw on the local forecast package
`results/corrected_multiresolution_evaluation_v2/` identified in the
[supplement](papers/unified_paper/supplementary_material.tex). The
public checkout omits the full set of individual forecasts, so it cannot
reproduce every thesis metric from scratch. The [results index](results/README.md)
identifies the source for each revision.

### Project map

Start with the [project map](project_map.md), [visual overview](results/reports/ghi_project_overview.html)
or [directory guide](docs/project_structure.md).

| Area | Where to look |
|---|---|
| Code | [Source tree](solar_forecasting/) · [Models](solar_forecasting/models/) · [Experiments](solar_forecasting/experiments/) · [Command catalog](solar_forecasting/commands.md) |
| Data and results | [Inputs](data/) · [Run outputs](results/) · [Trained models](results/models/) · [Reports and dashboards](results/reports/README.md) · [Exported PDFs](results/pdf/) |
| Papers and protocols | [Manuscripts](papers/) · [Thesis paper](papers/unified_paper/) · [Documentation](docs/) |
| Validation | [Tests](tests/) · [CI workflow](.github/workflows/tests.yml) |

Audit records, file names and data keys retain their original wording,
including Portuguese, so existing scripts and manifests remain usable.
The [path mapping](docs/organization/code_migration_20261027.json)
and [source archive](docs/organization/source_snapshot_20261027.zip)
connect historical audits to the code used at the time.

### Set up and test the thesis code

Use **CPython 3.12**. On **Windows**, choose a short checkout path such as
`C:\src\ghi` because some audit files are deeply nested. From `C:\src`,
enable long paths for this clone.

```powershell
git clone -c core.longpaths=true https://github.com/enggusttavomn/solar-irradiance-forecasting.git ghi
cd ghi
```

On **Linux or macOS**, use the default checkout name.

```bash
git clone https://github.com/enggusttavomn/solar-irradiance-forecasting.git
cd solar-irradiance-forecasting
```

From the repository root, create a virtual environment with
`python -m venv .venv`. Activate it with `source .venv/bin/activate` on
Linux or macOS, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell.

For the same test suite that CI runs on Linux and Windows, install the
test dependencies and run pytest.

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-test.txt
python -m pytest -q
```

For training and evaluation, install the full environment, validated on CPU.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

### Run experiments

Review the options before starting a long run. Run these commands from the
root of the `main` checkout.

```bash
python -m solar_forecasting.experiments.multiresolution_experiment --help
python -m solar_forecasting.experiments.reference_monthly_experiment --help
python -m solar_forecasting.publishing.generate_unified_paper_artifacts --help
python -m solar_forecasting.experiments.run_all_model_quantization --help
python -m solar_forecasting.reporting.audit_all_model_quantization --help
python -m solar_forecasting.monitoring.quantization_progress_dashboard --help
```

On Windows, `open_progress_dashboard.cmd` runs the [PowerShell launcher](solar_forecasting/monitoring/open_progress_dashboard.ps1)
for the [training dashboard](results/reports/training_dashboard.html).

For a new NSRDB download, copy [`.env.example`](.env.example) to `.env`,
set `NREL_API_KEY` and `NREL_EMAIL`, and keep `.env` local. Product revisions
can change the data, so a fresh download may differ from the original series.

### Interpret the results

- The National Solar Radiation Database (NSRDB) provides modeled GHI estimates.
  The study includes no factory sensor measurements, electricity demand,
  production records or photovoltaic generation data.
- The ten sites form a nonrandom sample. Overlapping horizons reduce the
  independence of observations, and a single hourly seed cannot capture
  variation across initializations. The retrospective results apply to the
  configurations tested. They establish neither operational performance
  nor the general superiority of a model architecture.
- [Earlier multiresolution](results/multiresolution_evaluation/) and
  [monthly](results/canonical_monthly_evaluation/) runs document previous
  studies. Check the designated run, settings, seeds, SHA-256 hashes and
  completion status before citing results. Correction and `validation`
  folders may contain intermediate work. A `smoke` run checks software only.

## Contributing, citation and reuse

Read the [contribution guide](.github/CONTRIBUTING.md) before opening a pull
request. Follow the [security policy](.github/SECURITY.md) to report a
vulnerability. Use [CITATION.cff](CITATION.cff) or GitHub’s **Cite this
repository** option for attribution. The repository declares no reuse
license. Contact the authors before reusing or redistributing code, data
or manuscripts.
