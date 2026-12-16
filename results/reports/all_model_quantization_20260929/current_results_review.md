# Input quantization across all models · 2024 test

This archived summary for Thales draws on the full audit of forecasts and
checkpoints. Counts refer to the complete forecast horizon of each task.

> Good morning, Thales. I completed all four tasks for every model. I kept
> min–max scaling and compared 64, 128, and 256 levels with the unquantized
> control. The PDF has a separate table for each input level, with all
> models shown together.
>
> For the variants selected during validation, test MAE decreased in 13
> model–task combinations, increased in 21, and was effectively unchanged
> in 0. Validation retained the unquantized control in the other 10 cases.
> These counts describe the observed errors. I did not perform a statistical
> significance test.

## Full-horizon test results

MAE is in W/m². The percentage change compares the validation choice with
the same model's unquantized control. A negative value means lower MAE.

| Task | Model | Validation choice | Control MAE | Selected MAE | Change (%) |
|---|---|---|---:|---:|---:|
| Daily | ARIMA | 256 levels | 50.6903 | 50.6819 | -0.0167 |
| Daily | Climatology | 64 levels | 45.5125 | 45.5265 | 0.0308 |
| Daily | DilatedRNN | 256 levels | 44.0686 | 44.1353 | 0.1514 |
| Daily | GRU | 64 levels | 44.2309 | 44.2369 | 0.0135 |
| Daily | Informer | 64 levels | 45.4674 | 45.4603 | -0.0158 |
| Daily | LSTM | Unquantized | 44.1842 | 44.1842 | 0.0000 |
| Daily | Persistence | 128 levels | 60.2759 | 60.2787 | 0.0047 |
| Daily | Seasonal naïve | 64 levels | 58.7765 | 58.8458 | 0.1180 |
| Daily | TimesNet | 64 levels | 42.1708 | 42.1655 | -0.0124 |
| Daily | Transformer | 256 levels | 43.8807 | 43.8869 | 0.0141 |
| Daily | XGBoost | Unquantized | 43.9335 | 43.9335 | 0.0000 |
| Hourly | ARIMA | 128 levels | 134.6525 | 134.6937 | 0.0306 |
| Hourly | Climatology | Unquantized | 52.8731 | 52.8731 | 0.0000 |
| Hourly | DilatedRNN | Unquantized | 55.6725 | 55.6725 | 0.0000 |
| Hourly | GRU | 256 levels | 51.5246 | 51.5279 | 0.0064 |
| Hourly | Informer | Unquantized | 137.6798 | 137.6798 | 0.0000 |
| Hourly | LSTM | 64 levels | 54.0947 | 53.5241 | -1.0548 |
| Hourly | Persistence | Unquantized | 58.1088 | 58.1088 | 0.0000 |
| Hourly | Seasonal naïve | Unquantized | 65.8965 | 65.8965 | 0.0000 |
| Hourly | TimesNet | 256 levels | 47.9145 | 47.9179 | 0.0071 |
| Hourly | Transformer | Unquantized | 53.2061 | 53.2061 | 0.0000 |
| Hourly | XGBoost | Unquantized | 50.3955 | 50.3955 | 0.0000 |
| One month | ARIMA | 64 levels | 16.2555 | 16.2463 | -0.0565 |
| One month | Climatology | 256 levels | 12.5747 | 12.5668 | -0.0627 |
| One month | DilatedRNN | 128 levels | 13.0054 | 13.1694 | 1.2611 |
| One month | GRU | Unquantized | 13.8648 | 13.8648 | 0.0000 |
| One month | Informer | 128 levels | 12.8481 | 12.7266 | -0.9461 |
| One month | LSTM | 128 levels | 14.2711 | 14.2883 | 0.1202 |
| One month | Persistence | 256 levels | 35.0877 | 35.0555 | -0.0916 |
| One month | Seasonal naïve | 128 levels | 16.9428 | 17.0002 | 0.3383 |
| One month | TimesNet | 256 levels | 13.8561 | 13.9215 | 0.4718 |
| One month | Transformer | 128 levels | 13.1196 | 13.1467 | 0.2059 |
| One month | XGBoost | 64 levels | 14.8171 | 14.8154 | -0.0113 |
| Six months (exploratory) | ARIMA | 64 levels | 19.1673 | 18.6639 | -2.6263 |
| Six months (exploratory) | Climatology | 128 levels | 13.0272 | 13.0300 | 0.0219 |
| Six months (exploratory) | DilatedRNN | 128 levels | 14.3692 | 14.3525 | -0.1164 |
| Six months (exploratory) | GRU | 128 levels | 14.3988 | 14.4006 | 0.0127 |
| Six months (exploratory) | Informer | 128 levels | 13.8803 | 13.6679 | -1.5305 |
| Six months (exploratory) | LSTM | 128 levels | 14.7565 | 14.7623 | 0.0387 |
| Six months (exploratory) | Persistence | 64 levels | 91.8868 | 91.9732 | 0.0940 |
| Six months (exploratory) | Seasonal naïve | 256 levels | 18.0012 | 18.0286 | 0.1523 |
| Six months (exploratory) | TimesNet | 128 levels | 14.1975 | 14.2176 | 0.1417 |
| Six months (exploratory) | Transformer | 64 levels | 14.4302 | 14.3965 | -0.2335 |
| Six months (exploratory) | XGBoost | 256 levels | 14.7222 | 14.7663 | 0.2998 |

## Interpretation

Both the 2024 evaluation and the historical experiments were retrospective.
Differences in sites, aggregation, and data splits limit comparisons with
Luís's paper.

This summary treats an absolute MAE difference of at most 0.0000001 W/m²
as a numerical tie. That threshold has no statistical significance
interpretation.

Hourly XGBoost used a new control for final training. The full control
run was repeated and audited after an unexplained discrepancy in the
earlier run. The validation choices were preserved. The reported changes
compare quantized inputs with the control from this run.
