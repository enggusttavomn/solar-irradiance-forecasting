# Solar forecasting project map

The `main` branch contains the undergraduate thesis (TCC). For the current
undergraduate research study and its manuscripts in English and Portuguese,
see the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).
The [visual overview](resultados/relatorios/panorama_projeto_ghi.html)
summarizes the thesis results.

| Directory | Purpose | Examples |
|---|---|---|
| [codigo_fonte/](codigo_fonte/) | Programs, models, and commands grouped by task | Data collection, TimesNet training, PDF generation |
| [dados/](dados/) | Research inputs | Irradiance series and weather data |
| [resultados/](resultados/) | Outputs from each run | Forecasts, trained models, metrics, figures, PDFs, and audits |
| [artigos/](artigos/) | Manuscripts and publication materials | Articles, tables, figures, and supplements |
| [documentacao/](documentacao/) | Instructions, protocols, and thesis materials | Run guides, work plans, references, and deliverables |
| [testes/](testes/) | Automated checks | Tests for models, metrics, file integrity, and recovery |
| `tmp/` | Local previews and recovery state | Drafts, short test runs, and files needed to resume work |

## Find code by task

```text
codigo_fonte/
  coleta_e_preparacao/     Collect, clean, and assemble datasets
  modelos/                 Implement forecasting models
  experimentos/            Train, evaluate, optimize, and quantize models
  analises_e_relatorios/   Calculate metrics, audit results, and generate figures and PDFs
  acompanhamento/          Monitor queues, track processes, and resume runs
  publicacoes/             Prepare manuscripts, presentations, and synchronization
  utilitarios/             Share settings and utility functions
```

Each directory groups commands with the functions they use. Look up the
module in the [command catalog](codigo_fonte/COMANDOS.md). For example, run
the following command from the repository root to view quantization options.

```powershell
.\.venv\Scripts\python.exe -m codigo_fonte.experimentos.rodar_quantizacao_todos_modelos --help
```

## Locate experiment outputs

```text
resultados/
  <experiment_name>/       Forecasts, metrics, settings, and manifests
  modelos/                 Archived trained models
  relatorios/              Analyses, audits, and dashboards by topic and date
  pdf/                     Exported PDFs for reading and distribution
```

Keep each experiment's files together. For a PDF report, the generator
belongs in `codigo_fonte/analises_e_relatorios/`, the exported document in
`resultados/pdf/`, and the reproduction instructions in `documentacao/`.

The thesis manuscript draws on the local run in
`resultados/avaliacao_multirresolucao_corrigida_v2/`. The public repository
omits the full set of individual forecasts for this run. The
[results index](resultados/README.md) identifies the source of the reported
numbers and distinguishes it from earlier runs.

## Research materials

- [Thesis manuscript and supplement](artigos/revista_unificado/)
- [EA019 thesis work plan](documentacao/plano_de_trabalho/)
- [Dated packages for the supervisors](documentacao/entregas_aos_orientadores/)
- [Reference papers, images, and templates](documentacao/materiais_de_referencia/)
- [Guides and protocols for running and interpreting the study](documentacao/README.md)

Keep the hourly, daily, and monthly datasets in `dados/brutos/`. They cover
different time resolutions or periods and serve distinct purposes.

## Changes to the directory structure

| Previous location | Current location |
|---|---|
| `codigo_fonte/`, `scripts/`, `executaveis/`, and programs at the repository root | `codigo_fonte/`, grouped by task |
| `relatorios/` | `resultados/relatorios/` |
| `output/pdf/` | `resultados/pdf/` |
| `testes/` and `tests/` | `testes/` |

The [migration record](documentacao/organizacao/reorganizacao_codigo_20261027.json)
maps the original paths to the current structure. The
[archived source files](documentacao/organizacao/fontes_antes_reorganizacao_20261027.zip)
preserve the exact bytes used in earlier audits. Historical manifests describe
the environment and paths in use at the time of each run.

The [directory inventory](documentacao/organizacao/inventario_de_pastas.csv)
lists file counts and disk usage. Parent directories include their
subdirectories, so summing all rows would count some files more than once.
The inventory excludes Git metadata, environments, tools, caches, and `tmp/`.

The `.venv/`, `.tools/`, and `.git/` directories hold the local environment,
tools, and version history. Inspect files in `tmp/` individually before
removing them. Some contain recovery state for unfinished runs.
