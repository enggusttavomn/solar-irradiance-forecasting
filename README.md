# Solar irradiance forecasting

**[Active research study (`ic`)](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic)** · [English paper](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/artigos/pdf/artigo_en.pdf) · [Portuguese paper](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/artigos/pdf/artigo_pt.pdf) · [All 16 comparisons](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/resultados/resumo.md) · [How to verify the paper](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic#how-to-verify-the-paper)

The `ic` branch has a separate Git history from `main`, which preserves the
undergraduate thesis (TCC). The two studies use different models and evaluation
protocols. Both examine global horizontal irradiance (GHI) at ten electric
vehicle manufacturing sites in Brazil, Mexico and the United States.

The active study compares TimesNet, Transformer, LSTM, persistence and the
annual seasonal naïve method. Review its [data](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic/dados),
[protocol](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic/protocolo)
and [experiments](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/docs/experimentos.md).
To explore site-level results offline, [download the study ZIP](https://github.com/enggusttavomn/solar-irradiance-forecasting/archive/refs/heads/ic.zip),
extract it in full and open `index.html` in a browser.

## Undergraduate thesis (`main`)

[![Thesis tests](https://github.com/enggusttavomn/solar-irradiance-forecasting/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/enggusttavomn/solar-irradiance-forecasting/actions/workflows/testes.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)

The [thesis manuscript](artigos/revista_unificado/README.md) compares TimesNet,
DilatedRNN, LSTM, XGBoost, persistence, seasonal naïve forecasting and
climatology. Within each task, the models share forecast origins. Training
uses chronological splits and excludes test targets. We compute metrics for
each site before averaging them with equal weight.

| Resolution | Forecast horizon | Role | Random seeds |
|---|---|---|---|
| Hourly | Up to 72 hours | Extension | One (`42`) |
| Daily | Up to 30 days | Primary analysis | Five |
| Monthly | One month | Primary analysis | Five |
| Monthly | Up to six months | Exploratory analysis | Five |

**Reproducibility limit.** The four tasks draw on the local forecast package
`resultados/avaliacao_multirresolucao_corrigida_v2/` identified in the
[supplement](artigos/revista_unificado/supplementary_material.tex). The
public checkout omits the full set of individual forecasts, so it cannot
reproduce every thesis metric from scratch. The [results index](resultados/README.md)
identifies the source for each revision.

### Project map

Start with the [project map](MAPA_DO_PROJETO.md), [visual overview](resultados/relatorios/panorama_projeto_ghi.html)
or [directory guide](documentacao/estrutura_do_projeto.md).

| Area | Where to look |
|---|---|
| Code | [Source tree](codigo_fonte/) · [Models](codigo_fonte/modelos/) · [Experiments](codigo_fonte/experimentos/) · [Command catalog](codigo_fonte/COMANDOS.md) |
| Data and results | [Inputs](dados/) · [Run outputs](resultados/) · [Trained models](resultados/modelos/) · [Reports and dashboards](resultados/relatorios/README.md) · [Exported PDFs](resultados/pdf/) |
| Papers and protocols | [Manuscripts](artigos/) · [Thesis paper](artigos/revista_unificado/) · [Documentation](documentacao/) |
| Validation | [Tests](testes/) · [CI workflow](.github/workflows/testes.yml) |

Audit records, file names and data keys retain their original wording,
including Portuguese, so existing scripts and manifests remain usable.
The [path mapping](documentacao/organizacao/reorganizacao_codigo_20261027.json)
and [source archive](documentacao/organizacao/fontes_antes_reorganizacao_20261027.zip)
connect historical audits to the code used at the time.

### Set up and test the thesis code

Use **CPython 3.12**. On **Windows**, choose a short checkout path such as
`C:\src\ghi` because some audit files are deeply nested. From `C:\src`,
enable long paths for this clone.

```powershell
git clone -c core.longpaths=true https://github.com/enggusttavomn/solar-irradiance-forecasting.git ghi
cd ghi
```

On **Linux or macOS**, use the default checkout name.

```bash
git clone https://github.com/enggusttavomn/solar-irradiance-forecasting.git
cd solar-irradiance-forecasting
```

From the repository root, create a virtual environment with
`python -m venv .venv`. Activate it with `source .venv/bin/activate` on
Linux or macOS, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell.

For the same test suite that CI runs on Linux and Windows, install the
test dependencies and run pytest.

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-test.txt
python -m pytest -q
```

For training and evaluation, install the full environment, validated on CPU.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

### Run experiments

Review the options before starting a long run. Run these commands from the
root of the `main` checkout.

```bash
python -m codigo_fonte.experimentos.experimento_multirresolucao --help
python -m codigo_fonte.experimentos.experimento_mensal_canonico --help
python -m codigo_fonte.publicacoes.gerar_artefatos_artigo_unificado --help
python -m codigo_fonte.experimentos.rodar_quantizacao_todos_modelos --help
python -m codigo_fonte.analises_e_relatorios.auditar_quantizacao_todos_modelos --help
python -m codigo_fonte.acompanhamento.painel_progresso_quantizacao --help
```

On Windows, `Abrir painel de progresso.cmd` runs the [PowerShell launcher](codigo_fonte/acompanhamento/abrir_painel_progresso.ps1)
for the [training dashboard](resultados/relatorios/painel_treinamentos.html).

For a new NSRDB download, copy [`.env.example`](.env.example) to `.env`,
set `NREL_API_KEY` and `NREL_EMAIL`, and keep `.env` local. Product revisions
can change the data, so a fresh download may differ from the original series.

### Interpret the results

- The National Solar Radiation Database (NSRDB) provides modeled GHI estimates.
  The study includes no factory sensor measurements, electricity demand,
  production records or photovoltaic generation data.
- The ten sites form a nonrandom sample. Overlapping horizons reduce the
  independence of observations, and a single hourly seed cannot capture
  variation across initializations. The retrospective results apply to the
  configurations tested. They establish neither operational performance
  nor the general superiority of a model architecture.
- [Earlier multiresolution](resultados/avaliacao_multirresolucao/) and
  [monthly](resultados/avaliacao_mensal_canonica/) runs document previous
  studies. Check the designated run, settings, seeds, SHA-256 hashes and
  completion status before citing results. Correction and `validacao`
  folders may contain intermediate work. A `smoke` run checks software only.

## Contributing, citation and reuse

Read the [contribution guide](.github/CONTRIBUTING.md) before opening a pull
request. Follow the [security policy](.github/SECURITY.md) to report a
vulnerability. Use [CITATION.cff](CITATION.cff) or GitHub’s **Cite this
repository** option for attribution. The repository declares no reuse
license. Contact the authors before reusing or redistributing code, data
or manuscripts.
