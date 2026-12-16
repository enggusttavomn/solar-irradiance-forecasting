# Thesis documentation

This directory contains instructions, protocols, and supporting material
for the undergraduate thesis (TCC) on `main`. For the current undergraduate
research paper in English and Portuguese, see the
[`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

Start with the [project map](../project_map.md) or the
[directory guide](project_structure.md) to find an existing file or
choose where to put a new one. Store run outputs in `results/`, including
PDFs, reports, and audits.

## Guides and results

| Document | Purpose |
|---|---|
| [Directory guide](project_structure.md) | Repository layout and where to store new files |
| [2024 GHI results](ghi_results_2024.pdf) | Results for all four tasks, comparisons between the original and optimized TimesNet configurations, and an appendix on monthly input quantization |
| [Monthly TimesNet quantization](monthly_timesnet_quantization.md) | Tests with min–max scaling and 64, 128, or 256 input levels on both monthly tasks |
| [Monthly TimesNet optimization](monthly_timesnet_optimization.md) | Candidate selection, validation, and limits of the monthly search |
| [TimesNet optimization across four tasks](timesnet_optimization_four_tasks.md) | Search protocol, reproduction steps, and limitations |
| [Hourly and daily TimesNet quantization](hourly_daily_timesnet_quantization.md) | Quantization experiments at hourly and daily resolution |
| [Quantization across models](all_model_quantization.en.md) | Protocol and progress tracking for the broader model comparison |
| [Quantization feedback](thales_quantization_feedback.md) | Results and follow-up notes for Thales |
| [Literature review](advisor_meeting_literature_review.md) | Reading material for the meeting with the supervisor |
| [Repository overview](../README.md) | Installation and navigation |
| [Paper guide](paper_guide.md) | An introduction to the studies |
| [Monthly evaluation](../results/canonical_monthly_evaluation/README.md) | Specification for the reference monthly evaluation |
| [Thesis manuscript](../papers/unified_paper/README.md) | File layout and compilation steps for the thesis paper |
| [Reports](../results/reports/README.md) | Dashboards, audits, and reviews by run |
| [Command catalog](../solar_forecasting/commands.md) | Commands grouped by task |
| [VS Code synchronization](automatic_sync.md) | Optional local setup for the thesis workspace |

## Subdirectories

| Directory | Contents |
|---|---|
| [`work_plan/`](work_plan/) | Final versions of the EA019 work plan |
| [`advisor_submissions/`](advisor_submissions/) | Dated packages delivered to the supervisors |
| [`licenses/`](licenses/) | Licenses for third-party data and materials |
| [`reference_materials/`](reference_materials/) | Papers, images, templates, and earlier manuscript versions |
| [`organization/`](organization/) | Inventory, migration records, and original sources for audits |

Keep methodological decisions and limitations with the code, manifest, or
manuscript they concern. Exclude personal drafts, copies of third-party papers,
and operational handoff notes from this documentation. Preserve document paths
that manifests or delivery packages already reference. Add links to the index
to improve navigation without breaking those references.

## Reading the archive

Use the [English quantization guide](all_model_quantization.en.md) for the
study design and the [results review](thales_quantization_feedback.md) for
findings and limitations. The [original guide](all_model_quantization.md)
is part of the evidence identified by SHA-256 in the thesis archive.

Historical input snapshots, run logs and audited files retain their original
language, file names and checksums. Some record machine-specific paths and
tools used during the run. For current commands, use the
[command catalog](../solar_forecasting/commands.md). The [report index](../results/reports/)
distinguishes monitoring files from completed experiments.
