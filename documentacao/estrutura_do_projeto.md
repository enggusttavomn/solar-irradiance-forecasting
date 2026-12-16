# Thesis repository layout

Use the [project map](../MAPA_DO_PROJETO.md) to navigate the `main` branch
and the [command catalog](../codigo_fonte/COMANDOS.md) to run a task.

## Main directories

| Directory | Contents |
|---|---|
| `codigo_fonte/` | Source code and commands grouped by task |
| `dados/` | Raw, external, and processed inputs |
| `resultados/` | Forecasts, trained models, metrics, and manifests |
| `resultados/relatorios/` | Generated audits, analyses, and dashboards |
| `resultados/pdf/` | PDFs exported for review and delivery |
| `artigos/` | Manuscripts and publication materials |
| `documentacao/` | Guides, protocols, work plan, references, and deliverables |
| `testes/` | Automated tests |
| `tmp/` | Temporary work and local recovery files |

## Source code by task

```text
codigo_fonte/
  coleta_e_preparacao/     Data collection, cleaning, and assembly
  modelos/                 Forecasting models by family
  experimentos/            Training, evaluation, optimization, and quantization
  analises_e_relatorios/   Metrics, audits, figures, and PDFs
  acompanhamento/          Queues, processes, dashboards, and recovery
  publicacoes/             Papers, presentations, and synchronization
  utilitarios/             Configuration and shared functions
```

Keep reusable functions and the commands that call them in the same area.
Give each new command a descriptive name and make it runnable as a Python
module. These examples display the available options.

```bash
python -m codigo_fonte.experimentos.rodar_quantizacao_todos_modelos --help
python -m codigo_fonte.analises_e_relatorios.auditar_quantizacao_todos_modelos --help
python -m codigo_fonte.acompanhamento.painel_progresso_quantizacao --help
```

## Where to put new files

| File type | Destination |
|---|---|
| Program, function, or command | `codigo_fonte/<tarefa>/` |
| Automated test | `testes/` for general tests or `testes/operacao/` for local operations |
| Original input | `dados/brutos/` or `dados/externos/` |
| Processed dataset | `dados/processados/` |
| Evidence from a run | `resultados/<assunto>_<AAAAMMDD>/` |
| Generated analysis or audit | `resultados/relatorios/<assunto>_<AAAAMMDD>/` |
| Exported PDF | `resultados/pdf/` |
| Manuscript and publication figures | `artigos/<publicacao>/` |
| Instructions or protocol | `documentacao/` |
| Delivered package | `documentacao/entregas_aos_orientadores/<assunto>_<AAAAMMDD>/` |
| Disposable preview | `tmp/<assunto>_<AAAAMMDD>/` |

Use descriptive names for the task (`tarefa`), topic (`assunto`), or
publication (`publicacao`). Dates follow the year-month-day order
(`AAAAMMDD`, equivalent to `YYYYMMDD`). Give each run its own directory to
preserve earlier evidence.

## Historical sources and audits

The [migration record](organizacao/reorganizacao_codigo_20261027.json)
maps the old paths. The [original source archive](organizacao/fontes_antes_reorganizacao_20261027.zip)
preserves the code used for earlier runs. Historical manifests retain the
layout that existed when those runs took place.

Record paths, settings, seeds, and hashes for each new run. Run
`python -m pytest -q` from the repository root before committing changes.
Keep configuration files, dependency lists, and tool metadata at the root.
