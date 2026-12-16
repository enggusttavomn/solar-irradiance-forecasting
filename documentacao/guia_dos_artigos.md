# Presentation guide to the two historical DeepNPTS papers

> **Historical scope.** This guide covers an earlier monthly DeepNPTS experiment
> from the undergraduate thesis (TCC). Both the full IEEE-format draft and
> the shorter III MCSM paper reported that experiment. The IEEE manuscript
> now in this repository covers hourly TimesNet forecasts. For the current
> five-model study, see the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

## How to use this guide

Part 1 follows the longer IEEE-format draft section by section. It explains
the technical terms, why each choice matters, and how to present the findings
aloud. Part 2 highlights the changes made for III MCSM. A short presentation
script and likely questions follow.

## Part 1 — IEEE-format draft

### 1. Title

**Evaluation of DeepNPTS and Reference Models for Monthly Prediction of Global
Horizontal Irradiance at Electric Vehicle Manufacturing Sites**

The study tested whether DeepNPTS could forecast the following month's mean
solar irradiance. It compared the model with nine alternatives, ranging from
simple rules to neural networks, at ten sites associated with electric vehicle
factories.

The factories supplied geographic coordinates only. The researchers used no
vehicle production records, electricity consumption data, solar panel data, or
internal company information.

**Suggested wording**

> We used ten electric vehicle manufacturing sites as geographic reference
> points. At each site, we asked how well DeepNPTS could predict the next
> month's average solar irradiance compared with nine other methods.

### 2. Abstract

#### Monthly GHI forecasts

Global horizontal irradiance (GHI) measures the total solar power reaching a
horizontal surface per unit area, expressed in W/m². The target was the mean
GHI over the next calendar month.

**Suggested wording**

> GHI tells us how much solar power reaches each square meter of a horizontal
> surface. We forecast the average for the following month.

#### One-month horizon

Each forecast covered one monthly step. For example, data through January
informed the forecast for February. Once the February reference value became
available, it joined the history used to predict March. The system never
predicted a full year in one pass.

#### Ten sites

Each site supplied one time series. Comparing the ten series helped reveal
how performance varied across locations with different climatic conditions.

#### Monthly aggregation of NSRDB data for 2019–2024

The study used the National Solar Radiation Database (NSRDB). Queries at
60-minute intervals supplied the values used to calculate the daily means.
The researchers retained those means and averaged them by calendar month.

| Period | Months | Role |
| --- | ---: | --- |
| 2019 | 12 | Initial history |
| 2020–2023 | 48 | Training targets |
| 2024 | 12 | Test targets |
| Total | 72 | Six years of data per site |

**Suggested wording**

> The first year gave us the initial history, the next four years supplied
> training targets, and we tested the forecasts on 2024.

#### Normalization and quantization before testing

The researchers scaled the values to the interval from 0 to 1 and quantized
them into 128 levels. Normalization made the scales comparable. Quantization
mapped continuous values to discrete levels, so nearby values could share
one representation.

The transformation limits came exclusively from data available before the
test period. This prevented the 2024 targets from influencing preprocessing.

**Suggested wording**

> We set the scale and the 128 quantization levels before using the test
> targets.

#### Three simple baselines and six other trained models

| Baseline | Forecast for the next month |
| --- | --- |
| Persistence | The preceding month's value |
| Seasonal naïve | The value for the same calendar month one year earlier |
| Monthly climatology | The historical mean for that calendar month |

XGBoost, MLP, RNN, LSTM, DilatedRNN, and DeepAR were the other six trained
models. Including DeepNPTS brought the comparison to ten methods.

#### 48 training targets

For each site, the 48 months from 2020 through 2023 each provided one target.
Each example also included a sequence of preceding months as inputs. The
count refers to target months per series, with ten series in total.

#### 12 walk-forward forecast origins per site

A forecast origin is the time when a forecast is issued. The test moved
through all 12 months of 2024 in chronological order.

1. Use the history through December 2023 to predict January 2024.
2. Add the January reference value to the history and predict February.
3. Repeat until the forecast for December has been issued.

