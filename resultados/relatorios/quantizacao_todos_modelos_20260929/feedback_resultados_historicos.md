# Comparing training histories on the same validation and test dates

This archived summary for Thales compares unquantized controls at the
full forecast horizon of each task.

> Thales, I also completed the experiments with the 1998–2022 records.
> The historical results PDF includes tables for each quantization level.
> I compared the long history with a shorter one starting in April 2014,
> using identical validation and test dates.
>
> For the unquantized controls, the long history yielded a lower MAE in
> 34 of the 44 model–task combinations, a higher MAE in 2, and virtually
> no difference in 8. The comparison helps assess the effect of training
> history length. It cannot establish that climate variability caused
> the differences or fully replicate Luís's study.

The counts are descriptive. No significance test was performed. An
absolute MAE difference of at most 0.0000001 W/m² counts as a numerical
tie. The PDF gives the results by quantization level.

## Full-horizon MAE in W/m²

The difference is the long-history MAE minus the short-history MAE.
Negative values favor the longer history.

| Task | Model | Short history | Long history | Difference (W/m²) |
|---|---|---:|---:|---:|
| Daily | ARIMA | 50.3377 | 50.0599 | -0.2779 |
| Daily | Climatology | 46.6632 | 44.1234 | -2.5398 |
| Daily | DilatedRNN | 44.9736 | 44.0460 | -0.9275 |
| Daily | GRU | 44.5292 | 43.7646 | -0.7646 |
| Daily | Informer | 46.0223 | 43.5925 | -2.4297 |
| Daily | LSTM | 44.2693 | 43.2834 | -0.9860 |
| Daily | Persistence | 59.6428 | 59.6428 | 0.0000 |
| Daily | Seasonal naïve | 56.8612 | 56.8612 | 0.0000 |
| Daily | TimesNet | 42.7122 | 42.3306 | -0.3816 |
| Daily | Transformer | 44.6667 | 44.4850 | -0.1817 |
| Daily | XGBoost | 44.1016 | 43.9268 | -0.1747 |
| Hourly | ARIMA | 137.8963 | 138.1525 | 0.2562 |
| Hourly | Climatology | 55.0566 | 52.2497 | -2.8070 |
| Hourly | DilatedRNN | 56.4941 | 55.8311 | -0.6630 |
| Hourly | GRU | 52.2633 | 51.4303 | -0.8330 |
| Hourly | Informer | 136.2112 | 60.8980 | -75.3132 |
| Hourly | LSTM | 53.7187 | 61.6058 | 7.8871 |
| Hourly | Persistence | 59.1608 | 59.1608 | 0.0000 |
| Hourly | Seasonal naïve | 65.3341 | 65.3341 | 0.0000 |
| Hourly | TimesNet | 48.4050 | 47.8749 | -0.5301 |
| Hourly | Transformer | 55.4797 | 52.3673 | -3.1124 |
| Hourly | XGBoost | 51.3435 | 50.6888 | -0.6547 |
| One month | ARIMA | 20.5531 | 16.6368 | -3.9163 |
| One month | Climatology | 13.9241 | 13.6444 | -0.2797 |
| One month | DilatedRNN | 15.2153 | 13.4320 | -1.7834 |
| One month | GRU | 16.0544 | 15.0455 | -1.0090 |
| One month | Informer | 16.2183 | 13.8831 | -2.3352 |
| One month | LSTM | 15.4460 | 14.6593 | -0.7867 |
| One month | Persistence | 35.4874 | 35.4874 | 0.0000 |
| One month | Seasonal naïve | 16.9889 | 16.9889 | 0.0000 |
| One month | TimesNet | 14.9431 | 14.1121 | -0.8310 |
| One month | Transformer | 16.3974 | 14.0825 | -2.3150 |
| One month | XGBoost | 14.9807 | 14.7338 | -0.2470 |
| Six months (exploratory) | ARIMA | 20.6923 | 16.2717 | -4.4206 |
| Six months (exploratory) | Climatology | 14.0615 | 13.6813 | -0.3802 |
| Six months (exploratory) | DilatedRNN | 15.0680 | 14.2795 | -0.7885 |
| Six months (exploratory) | GRU | 15.4633 | 14.7668 | -0.6965 |
| Six months (exploratory) | Informer | 16.2222 | 14.7247 | -1.4975 |
| Six months (exploratory) | LSTM | 15.3925 | 15.0537 | -0.3388 |
| Six months (exploratory) | Persistence | 85.8955 | 85.8955 | 0.0000 |
| Six months (exploratory) | Seasonal naïve | 17.4737 | 17.4737 | 0.0000 |
| Six months (exploratory) | TimesNet | 15.9145 | 14.8686 | -1.0459 |
| Six months (exploratory) | Transformer | 17.1950 | 14.9112 | -2.2838 |
| Six months (exploratory) | XGBoost | 15.7094 | 15.2320 | -0.4774 |
