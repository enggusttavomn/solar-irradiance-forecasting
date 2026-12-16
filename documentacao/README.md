# Thesis documentation

This directory contains instructions, protocols, and supporting material
for the undergraduate thesis (TCC) on `main`. For the current undergraduate
research paper in English and Portuguese, see the
[`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

Start with the [project map](../MAPA_DO_PROJETO.md) or the
[directory guide](estrutura_do_projeto.md) to find an existing file or
choose where to put a new one. Store run outputs in `resultados/`, including
PDFs, reports, and audits.

## Guides and results

| Document | Purpose |
|---|---|
| [Directory guide](estrutura_do_projeto.md) | Repository layout and where to store new files |
| [2024 GHI results](tabela_resultados_ghi_2024.pdf) | Results for all four tasks, comparisons between the original and optimized TimesNet configurations, and an appendix on monthly input quantization |
| [Monthly TimesNet quantization](QUANTIZACAO_TIMESNET_MENSAL.md) | Tests with min–max scaling and 64, 128, or 256 input levels on both monthly tasks |
| [Monthly TimesNet optimization](OTIMIZACAO_TIMESNET_MENSAL.md) | Candidate selection, validation, and limits of the monthly search |
| [TimesNet optimization across four tasks](OTIMIZACAO_TIMESNET_QUATRO_CASOS.md) | Search protocol, reproduction steps, and limitations |
| [Hourly and daily TimesNet quantization](QUANTIZACAO_TIMESNET_HORARIO_DIARIO.md) | Quantization experiments at hourly and daily resolution |
| [Quantization across models](QUANTIZACAO_TODOS_MODELOS.en.md) | Protocol and progress tracking for the broader model comparison |
| [Quantization feedback](FEEDBACK_THALES_QUANTIZACAO.md) | Results and follow-up notes for Thales |
| [Literature review](REVISAO_BIBLIOGRAFICA_REUNIAO_ORIENTADOR.md) | Reading material for the meeting with the supervisor |
| [Repository overview](../README.md) | Installation and navigation |
| [Paper guide](guia_dos_artigos.md) | An introduction to the studies |
| [Monthly evaluation](../resultados/avaliacao_mensal_canonica/README.md) | Specification for the reference monthly evaluation |
| [Thesis manuscript](../artigos/revista_unificado/README.md) | File layout and compilation steps for the thesis paper |
| [Reports](../resultados/relatorios/README.md) | Dashboards, audits, and reviews by run |
| [Command catalog](../codigo_fonte/COMANDOS.md) | Commands grouped by task |
| [VS Code synchronization](sincronizacao_automatica.md) | Optional local setup for the thesis workspace |

## Subdirectories

| Directory | Contents |
|---|---|
| [`plano_de_trabalho/`](plano_de_trabalho/) | Final versions of the EA019 work plan |
| [`entregas_aos_orientadores/`](entregas_aos_orientadores/) | Dated packages delivered to the supervisors |
| [`licencas/`](licencas/) | Licenses for third-party data and materials |
| [`materiais_de_referencia/`](materiais_de_referencia/) | Papers, images, templates, and earlier manuscript versions |
| [`organizacao/`](organizacao/) | Inventory, migration records, and original sources for audits |

Keep methodological decisions and limitations with the code, manifest, or
manuscript they concern. Exclude personal drafts, copies of third-party papers,
and operational handoff notes from this documentation. Preserve document paths
that manifests or delivery packages already reference. Add links to the index
to improve navigation without breaking those references.

## Reading the archive

Use the [English quantization guide](QUANTIZACAO_TODOS_MODELOS.en.md) for the
study design and the [results review](FEEDBACK_THALES_QUANTIZACAO.md) for
findings and limitations. The [original guide](QUANTIZACAO_TODOS_MODELOS.md)
is part of the evidence identified by SHA-256 in the thesis archive.

Historical input snapshots, run logs and audited files retain their original
language, file names and checksums. Some record machine-specific paths and
tools used during the run. For current commands, use the
[command catalog](../codigo_fonte/COMANDOS.md). The [report index](../resultados/relatorios/)
distinguishes monitoring files from completed experiments.