The model parameters stayed fixed throughout this process.

#### Five random seeds

The researchers trained each learned model five times with seeds 11, 23, 42,
67, and 89. This showed how sensitive the results were to random initialization
and training.

#### Fixed parameters during testing

Weights, hyperparameters, and settings remained fixed when testing began.
Only the available history grew. Tuning the model after examining test errors
could have made the evaluation overly optimistic.

#### Main finding

Monthly climatology had the lowest mean absolute error (MAE), 12.07 W/m².
DeepNPTS had an MAE of 17.70 W/m² and ranked ninth out of ten, ahead of
persistence alone.

**Suggested wording**

> A simple seasonal baseline had the smallest error. The more complex
> DeepNPTS model finished ninth in this test window.

#### Probabilistic comparison with DeepAR

DeepNPTS had a higher continuous ranked probability score (CRPS), indicating
poorer distributional forecasts by the primary probabilistic measure.
Its prediction intervals achieved close to the nominal 90% coverage, but
they were 4.10 times as wide as DeepAR's. A sufficiently wide interval can
include many outcomes while offering little precision.

### 3. Introduction

#### Why solar resource forecasts matter

Photovoltaic (PV) output depends on available solar radiation. Forecasts can
support planning and operations. Their usefulness depends on the forecast
horizon, the sampling interval, and the weather information available when
issuing each forecast.

**Suggested wording**

> Forecasting reduces uncertainty about the available solar resource.
> Predicting next month's mean and predicting next hour's value require
> different horizons and temporal resolutions.

#### Components of GHI

`GHI = DHI + DNI × cos(θz)`

- Diffuse horizontal irradiance (DHI) is sunlight scattered by the atmosphere
  that reaches the horizontal surface from different directions.
- Direct normal irradiance (DNI) is the direct beam measured on a surface
  perpendicular to the Sun's rays.
- The cosine of the solar zenith angle θz projects that direct beam onto
  the horizontal surface.

For a given DNI, the horizontal contribution is larger when the Sun is high
and smaller near the horizon. The target is average irradiance in W/m².
Energy in kWh and PV generation are separate quantities.

#### Why forecast monthly means?

Averaging over a month smooths out rapid changes such as passing clouds and
morning-to-afternoon variation. Seasonal patterns become more visible,
but only 12 observations remain per year. With four annual cycles of
training targets, simple methods can compete with data-intensive neural
networks.

#### Model families

- **XGBoost** combines decision trees.
- **MLP** uses a feedforward neural network without recurrent memory.
- **RNN** carries a hidden state from one time step to the next.
- **LSTM** uses gates to control which information to retain or forget.
- **DilatedRNN** connects recurrent states separated by different lags.
- **Simple baselines** use rules that require no neural network training.

#### Global models, DeepAR, and DeepNPTS

A global model learns shared parameters from all ten series. Each trained
model therefore served all ten sites.

DeepAR specifies a continuous family for its predictive distribution. This
experiment used a Student's t distribution. DeepNPTS is nonparametric and
assigns probabilities to values in its historical context. The choice of
distribution alone does not determine forecast quality.

#### Research question and contributions

Could the discrete GluonTS version of DeepNPTS outperform seasonal baselines
and other trained models when forecasting the next month? All methods had
the same target months and forecast origins. Their input representations
suited their respective architectures.

The study evaluated a global DeepNPTS model on ten series, compared it with
nine alternatives, documented an auditable protocol, and stated the limits
of the comparison.

**Suggested wording**

> Our contribution is a controlled, documented evaluation of an existing
> model for a particular monthly forecasting problem.

### 4. System flow diagram

