# Source code

The project groups programs and commands by task under `codigo_fonte/`.

| Directory | Purpose |
| --- | --- |
| [`coleta_e_preparacao/`](coleta_e_preparacao/) | Query data sources, clean records, and build datasets |
| [`modelos/`](modelos/) | Implement forecasting models by family |
| [`experimentos/`](experimentos/) | Train, evaluate, tune, and quantize models |
| [`analises_e_relatorios/`](analises_e_relatorios/) | Calculate metrics, run audits, and generate charts and PDFs |
| [`acompanhamento/`](acompanhamento/) | Monitor queues, processes, dashboards, and resumed runs |
| [`publicacoes/`](publicacoes/) | Prepare papers and presentations and synchronize publications |
| [`utilitarios/`](utilitarios/) | Provide shared configuration and utility functions |

See the [command reference](COMANDOS.md) and run modules from the repository
root. For example, these commands list the options for a forecasting experiment
and the progress dashboard.

```bash
python -m codigo_fonte.experimentos.experimento_multirresolucao --help
python -m codigo_fonte.acompanhamento.painel_progresso_quantizacao --help
```

## Key modules

- `coleta_e_preparacao/base_mensal.py` builds the monthly dataset for all sites.
- `modelos/timesnet_horario.py` implements the TimesNet components.
- `experimentos/experimento_multirresolucao.py` coordinates the hourly, daily, and monthly tasks.
- `analises_e_relatorios/metricas.py` computes and saves evaluation metrics.
- `publicacoes/artefatos_artigo_unificado.py` prepares the manuscript files.

See [`../dados/`](../dados/) for inputs, [`../resultados/`](../resultados/)
for outputs including PDFs and reports, and [`../documentacao/`](../documentacao/)
for instructions.

The [migration log](../documentacao/organizacao/reorganizacao_codigo_20261027.json)
identifies the ZIP archive of the source files as they stood before the
reorganization.
