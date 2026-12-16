# Thesis results

This directory contains forecasts, metrics, trained models, figures, PDFs,
analyses, and audits for the undergraduate thesis (TCC) on `main`.
For the current undergraduate research paper in English and Portuguese,
see the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).
The two studies use different evaluation protocols.

| Material | Location |
|---|---|
| Evidence for an individual experiment | Directory named for that run |
| Saved models | [`models/`](models/) |
| Analyses, audits, and dashboards | [`reports/`](reports/) |
| Exported PDFs | [`pdf/`](pdf/) |

See the [source code](../solar_forecasting/) for the programs that generate
these files and the [documentation](../docs/) for instructions.

## Sources for the thesis papers

The first three entries below refer to the September 7, 2026 revision of
the [multiresolution thesis manuscript](../papers/unified_paper/README.md).
Other papers and later experiments have their own records.

| Path | Role |
|---|---|
| `corrected_multiresolution_evaluation_v2/` | Local source for the 72-hour, 30-day, one-month, and six-month tasks |
| [`unified_paper/review_20260907/`](unified_paper/review_20260907/) | Selected comparisons, seven-day profiles, and the manifest for the derived materials |
| [`unified_paper/results_audit_20260907/`](unified_paper/results_audit_20260907/) | Numerical audit of forecasts and metrics |
| [`canonical_monthly_evaluation/`](canonical_monthly_evaluation/) | Reference monthly evaluation for the earlier papers and website |
| [`hourly_timesnet_evaluation/`](hourly_timesnet_evaluation/) | Original hourly run for the IEEE paper, used as the reference for the hourly extension |

**The public repository omits the full forecast package from
`corrected_multiresolution_evaluation_v2/`.** The original study kept the
complete source and derived files locally. A clone alone cannot reproduce
all manuscript metrics from individual forecasts. The supplement identifies
the package and its artifacts. A path in this index describes the role of
a directory and does not guarantee that all its contents are under version
control.

For later experiments, see the [TimesNet optimization protocol](../docs/timesnet_optimization_four_tasks.md)
and the [quantization study](../docs/all_model_quantization.en.md).

## Earlier results

`multiresolution_evaluation/` and `unified_paper/result_artifacts/`
preserve earlier versions of the evaluation and its consolidated results.
The audited consolidation in
`unified_paper/corrected_results_artifacts_FINAL/` predates
the September 7, 2026 revision.

Earlier stages also include the [corrected monthly evaluation](corrected_monthly_evaluation/),
the [superseded run with unregistered embeddings](legacy_monthly_evaluation_without_embeddings/),
the [exploratory network experiments](advanced_network_experiments/),
`all_sites/`, and `all_sites_monthly/`. To check the
multiresolution thesis manuscript, use the sources listed for its revision
above.

Treat local `smoke`, `validation`, correction, and visual review directories
as intermediate work until a validated run is explicitly designated as a
source. A name such as `corrigida` or a Git exclusion alone tells you
nothing about the scientific status of a run. For example, the thesis
uses the local `corrected_multiresolution_evaluation_v2/` package.

## Publication checks

Use a run as publication evidence only when `status_execucao.json` records
completion and eligibility for publication, the manifest and hashes match
the code used, and the run is the designated source for that study.

- Regenerate derived CSVs, JSON files, tables, and figures from their sources.
  Never edit the results by hand.
- Preserve the configuration, seeds, environment, run status, and input hashes.
- Use `smoke` runs only to check the software workflow.
- Record failures and limitations alongside the artifacts. Keep partial
  runs clearly identified.
- Update this index and the tests whenever a new run replaces a designated
  source.
