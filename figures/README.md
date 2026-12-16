# Reproducing the figures

Activate a Python 3.12 environment and run these commands from the repository root.

```sh
python -m pip install -r requirements/figures.txt
python -m figures
```

The generator reads the [validated metrics](../analysis/audit.py) and [site context files](../data/context/). After installation, it runs offline without a GPU or API access. It writes six PDFs per language to `build/figures/en/` and `build/figures/pt/`. Subsequent runs replace only those copies. The manuscripts use the files in the [English](../papers/en/figures/) and [Portuguese](../papers/pt/figures/) source directories.

| Figure | Source | What to check |
|---|---|---|
| 1 | [map.py](map.py) | The geographic CSV supplies site coordinates and climate classes sampled at 1 km resolution. The map background uses the 0.5° grid from Beck et al. |
| 2 and 3 | Study design ([EN](../papers/en/figures/pipeline.tex) · [PT](../papers/pt/figures/pipeline.tex)) and training and testing ([EN](../papers/en/figures/temporal_protocol.tex) · [PT](../papers/pt/figures/temporal_protocol.tex)) | LaTeX draws these black-and-white diagrams in TikZ when compiling each manuscript. |
| 4 | [comparisons.py](comparisons.py) | Cumulative MAE with unquantized inputs. Forecasting the next month's mean GHI is a separate task. |
| 5 | [comparisons.py](comparisons.py) | At each site, subtract TimesNet MAE from the deterministic baseline's MAE. All ten sites use the baseline with the lowest average MAE for that task. |
| 6 | [comparisons.py](comparisons.py) | Subtract TimesNet MAE from the best competitor's MAE. Within each panel, all five models use the same input precision. |
| 7 | [week.py](week.py) | The upper panel shows 168 hours of GHI and both deterministic forecasts. The lower panel shows MAE for all five models across the 363 forecast origins in 2024 at Hyundai Metaplant Georgia. |
| S1 | [ranking.py](ranking.py) | Ranking by cumulative MAE with unquantized inputs for five models and 12 horizons. |

[style.py](style.py) defines the colors and markers. The axis limits reflect the data in the paper. If a new series exceeds the plotted range in Figure 4 or 7, the generator requests a review of the limits before plotting the series.

When reproducing the figures on another system, compare the scales, values and labels with the manuscript PDFs. Font and graphics library versions can change the binary encoding of a PDF even when it looks identical.