| Stage | What happens |
| --- | --- |
| A — Related series | Ten daily GHI series represent the same variable at sites with different average levels and seasonal patterns. |
| B — Audit and aggregation | The code checks for missing dates, duplicate records, infinite or invalid values, negative GHI, and inconsistent coverage. It then calculates a mean for each calendar month. |
| C — Transformations and inputs | After normalization and quantization, tabular models receive 12 lags, moving averages, calendar features, and site identity. Recurrent networks receive ordered sequences and covariates. DeepAR and DeepNPTS receive processed series and a categorical site identifier. |
| D — Fitting | For each seed, each trained method fits a single global model across all ten sites. Simple baselines require no joint training. |
| E — Retrospective testing | The history advances monthly. Each newly available reference value enters the next forecast's context without refitting. |
| F — Evaluation | Predictions return to W/m². Negative values are set to zero to respect the physical lower bound. There is no upper cap, so large positive errors remain visible. |

### 5. How DeepNPTS works

#### Main idea

DeepNPTS considers the most recent `C` values at a site. Here, `C = 12`
months. The network assigns a probability to each position in that window.
The following simplified example shows only three of the twelve positions.

| Month in the context window | Value | Sampling probability |
| --- | ---: | ---: |
| Previous January | 180 | 10% |
| Previous February | 190 | 20% |
| … | … | … |
| Previous December | 210 | 30% |

Repeatedly sampling positions according to these probabilities produces
a distribution of forecast values.

#### Reading the formula

| Symbol | Meaning |
| --- | --- |
| F̂ | Estimated cumulative distribution function |
| ℓ | Site |
| t | Last observed month |
| C | Context length |
| p | Probability assigned to a position |
| I | Indicator equal to 1 when its condition holds and 0 otherwise |
| x | Value at which the distribution is evaluated |

The sum adds the probabilities assigned to context values less than or
equal to x. This yields the cumulative probability at x.

#### Structural limitation

The discrete model can sample only values present in the context window.
This can preserve observed patterns while limiting extrapolation beyond
the available history.

#### Local GluonTS correction

The researchers corrected how PyTorch registered the categorical embedding
parameters that encode site identity. They retained the official DeepNPTS
architecture and predictive distribution.

#### Combining runs across seeds

For point forecast models, the researchers averaged predictions from the
five runs. For DeepNPTS and DeepAR, each seed generated 500 samples. Pooling
five runs produced 2,500 samples per forecast origin. The median served as
the point forecast. The 5th and 95th percentiles defined the central 90%
prediction interval.

### 6. Algorithm overview

The algorithm takes the series, model specifications, seeds, context length,
horizon, cutoff date, quantization levels, and forecast origins as inputs.

1. Audit the data and calculate monthly means.
2. Fit transformations on past data and build inputs using only information
   available before the forecast.
3. Select settings independently of the test data and train one global model
   for each combination of learned method and seed.
4. At each test origin, truncate the history at the correct date, forecast
   the following month, and convert predictions back to physical units.
5. Combine predictions across seeds, calculate metrics by site, average
   across sites, and rank the methods by MAE.

**Suggested wording**

> We validated the data, prevented leakage during preprocessing, trained
> across sites, simulated the 2024 forecasts, and compared errors.

### 7. Experimental setup

#### Data source

The NSRDB GOES Aggregated PSM v4 product combines satellite information with
physical models. Its GHI values are modeled reference estimates. The study
used no ground sensors installed at the factories.

#### Sites

The ten sites were BYD Camaçari, BMW San Luis Potosí, Ford Rouge, GM Factory
Zero, Hyundai Georgia, Lucid Casa Grande, Rivian Normal, Tesla Fremont,
Tesla Nevada, and Tesla Texas.

#### Chronological split and study design

The 2019 observations supplied the initial context, the 2020–2023 targets
supported training, and the 2024 targets supported testing. The authors had
already inspected 2024 during development. The evaluation was therefore
retrospective and exploratory.

**Suggested wording**

> We simulated forecasts using historical data. Because we had already
> examined the 2024 window, we cannot describe the test as a blind
> prospective validation.

#### Computing environment

The paper recorded the operating system, processor, memory, and library
versions for reproducibility. The experiments used 2 vCPUs and 7.76 GiB
of RAM, with no GPU.

### 8. Models and hyperparameters

