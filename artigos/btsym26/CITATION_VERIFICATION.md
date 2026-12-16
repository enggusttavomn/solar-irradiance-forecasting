# Citation verification for the BTSym'26 paper

This note links the claims in [`main.tex`](main.tex) to the literature and
the local experimental evidence used in the BTSym'26 submission.

## External references

- Chang et al. (2017) define dilated recurrent connections and explain their
  motivation. The local implementation reproduces only the skipped-state
  operation from the original architecture.
- Ozoegwu (2019) discusses monthly solar-resource forecasting with lagged
  observations and calendar information in neural autoregressive models.
- Jung et al. (2020) discuss recurrent modeling across multiple sites using
  monthly irradiation and site-dependent inputs.
- Salinas et al. (2020) describe DeepAR as a global, autoregressive,
  probabilistic model. The experiment reports only its median point
  forecast and attributes no probabilistic metric to this reference.
- Sengupta et al. (2018) describe the satellite-derived, modeled NSRDB data
  and the physical interpretation of GHI.
- The National Laboratory of the Rockies API documentation identifies the
  GOES Aggregated PSM v4 product and its available temporal resolutions.
- Voyant et al. (2017, 2022) provide forecasting context and motivate
  comparisons with simple baselines appropriate to each horizon.
- Hyndman and Koehler (2006) support the forecast error measures used in the
  primary comparison. The paper defines R² and the chosen nRMSE normalization
  explicitly, without attributing both solely to that source.
- Hewamalage, Bergmeir, and Bandara (2021) explain how RNN performance
  depends on design and evaluation choices, including the inputs and the
  forecasting protocol.
- Montero-Manso and Hyndman (2021) describe global forecasting methods.
  Parameter sharing neither requires identical series nor implies an
  inherent representational advantage over local methods.

## Local experimental evidence

The [monthly data module](../../codigo_fonte/coleta_e_preparacao/base_mensal.py)
and [global neural models](../../codigo_fonte/modelos/recorrentes/modelos_neurais_globais.py)
document the architecture and training protocol. The
[NSRDB manifest](../../dados/brutos/localidades_ev/manifesto_nsrdb.csv)
records the factory-to-grid mapping, NSRDB site identifiers, collection
metadata, and source file hashes.

The [monthly evaluation directory](../../resultados/avaliacao_mensal_canonica/)
contains the following evidence.

| Evidence | Files |
| --- | --- |
| Executed hyperparameters and random seeds | `hiperparametros_executados.csv` and `manifesto_execucao.json` |
| Overall metrics | `metricas_medias_modelos.csv` |
| Metrics by site and seed | `metricas_por_localidade.csv` and `metricas_por_localidade_seed.csv` |
| Forecast time series and variation across seeds | `previsoes_consolidadas.csv` and `previsoes_por_modelo_seed.csv` |
| Data integrity counts | `auditoria_dados.csv` |
| Software versions, file hashes, and run metadata | `manifesto_execucao.json` |

The paired win and loss counts, mean absolute error gaps, and threshold
counts were recomputed from `previsoes_consolidadas.csv`. The paper reports
only the models and metrics in its final comparison and makes no claims
about probabilistic uncertainty beyond the evidence available.
