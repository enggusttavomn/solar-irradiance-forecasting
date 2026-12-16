# Using Cabral et al. (2026) as a structural reference

The [paper by Cabral, Fraidenraich, and Capretz](https://doi.org/10.1016/j.solener.2026.114964)
provides a reference for organization, depth of literature review, methodological
traceability, and presentation of results. All TimesNet and DilatedRNN results
in this September 2026 manuscript come from the project's own experiments.
Do not copy the reference paper's text, figures, or data. Create original
diagrams and charts from this project's code and outputs. Identify and cite
any visual element adapted from another source.

## Mapping the reference paper to the unified manuscript

| Element in Cabral et al. (2026) | Content of the reference paper | Application to the unified manuscript |
| --- | --- | --- |
| Introduction and contributions | Motivation, taxonomy of horizons, research question, scope, and explicit contributions | Explain how the study extends the two earlier papers, define resolution and horizon together, and state verifiable contributions |
| Section 2 | Critical comparison of related work | Verify the sources and develop an independent critical synthesis |
| Tables 1–3 | Three parts of a literature matrix covering inputs, cleaning, transformations, feature engineering, model, horizon, and robustness assessment | Build a factual comparison of related studies. Avoid reusing the wording or adopting subjective ratings such as “weak,” “high,” or “superior” |
| Section 3 | Background on climate and the architectures evaluated in the reference paper | Cover GHI, forecast horizons, TimesNet, DilatedRNN, global models, and climate variability |
| Table 4 | Definitions of Köppen–Geiger climate codes | Explain only the classes found at the ten sites, using one documented source |
| Table 5 | List of sites with latitude, longitude, and climate class | Report the factory or site, city, country, coordinates, NSRDB grid cell, time zone, and climate class when verified |
| Figure 1, p. 6 | Three panels showing (a) acquisition, (b) integrity checks and resampling, and (c) preparation, modeling, and forecasting | Design an original diagram with blocks A, B, and C showing the hourly, daily, and monthly paths |
| Algorithm 1, p. 6 | GHI acquisition by location | Describe data collection, metadata, and temporal alignment in pseudocode |
| Algorithm 2, p. 6 | Integrity checks and resampling | Document the auditing, processing, and aggregation steps implemented in this project's code |
| Algorithm 3, p. 7 | Quantization and normalization | Describe only the transformations actually used and fit them exclusively on pretest data |
| Algorithm 4, p. 7 | Training and forecast generation | Describe the TimesNet and DilatedRNN procedures separately, including seeds, epoch selection, refitting, and inference |
| Algorithm 5, p. 10 | Chronological training, validation, and test split | Specify reproducible splits and forecast origins for each resolution |
| Figures 3–4, p. 9 | World map and regional insets for closely spaced sites | Create an original map of the ten sites, adding insets only where they improve legibility |
| Table 6 | Long-term experiment settings and hyperparameters | Keep essential parameters in the main text and move search grids, epochs by seed, and secondary settings to the appendix |
| Tables 7–8 | A difficult case in Recife and a favorable case in Reno | Select contrasting cases using a transparent, unbiased rule and report the complete results as well |
| Table 9 | Average performance across 40 sites in the reference study | Present aggregate results by resolution and horizon before individual cases |
| Tables 10–12 | Training time, test time, and parameter count | Summarize computational cost, model capacity, computing environment, and inference time in one table |
| Figure 5, p. 11 | Visual comparison of forecasts over a five-year horizon | Plot the observed reference series and competing forecasts, labeling the horizon clearly |
| Table 13 | Configuration of the experiment called “daily prediction” | Classify this protocol as hourly. See the distinction below |
| Table 14 and Figure 6 | Results and curves for Manaus during a rainy period | Analyze adverse weather only when an independent meteorological source confirms the conditions |
| Conclusion and declarations | Synthesis, limitations, conflicts of interest, acknowledgments, and data availability | Base conclusions on the complete tests and include the journal's required declarations |

## Interpreting the “daily prediction” experiment

Table 13 in Cabral et al. (2026) uses one sample per hour, 120 input samples,
and 120 output samples. The model therefore predicts five days of hourly
values (`120 h -> 120 h`). The unified manuscript distinguishes between
two forecasting tasks.

1. Forecast hourly values several days ahead.
2. Forecast a series aggregated to one value per day.

The results, hyperparameters, and conclusions of the first protocol cannot
be transferred automatically to the second.

## Research integrity

- Use the reference paper only as a guide to structure and level of detail.
- Write the manuscript from this project's data, code, and results.
- Attribute any adapted figures, pseudocode, tables, or wording.
- Keep numerical values from the reference paper separate from this study's
  TimesNet and DilatedRNN results.
- Describe a one-step monthly forecast as one month ahead.
- State how favorable and unfavorable cases were selected. Include aggregate
  results and disclose where the method under study loses.
- Treat climate zones as descriptive context. Ten sites alone cannot
  establish a causal effect of climate.
- Require independent meteorological confirmation before labeling rain or
  cloud cover. Low GHI alone cannot establish either condition.

## Structure used in the revision of 6 September 2026

1. Introduction
2. Related Work
3. Theoretical Background
4. Unified Proposed Approach, covering data, methods, three algorithms,
   experimental design, and metrics.
5. Results and Discussion, covering the best-performing model for each task,
   site-level comparisons, seeds, the full benchmark, contrasting cases,
   climate context, seven-day profiles in Section 5.7, and limitations.
6. Conclusion

The supplement retains the full benchmark, additional algorithms, and
reproducibility records. Figure 6 in Cabral et al. informed the design of the
forecast plots. Each seven-day profile in this study combines the first
24 hours from seven forecasts issued on consecutive days. It does not
represent a direct five- or seven-day output.

The three main algorithms cover selection and refitting, TimesNet, and
DilatedRNN. They use neither quantization nor large language model
reprogramming.