Hyperparameters include the number of layers and units, learning rate,
and maximum epoch count. Researchers select them before or during
validation. The training process learns the model weights.

| Model | Configuration and interpretation |
| --- | --- |
| XGBoost | Fits trees sequentially to correct earlier errors. Tree depth, learning rate, regularization, and tree count control complexity. |
| MLP | Uses dense layers of 64 and 32 units with prepared features such as lags and calendar variables. It has no recurrent state. |
| RNN | Processes months in sequence and carries an internal state forward to inform the forecast. |
| LSTM | Uses recurrent gates to control retention and forgetting. It had the lowest macro-MAE among trained models, slightly behind climatology. |
| DilatedRNN | Uses skips of 1, 2, and 4 steps to connect states at different time scales. This custom implementation reproduces selected features of the original architecture. |
| DeepNPTS | Uses a 12-month context, two layers of 12 units, a 5-dimensional site embedding, and 100 training epochs. It produces 500 samples per seed. |
| DeepAR | Uses two layers of 40 units and a Student's t distribution. A nominal context of 12 months plus the model's lags extends the effective history to 23 months. The experiment retained this architectural difference. |

### 9. Point forecast metrics

Define the error as `reference value − forecast`. A positive error means the
model underpredicted. A negative error means it overpredicted.

| Metric | Interpretation |
| --- | --- |
| MAE | Mean absolute error keeps positive and negative errors from canceling. The primary metric is easy to interpret in W/m². |
| MSE | Mean squared error gives greater weight to large errors. Its squared unit, W²/m⁴, is harder to interpret directly. |
| RMSE | The square root of MSE retains the greater penalty for large errors and restores the unit W/m². |
| R² | The coefficient of determination compares squared errors with those of a constant mean prediction. Values near 1 usually indicate a close fit. Read it alongside MAE and RMSE. |
| nRMSE | Divide RMSE by the site's mean GHI and express the ratio as a percentage to compare sites with different scales. |
| Macro-MAE | Compute MAE at each site and take the arithmetic mean of the ten values. Each site has equal weight. |
| Standard deviation across seeds | Measures how much macro-MAE varied across the five random runs. Site-to-site variation is a separate quantity. |

### 10. Probabilistic metrics

**Continuous ranked probability score (CRPS)** compares the full predictive
distribution with the observed outcome. It rewards distributions concentrated
near the outcome and penalizes poor placement or excessive spread. Lower
scores are better.

**Prediction interval coverage probability (PICP)** is the percentage of
reference values inside the prediction intervals. For a nominal 90% interval,
the empirical coverage should be close to 90%.

**Mean prediction interval width (MPIW)** is the average width of those 90%
intervals. Narrower intervals are preferable when coverage remains adequate.

Read coverage and width together. A very wide interval can include almost
every outcome while offering little help in decisions. The aim is to keep
intervals as narrow as possible while maintaining coverage close to 90%.

### 11. Overall performance

The historical paper ranked methods in ascending order of macro-MAE.

| Rank | Method | Macro-MAE (W/m²) |
| ---: | --- | ---: |
| 1 | Monthly climatology | 12.07 |
| 2 | LSTM | 12.22 |
| 3 | RNN | 12.55 |
| 4 | DilatedRNN | 13.42 |
| 5 | DeepAR | 14.18 |
| 6 | XGBoost | 14.57 |
| 7 | MLP | 16.06 |
| 8 | Seasonal naïve | 16.94 |
| 9 | DeepNPTS | 17.70 |
| 10 | Persistence | 35.09 |

Climatology led LSTM by 0.15 W/m². DeepNPTS had 5.63 W/m² more error than
climatology and outperformed only persistence. Its standard deviation across
seeds was 9.22 W/m², much higher than for the other models. The results were
sensitive to random initialization.

#### Statistical comparison in the IEEE draft

The paired confidence interval for the difference in MAE, DeepNPTS minus
climatology, ranged from 3.76 to 7.55 W/m². The entire interval was above
zero, indicating higher error for DeepNPTS in this sample. The Wilcoxon test
gave `p = 0.0176` after Holm correction.

