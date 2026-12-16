# Command reference

Run modules from the repository root using the virtual environment's
Python interpreter. The general syntax is `python -m codigo_fonte.<area>.<module>`.
In PowerShell, replace `python` with `.\.venv\Scripts\python.exe`.

## Command-line help

Append `--help` to any module in this table to review its options before
you run it.

| Task | Module after `python -m` |
| --- | --- |
| Collect hourly NSRDB data | `codigo_fonte.coleta_e_preparacao.coletar_dados_horarios_nsrdb` |
| Collect meteorological context data | `codigo_fonte.coleta_e_preparacao.coletar_contexto_meteorologico` |
| Evaluate all four forecasting tasks | `codigo_fonte.experimentos.experimento_multirresolucao` |
| Evaluate the monthly protocol | `codigo_fonte.experimentos.experimento_mensal_canonico` |
| Evaluate hourly TimesNet forecasts | `codigo_fonte.experimentos.experimento_horario_timesnet` |
| Tune monthly hyperparameters | `codigo_fonte.experimentos.otimizacao_timesnet_mensal` |
| Quantize hourly and daily inputs | `codigo_fonte.experimentos.rodar_quantizacao_resolucoes` |
| Run quantization experiments for the comparison models | `codigo_fonte.experimentos.rodar_quantizacao_todos_modelos` |
| Audit monthly quantization | `codigo_fonte.analises_e_relatorios.auditar_quantizacao_timesnet` |
| Audit hourly and daily quantization | `codigo_fonte.analises_e_relatorios.auditar_quantizacao_resolucoes` |
| Audit the comparison models | `codigo_fonte.analises_e_relatorios.auditar_quantizacao_todos_modelos` |
| Check whether input histories match across runs | `codigo_fonte.analises_e_relatorios.auditar_pareamento_historicos` |
| Generate figures for the monthly evaluation | `codigo_fonte.analises_e_relatorios.gerar_figuras_avaliacao_canonica` |
| Build the PDF for all four tasks | `codigo_fonte.analises_e_relatorios.gerar_pdf_quantizacao_quatro_casos` |
| Build the PDF for the comparison models | `codigo_fonte.analises_e_relatorios.gerar_pdf_quantizacao_todos_modelos` |
| Generate manuscript files | `codigo_fonte.publicacoes.gerar_artefatos_artigo_unificado` |
| Open the progress dashboard | `codigo_fonte.acompanhamento.painel_progresso_quantizacao` |
| Fix images in a presentation | `codigo_fonte.publicacoes.corrigir_apresentacao_imagens` |

For example, inspect the options for the model comparison.

```powershell
.\.venv\Scripts\python.exe -m codigo_fonte.experimentos.rodar_quantizacao_todos_modelos --help
```

## Specialized tools

Review the arguments and paths in each script before running it. Some tools
start immediately and do not support `--help`.

| Module or file | Purpose or requirement |
| --- | --- |
| [`coleta_e_preparacao/preparar_historico_nsrdb_1998_2022.py`](coleta_e_preparacao/preparar_historico_nsrdb_1998_2022.py) | Prepare historical NSRDB data |
| [`acompanhamento/finalizar_sequencia_recuperacao.py`](acompanhamento/finalizar_sequencia_recuperacao.py) | Finish local recovery and check queues. Runs immediately, even with `--help` |
| [`publicacoes/gerar_apresentacao_modelos_ml.py`](publicacoes/gerar_apresentacao_modelos_ml.py) | Generate the model presentation |
| [`publicacoes/gerar_figura_dilatedrnn_btsym.py`](publicacoes/gerar_figura_dilatedrnn_btsym.py) | Recreate the monthly BTSym figure from the reference CSV files |
| [`publicacoes/gerar_apresentacao_modelos_ml_template_sidi.py`](publicacoes/gerar_apresentacao_modelos_ml_template_sidi.py) | Requires a configured SiDi template |
| [`publicacoes/corrigir_ppt_share_knowledge.py`](publicacoes/corrigir_ppt_share_knowledge.py) | Requires the configured original presentation |
| [`publicacoes/renderizar_preview_pptx.py`](publicacoes/renderizar_preview_pptx.py) | Takes a PPTX file as a positional argument |

Some original presentation files are absent from the checkout. The PPTX
generators use `python-pptx` and rely on Pillow for image processing.

## Dashboard and synchronization

- [`Abrir painel de progresso.cmd`](../Abrir%20painel%20de%20progresso.cmd)
  starts the local dashboard using an available Python environment.
  [`acompanhamento/abrir_painel_progresso.ps1`](acompanhamento/abrir_painel_progresso.ps1)
  implements the shortcut.
- [`publicacoes/configurar_sincronizacao_automatica.ps1`](publicacoes/configurar_sincronizacao_automatica.ps1)
  installs a Windows task that commits and pushes saved changes to GitHub
  every minute. The [automatic sync guide](../documentacao/sincronizacao_automatica.md)
  explains how to check its status, disable it, or configure another computer.
- [`publicacoes/sincronizar_projeto.cmd`](publicacoes/sincronizar_projeto.cmd)
  and [`publicacoes/sincronizar_projeto.sh`](publicacoes/sincronizar_projeto.sh)
  synchronize the current branch after you review, test, and commit the changes.
- [`publicacoes/sincronizar_overleaf.cmd`](publicacoes/sincronizar_overleaf.cmd)
  synchronizes the configured manuscript with Overleaf.
- [`publicacoes/configurar_monitor_overleaf.ps1`](publicacoes/configurar_monitor_overleaf.ps1)
  configures the publication monitor on Windows.

The monitor and synchronization scripts use existing local settings and
credentials. Review each script before changing the publication workflow.

## Outputs

[`../resultados/`](../resultados/) holds PDFs in `pdf/`, audits and dashboards
in `relatorios/`, and experiments in their respective directories. The
[project map](../MAPA_DO_PROJETO.md) lists all output locations.
