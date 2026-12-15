# Solar irradiance forecasting at electric vehicle factory locations

**Which forecasting tasks favor TimesNet?** We compared TimesNet, Transformer, LSTM, persistence and the annual seasonal naïve method at ten sites in Brazil, Mexico and the United States. The study uses estimates of global horizontal irradiance (GHI) from the National Solar Radiation Database (NSRDB) for 2019–2024.

Gustavo de Melo Nascimento · Thales Wulfert Cabral · Gustavo Fraidenraich<br>
School of Electrical and Computer Engineering, University of Campinas (Unicamp), Brazil

**`ic` is the active research branch.** Its [commit history](https://github.com/enggusttavomn/solar-irradiance-forecasting/commits/ic/) is independent of [`main`](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/main), which preserves the earlier undergraduate thesis (TCC). Use `ic` for the five-model study and its supporting data.

[Download the complete study (ZIP)](https://github.com/enggusttavomn/solar-irradiance-forecasting/archive/refs/heads/ic.zip) · [View all 16 comparisons](resultados/resumo.md) · [Verify the results](#how-to-verify-the-paper)

## Paper and supplementary material

| Language | Paper | Supplement | LaTeX sources |
|---|---|---|---|
| English | [Full paper](artigos/pdf/artigo_en.pdf) · [IEEE format](artigos/pdf/artigo_ieee.pdf) | [Supplement](artigos/pdf/suplemento_en.pdf) | [English sources](artigos/en/) |
| Portuguese | [Full paper](artigos/pdf/artigo_pt.pdf) | [Supplement](artigos/pdf/suplemento_pt.pdf) | [Portuguese sources](artigos/pt/) |

To explore the results offline, extract the entire ZIP and open [index.html](index.html) in a browser. Choose an input precision and expand any task to compare the five models at all ten sites. No installation is required.

## 2024 test results

With unquantized inputs, TimesNet achieved the lowest mean absolute error (MAE) in three tasks. Transformer achieved the lowest MAE for the next month's mean GHI and the lowest root mean squared error (RMSE) in three tasks. Each site contributes equally to the average.

| Task | Lowest MAE (W/m²) | Second-lowest MAE (W/m²) | Reduction vs. second place | Sites where TimesNet ranked first |
|---|---:|---:|---:|---:|
| 72 hours | **TimesNet · 47.91** | Transformer · 53.21 | 9.95% | 10 of 10 |
| 30 days | **TimesNet · 42.17** | Transformer · 43.88 | 3.90% | 9 of 10 |
| 1 month | **Transformer · 13.12** | TimesNet · 13.86 | 5.32% | 2 of 10 |
| 6 months | **TimesNet · 14.20** | Transformer · 14.43 | 1.61% | 3 of 10 |

The six-month task illustrates why site-level results matter. TimesNet had the lowest average MAE but ranked first at only three sites. With seven forecast origins per site, this result is exploratory. The comparison is retrospective because preliminary 2024 results informed further tuning of TimesNet.

[![Cumulative MAE for the five models across forecast horizons with unquantized inputs](docs/horizontes.png)](artigos/en/figures/horizontes_cinco_modelos.pdf)

*Figure 4. Each point includes all forecast steps through the indicated horizon. The one-month task uses separately trained models. Compare models within each panel.*

## How to verify the paper

To work with Git, clone the active branch.

```sh
git clone --single-branch --branch ic https://github.com/enggusttavomn/solar-irradiance-forecasting.git irradiancia-ic
cd irradiancia-ic
```

From the root of the clone or extracted ZIP, run the following commands with **Python 3.12**. All three run offline with the standard library and require no GPU.

```sh
python -m verificacao
python -m analise
python -m unittest discover -s tests -v
```

| Command | What it checks |
|---|---|
| `python -m verificacao` | Checks [190 reference files](SHA256SUMS), 21,920 daily records and 526,080 hourly records. Verifies temporal cutoffs and scaling, reconstructs both CSVs in `build/recorte/` and checks 512 values across Tables 6–10 of the English and Portuguese LaTeX manuscripts. |
| `python -m analise` | Recomputes site averages from 2,400 site-level rows, checks 240 aggregate rows and writes 16 comparisons to `build/analise/`. The repository includes the summaries in [Markdown](resultados/resumo.md) and [CSV](resultados/resumo.csv). |
| `python -m unittest discover -s tests -v` | Runs the [test suite](tests/), including cases with missing observations, aggregation errors and discrepancies between languages. |

### Optional reproduction steps

To recalculate the two deterministic baselines from GHI or regenerate the figures, create a virtual environment with `python -m venv .venv`. Activate it with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash.

| Goal | Install | Run |
|---|---|---|
| [Verify 5,280 values for persistence and the annual seasonal naïve method](docs/experimentos.md) | `python -m pip install -r requirements/experimentos.txt` | `python -m codigo_fonte.verificar_referencias` |
| [Generate 12 figure PDFs across both languages](figuras/README.md) | `python -m pip install -r requirements/figuras.txt` | `python -m figuras` |
| [Recompile all five documents and their TikZ diagrams](artigos/README.md) | Tectonic 0.17.0 | [Build commands](artigos/README.md#build-the-documents) |

**Neural network reproducibility.** This branch includes the implementations, configurations and metrics for TimesNet, Transformer and LSTM. The archived metrics support reconstruction of the tables. The archive contains only a subset of the model weights, individual predictions and training records. Reproducing the full training runs would require recovering the [missing artifacts](docs/experimentos.md#reproducibility-limits).

## Repository guide

| Directory | Contents |
|---|---|
| [dados/](dados/README.md) | NSRDB series, external sources, data dictionary and evidence for the tables |
| [protocolo/](protocolo/README.md) | Dates, forecast windows, seeds, hyperparameters, scaling and provenance |
| [codigo_fonte/](codigo_fonte/) | Original research code and the baseline verification program |
| [verificacao/](verificacao/) | File integrity, time series coverage, CSV reconstruction and LaTeX table checks |
| [analise/](analise/) | Model comparisons and offline report generation |
| [resultados/](resultados/) | [Site-level metrics](resultados/metricas_locais.csv), [site averages](resultados/metricas_macro.csv) and summaries |
| [figuras/](figuras/README.md) and [artigos/](artigos/README.md) | Plots, maps, manuscript sources and PDFs |

See [CONTRIBUTING.md](CONTRIBUTING.md) for the review process and [CITATION.cff](CITATION.cff) for citation metadata. Credit the [original data providers](dados/README.md) when sharing the results.
