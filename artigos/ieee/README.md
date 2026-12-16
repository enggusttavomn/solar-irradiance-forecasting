# IEEE paper — Hourly forecasting with TimesNet

[`artigo.tex`](artigo.tex) is the source of record for the IEEE manuscript.
It is independent of the MCSM paper and uses only the results in

```text
../../resultados/avaliacao_horaria_timesnet/
```

The [figures directory](figuras/) contains both images used in the manuscript.
`previsao_horaria_timesnet_72h.png` shows a forecast over time.
`comparacao_rmse_modelos.png` shows how RMSE changes with the forecast
horizon and compares the sites. The [MCSM figures](../mcsm/figuras/) are
maintained separately.

The supervisor supplied `artigoexemplo1.pdf`, `artigoexemplo2.pdf`, and
`artigoexemplo3.pdf` as editorial references for structure, information
density, argumentation, and pagination. Preserve these files in any local
copy that contains them. The paper cites the third example as complementary
work on long-term GHI forecasting. Its data, models, and results remain
separate from this hourly experiment. The examples are absent from this
checkout. Only `artigo.tex` and `figuras/` are needed for Overleaf.

## Experimental design

The paper compares daily persistence, an annual seasonal naïve baseline,
LSTM, and TimesNet. Each model receives 336 hours of history and predicts
72 hours. The evaluation uses the first 24, 48, and 72 hours of each
forecast. The reference run uses a single random seed, 42.

| Stage | Period |
| --- | --- |
| Initial training | 2019–2022 |
| Epoch selection for the neural networks | 2023 |
| Refitting | 2019–2023 |
| Testing | 2024 |

TimesNet has the lowest macro-average RMSE at all three horizons, followed
by LSTM, persistence, and the seasonal naïve baseline. At 72 hours, the RMSE
is 101.04 W/m² for TimesNet and 104.68 W/m² for LSTM. The raw results retain
additional models for auditing. The manuscript update script selects the
four models in scope and leaves the research CSV files untouched.

## Reproducing the experiment

Run the following commands from the repository root. Install the additional
dependencies for the hourly experiment.

```bash
pip install -r requirements_horario_timesnet.txt
```

To collect the hourly data again, run

```bash
python -m codigo_fonte.coleta_e_preparacao.coletar_dados_horarios_nsrdb --inicio 2019 --fim 2024
```

To run the full evaluation, use

```bash
python -m codigo_fonte.experimentos.experimento_horario_timesnet \
  --modo completa \
  --confirmar-execucao-longa \
  --saida resultados/avaliacao_horaria_timesnet
```

The experiment exports overall and daytime metrics, raw and postprocessed
forecasts, checkpoints, and a manifest. To update the numerical sections
of the manuscript and regenerate the two figures for Overleaf, run

```bash
python -m codigo_fonte.publicacoes.atualizar_artigo_ieee_timesnet
```

To check the manuscript against the results without writing files, run

```bash
python -m codigo_fonte.publicacoes.atualizar_artigo_ieee_timesnet --verificar
```

Compile `artigo.tex` twice with pdfLaTeX in Overleaf or in a local TeX
distribution that includes `IEEEtran.cls`.

## Protecting the hourly manuscript

The [legacy generator](../../codigo_fonte/publicacoes/preencher_artigos_canonicos.py)
and [IEEE template](../templates/IEEE/artigo_compacto_canonico.tex) describe
an earlier monthly experiment. Never direct that generator to
`artigos/ieee/artigo.tex`. It would overwrite the hourly paper. Leave the
MCSM manuscript and figures untouched during this workflow.
