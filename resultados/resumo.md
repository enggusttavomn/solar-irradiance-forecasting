# Solar irradiance forecasting · 2024 test results

Mean absolute error (MAE) and root mean squared error (RMSE) include all forecast steps for each task. Both metrics are in W/m² and give equal weight to each of the ten sites. All calculations use unrounded values.

The first percentage compares the lowest MAE with the second-lowest MAE. The second shows the reduction in MAE for TimesNet relative to the deterministic baseline with the lower average MAE. TimesNet earns a site win when it achieves the lowest MAE among all five models at that site.

## Unquantized

| Task | Lowest MAE | Second-lowest MAE | Reduction vs. second place | Best baseline | TimesNet reduction vs. baseline | TimesNet site wins | Lowest RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 hours | TimesNet (47.91) | Transformer (53.21) | 9.95% | Persistence | 17.54% | 10/10 | TimesNet (102.98) |
| 30 days | TimesNet (42.17) | Transformer (43.88) | 3.90% | Annual seasonal naïve | 28.25% | 9/10 | Transformer (55.12) |
| 1 month | Transformer (13.12) | TimesNet (13.86) | 5.32% | Annual seasonal naïve | 18.22% | 2/10 | Transformer (16.50) |
| 6 months | TimesNet (14.20) | Transformer (14.43) | 1.61% | Annual seasonal naïve | 21.13% | 3/10 | Transformer (17.69) |

## 64 levels

| Task | Lowest MAE | Second-lowest MAE | Reduction vs. second place | Best baseline | TimesNet reduction vs. baseline | TimesNet site wins | Lowest RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 hours | TimesNet (47.93) | Transformer (53.21) | 9.93% | Persistence | 17.78% | 10/10 | TimesNet (102.91) |
| 30 days | TimesNet (42.17) | Transformer (43.88) | 3.90% | Annual seasonal naïve | 28.35% | 9/10 | Transformer (55.12) |
| 1 month | Transformer (13.04) | TimesNet (13.79) | 5.44% | Annual seasonal naïve | 18.14% | 2/10 | Transformer (16.32) |
| 6 months | TimesNet (14.08) | Transformer (14.40) | 2.23% | Annual seasonal naïve | 21.27% | 3/10 | Transformer (17.62) |

## 128 levels

| Task | Lowest MAE | Second-lowest MAE | Reduction vs. second place | Best baseline | TimesNet reduction vs. baseline | TimesNet site wins | Lowest RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 hours | TimesNet (47.90) | Transformer (53.22) | 9.98% | Persistence | 17.62% | 10/10 | TimesNet (103.01) |
| 30 days | TimesNet (42.17) | Transformer (43.88) | 3.90% | Annual seasonal naïve | 28.26% | 9/10 | Transformer (55.12) |
| 1 month | Transformer (13.15) | TimesNet (13.94) | 5.72% | Annual seasonal naïve | 17.98% | 2/10 | Transformer (16.53) |
| 6 months | TimesNet (14.22) | Transformer (14.49) | 1.86% | Annual seasonal naïve | 21.26% | 3/10 | Transformer (17.73) |

## 256 levels

| Task | Lowest MAE | Second-lowest MAE | Reduction vs. second place | Best baseline | TimesNet reduction vs. baseline | TimesNet site wins | Lowest RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 hours | TimesNet (47.92) | LSTM (53.18) | 9.90% | Persistence | 17.55% | 10/10 | TimesNet (102.91) |
| 30 days | TimesNet (42.17) | Transformer (43.89) | 3.90% | Annual seasonal naïve | 28.26% | 9/10 | Transformer (55.12) |
| 1 month | Transformer (13.10) | TimesNet (13.92) | 5.87% | Annual seasonal naïve | 17.97% | 2/10 | Transformer (16.45) |
| 6 months | TimesNet (14.21) | Transformer (14.43) | 1.58% | Annual seasonal naïve | 21.20% | 3/10 | Transformer (17.67) |

The six-month task is exploratory, with seven forecast origins per site in the test set. Preliminary 2024 results informed further tuning of TimesNet. This retrospective comparison describes the configurations tested and cannot isolate the effect of model architecture.
