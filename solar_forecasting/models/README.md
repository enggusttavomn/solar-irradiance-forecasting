# Forecasting models

Each model family groups its implementations with the functions that build,
train, and run the models. The `main` branch preserves the broader set of
experiments from the undergraduate thesis (TCC). The current five-model
paper lives on the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

| Directory or file | Contents |
| --- | --- |
| [`baselines/`](baselines/) | Persistence, seasonal naïve, climatology, and utilities for statistical models |
| [`tabular/`](tabular/) | XGBoost and MLP |
| [`recurrent/`](recurrent/) | RNN, LSTM, and DilatedRNN |
| [`probabilistic/`](probabilistic/) | DeepAR and DeepNPTS |
| [`hourly_timesnet.py`](hourly_timesnet.py) | TimesNet components and architecture |
| [`extra_baseline_models.py`](extra_baseline_models.py) | Additional baselines |

Each model's public functions reuse the implementation for its family.
[`../experiments/`](../experiments/) coordinates training and evaluation.
[`../../results/`](../../results/) holds trained models and metrics.

For historical audits, the migration log identifies the
[original source archive](../../docs/organization/source_snapshot_20261027.zip)
from before the reorganization.
