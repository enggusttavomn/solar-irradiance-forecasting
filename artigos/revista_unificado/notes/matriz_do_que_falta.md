# Experiment and content checklist

This checklist covers the historical September 2026 comparison of TimesNet
and DilatedRNN in the undergraduate thesis (TCC).

## Scope

The unified study draws on the IEEE paper on TimesNet and the BTSym paper on
DilatedRNN. It excludes the MCSM paper and the DeepNPTS approximation.
[Cabral et al. (2026)](https://doi.org/10.1016/j.solener.2026.114964)
provided a reference for the paper's structure.

## Evidence from the original studies

| Resolution | Model | Input | Output | Period | Status |
| --- | --- | ---: | --- | --- | --- |
| Hourly | TimesNet | 336 h | Direct 72 h forecast, also evaluated over the first 24 and 48 h | 2019–2024 | Complete |
| Monthly | DilatedRNN | 12 months | 1 month | 2019–2024 | Complete |

## Additional experiments for comparable evaluations

| Experiment | Status | Design |
| --- | --- | --- |
| Hourly DilatedRNN | Complete | Extended to 336 h → 72 h using seed 42, with a one-to-one match to the TimesNet results |
| Monthly TimesNet | Complete | 12 → 1 and 12 → 6 months with five seeds |
| Daily TimesNet | Complete | 365 → 30 days, with horizons fixed before testing |
| Daily DilatedRNN | Complete | Same samples, forecast origins, and rules as the daily TimesNet task |
| Multimonth TimesNet and DilatedRNN | Complete, exploratory | Direct six-month output with seven test origins per site |

The original experiment used `../../../resultados/avaliacao_multirresolucao_corrigida_v2/`.
See the [historical input requirements](../README.md#regenerating-the-historical-tables-and-figures)
before attempting a rerun. Summaries and contextual data are in
[`../../../resultados/artigo_revista_unificado/`](../../../resultados/artigo_revista_unificado/).

## Completed work

- Organized the literature review by target, available information, and horizon.
- Defined temporal resolution and forecast horizon together.
- Documented the Köppen–Geiger climate classes for all ten sites.
- Prepared a world map with insets for nearby sites.
- Used independent NASA POWER meteorological data only after evaluation.
- Applied a prespecified rule across all sites to select the largest gain and loss.
- Used five seeds for the daily and monthly tasks.
- Explained the single seed in the hourly protocol.
- Recorded hyperparameters, timing rules, versions, and hashes in the appendix.
- Reported aggregate metrics, site-level results, variability, and paired comparisons.
- Discussed statistical and meteorological limitations and external validity.

## Actions before submission

- Replace the descriptions of the two source manuscripts with formal citations
  once public publication details or authorized submission metadata are available.
- Recompile all three documents after final edits and inspect the PDFs.
  The September 2026 revision used Tectonic locally.
- Complete the selected journal's data and code availability, funding,
  CRediT, and conflict of interest statements at submission. Confirm the
  details with the authors.

## Research integrity

- Keep numerical comparisons within the same forecasting task. Hourly and
  monthly errors have different interpretations.
- Describe a one-step monthly forecast as one month ahead.
- Require independent meteorological evidence before identifying rain.
- Report unfavorable sites and metrics alongside favorable ones.
- Leave missing results explicit. Never invent or interpolate them.

## Revision of 6 September 2026

- An [independent audit](../../../resultados/artigo_revista_unificado/auditoria_topico5_20260906/)
  checked the results against saved forecasts.
- The main table compares TimesNet and DilatedRNN at each cumulative horizon.
- Supplementary Table S1 and Figure S1 retain the complete benchmark.
- The main text links three algorithms to the method diagram.
- Section 5.7 shows seven-day profiles at three sites. Each profile combines
  the first 24 hours of seven daily forecasts. No model produced a direct
  168-hour forecast.
- The [structure notes](mapeamento_article_thales.md) explain how the article
  by Thales Wulfert Cabral and coauthors informed the organization and level
  of detail. The results, figures, and procedures come from this experiment.
