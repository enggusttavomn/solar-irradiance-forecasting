# Exploratory network experiments

> **Archived results. Do not use any file in this directory in the thesis,
> a paper, a conference submission, an abstract, a presentation, or a
> primary comparison.** The [results index](../README.md) identifies the
> appropriate source for each study.

The exploratory run on 2026-06-29 predates the coordinated
corrections to the continuous target, 12 input lags, baselines, random
seeds, and statistical inference. Its results cannot be compared directly
with those from the [corrected monthly evaluation](../corrected_monthly_evaluation/).

## Model names in the archive

| Historical label | Interpretation |
|---|---|
| `DilatedRNN` | Experimental multiscale recurrent network |
| `DeepAR_exp` | Local approximation using an LSTM and Gaussian loss, distinct from the standard DeepAR implementation |
| `DeepNPTS_aprox` | Misleading historical label for a weighted nearest-neighbor smoother. Read it as `VizinhosHistoricos_aprox`. It **does not implement DeepNPTS**. |

The original CSVs retain their filenames and values for traceability.
The archived `comparacao_com_modelos_oficiais.csv` tables read results
from the earlier pipeline. They cannot support a valid comparison with
the corrected evaluation.

## Reproducing the legacy run

The former `executaveis/advanced_network_experiments.py` script is now
[`solar_forecasting/experiments/advanced_network_experiments.py`](../../solar_forecasting/experiments/advanced_network_experiments.py).
The script requires `--aceitar-experimento-legado` to prevent accidental
execution. It labels new smoother outputs `VizinhosHistoricos_aprox` and
does not label any daily comparison as official. If a monthly comparison
is requested, it reads only
`results/corrected_monthly_evaluation/metricas_geral.csv` for the
reference results and marks the combined table as diagnostic.

Run the command from the root of a separate working copy to protect the
archived outputs. The flag allows execution only. Results from a rerun
remain ineligible for publication.

```bash
python -m solar_forecasting.experiments.advanced_network_experiments \
  --aceitar-experimento-legado \
  --frequencia mensal
```

## Later monthly studies

At the time of the exploratory run, the optional global pipeline
`executar_avaliacao_mensal_canonica.py` had no completed, validated run.
The original instructions therefore identified
`results/corrected_monthly_evaluation/` and the companion notebook
`cadernos_jupyter/04_avaliacao_mensal_corrigida.ipynb` as the resources
for analysis, reproduction, and writing.

The [reference monthly evaluation](../canonical_monthly_evaluation/) later
documented a completed run using the standard GluonTS implementations of
DeepAR and DeepNPTS. Keep smoke-test outputs out of all publications.