This is evidence of a difference under the tested protocol. It does not
establish that climatology will outperform DeepNPTS on every dataset.

### 12. DeepNPTS by site

DeepNPTS had its lowest MAE at Lucid Casa Grande (10.79 W/m²) and its
highest at Rivian Normal (25.61 W/m²). The gap of 14.82 W/m² illustrates
the variation across sites.

LSTM ranked first at four sites and climatology at three. RNN, DeepAR,
and the seasonal naïve method each led at one site. DeepNPTS led at none.
These counts are descriptive. The prespecified primary criterion was
macro-MAE.

### 13. Camaçari figures

#### Point forecasts

The plot compares the NSRDB reference series with DeepNPTS and climatology
for each month of 2024. DeepNPTS had smaller errors in six months and
climatology in the other six. Error magnitude explains why the two methods
tied on the number of months yet differed in MAE. Climatology achieved
13.14 W/m² and DeepNPTS 15.74 W/m².

#### Prediction intervals

The center line shows the median of the DeepNPTS samples. The shaded region
spans the 5th to 95th percentiles, the central 90% of the distribution.
A wide region indicates substantial predictive uncertainty.

### 14. DeepNPTS and DeepAR

| Method | CRPS (W/m²) | Coverage | Mean width (W/m²) |
| --- | ---: | ---: | ---: |
| DeepNPTS | 15.90 | 90.83% | 145.56 |
| DeepAR | 10.83 | 61.67% | 35.50 |

DeepNPTS came close to 90% coverage at the cost of very wide intervals.
DeepAR produced narrower intervals that missed many outcomes. Its lower
CRPS favored its overall predictive distribution.

**Suggested wording**

> DeepNPTS came closer to the coverage target, but its intervals were
> 4.10 times as wide as DeepAR's. DeepAR fell short on coverage and had
> the lower CRPS. These measures capture different aspects of the forecast.

### 15. Limitations

- **Short history.** Six years of data supplied only four annual cycles
  of training targets, a small sample for deep models.
- **One test window.** An unusual year could change the ranking substantially.
- **Prior inspection.** The developers had examined 2024, making the
  evaluation retrospective and exploratory.
- **Five seeds.** Five runs capture only some of the possible random variation.
- **Site selection.** Factory locations formed a selected sample. Generalizing
  to other regions requires further evidence.
- **Different representations.** Trained models received normalized,
  quantized values. Simple baselines used the original physical values.
  Quantization may discard information.
- **Saturation.** Inputs beyond the training limits were clipped to 0 or 1
  after normalization. This can hide the magnitude of extreme values.
- **Modeled reference data.** NSRDB uses satellite observations and physical
  models. It cannot substitute for on-site observations in every application.
- **Hourly records.** This historical experiment retained daily means.
  The original hourly records cannot be reconstructed exactly from them.
- **Industrial data.** The study cannot establish PV production, electricity
  use, or operational characteristics of the factories.

### 16. Conclusion

Climatology achieved the lowest macro-MAE. DeepNPTS ranked ninth and beat
only persistence. Compared with DeepAR, it had greater point forecast error,
higher CRPS, and much wider intervals despite coverage close to 90%.

The study cannot support universal claims about climatology or DeepNPTS,
assess a factory's generation potential, or establish that the ranking will
hold for other regions, sampling frequencies, or horizons.

Future work could extend the historical record, reserve an unseen prospective
test window, examine other horizons, introduce meteorological variables, and
separate the effects of normalization, saturation, and quantization.

## Part 2 — III MCSM paper

### 1. Relationship to the IEEE draft

The shorter paper adapted the same objective, dataset, models, metrics,
and results to the event's format. The explanations in Part 1 apply to both.

### 2. Abstract

The MCSM abstract explicitly states that quantization used **128 levels**.
It reports the climatology and DeepNPTS findings and leaves the full interval
comparison to the longer IEEE abstract.

### 3. Introduction

