# Unified journal paper

This directory on `main` preserves the September 2026 manuscript from the
undergraduate thesis (TCC). For the current five-model study in English and
Portuguese, see the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

The historical paper extends two earlier studies.

- The [IEEE paper](../ieee/artigo.tex) used TimesNet to forecast hourly
  global horizontal irradiance (GHI).
- The [BTSym'26 paper](../btsym26/main.tex) used DilatedRNN to forecast
  monthly GHI.

The MCSM paper and the DeepNPTS approximation fall outside this comparison.
Keep the original papers unchanged when revising the unified manuscript.

The original hourly and monthly results address different tasks. To compare
the two architectures, the study aligns samples, forecast origins, inputs,
and postprocessing within each task. The
[experiment and content checklist](notes/matriz_do_que_falta.md) records the
completed work and its limitations.

## Findings as of 11 September 2026

**Multi-Resolution Solar Irradiance Forecasting: A Comparative Study of
TimesNet and DilatedRNN**

DilatedRNN achieved lower cumulative mean absolute error averaged over sites
(macro-MAE) at the full horizon in three of four tasks. The largest reduction
relative to TimesNet was 6.38% for one-month forecasts. DilatedRNN had lower
MAE at six of ten sites and in four of five paired runs with matching seeds.
TimesNet led at the hourly resolution. The daily and six-month margins were
small. The task count is descriptive and establishes neither an overall
score nor statistical superiority.

The revision retained the full benchmark, numerical results, tables,
figures, and experimental protocol. The supplement and IEEE layout use the
same title as the primary manuscript.

## Files

| File or directory | Purpose |
| --- | --- |
| [`main.tex`](main.tex) | Primary manuscript in the Elsevier 5p layout with Times and two columns |
| [`main_ieee.tex`](main_ieee.tex) | IEEE layout using the same sections |
| [`supplementary_material.tex`](supplementary_material.tex) | Reproducibility details and full benchmark |
| [`references.bib`](references.bib) | Shared bibliography |
| [`sections/`](sections/), [`tables/`](tables/), [`figures/`](figures/), [`appendices/`](appendices/) | Manuscript components |
| [`../../resultados/artigo_revista_unificado/`](../../resultados/artigo_revista_unificado/) | Geographic and meteorological context, summaries, and audit records |

The manuscript uses PNG files and a TikZ diagram. Retain SVG files as
editable sources and convert them to a supported format before including
them in LaTeX.

## Building the documents

With `latexmk` installed, run the following commands from this directory.

```text
latexmk -pdf main.tex
latexmk -pdf main_ieee.tex
latexmk -pdf supplementary_material.tex
```

The three compiled documents are excluded from version control here so
they cannot drift out of sync with their sources. Build the final PDFs
locally or in Overleaf, then publish the approved files as release or
submission artifacts.

## Overleaf publication

The [GitHub Actions workflow](../../.github/workflows/sincronizar-overleaf.yml)
requires a manual start on `main`, a dedicated thesis destination in the
`TCC_OVERLEAF_PROJECT_ID` repository variable, and the `OVERLEAF_TOKEN`
secret. The workflow updates the manuscript and supplement dependencies
and preserves other files. Back up edits to files with matching names.
Keep both current research projects separate from the thesis.

The optional local monitor groups consecutive saves, commits changes in
this directory to the working branch, and pushes them to GitHub. A push alone
does not publish to Overleaf. The current English and Portuguese manuscripts
use separate Overleaf projects.

## Results and pseudocode revision of 7 September 2026

The main comparison identifies which of TimesNet and DilatedRNN has lower
error for each task and horizon. The supplement includes the full benchmark,
including models that outperform both architectures.

| File | Content |
| --- | --- |
| [`sections/04_algorithm_protocol.tex`](sections/04_algorithm_protocol.tex) | Data preparation, epoch selection, and refitting after the common protocol |
| [`sections/04_algorithm_timesnet.tex`](sections/04_algorithm_timesnet.tex) and [`sections/04_algorithm_dilatedrnn.tex`](sections/04_algorithm_dilatedrnn.tex) | Direct forecasting architectures alongside the corresponding methods |
| [`sections/04_algorithms.tex`](sections/04_algorithms.tex) | Compatibility file collecting the three algorithms |
| [`tables/vencedores_por_horizonte.tex`](tables/vencedores_por_horizonte.tex) | Main comparison, with differences calculated before rounding |
| [`figures/perfis_sete_dias.png`](figures/perfis_sete_dias.png) | Three seven-day profiles assembled from the first 24 hours of each daily forecast |
| [Independent audit](../../resultados/artigo_revista_unificado/auditoria_topico5_20260906/RELATORIO.md) | Forecast and metric checks |
| [Revision files](../../resultados/artigo_revista_unificado/revisao_20260907/) | CSV files and manifest for the revised tables and figures |

The revision improved the readability of the tables and seven-day profiles,
updated supplement references and numbering, and moved each algorithm next
to its explanation. The audited values stayed unchanged. All three documents
were compiled with Tectonic during this revision.

### Regenerating the historical tables and figures

The [revision manifest](../../resultados/artigo_revista_unificado/revisao_20260907/manifesto_revisao.json)
records the input checksums. The generator expects two historical directories
relative to the repository root.

- `resultados/avaliacao_multirresolucao_corrigida_v2/` holds the four task runs.
- `resultados/artigo_revista_unificado/artefatos_resultados_corrigidos_FINAL/`
  holds the audited summaries.

Both paths are absent from this checkout. The archived
[multiresolution runs](../../resultados/avaliacao_multirresolucao/) and
[summary files](../../resultados/artigo_revista_unificado/artefatos_resultados/)
have different checksums for key inputs. Verify the original inputs against
the manifest before regenerating the September outputs.

With the historical inputs in place, run the following command from the
repository root. It uses saved forecasts without retraining the models.

```bash
python -m codigo_fonte.analises_e_relatorios.gerar_comparacao_focal_artigo
```
