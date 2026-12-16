# Processed data by site

For the corrected monthly evaluation, use only the ten files matching
`*_features_mensal_v2.csv`. To rebuild them, run the following command from
the repository root.

```bash
python -m codigo_fonte.experimentos.treinar_todas_localidades --frequencia mensal
```

Each file contains 12 consecutive monthly lags, 3-, 6-, and 12-month moving
averages, a cyclical encoding of the target month, and a continuous target
scaled using min–max normalization. Columns containing `quantizado` serve
only as an audit trail. The published models exclude them from both
features and targets.

## Earlier protocols

Files matching `*_features_mensal.csv` without the `_v2` suffix use fewer
lags and discretized transformations. We retain them for traceability.
Do not use them to reproduce, interpret, or update the undergraduate thesis
(TCC) or the current papers.

The daily `*_features.csv` files also belong to a separate protocol.
The integrated audit of the monthly experiment did not cover these files.