The MCSM version states directly that daily mean GHI covers all 24 hours
of each day. The unit W/m² describes irradiance. Generated energy would
require a separate calculation in units such as kWh.

### 4. Method

The shorter paper groups the workflow into five blocks.

1. Daily NSRDB GHI.
2. Data audit and monthly aggregation.
3. Normalization, quantization, and causal inputs.
4. Global models and baselines.
5. Testing and metrics.

Causal inputs include only information available before the forecast month.

### 5. DeepNPTS description

The MCSM paper retains the main formula and shortens the mathematical
explanation. The model considers a context of C values and assigns a
probability to each position. The discrete variant samples values from
that context. The embedding correction leaves the official architecture
unchanged. Pooling the five seeds yields a mixture of 2,500 samples.

### 6. Experimental setup

After reserving 2019 as initial history, 60 of the 72 months were eligible
targets. The MCSM paper describes this as an 80%/20% split. Training used
48 targets from 2020–2023 (80%) and testing used 12 from 2024 (20%).

### 7. Tables

The MCSM summary table omits MSE to save space and retains MAE, standard
deviation, RMSE, R², and nRMSE. The ranking, main values, and essential
site-level results are the same in both drafts.

### 8. Discussion

The MCSM paper summarizes the statistical comparison. For questions about
statistical significance, the IEEE draft provides the confidence interval
and the Wilcoxon test with Holm correction.

### 9. Limitations and conclusion

The shorter discussion preserves the same qualifications. The history was
short, testing was retrospective, the reference values were modeled, and
quantization may have affected performance. Further validation is needed
before generalizing.

## Short presentation script

> We assessed whether DeepNPTS could forecast next month's average GHI at
> ten sites. GHI measures solar power reaching each square meter of a
> horizontal surface. PV generation is a different quantity.
>
> We used NSRDB data from 2019 through 2024. The first year supplied the
> initial history. The 48 months from 2020 to 2023 provided training targets,
> and we simulated forecasts for each of the 12 months of 2024.
>
> We compared DeepNPTS with three simple baselines and six other trained
> models. Our primary criterion was macro-MAE, which gives each site equal
> weight.
>
> Climatology had the lowest error at 12.07 W/m². DeepNPTS recorded
> 17.70 W/m² and ranked ninth out of ten, ahead of persistence alone.
>
> DeepNPTS came close to 90% coverage, but its intervals were 4.10 times
> as wide as DeepAR's. DeepAR had the lower CRPS.
>
> The conclusion applies to this period and setup. The short history,
> one test window, and quantization limit how far we can generalize.

## Likely questions

### Why did climatology outperform a deep model?

Monthly GHI has a strong annual pattern that climatology uses directly.
Only four annual cycles supplied training targets, leaving limited data
for deep models.

### Why use electric vehicle factories?

They provided geographic points of interest. The study used no industrial
records from the factories.

### Why forecast GHI instead of PV output?

The data describe the available solar resource. Forecasting generation
would also require installed capacity, panel orientation, efficiency,
temperature, and loss estimates.

### What did the DeepNPTS comparison teach us?

The experiment identified a trade-off. DeepNPTS coverage approached the
target, but its intervals were wide and its point forecasts were less
accurate than most alternatives. That finding helps define when the model
may be useful.

### What does global mean?

A single model learns shared parameters across the ten sites. The neural
models can encode site identity through an embedding.

### What is an embedding?

A small learned numerical vector represents each site. This gives the
network a way to distinguish sites without processing their names as text.

### Why use five seeds?

Repeating training with different seeds tests sensitivity to random
initialization. The high standard deviation for DeepNPTS showed substantial
variation across runs.

### Why call the test retrospective?

It reconstructs forecasts that could have been issued in the past.
The researchers had already examined 2024 during development, so the
evaluation cannot establish performance in a blind prospective test.

### Does greater coverage always imply a better interval?

No. Very wide intervals can cover almost every outcome. Read coverage,
interval width, and CRPS together.

### Is DeepNPTS always less accurate?

The study establishes its relative performance only for the sites, period,
horizon, and configurations evaluated here.
