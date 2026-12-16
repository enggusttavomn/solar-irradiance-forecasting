# Forecasting models

Each model family groups its implementations with the functions that build,
train, and run the models. The `main` branch preserves the broader set of
experiments from the undergraduate thesis (TCC). The current five-model
paper lives on the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

| Directory or file | Contents |
| --- | --- |
| [`referencias_simples/`](referencias_simples/) | Persistence, seasonal naïve, climatology, and utilities for statistical models |
| [`tabulares/`](tabulares/) | XGBoost and MLP |
| [`recorrentes/`](recorrentes/) | RNN, LSTM, and DilatedRNN |
| [`probabilisticos/`](probabilisticos/) | DeepAR and DeepNPTS |
| [`timesnet_horario.py`](timesnet_horario.py) | TimesNet components and architecture |
| [`modelos_baselines_adicionais.py`](modelos_baselines_adicionais.py) | Additional baselines |

Each model's public functions reuse the implementation for its family.
[`../experimentos/`](../experimentos/) coordinates training and evaluation.
[`../../resultados/`](../../resultados/) holds trained models and metrics.

For historical audits, the migration log identifies the
[original source archive](../../documentacao/organizacao/fontes_antes_reorganizacao_20261027.zip)
from before the reorganization.
