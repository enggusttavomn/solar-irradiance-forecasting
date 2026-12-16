# Project map

## Start here

The `ic` branch contains the five-model solar irradiance study. The earlier
thesis on `main` uses a different evaluation protocol.

- **Read the paper** in [English](../papers/pdf/paper_en.pdf) or
  [Portuguese](../papers/pdf/paper_pt.pdf). The [PDF folder](../papers/pdf/)
  also contains both supplements and the IEEE version.
- **Compare the models** across [16 task and input combinations](../results/summary.md)
  or download the [summary CSV](../results/summary.csv).
- **Share the study** using the [complete ZIP](https://github.com/enggusttavomn/solar-irradiance-forecasting/archive/refs/heads/ic.zip).
  Extract the entire folder and open [index.html](../index.html) in a browser.
  The offline reader uses relative links to the papers and figures.

## Trace a result

How did TimesNet score **47.91 W/m²** at 72 hours?

1. The [task definitions](../protocol/tasks.json) specify a 336-hour input
   window for `hourly_72_extension`. The score includes all 72 forecast steps.
2. In the [source index](../data/evidence/sources.csv), select TimesNet,
   that hourly task and the unquantized input condition. The entry identifies
   the [archived errors by site](../data/evidence/sites/).
3. In [site metrics](../results/site_metrics.csv), select the same combination
   and horizon 72. Average the ten site MAEs with equal weights. The
   [aggregate table](../results/macro_metrics.csv) gives approximately 47.91446 W/m².
   The [summary code](../analysis/summary.py) ranks models before rounding.

The [data guide](../data/README.md) describes the [raw GHI series](../data/raw/),
[external datasets](../data/external/) and [site context](../data/context/).
The [protocol](../protocol/README.md) explains the [scaling files](../protocol/scales/)
and [training records](../protocol/method_sources.json).

## What to edit

| Change | Edit | Regenerate and review |
|---|---|---|
| Manuscript | [English LaTeX](../papers/en/) and [Portuguese LaTeX](../papers/pt/) | Follow the [build guide](../papers/README.md) for the five PDFs. |
| Comparisons | [Metric checks](../analysis/audit.py) and [summary logic](../analysis/summary.py) | Run `python -m analysis` and compare the generated summaries with [results](../results/). |
| Offline reader | [Template](../analysis/template.html) and [page generator](../analysis/page.py) | Run `python -m analysis.page` to rebuild `index.html`. |
| Figures | [Plotting code](../figures/) | Follow the [figure guide](../figures/README.md) and run `python -m figures` to review both languages. |

Keep archived inputs and published metrics unchanged when editing the text
or layout. Review generated files before replacing published copies.

## Verify the study

Run these checks from the repository root with Python 3.12.

```sh
python -m verification
python -m analysis
python -m unittest discover -s tests
```

The [verification code](../verification/) checks the [reference hashes](../SHA256SUMS),
rebuilds the metric tables from archived evidence and checks both manuscripts.
The [tests](../tests/) cover the analysis and verification steps.

For a separate calculation of both deterministic baselines, follow the
[experiment guide](../docs/experiments.md) and run
`python -m solar_forecasting.verify_baselines`. The [research code](../solar_forecasting/)
includes [data preparation](../solar_forecasting/data_preparation/),
[models](../solar_forecasting/models/), [experiments](../solar_forecasting/experiments/),
[reporting](../solar_forecasting/reporting/) and [utilities](../solar_forecasting/utils/).
Some neural network training artifacts are missing from the archive.

## Read historical identifiers

The [path resolver](../solar_forecasting/utils/paths.py) maps old directory
and file names to the current layout using a [lookup table](../solar_forecasting/utils/legacy_paths.json).
Run IDs, column names and model labels in the evidence retain their original
spelling so that the tables can still be matched to the archived runs.
Use those exact keys when joining records across files.
