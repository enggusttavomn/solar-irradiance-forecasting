# Technical review of the multiresolution thesis paper

**September 7, 2026 · EA019 archive**

This review covered the main paper, supplement, IEEE layout, and supporting
files in `artigos/revista_unificado`. It compared the pseudocode with the
experiment implementation, checked citations against primary sources and
publisher metadata, and recomputed the results from saved forecasts.
The record describes the TimesNet and DilatedRNN thesis paper as it stood
on that date.

## Revisions

- **Algorithm scope.** The main and supplementary pseudocode, diagram,
  and methods section were revised to focus on TimesNet and DilatedRNN.
  The revision removed the XGBoost and LSTM branches from the algorithms,
  the detailed tree description, and the two XGBoost references added in
  the preceding review. The benchmark and results documentation retained
  the other models.
- **Bibliography.** The review corrected authorship in six entries, aligned
  the initials in Ahmed et al. with the verified names, classified TimesNet
  as a conference paper, completed the IRENA report title, and replaced
  the broken Ford link with an accessible official announcement.
- **Pseudocode.** The revision specified the rFFT amplitudes and indices,
  network dimensions, dilations, validation forecasts, reinitialization,
  scaling at each cutoff, import of the hourly file, and the order of
  averaging forecasts across seeds and applying the zero floor. The core
  TimesNet and DilatedRNN equations matched the implementation.
- **Attribution and metrics.** The paper clarified the compact adaptation
  of TimesNet, corrected the citations supporting the explanations of
  nRMSE and R², and documented how the code handles a sum of squares
  numerically indistinguishable from zero.
- **Related work.** The review corrected the descriptions of Huang's
  forecast weather data, Chow's qualitative GHI assessment, Zhao's weather
  inputs, Ozoegwu's month variable, and Cheng's daytime coverage. The
  bibliography retained Zhao's original title. The discussion used
  “solar radiation” because the available excerpts did not establish
  the unit unambiguously.
- **Unused table.** The review corrected 29 TimesNet values in
  `tables/terminal_location_comparison.tex`, a file excluded from the
  main documents. It checked all 40 site–task groups and their
  best-performing models.
- **IEEE layout.** Changes to figure and table spacing eliminated vertical
  overflow in the results section.

## Validation

- The audit covered all 52 original references. All 38 original DOIs
  resolved to publisher metadata. The final bibliography had 52 records,
  of which 49 were cited.
- The review checked 725,700 forecast rows, 10,440 site-level metric rows,
  and 1,044 macro-averaged rows. **All 276 numerical checks passed.**
  The largest numerical discrepancy was approximately 3.55 × 10⁻¹⁴,
  below the tolerance of 10⁻⁸.
- The checks confirmed model rankings, percentages, units, seeds,
  cumulative horizons, individual lead times, weather cases, and three
  seven-day profiles.
- Instantiating the networks without training confirmed all 12 parameter
  counts.
- All 44 existing tests passed for Overleaf export, the comparison between
  the two main models, TimesNet, and direct forecasting with DilatedRNN.
- The numerical results in the paper and supplement agreed with the
  reference artifacts.

## Review records

| Record | Coverage |
|---|---|
| [Bibliographic inventory](bibliografia.md) | All references and sources |
| [Pseudocode review](pseudocodigos.md) | Correspondence with the implementation |
| [Literature review](literatura.md) | Evidence for the ten studies examined. All five recommended corrections were applied. |
| [Publisher metadata](metadados_bibliograficos.json) | Bibliographic data consulted |
| [Revised source manifest](manifesto_fontes_revisadas.json) | Sources for the reviewed version |
| [Independent results audit](resultados.md) | Summary of the numerical checks |
| [Detailed numerical audit](../../artigo_revista_unificado/auditoria_resultados_20260907/auditoria_numerica.json) | Numerical verification records |
| [LaTeX and PDF checks](validacao_documentos.json) | Final build validation |
| [Overleaf verification](overleaf_verificado.json) | Dependencies and synchronization of the revised focus at the time |

## Limits of verification

The bibliography review distinguished publisher metadata, accessible
primary-source excerpts, and full-text readings. Some publishers blocked
full downloads of papers and reports. The inventory records the sources
and access limitations. The review did not establish that every reference
had been read in full or reproduce third-party experiments. The study's
own forecasts were audited without retraining the models.

The build could still report font substitutions in the IEEE layout under
Tectonic and missing ICLR page numbers for the TimesNet reference.
The bibliography left unverified page numbers blank.

## Document status for this build

The main paper had 19 pages, the supplement 9, and the IEEE layout 19.
The final PDFs contained no unresolved citations or cross-references,
duplicate keys, replacement characters, or vertical or horizontal
overflow. The [separate review before sharing](../revisao_pre_envio_20260907/)
recorded the page counts for its own package.

The historical outputs were `main.pdf`, `supplementary_material.pdf`,
and `main_ieee.pdf`. The repository provides the corresponding LaTeX
entry points for the [main paper](../../../artigos/revista_unificado/main.tex),
[supplement](../../../artigos/revista_unificado/supplementary_material.tex),
and [IEEE layout](../../../artigos/revista_unificado/main_ieee.tex).
The manifest above identifies the exact sources reviewed on September 7.
