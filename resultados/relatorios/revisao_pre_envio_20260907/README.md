# Review before sharing the thesis with the supervisors

**September 7, 2026 · EA019 archive**

The review found the main paper and supplementary material ready to share
with the supervisor and co-supervisor. This assessment did not constitute
institutional or editorial approval. No messages or files were sent to
the supervisors as part of the review.

## Changes and checks

- **EA019 work plan.** The final deadline changed from November 9 to
  November 2, 2026. The analysis, writing, and video stages were moved
  forward to finish by November 1. Asterisks with no corresponding note
  were removed from “DESCRIÇÃO”. The plan retained its actual preparation
  date of September 7, 2026. Edits open in Word and previous copies were
  preserved in the local `backup/plano/` directory for this review.
- **Scientific text.** The paper now specified the 1980–2016 period for
  the Köppen–Geiger classification and defined confidence as agreement
  among the 12 maps used by Beck et al. The TimesNet description distinguished
  reversing window standardization from the subsequent conversion to
  physical units.
- **Documentation.** The repository README and results index identified
  `avaliacao_multirresolucao_corrigida_v2/` as the local source for this
  manuscript and explained that the public snapshot omitted the full
  forecast package.
- **IEEE layout.** Adjustments to spacing specific to this layout resolved
  vertical overflow in the results section.
- **PDFs.** The main paper, supplement, and IEEE version were recompiled
  from the sources available at the time. SHA-256 checks confirmed that
  the saved copies matched the compiler outputs.

## Validation

- An independent check of 129 table values and best-performing models
  against the corrected CSVs found no discrepancies.
- The earlier numerical audit recorded 276 successful checks. The team
  did not repeat that full audit during this review.
- All 44 existing tests for Overleaf export, the comparison between the
  two main models, and manuscript artifact generation passed.
- The bibliography contained 52 records. The main and IEEE versions cited
  49 keys, and the supplement cited 11. No keys were missing, labels
  duplicated, or cross-references unresolved.
- The main paper had 19 pages, the supplement 9, and the IEEE version 18.
  The final audit found no horizontal or vertical overflow, replacement
  characters, or unresolved reference markers.
- Visual inspection covered all 19 pages of the paper, all 9 pages of the
  supplement, and pages 12–13 of the IEEE version, where the layout had
  changed.
- Tectonic still reported underfull boxes and font substitutions in the
  IEEE version. These warnings affected neither compilation nor readability.
- The review involved no model training or changes to numerical results.

The [document validation record](validacao_documentos.json) and
[frozen source manifest](manifesto_fontes_congeladas.json) identify this
specific package. A [separate technical review](../revisao_revista_unificado_20260907/)
on the same date recorded a different IEEE page count for its own build.

## Administrative issue recorded at the time

The FEEC calendar for EA019 in the second semester of 2026 listed
**August 31, 2026** as the deadline for the work plan and **November 2,
2026** for the final report and video. The plan was dated September 7, 2026.
Any extension or administrative exception still needed confirmation from
the instructors or the academic office. The date was kept intact. Sharing
drafts with the supervisors for review was separate from formal submission.

The review consulted the [FEEC thesis calendar](https://site.fee.unicamp.br/cg/tcc-trabalho-de-conclusao-de-curso)
and [Beck et al. (2018) on the Köppen–Geiger classification and confidence](https://www.nature.com/articles/sdata2018214)
on September 7, 2026.

## Final work plan and access restrictions

Word exported the corrected plan directly. The DOCX remained saved and
open at its original location. Both the PDF in the project root and the
copy prepared for sharing were updated. Each had two pages, showed the
November 2, 2026 deadline, omitted the old date, and included all references.
Inspection of both pages with PDFium confirmed that the text and tables
were legible, with no clipping. The distortion in the initial rendering
was specific to the PDF.js renderer used during the review.

Word's standard export retained the organization's **NASCA DRM** protection
on both the DOCX and PDF. A native Windows read confirmed the protected
header. Access through Word and authorized processes on that computer
did not establish whether the supervisors could open the files externally.
Sharing the plan required an authorized method that granted the recipients
access. The review left all protections intact.

The paper and supplement prepared for sharing were standard PDFs with
`%PDF` headers. Both were identical to their corresponding compiler outputs.

## Reviewed package

Formatting edits to the supplement arrived during the review and were
incorporated into the package. The 38 preserved source files in the
review's local `fontes_entrega/` directory included the single-column
supplement. All nine pages were rechecked after recompilation. The text,
metrics, and bibliography were preserved. Later edits to the working
sources did not change the reviewed PDFs. The frozen source manifest
identifies the version prepared for delivery.
