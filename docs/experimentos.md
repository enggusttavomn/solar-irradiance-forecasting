# Reproducing the solar irradiance experiments

The [verification program](../codigo_fonte/verificar_referencias.py) reconstructs the **persistence and annual seasonal naïve forecasts** from the 2019–2024 NSRDB series. It compares the resulting metrics with the paper's [site-level values](../resultados/metricas_locais.csv) and [site averages](../resultados/metricas_macro.csv). It runs on a CPU, works offline after installation and leaves the inputs and archived results unchanged.

## Verify the baselines

Activate a Python 3.12 virtual environment and run these commands from the root of the `ic` branch. The one-month task provides a quick check. The last command covers all four tasks.

```sh
python -m pip install -r requirements/experimentos.txt
python -m codigo_fonte.verificar_referencias --tarefa monthly_1
python -m codigo_fonte.verificar_referencias
```

| Value of `--tarefa` | Neural network input window | Cumulative horizons | Forecast origins per site in 2024 |
|---|---:|---|---:|
| `hourly_72_extension` | 336 hours | 24, 48 and 72 hours | 363 |
| `daily_30` | 365 days | 1, 3, 7, 14 and 30 days | 337 |
| `monthly_1` | 12 months | 1 month | 12 |
| `monthly_6` | 12 months | 1, 3 and 6 months | 7 |

A full run checks **5,280 values**. The 12 horizons, four input conditions and two baselines yield 96 combinations. Each combination has ten site-level rows and one aggregate row, with five metrics per row. The program returns a nonzero exit code if a combination is missing or duplicated, or if a value fails `math.isclose` with absolute and relative tolerances of `1e-12`.

The local verification ran on Windows with CPython 3.12.14 and the CPU build of PyTorch 2.6.0. The [requirements file](../requirements/experimentos.txt) records the versions used for this check. It includes PyTorch, scikit-learn and XGBoost because the verification code imports modules shared with other experiments. PyTorch installation details may vary by platform.

## From GHI to reported metrics

1. **Load each series.** The [hourly reader](../codigo_fonte/coleta_e_preparacao/dados_horarios_nsrdb.py) uses the [hourly NSRDB files](../dados/brutos/localidades_ev_horario/). The [daily and monthly routines](../codigo_fonte/experimentos/experimento_multirresolucao.py) use a [separate daily series](../dados/brutos/localidades_ev/). External climate data enter only the interpretation of the results.
2. **Set the input precision.** For the 2024 test, the code fits a separate GHI scale at each site using observations through 2023. The `sem_quantizacao` control preserves the original observations used by the baselines. For `q64`, `q128` and `q256`, [quantization](../codigo_fonte/experimentos/quantizacao_timesnet.py) clips the normalized input to [0, 1] and rounds it to the nearest uniformly spaced level. The targets remain continuous.
3. **Generate forecasts.** Both [baseline methods](../codigo_fonte/experimentos/quantizacao_referencias.py) use only observations available at the forecast origin. Persistence repeats the last 24 hours in the hourly task and the latest value in the other tasks. The annual seasonal naïve method retrieves the corresponding local hour, day or month from the previous year. For February 29, it uses February 28 of the previous year.
4. **Apply physical constraints and calculate errors.** The code sets negative forecasts and nighttime hourly forecasts to zero. Each cumulative horizon includes every forecast step through that horizon. The study computes MAE, MSE, RMSE, nRMSE and R² at each site, then averages each metric across the ten sites with equal weights. This also applies to RMSE. The nRMSE is the ratio of RMSE to the observed mean.

## Research code

The [source directory](../codigo_fonte/) contains 43 original files covering five experiment programs and their local dependencies. Their SHA-256 hashes match the archive transfer inventory. The baseline verifier is an additional module.

| Original program | Role in the paper |
|---|---|
| [Statistical baselines](../codigo_fonte/experimentos/experimento_quantizacao_estatisticos.py) | Persistence and annual seasonal naïve forecasts for all four tasks |
| [Hourly and daily TimesNet](../codigo_fonte/experimentos/experimento_quantizacao_resolucoes.py) | Forecasts up to 72 hours and 30 days |
| [Monthly TimesNet](../codigo_fonte/experimentos/experimento_quantizacao_timesnet.py) | One-month and six-month forecasts |
| [Competing models](../codigo_fonte/experimentos/experimento_quantizacao_concorrentes.py) | LSTM, monthly Transformer, window preparation and metric computation |
| [Deterministic attention](../codigo_fonte/experimentos/experimento_atencao_deterministica_v1.py) | Transformer for hourly and daily tasks on CUDA |

The network implementations are [`TimesNetHorario`](../codigo_fonte/modelos/timesnet_horario.py), [`LSTMEncoderDireto`](../codigo_fonte/experimentos/experimento_horario_timesnet.py) and [`TransformerDireto`](../codigo_fonte/modelos/modelos_baselines_adicionais.py). Some modules also contain models from earlier studies. The paper's tables cover only these three networks and the two baselines above.

## Reproducibility limits

The verifier recomputes both baselines from GHI. For the three neural networks, the [metrics audit](../analise/) checks coverage and site averages from the archived results. The verification process neither retrains the networks nor loads trained weights.

The original programs can write to `resultados/`. Use a separate working copy for new experiments. Some training steps depend on CUDA, configurations selected by earlier searches, run logs and intermediate predictions. The archive contains only a subset of the original weights, individual predictions and training records.

The programs refer to four historical directories that are outside this distribution.

- `busca_timesnet_resolucoes_20260922`
- `busca_timesnet_mensal_20260920`
- `avaliacao_multirresolucao_corrigida_v2`
- `avaliacao_baselines_revisao_20260912`

To inspect a program's options without starting an experiment, run it with `--help` from the repository root.

```sh
python -m codigo_fonte.experimentos.experimento_quantizacao_concorrentes --help
```
