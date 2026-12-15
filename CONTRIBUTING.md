# Contributing to the solar irradiance study

The active research branch is [`ic`](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic). It has a separate history from [`main`](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/main), which preserves the earlier undergraduate thesis (TCC). For work on the five-model paper, start from `ic` and select `ic` as the pull request base. Keep temporary branches short-lived and remove them after merging.

Focus each review on one change. Describe the affected files or tables, explain the reason for the change and report the test results. Use English for documentation and commit messages, and keep the English and Portuguese manuscripts consistent. Use paths relative to the repository root.

## Run the checks

Run these commands from the repository root with Python 3.12.

```sh
python -m unittest discover -s tests -v
python -m verificacao
python -m analise
git status --short
```

The [continuous integration workflow](.github/workflows/verificar.yml) repeats the tests and audit, compares the generated summaries with the committed copies and regenerates the figures. It does not publish the manuscripts.

## Review the affected outputs

- **Manuscripts and figures.** Review both languages, the supplements and the IEEE version. Follow the [build instructions](artigos/README.md) and [figure guide](figuras/README.md) to generate copies under `build/`. Compare them with the existing PDFs before replacing the reading copies.
- **Analysis.** Add a regression test in [tests/](tests/). Compare `build/analise/` with [resultados/](resultados/). To update the offline report from verified metrics, run `python -m analise.pagina`. Edit the [HTML template](analise/modelo.html) to change its layout.
- **New experiments.** Give each run a unique identifier. Record the data sources, protocol, time cutoffs, dependencies, hardware, seeds and site-level metrics. Use a separate working copy because the original experiment programs can write to `resultados/`.
- **Reference files.** Investigate any mismatch with the [SHA-256 manifest](SHA256SUMS). When replacing a reference, document its provenance and the reason for the change. Verify the replacement and update only its entry. If the scope changes, update the file count in the integrity test and the README.

## Before sharing

Inspect `git diff --cached --stat` and review the staged files. Keep credentials, virtual environments, personal paths, caches and temporary outputs out of Git. Preserve authorship and data attribution. Keep the 2024 test results separate from historical comparisons.
