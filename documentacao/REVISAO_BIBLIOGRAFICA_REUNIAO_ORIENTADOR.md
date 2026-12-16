# Literature review and research focus for the undergraduate thesis

> **Historical review for the advisor meeting, 12 September 2026.**
> This document records the evidence, recommendations, and open questions
> for an earlier undergraduate thesis (TCC) comparing DilatedRNN and TimesNet.
> Sections 1–7 reflect the assessment while additional runs were underway.
> Section 9 records the completed extension. Paths, commit IDs, and access
> notes refer to that period. The current five-model study is on the
> [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

## 1. Scientific assessment

**The project had a defensible empirical basis for an undergraduate thesis.**
The evidence did not establish an advance over the state of the art.
Its main strength was an auditable comparison under a common restriction
on the available information. Its weaknesses were limited novelty, a small
monthly sample, and several tasks on which the strongest baselines had
lower error. This technical assessment carried no guarantee of approval
or publication.

The review asked whether the scientific question was worth investigating.
Prior studies already used global horizontal irradiance (GHI) alone and
evaluated multiple locations. Cabral et al. directly forecast 60 monthly
means, extending five years ahead, at 40 sites. Neither the absence of
auxiliary weather data nor a long monthly horizon distinguishes the
project on its own.[^R6][^R9]

The initial recommendation was to focus on **DilatedRNN's forecast error
and model size**, with TimesNet as the primary comparator and all other
methods retained as controls.

> Can a compact dilated recurrent network compete with TimesNet's periodic
> modeling for GHI forecasting without auxiliary meteorological inputs?
> At which resolutions and horizons does the evidence support that choice?

DilatedRNN had lower cumulative mean absolute error averaged across sites
(macro-MAE) at the full horizon in three of four tasks. It used fewer
parameters in every configuration. The one-month result was the strongest
within this pair. The daily and six-month advantages were below 1%.
The results support a limited preference without establishing a causal
effect of dilation.

In the completed monthly tasks, Informer had lower MAE than DilatedRNN,
and climatology outperformed both. At the time of the initial assessment,
the daily and hourly runs for the additional models were pending. Keeping
all competitors, the original metric, and the four tasks fixed prevented
selective reporting. Section 6 sets out the evidence that would strengthen
or narrow the claim.

GHI was the only time-varying predictor for the neural models. They also
used a static site identifier, and hourly forecasts included astronomical
postprocessing. This input restriction defines a use case. Lower operating
cost, transfer to new sites, and independence from the dataset remained
unproven.

## 2. Review methods and limitations

The review was conducted and updated on 12 September 2026. Searches combined
architecture names with `solar irradiance`, `GHI`, `solar radiation`,
`solar forecasting`, `photovoltaic`, `short-term`, `long-term`, `univariate`,
and `GHI only`. The exact titles of the three papers recommended by the
advisor were checked against publisher records, original articles, and
author repositories. Queries for `DilatedRNN`, `Dilated RNN`, and
`dilated recurrent neural network` helped distinguish dilated recurrence
from dilated convolutions and papers that merely cited the architecture.

During the morning search on 12 September, Google Scholar was inaccessible
through both the browser and direct search queries. That round used general
web searches and the primary sources listed below. In the afternoon, Google
Scholar returned keyword results. Section 4.1 lists the queries, result
counts, and studies retained. Automated access to “Cited by” produced
duplicates and omitted the main DilatedRNN and TimesNet records. Citation
tracking therefore used the Semantic Scholar citation graph.

This was a **targeted, documented review** with limited coverage. A missing
search result cannot establish that no such study exists.

The review included experiments on irradiance, GHI, or solar power,
the original architecture papers, and comparable autoregressive studies
with enough information to identify the target and inputs. Photovoltaic
(PV) power studies supplied related evidence for a distinct target.
Electricity load forecasting, citations without an implementation, and
dilated convolutions alone did not qualify as direct applications of
dilated recurrence.

| Code | Evidence available at the time |
| --- | --- |
| **P** | Official record, abstract, or selected passages. Full-text review remained pending for unexamined details. |
| **A** | Accessible text with methods sections examined. This level of review did not include a replication audit. |
| **M** | Primary metadata only. Full-text review remained pending. |
| **NC** | Unconfirmed in the material consulted. The full paper may report the information. |

Numerical horizons in hours, days, or months take precedence over
context-dependent terms such as short, medium, or long term.

## 3. Repository snapshot before the review

### 3.1 Sources and preservation

The manuscript in `artigos/revista_unificado/` comprised `main.tex` and
`supplementary_material.tex`. The reference experiment used
`resultados/avaliacao_multirresolucao_corrigida_v2/`. Its hourly extension
read `resultados/avaliacao_horaria_timesnet_corrigida_retomavel/` without
modifying the files. These historical paths may differ from the present
checkout.

All four tasks had finished. The daily task already had 20 cached runs
from four models and five seeds. An older note describing the task as
pending did not justify rerunning it. The input hashes matched the records
for all four tasks. The commit observed during the inspection was
`936d6970aece9175ac0d072456652ef05f531e8f`. Existing edits and a large
staged reorganization were outside the review's scope and were to be preserved.

The build used for the review identified the seven-day panel as **Figure 6**
(`fig:seven_day_profiles`, `figures/perfis_sete_dias.png`). An older build
gave that number to the contrasting cases, now Figure 5
(`fig:contrasting_cases`, `figures/previsoes_casos_contrastantes.png`).
Both files were preserved to avoid redesigning a figure solely because its
number changed. An older Overleaf publication plan in the editor was separate
from the local research work. No manual commit or push ran as part of this
review. Existing automation created manuscript commits during editing.

### 3.2 Experimental design

| Task | Target | History | Output and evaluation horizons | Seeds for trained models |
| --- | --- | ---: | --- | --- |
| `hourly_72_extension` | Hourly GHI | 336 hours | 72 hours, evaluated at 24, 48, and 72 h | 42 |
| `daily_30` | Daily mean GHI | 365 days | 30 days, evaluated at 1, 3, 7, 14, and 30 d | 11, 23, 42, 67, 89 |
| `monthly_1` | Monthly mean GHI | 12 months | 1 month | 11, 23, 42, 67, 89 |
| `monthly_6` | Monthly mean GHI | 12 months | 6 months, evaluated at 1, 3, and 6 months | 11, 23, 42, 67, 89 |

The ten sites were BYD Camaçari, Tesla Gigafactory Nevada, Tesla Gigafactory
Texas, Hyundai Metaplant Georgia, Rivian Normal, Tesla Fremont Factory,
Lucid AMP 1 Casa Grande, GM Factory Zero, Ford Rouge Electric Vehicle Center,
and BMW San Luis Potosí. Each site represents an NSRDB grid point near an
industrial facility. The data contain no factory sensor readings, industrial
consumption measurements, or PV power output.

Hourly training used forecast origins from 2019–2022. The aggregated tasks
used origins from 2020–2022 with earlier history to build the input windows.
Validation used 2023. After selection, the models were refitted on eligible
data through 2023 and tested in 2024. The origin cutoffs kept the targets
within their respective partitions.

Each site had 363 hourly test origins, 337 daily origins, 12 one-month
origins, and seven six-month origins. The last task produced 42 forecasts
per site with overlapping target months. These observations were dependent.

Min–max scaling was fitted separately for each site using only observations
before the relevant cutoff. Output in physical units had a lower bound of
zero and no upper cap. Hourly forecasts also used an astronomical night
mask. Independent weather information was added for descriptive purposes
after selecting the illustrative cases. The models never received it as input.

### 3.3 Results available at the initial assessment

The table reports cumulative macro-MAE in W/m² at the full horizon.
Hourly models used seed 42. For the other tasks, predictions from five seeds
were averaged before scoring the trained models. Averaging scores across
seeds measures a different quantity from scoring the ensemble.

| Model | 72 hours | 30 days | 1 month | 6 months |
| --- | ---: | ---: | ---: | ---: |
| TimesNet | 52.48 | 44.08 | 13.89 | 14.46 |
| DilatedRNN | 52.96 | 43.85 | 13.01 | 14.37 |
| LSTM | 53.39 | 44.18 | 14.27 | 14.76 |
| XGBoost | 50.50 | 43.93 | 14.82 | 14.72 |
| Climatology | Outside the hourly extension | 45.51 | 12.57 | 13.03 |
| Persistence | 58.11 | 60.28 | 35.09 | 91.89 |
| Seasonal naïve | 65.90 | 58.78 | 16.94 | 18.00 |

Each column comes from `<tarefa>/metricas_macro.csv`, filtered to
`particao=teste_2024`, `tipo_horizonte=cumulativo`, and the final horizon.
`metricas_por_localidade.csv` contains site-level values, and
`previsoes_teste.csv.gz` preserves the forecasts. The table shows a subset
of the experiment.

DilatedRNN outperformed TimesNet in three of the four tasks by full-horizon
macro-MAE. Its relative improvement at one month was 6.38%. The task count
is descriptive. It provides neither a statistical test nor a pooled measure
of performance on equivalent problems. XGBoost led at 72 hours and
climatology led at both monthly horizons. Metric choice also mattered.
XGBoost had slightly lower daily RMSE than DilatedRNN despite slightly
higher daily MAE.

The original evaluation calculated MAE, RMSE, nRMSE (RMSE divided by mean
observed GHI), and R² at each site, then averaged across sites with equal
weights. The proposed extension calculated MSE from the same forecasts in
(W/m²)² while retaining the other metrics. **Squaring the average RMSE
does not yield macro-MSE.** The exact hourly leads of 24, 48, and 72 hours
fell at night under the chosen alignment. Zero error at those leads provides
no evidence of weather forecasting skill. nRMSE and R² remain undefined
when their denominators are zero.

## 4. Literature comparison by target, time scale, and information

Section 8 gives the complete references. Section 5 lists details that still
needed verification. NC marks fields left unconfirmed.

| ID and study | Model and target | Horizon and resolution | GHI only and additional inputs | Images and decomposition | Scope and access |
| --- | --- | --- | --- | --- | --- |
| R1 Chang, 2017 | DilatedRNN for general tasks | Outside solar forecasting | Not applicable | Not applicable | Original architecture paper, P |
| R2 Wu, 2023 | TimesNet for general tasks | Short and long horizons on the paper's datasets, with no direct mapping to solar tasks | Task-dependent | Internal periodic 2D representation, distinct from ICEEMDAN | Original architecture paper, P |
| R3 Li, 2025 | TimesNet and T2T-ViT fusion for GHI | Six 10-minute steps up to 1 h | Irradiance history and images | Images used, external decomposition NC | Site count NC, P |
| R4 Zhao, 2024 | ICEEMDAN–TimesNet for solar irradiance | 24, 48, 96, and 168 h at hourly resolution with 48 h of history | Decomposed series and meteorological variables | Images NC, ICEEMDAN | Denver, Clark, and Folsom, P |
| R5 Gong, 2024 | TimesNet for GHI | 4 days ahead using hourly data | GHI, temperature, humidity, atmospheric pressure, wind speed, and cloud cover | NC / NC | Sites NC, P (abstract) |
| R6 Guariso, 2020 | Feedforward networks and LSTM for global irradiance | 1–12 h at hourly resolution with 24 h of history | GHI only, purely autoregressive | Neither in the formulation reviewed | Como and transfer to other stations, A |
| R7 Cheng, 2021 | 1D convolution and LSTM for irradiance | Next day through one week, daytime hours | Irradiance and weather data including forecasts | Images NC, decomposition NC | Taiwan, station count NC, P |
| R8 Zhu, 2024 | TimesNet, Informer, Transformer, and Pyraformer for ITI, IDA, STA, and WC | Nine horizons from 10 min to 24 h, sampled every minute | Multiparameter design with 18 environmental and solar factors and different input combinations | NC / NC | PV greenhouse experiment in Kunming, A with some details pending |
| R9 Cabral, 2026 | GPT-Neo and competitors for GHI | 60 monthly means as input and a direct 60-month output spanning five years | GHI only, normalized and quantized into 128 levels, with task conditioning in the language model | No images in the proposed pipeline. Quantization differs from empirical decomposition. | 40 sites, A, published PDF examined |
| R10 Smyl, 2026 | AQ-RNN with dilated recurrent cells for normalized PV generation | 48 h at hourly resolution | PV history, week of year, and cross-region context without external weather data | Neither in the formulation described | 259 European regions, preprint A |
| R11 Yu, 2025 | Modified TimesNet for PV power | 1, 3, 6, and 12 h, resolution NC | Weather parameters | Images NC, modified feature extraction distinct from ICEEMDAN | Three datasets, P |
| R12 Shi, 2026 | 2DTFM for irradiance | Multiscale modeling, numerical horizons NC | Complete input list NC | Images NC, B-splines distinct from empirical decomposition | Sites NC, P |

### Evaluation protocols and relevance to the thesis

| ID | Confirmed splits, metrics, and baselines | Implications |
| --- | --- | --- |
| R3 | Split, metrics, and baseline details pending | Combines two modalities for subhourly forecasting. It does not isolate TimesNet with the inputs used here. |
| R4 | Includes Autoformer, DLinear, and Informer. Split and exact values pending. | Previous solar application of TimesNet with decomposition and weather variables. |
| R5 | The abstract reports MSE 0.198, MAE 0.259, RMSE 0.445, and R² 0.787 without specifying scale. Three unnamed long-term models were compared. Split pending. | Multiday GHI forecasting with TimesNet and weather data. Direct numerical comparison with our W/m² errors would be inappropriate. |
| R6 | Training 2014–2017, validation 2018, testing 2019. Persistence, 24 h persistence, and clear-sky baselines. Complete metric list NC. | Prior GHI-only forecasting and transfer without retraining limit novelty claims based solely on univariate inputs or multiple sites. |
| R7 | Full split and metrics pending | A week-ahead forecast differs from a monthly mean. Weather forecasts also change the information available. |
| R8 | MAE, MSE, RMSE, R², five training set sizes, and four seasons. Data collected from 17 August 2021 to 16 August 2023. Split and error scale unclear in the reviewed passages. | Compares four architectures across seasons. ITI combines irradiance components. Its equivalence to GHI remains unconfirmed, and the errors cannot rank models on our NSRDB data. |
| R9 | Algorithm 5 splits 240 monthly means into 120 for training, 60 for validation, and 60 for testing. Table 6 reports context 60, output 60, SMAPE/Adam, 500 epochs, and seed 1. Metrics include MAE, RMSE, R², JSD, and OVC. Baselines include persistence, smart persistence, SARIMA, and neural networks. | A close precedent for GHI-only, NSRDB, and long-term forecasting. GPT-Neo leads aggregate MAE, RMSE, and R². Another model leads JSD and OVC. The errors cannot be directly compared with our 1- and 6-month horizons. |
| R10 | Training before 2010, validation 2010–2012, testing 2013–2015. CRPS and quantile measures, with ARIMA and Transformer among the baselines. | Evidence for dilated recurrence in solar forecasting. The cell, probabilistic target, data, and context differ from the classical DilatedRNN implementation used here. |
| R11 | RMSE and MAPE in the reviewed material. Comparison with the original TimesNet. Split pending. | Evaluates a modification for PV power. Our question concerns compact TimesNet for monthly GHI. |
| R12 | Detailed splits, metrics, and protocols pending | Explicit multiscale irradiance research already exists, limiting broad claims of novelty. |

### 4.1 Additional Google Scholar search on the afternoon of 12 September 2026

| Google Scholar query | Filter | Results | Findings |
| --- | --- | ---: | --- |
| `"dilated recurrent" OR "dilated RNN" solar irradiance forecasting` | Since 2017 | 20 | Only R10 covered solar forecasting with dilated recurrence. |
| `"dilated RNN" OR "DilatedRNN" photovoltaic OR GHI forecasting` | Since 2017 | 3 | No direct application. Section 5 discusses an excluded study. |
| `"dilated LSTM" OR "dilated GRU" OR "dilated recurrent neural network" solar OR photovoltaic forecasting` | Since 2017 | About 36 | No direct application to irradiance. |
| `"Attention-Dilated LSTM"` | None | 4 | Molu et al. (2024) used dilated convolution. |
| `TimesNet "solar irradiance" OR "global horizontal irradiance" forecasting` | Since 2023 | About 123 | Confirmed R4 and R5 and added R13. |
| `TimesNet photovoltaic power forecasting` | Since 2023 | About 511 | Most papers covered PV power with decomposition or fusion. |
| `univariate "global horizontal irradiance" deep learning forecasting "without meteorological"` | Since 2020 | 6 | No additional GHI-only precedent with a comparable design. |

#### Citation tracking in Semantic Scholar on 12 September

- **Chang et al. (2017), R1.** Of 355 indexed citations, only two titles
  concerned PV power. Izadi et al. (2026, *Energy and AI*, DOI
  10.1016/j.egyai.2026.100890) used CNN–GRU with sky images. The abstract
  mentioned no dilated recurrence. Julaiti et al. (2026, ICCMS, DOI
  10.1109/ICCMS69991.2026.11642670) had no indexed abstract. The title
  described XGBoost–Transformer fusion.
- **Zhao et al. (2024), R4.** Of 62 citations, 28 mentioned solar or PV
  in the title. These included R14 through R18.
- **Li et al. (2025), R3.** Six citations included Cabral et al. (R9).
  None added a new TimesNet application to GHI.
- **Gong et al. (2024), R5.** None of the three citations concerned irradiance.

#### Additional studies

| ID and study | Model and target | Horizon and resolution | GHI only and additional inputs | Images and decomposition | Scope and access |
| --- | --- | --- | --- | --- | --- |
| R13 Wei, 2026 | Two-branch multimodal fusion for GHI | Short term, values NC | GHI history, satellite imagery, and an extraterrestrial irradiance layer | Images used, decomposition NC | Sites NC, P (Google Scholar abstract). A TimesNet query found the paper, but its abstract did not mention TimesNet. |
| R14 Umar, 2026 | CSI-DECOB-Ensemble with 15 submodels and clear-sky cross-attention for irradiance | 1–15 days at daily resolution | NC. The abstract mentions historical atmospheric dynamics and future clear-sky potential. | Neither | Abu Dhabi, Aswan, Islamabad, and Longreach. Compared with boosting and PatchTST. P, open-access journal, full text unexamined. |
| R15 Li, 2026 | Decision tree, RF, GBRT, naïve Bayes, linear regression, and ensemble mean for GHI | Monthly, lead time NC | JMA/MRI-CPS3 climate forecasts and ERA5 reanalysis | No images, EOF for predictor selection | Stations in China, validation from February 2022 through January 2024, P |
| R16 Ayata, 2026 | ARIMA, SARIMA, SES, and Holt–Winters for global horizontal irradiation | Resolution and horizon NC | NC. The abstract mentions historical and seasonal meteorological parameters. | Neither | Hakkâri, Türkiye, 2019–2022. Grid search and K-fold validation, P |
| R17 Chen, 2025 | Modified, interpretable Informer for GHI | NC | NC | NC / NC | M, full text pending |
| R18 Yu W., 2025 | Parallel TimesNet and AT-Informer-AT for PV power | Short term, values NC | NC | NC / NC | M, full text pending |
| R19 Zhang, 2026 | Cross-Unet, an encoder–decoder Transformer for PV power | 4 h to 7 days at 15-minute resolution | Generation history with numerical weather prediction, satellite irradiance, or AI weather forecasts | Neither | Five plants in northern China and central Australia. Ten neural networks and operational references as baselines, P |

#### Implications for the thesis

- **DilatedRNN.** Neither search identified a classical DilatedRNN application
  to GHI forecasting or a direct DilatedRNN–TimesNet comparison with GHI as
  the only dynamic input. These are search findings, insufficient to establish
  priority.
- **TimesNet.** Solar applications already used weather data, decomposition,
  imagery, or combinations with Informer (R4, R5, R18). Evaluating a compact
  GHI-only configuration changes the experimental design.
- **GHI-only inputs.** The search found no additional comparable precedents
  beyond R6 and R9. R19 combined PV history with numerical, satellite, or AI
  weather forecasts and outperformed ten reference networks. The abstract
  did not isolate the forecasts' contribution to this gain. Restricting the
  input to GHI defines a lower-data scenario without guaranteeing better accuracy.
- **Baselines.** R16 documents the continuing use of ARIMA and SARIMA for
  irradiation. R14 and R15 offer daily and monthly examples with external
  inputs and comparisons against simpler methods.

## 5. Findings and remaining reading

### TimesNet and the three papers recommended by the advisor

All three records had DOIs. R3 documented fusion with images. R4 combined
decomposed irradiance series with weather variables. **R4 used more than
GHI alone.** The R5 abstract indexed by Semantic Scholar (CorpusId 271246471),
consulted on 12 September, confirmed four-day GHI forecasts from hourly
data. Its inputs included temperature, humidity, atmospheric pressure, wind
speed, and cloud cover. It compared three models. The abstract resolved the
horizon and variable list, but the sites, split, and model names still
required the full text. See [R3](https://www.sciencedirect.com/science/article/pii/S0960148124022602), [R4](https://www.sciencedirect.com/science/article/pii/S096014812301621X), [R5 proceedings](https://www.proceedings.com/content/075/075354webtoc.pdf).

These papers rule out a claim that the thesis introduced TimesNet to solar
forecasting. The afternoon search added TimesNet combined with Informer for
PV power and a modified Informer for GHI (Section 4.1). A controlled
comparison against dilated recurrence without the extra modules or inputs
remained relevant. The design alone cannot show that fewer inputs improve
accuracy.

### DilatedRNN across applications

The searches did not confirm an experiment applying **Chang's classical
DilatedRNN** directly to GHI across the tasks considered here. That finding
also applies to short-, medium-, and long-term, multistep, and multisite
forecasts. The 20 Google Scholar results for dilated recurrence and solar
irradiance and approximately 36 results for dilated LSTM or GRU in solar
or PV forecasting yielded only the related R10 study. Among the 355
Semantic Scholar citations to Chang, two titles concerned PV power.
One abstract described no dilated recurrence and the other was unavailable.
See Section 4.1 and the [Original paper R1](https://proceedings.neurips.cc/paper_files/paper/2017/hash/32bb90e8976aab5298d5da10fe66f21d-Abstract.html).

R10 used dilated recurrence for probabilistic PV generation forecasts
48 hours ahead across multiple regions. This **preprint** established
related solar use of dilated recurrence. Its modified cell, cross-region
context, and PV target distinguish it from this implementation. The author's
publication list reported a submission. A journal name in a template provides
no evidence of acceptance. See [Preprint R10](https://arxiv.org/html/2602.05660v1), [author’s publication list](https://gdudek.el.pcz.pl/publications).

Two exclusions illustrate the screening criteria. Castillo-Rojas et al.
cited DilatedRNN in a PV paper, but their experimental formulation used
LSTM/GRU and MLP. Choi's dilated recurrent attention network forecast
**electricity load**. Neither study directly evaluated dilated recurrence
for GHI. See [Castillo-Rojas et al., DOI 10.3390/en16135093](https://www.mdpi.com/1996-1073/16/13/5093), [Choi, DOI 10.7557/18.5136](https://septentrio.uit.no/index.php/nldl/article/view/5136).

The afternoon search added three exclusions. Molu et al. (2024) called their
model “Attention-Dilated LSTM,” but the abstract described attention and
dilated **convolutions** for irradiance in Douala. An *Applied Sciences*
paper on detecting attacks in PV communications appeared in the dilated RNN
search and proposed a Transformer. Chen et al. (2024) combined LSTM and
CNN–BiLSTM with attention for PV power. None applied dilated recurrence to
irradiance forecasting. See [Molu et al., DOI 10.1016/j.rineng.2024.102461](https://doi.org/10.1016/j.rineng.2024.102461), [Applied Sciences, DOI 10.3390/app14219820](https://doi.org/10.3390/app14219820), [Chen et al., DOI 10.11930/j.issn.1004-9649.202406005](https://doi.org/10.11930/j.issn.1004-9649.202406005).

### Prior work using GHI alone

Guariso et al. explicitly described an autoregressive approach and evaluated
transfer across stations. Cabral et al. used GHI alone at multiple sites.
Reduced reliance on auxiliary measurements therefore remains a question
for deployment. Other authors have studied the same restriction. See [R6](https://www.mdpi.com/1996-1073/13/15/3987), [R9](https://www.sciencedirect.com/science/article/pii/S0038092X26006535).

The precise claim is “reduced dependence on auxiliary meteorological
variables.” The evidence does not support dataset independence, complete
independence from external data at every stage, automatic generalization,
or inherent robustness from univariate inputs. Performance still depends
on the quality and representativeness of the historical data, resolution,
training sites, and climate regime.

### Questions for library or VPN access

| Priority | Source and status | Details to verify before adding claims |
| --- | --- | --- |
| High | R5 Gong, full text pending | The abstract confirms the 4-day horizon, hourly resolution, variables, and metrics. Verify history length, sites, observed versus forecast covariates, split, names of the three comparators, and error scale. |
| High | R3 Li, full text pending | Dataset, sites, GHI and image alignment, other inputs, split, and comparisons isolating individual modules. |
| High | R4 Zhao, full text pending | Covariate list, observed versus forecast inputs, whether decomposition used only past information, split boundaries, metrics, and results without ICEEMDAN. |
| Clarification | R9 Cabral, published paper available locally at review time | The five-year horizon, monthly resolution, and 120/60/60 split were confirmed. Clarify with the authors how the 1998–2018 endpoints correspond to 240 months and how normalization was fitted in each partition before replication. |
| Clarification | R8 Zhu, full copy in an author's institutional repository | Kunming, minute-level sampling, and 2021–2023 coverage were confirmed. Clarify task-specific splits, error scale and normalization, operational definition of ITI, and when each covariate became available. |
| Medium | R11 and R12, full texts pending | Inputs, chronological cutoffs, horizons and resolutions, exact role of TimesNet, and data and code availability. |

R10 also required clarification of the refitting cutoff before replication.
Ambiguous wording alone does not demonstrate leakage.

### Details established from full texts

For R9, the copy at `documentacao/materiais_de_referencia/article_thales.pdf`
matched the publication record in title, authors, DOI, journal, and acceptance
date of 26 July 2026. Pages 9–10 and Algorithm 5 confirmed a **five-year**
horizon with monthly sampling. Table 6 gave a 60-month context and 60-month
output. Table 9 compared results at 40 sites. This close precedent calls for
a contribution beyond GHI-only inputs and a long horizon. The relationship
between the stated calendar period and the number of months remains a
replication question.[^R9]

For R8, Sections 2.1–2.2 on pages 4–5 confirmed an experimental site in
Kunming with observations every minute for two years. The study combined
environmental variables with solar factors, which distinguishes it from
direct GHI forecasting. Even with the PDF available, the error units and
scale still required clarification before quantitative comparisons.[^R8]

## 6. Scientific comparison and choice of focus

| Dimension | DilatedRNN in this project | TimesNet in this project |
| --- | --- | --- |
| Core idea | Recurrent connections across different lags | Periodicity and a two-dimensional temporal representation |
| Solar literature | No direct classical application confirmed in this search. Related evidence for dilated recurrence in PV forecasting. | Confirmed solar applications including multimodal models and decomposition. |
| Results | Lower full-horizon daily and monthly MAE than TimesNet, especially at one month | Lower full-horizon hourly MAE than DilatedRNN and lower error at some intermediate horizons |
| Limits | Climatology leads monthly. Two margins are small. | XGBoost leads hourly. No general architectural advantage established. |
| Complexity | Fewer parameters in the evaluated configurations | More parameters in the evaluated configurations. A compact adaptation of the official architecture. |
| Computational cost | Fewer parameters alone cannot establish lower runtime or energy use. | FFT and convolution operations require measurement to establish cost. |
| Available information | GHI history and a static site identifier | Same admissible information |
| Defensible contribution | Comparative evidence for an existing architecture in this design | A controlled comparison under restricted input availability, building on prior solar applications |

The working hypothesis was that **a compact dilated recurrent configuration
could match or improve on TimesNet without adding dynamic inputs**. The
hypothesis was open to refutation. Resolution, horizon, sample size,
normalization, and capacity varied across tasks or configurations. The
experiment could not isolate the causal effect of dilation.

### 6.1 Assessment against the literature

The following judgments reflect the cited papers and audited protocol.
They do not predict an examining committee's assessment or editorial acceptance.

| Criterion | Evidence | Assessment and consequence |
| --- | --- | --- |
| Relevance | Guariso examined autoregressive forecasting and selection among simple and complex methods. The recommended TimesNet studies used additional inputs.[^R6][^R3][^R4][^R5] | It is useful to identify when a compact model suffices without auxiliary meteorology. Industrial economic benefit remained unmeasured. |
| Input novelty | Guariso and Cabral already used irradiance history without other meteorological variables.[^R6][^R9] | GHI-only inputs define available information. They confer no inherent claim of novelty or superiority. |
| Horizon and geography | Cabral evaluated 60 monthly steps at 40 sites. Shi explicitly investigated multiscale modeling.[^R9][^R12] | Ten sites and four tasks alone do not identify a research gap. Some precedents cover longer horizons. |
| Architecture | Chang proposed DilatedRNN, and Smyl applied modified dilated recurrence to PV forecasting.[^R1][^R10] | The architecture already exists. Failure to confirm a direct classical application to GHI in this search cannot establish priority. |
| Comparison quality | Shared origin and target keys, cutoffs, postprocessing, metrics, five daily and monthly seeds, and simple controls | The design permits verification of differences. Hyperparameter search effort and capacity were unequal. |
| Gain magnitude and stability | Three full-horizon wins over TimesNet, two below 1%, with the most consistent seed-level advantage at one month | The evidence supports a specific preference. The task count cannot establish broad or statistically significant superiority. |
| Utility relative to alternatives | Climatology led both monthly tasks. Informer had lower monthly MAE than DilatedRNN. | Evaluate error and size against these controls too. Accuracy alone cannot justify a general recommendation for DilatedRNN. |
| External validity | One test year, identical sites in training and testing, NSRDB targets, few monthly origins, and overlapping targets | Performance on ground sensors, future years, and unseen sites remained unverified. |

The strongest contribution was empirical and incremental. The question and
protocol could support an undergraduate thesis and motivate a paper. Journal
suitability would depend on scope, further evidence, and editorial review.
The available evidence did not demonstrate state-of-the-art performance.

### 6.2 Questions left open by the closest studies

An exact combination of two model names, ten cities, and four horizons
may be uncommon. A more useful comparison asks which modeling decision
the new evidence can inform.

| Precedent | Overlap | Question worth examining |
| --- | --- | --- |
| Guariso, R6 | Irradiance history, multiple steps, recurrent models, baselines, and transfer across stations | Does a different memory structure help with these aggregated tasks and compact configurations? Autoregressive and multisite studies already exist. |
| Li, Zhao, and Gong, R3–R5 | Solar forecasting with TimesNet | How does TimesNet perform under restricted inputs? Gains from fusion, weather, or decomposition cannot be attributed solely to TimesNet. Restricting inputs has no demonstrated accuracy benefit. |
| Zhu, R8 | TimesNet, Informer, and Transformer comparisons across conditions and horizons | How robust are the findings at other sites and on daily and monthly GHI? The ITI, IDA, STA, and WC factors differ from our GHI target. A multimodel comparison alone adds limited novelty. |
| Cabral, R9 | GHI-only NSRDB forecasts across climates with strong comparators and monthly targets | Can a compact configuration support a focused comparison of recurrence and periodicity? Cross-study parameter counts alone cannot establish runtime or overall efficiency. |
| Smyl, R10 | Dilated recurrence in solar forecasting without external meteorology | How does a compact classical version perform for deterministic GHI? Smyl's task used probabilistic PV targets and regional context. |
| Shi, R12 | Multiscale temporal structure and pattern representation | What do the empirical configurations reveal beyond an architectural proposal using functional representations? Four tasks alone cannot demonstrate a better multiscale mechanism. |

### 6.3 How strong was the case for DilatedRNN?

The criterion remained cumulative macro-MAE at each task's full horizon.
No errors were averaged across resolutions. Percentages came from unrounded
values in `metricas_macro.csv`, and parameter counts from
`artigos/revista_unificado/tables/model_capacity.tex`.

| Horizon | MAE in W/m², TimesNet / DilatedRNN | Relative advantage of DilatedRNN | Parameters, TimesNet / DilatedRNN | Interpretation |
| --- | ---: | ---: | ---: | --- |
| 72 hours | 52.48 / 52.96 | −0.91% | 27,009 / 3,096 | DilatedRNN is smaller but has higher MAE. The hourly task uses a single seed. |
| 30 days | 44.08 / 43.85 | +0.51% | 13,725 / 2,382 | Small advantage with three of five seed pairs favoring DilatedRNN. TimesNet leads at the earlier daily horizons. |
| 1 month | 13.89 / 13.01 | +6.38% | 2,758 / 1,889 | Strongest evidence within the pair. Four of five seeds and six of ten sites favor DilatedRNN. |
| 6 months | 14.46 / 14.37 | +0.62% | 2,823 / 1,974 | Small exploratory advantage. Four of five seeds and seven of ten sites favor DilatedRNN. |

The two monthly tasks use the same type of aggregated data and overlapping
2024 targets. They provide dependent evidence. Three favorable tasks out of
four cannot be read as a 75% probability of winning future applications.

At one month, DilatedRNN used approximately 31.51% fewer trainable parameters
than TimesNet. This measures size. Runtime, energy consumption, and peak
memory require separate measurements. The result also cannot establish
equivalence with other model capacities or datasets.

#### Completed monthly controls

| Model | 1 month, macro-MAE (W/m²) | 6 months, macro-MAE (W/m²) |
| --- | ---: | ---: |
| Climatology | 12.57 | 13.03 |
| Informer | 12.85 | 13.88 |
| DilatedRNN | 13.01 | 14.37 |
| TimesNet | 13.89 | 14.46 |

These values came from the final monthly forecasts. The checks covered
the original forecasts and
`resultados/avaliacao_baselines_revisao_20260912/{monthly_1,monthly_6}/informer/`
using run specifications, manifests, and exact target matching. Informer
led DilatedRNN on **MAE**, while DilatedRNN retained lower RMSE at one
month. Neither outperformed climatology in the monthly MAE summary.

Within the focal pair, DilatedRNN was preferable on daily and monthly
full-horizon macro-MAE and parameter count, particularly at one month.
The evidence could not support calling it the study's best model overall
or the most efficient GHI forecasting solution available.

### 6.4 Evidence needed to strengthen the contribution

The status column records the initial assessment. Section 9 reports the
subsequent extension.

| Priority | Evidence needed | Purpose | Status at the initial review |
| --- | --- | --- | --- |
| Immediate | Complete and consolidate all requested models for each task | Check whether the leading focal model remains competitive against practical alternatives | ARIMA and new monthly networks complete. Daily and hourly networks awaiting consolidation. |
| Immediate | Report effect sizes, sites, seeds, and baselines in the main text | Avoid overgeneralizing from small margins or selected competitors | Focal results available. Extension in progress. |
| Literature | Review full texts of Li, Zhao, and particularly Gong | Clarify available inputs and protocols and delimit application novelty | Full texts pending. Other precedents already supported several conclusions. |
| High for efficiency claims | Measure training time, inference time, and peak memory under comparable conditions | Assess error and cost beyond parameter count | No common measurement. Durations of concurrent jobs would yield an unfair ranking. |
| High for robustness | Backtest across periods and, ideally, reserve a future window untouched by prior decisions | Check whether the advantage persists beyond 2024 | Proposed only. A retrospective backtest cannot provide fresh blind validation. |
| High for mechanism claims | Compare models with and without dilation while controlling capacity, normalization, and validation selection | Isolate the contribution of dilated connections | Proposed only. Preserve the original experiment. |
| Conditional on the claim | Compare GHI alone with covariates available at issuance, test unseen sites, and assess daylight performance | Support claims about input selection, transfer, or accuracy during generation hours | Outside the demonstrated protocol. |

These extensions were not all prerequisites for completing the thesis.
Clear limitations can support an incremental comparative study. Efficiency,
robust superiority, and causal mechanisms require additional evidence.

### 6.5 Recommended direction and conditions for revision

The recommendation was to retain DilatedRNN as the **provisional focus**
of the error–size question while preserving the data, hyperparameters,
and all four tasks. The one-month result could receive emphasis as the
strongest observed finding. Choosing it after inspecting errors would
preclude treating it as a new confirmatory test.

If the complete comparison supported a competitive and usefully compact
DilatedRNN configuration, the manuscript could recommend it within those
conditions. If other models dominated on the relevant criteria, the
recommendation would need to change. Studying the limits of the architecture
and of forecasting from historical GHI alone would still be informative.

The assessment considered novelty, literature, performance, stability,
size, and practical relevance. A favorable task count alone cannot
demonstrate a contribution to knowledge.

## 7. Follow-up plan recorded at the time

### Experiments and traceability

The plan retained persistence, seasonal naïve, LSTM, XGBoost, and climatology.
The reference matrix still needed **ARIMA, GRU, a standard Transformer, and
Informer**. The extension covered ten sites and all evaluation horizons in
the four tasks. Neural models used seed 42 for the hourly task and the
five seeds for the other tasks. A fixed ARIMA configuration is deterministic,
so assigning an artificial standard deviation across seeds would be misleading.

The plan specified a separate output directory for new results. Earlier
forecasts would be read and aligned by key without redundant retraining or
overwriting the original files. Run records would document settings, seeds,
input and code hashes, cutoffs, versions, and validation choices. Quick
test runs would be marked unsuitable for publication. The Informer
implementation required ProbSparse attention, distillation, and single-pass
decoding. Renaming a standard Transformer would not meet that specification.

The data and evaluation protocol stayed fixed. New hyperparameters were
to be declared before examining test errors. Model selection and early
stopping would use 2023 only. Refitting would use the selected epoch count.
No weather forecasts or future targets would enter the inputs. Failed fits
would be recorded explicitly, without substituting another method's results.

### Manuscript plan

The planned literature update covered `sections/01_introduction.tex`,
`sections/02_related_work.tex`, `references.bib`, and
`tables/literature_review.tex`. Claims were limited to verified evidence.
The research question and contributions centered on a comparison under
restricted inputs. Results published on other datasets would remain distinct
from the local experiments.

After verification, the plan called for updating the protocol, models,
metrics, tables, abstract, results, limitations, and conclusion. First and
second place would be marked only among comparable results. Figure 6 would
be preserved. The manuscript and supplement would be compiled and checked
for layout issues. EA019 course materials were outside the scope of that
revision.

Potential future work included additional years, unseen sites, greater
climate diversity, independent datasets, a controlled comparison of GHI
alone against weather data available at issuance, time and memory
measurements, capacity and normalization ablations, and daylight analysis.
Baselines completed in the extension belong among the results.

## 8. References

**R1.** Chang, S.; Zhang, Y.; Han, W.; Yu, M.; Guo, X.; Tan, W.; Cui, X.; Witbrock, M.; Hasegawa-Johnson, M.; Huang, T. S. (2017). *Dilated Recurrent Neural Networks*. Advances in Neural Information Processing Systems 30. No DOI identified. [Official proceedings](https://proceedings.neurips.cc/paper_files/paper/2017/hash/32bb90e8976aab5298d5da10fe66f21d-Abstract.html). [Authors' version](https://arxiv.org/abs/1710.02224).

**R2.** Wu, H.; Hu, T.; Liu, Y.; Zhou, H.; Wang, J.; Long, M. (2023). *TimesNet: Temporal 2D-Variation Modeling for General Time Series Analysis*. ICLR. No conference DOI identified. [Official record](https://openreview.net/forum?id=ju_Uqw384Oq). [Authors' text](https://arxiv.org/abs/2210.02186).

**R3.** Li, H.; Ma, G.; Wang, B.; Wang, S.; Li, W.; Meng, Y. (2025). *Multi-modal feature fusion model based on TimesNet and T2T-ViT for ultra-short-term solar irradiance forecasting*. Renewable Energy 240, 122192. DOI [10.1016/j.renene.2024.122192](https://doi.org/10.1016/j.renene.2024.122192). [Publisher](https://www.sciencedirect.com/science/article/pii/S0960148124022602). Full-text review pending.

**R4.** Zhao, H.; Huang, X.; Xiao, Z.; Shi, H.; Li, C.; Tai, Y. (2024). *Week-ahead hourly solar irradiation forecasting method based on ICEEMDAN and TimesNet networks*. Renewable Energy 220, 119706. DOI [10.1016/j.renene.2023.119706](https://doi.org/10.1016/j.renene.2023.119706). [Publisher](https://www.sciencedirect.com/science/article/pii/S096014812301621X). Full-text review pending.

**R5.** Gong, F.; Shan, S.; Wei, H.; Zhang, K. (2024). *Long-term Solar Irradiance Forecasting Based on TimesNet with Multiple Weather Parameters*. 36th Chinese Control and Decision Conference, pp. 6286–6291. DOI [10.1109/CCDC62350.2024.10587733](https://doi.org/10.1109/CCDC62350.2024.10587733). [IEEE](https://ieeexplore.ieee.org/document/10587733). [Proceedings contents](https://www.proceedings.com/content/075/075354webtoc.pdf). Full-text review pending.

**R6.** Guariso, G.; Nunnari, G.; Sangiorgio, M. (2020). *Multi-Step Solar Irradiance Forecasting and Domain Adaptation of Deep Neural Networks*. Energies 13(15), 3987. DOI [10.3390/en13153987](https://doi.org/10.3390/en13153987). [Publisher's text](https://www.mdpi.com/1996-1073/13/15/3987).

**R7.** Cheng, H.-Y.; Yu, C.-C.; Lin, C.-L. (2021). *Day-ahead to week-ahead solar irradiance prediction using convolutional long short-term memory networks*. Renewable Energy 179, 2300–2308. DOI [10.1016/j.renene.2021.08.038](https://doi.org/10.1016/j.renene.2021.08.038). [Publisher](https://www.sciencedirect.com/science/article/abs/pii/S096014812101199X). Full-text review pending.

**R8.** Zhu, Y.; Li, M.; Ma, X.; Wang, Y.; Li, G.; Zhang, Y.; Liu, Y.; Hassanien, R. H. E. (2024). *Solar irradiance prediction with variable time lengths and multi-parameters in full climate conditions based on photovoltaic greenhouse*. Energy Conversion and Management 315, 118758. DOI [10.1016/j.enconman.2024.118758](https://doi.org/10.1016/j.enconman.2024.118758). [Publisher](https://www.sciencedirect.com/science/article/abs/pii/S019689042400699X). [Authors' preprint](https://ssrn.com/abstract=4823038). [PDF on an author's institutional page](https://scholar.cu.edu.eg/sites/default/files/redagreen/files/energy_conversion_and_management__q1_single_solar_irradiance_prediction_with_variable_time_lengths_and_multi-parameters_in_full_climate_conditions_based_on_photovoltaic_greenhouse.pdf). Full text available. The review covered Sections 2.1–2.2 and the evaluation tables. Section 5 lists outstanding questions.

**R9.** Cabral, T. W.; Fraidenraich, G.; Capretz, M. A. M. (2026). *Can large language models predict solar irradiance in the long term?* Solar Energy 317, 114964. DOI [10.1016/j.solener.2026.114964](https://doi.org/10.1016/j.solener.2026.114964). [Publisher](https://www.sciencedirect.com/science/article/pii/S0038092X26006535). Online record consulted for the October 2026 issue. Published text at `documentacao/materiais_de_referencia/article_thales.pdf`. The review covered pages 5–11, Algorithms 2–5, and Tables 6 and 9–12. The five-year horizon and monthly split were confirmed. Section 5 lists replication questions.

**R10.** Smyl, S.; Pełka, P.; Dudek, G. (2026). *Probabilistic Multi-Regional Solar Power Forecasting with Any-Quantile Recurrent Neural Networks*. Preprint arXiv:2602.05660, v1, 5 February. DOI [10.48550/arXiv.2602.05660](https://doi.org/10.48550/arXiv.2602.05660). [Full text](https://arxiv.org/html/2602.05660v1). The DOI identifies the preprint. Journal acceptance and a journal DOI were unconfirmed.

**R11.** Yu, S.; He, B.; Fang, L. (2025). *Multi-step short-term forecasting of photovoltaic power utilizing TimesNet with enhanced feature extraction and a novel loss function*. Applied Energy 388, 125645. DOI [10.1016/j.apenergy.2025.125645](https://doi.org/10.1016/j.apenergy.2025.125645). [Publisher](https://www.sciencedirect.com/science/article/pii/S0306261925003757). Full-text review pending.

**R12.** Shi, C.; Zhao, W.; Zeng, X.-J.; Tseng, C.-H.; Chang, Y. (2026). *2D Time-varying functional modeling framework for multi-scale solar irradiance forecasting*. Neural Networks 196, 108443. DOI [10.1016/j.neunet.2025.108443](https://doi.org/10.1016/j.neunet.2025.108443). [Publisher](https://www.sciencedirect.com/science/article/pii/S0893608025013243). Full-text review pending.

**R13.** Wei, X.; Yue, D.; Teng, X.; Hancke, G. P.; Chen, J. (2026). *Multimodal Fusion for Short-Term Solar Irradiance Forecast With Satellite and Extraterrestrial Irradiance Data*. IEEE Transactions on Industrial Informatics. DOI [10.1109/TII.2026.3722536](https://doi.org/10.1109/TII.2026.3722536). [IEEE](https://ieeexplore.ieee.org/abstract/document/11664903/). Abstract via Google Scholar. Full-text review pending.

**R14.** Umar, S.; El-Fouly, T. H. M.; Al-Durra, A. (2026). *Multi-horizon daily solar irradiance forecasting with clear-sky cross attention and decorrelated bagging*. Energy Conversion and Management: X 30, 101861. DOI [10.1016/j.ecmx.2026.101861](https://doi.org/10.1016/j.ecmx.2026.101861). Abstract via OpenAlex. The paper was open access. Its full text was outside the review.

**R15.** Li, M.; Wang, C.; Li, J.; Yang, W.; Shen, Y. (2026). *An enhanced monthly GHI prediction framework for China using a hybrid dynamical—machine learning approach*. Theoretical and Applied Climatology. DOI [10.1007/s00704-026-06060-x](https://doi.org/10.1007/s00704-026-06060-x). Publisher's abstract.

**R16.** Ayata, F.; Seyyarer, E.; Yüzer, E. Ö. (2026). *Solar Irradiation Prediction Using Time Series Models: Performance Evaluation with Hyperparameter Optimization and K-Fold Cross-Validation*. Journal of Electrical Engineering & Technology. DOI [10.1007/s42835-026-02687-y](https://doi.org/10.1007/s42835-026-02687-y). Publisher's abstract.

**R17.** Chen, W.; Zhou, G. (2025). *An interpretable prediction model for global horizontal irradiance based on Improved-Informer*. Measurement 258, 119449. DOI [10.1016/j.measurement.2025.119449](https://doi.org/10.1016/j.measurement.2025.119449). Metadata only. Full-text review pending.

**R18.** Yu, W.; Dai, Y.; Wang, W.; Ren, T.; Leng, M. (2025). *Short-term photovoltaic forecasting: A parallel TimesNet and AT-Informer-AT method*. Renewable Energy 258, 125012. DOI [10.1016/j.renene.2025.125012](https://doi.org/10.1016/j.renene.2025.125012). Metadata only. Full-text review pending.

**R19.** Zhang, Y.; Zhang, Y.; Dai, Z.; Zhang, R. (2026). *Rethinking the use of deep learning methods for photovoltaic power forecasting*. Nature Communications. DOI [10.1038/s41467-026-73817-3](https://doi.org/10.1038/s41467-026-73817-3). Abstract recorded in Crossref.

### Agenda for the next advisor meeting

1. Discuss the empirical basis for the thesis and the remaining limits on
   novelty and practical value.
2. Show the precedents for GHI-only, long-term, and multisite forecasting,
   especially Guariso and Cabral.
3. Present the compact DilatedRNN hypothesis, the three favorable full-horizon
   comparisons with TimesNet, and the magnitude of each gain.
4. Include the stronger monthly results for Informer and climatology.
5. Discuss whether an incremental contribution is sufficient or a paper
   would also need cost measurements, ablations, and additional temporal
   validation. Request the outstanding full texts by Gong, Li, and Zhao.

### Source notes for the assessment

[^R1]: Chang et al. (2017), *Dilated Recurrent Neural Networks*, [official proceedings](https://proceedings.neurips.cc/paper_files/paper/2017/hash/32bb90e8976aab5298d5da10fe66f21d-Abstract.html). General architecture paper without a solar experiment.
[^R3]: Li et al. (2025), *Multi-modal feature fusion model based on TimesNet and T2T-ViT for ultra-short-term solar irradiance forecasting*, [DOI](https://doi.org/10.1016/j.renene.2024.122192). Publisher abstract and excerpts. Full-text review pending.
[^R4]: Zhao et al. (2024), *Week-ahead hourly solar irradiation forecasting method based on ICEEMDAN and TimesNet networks*, [DOI](https://doi.org/10.1016/j.renene.2023.119706). Publisher abstract and excerpts. Full-text review pending.
[^R5]: Gong et al. (2024), *Long-term Solar Irradiance Forecasting Based on TimesNet with Multiple Weather Parameters*, [DOI](https://doi.org/10.1109/CCDC62350.2024.10587733) and [proceedings](https://www.proceedings.com/content/075/075354webtoc.pdf). Metadata only. Detailed protocol pending.
[^R6]: Guariso et al. (2020), *Multi-Step Solar Irradiance Forecasting and Domain Adaptation of Deep Neural Networks*, [primary text](https://www.mdpi.com/1996-1073/13/15/3987), Sections 2, 3, and 5.
[^R8]: Zhu et al. (2024), *Solar irradiance prediction with variable time lengths and multi-parameters in full climate conditions based on photovoltaic greenhouse*, [DOI](https://doi.org/10.1016/j.enconman.2024.118758), Sections 2.1–2.2, pages 4–5. R8 links to the institutional PDF.
[^R9]: Cabral et al. (2026), *Can large language models predict solar irradiance in the long term?*, [DOI](https://doi.org/10.1016/j.solener.2026.114964), pages 9–11, Algorithm 5, and Tables 6 and 9–12. The local copy was at `documentacao/materiais_de_referencia/article_thales.pdf`.
[^R10]: Smyl et al. (2026), *Probabilistic Multi-Regional Solar Power Forecasting with Any-Quantile Recurrent Neural Networks*, [preprint v1](https://arxiv.org/html/2602.05660v1), Sections 2–4. The paper forecasts PV output with a modified cell. Classical DilatedRNN for GHI is a separate application.
[^R12]: Shi et al. (2026), *2D Time-varying functional modeling framework for multi-scale solar irradiance forecasting*, [DOI](https://doi.org/10.1016/j.neunet.2025.108443). Abstract and excerpts from the original methods. Full protocol pending.

<!-- RESULTADOS_ADICIONAIS_INICIO -->

## 9. Results of the experimental extension

The full runs and consolidation were verified. The initial failed ARIMA
attempt was preserved. The final version used L-BFGS and switched to Powell
only if L-BFGS failed to converge. Validation and test errors played no role
in optimizer selection.

### Cumulative macro-MAE at the full horizon (W/m²)

| Model | 72 h | 30 d | 1 month | 6 months |
|---|---:|---:|---:|---:|
| Persistence | 58.11 | 60.28 | 35.09 | 91.89 |
| Seasonal naïve | 65.90 | 58.78 | 16.94 | 18.00 |
| Climatology | Not evaluated | 45.51 | 12.57 | 13.03 |
| ARIMA | 134.65 | 50.69 | 16.26 | 19.17 |
| XGBoost | 50.50 | 43.93 | 14.82 | 14.72 |
| GRU | 51.52 | 44.23 | 13.86 | 14.40 |
| LSTM | 53.39 | 44.18 | 14.27 | 14.76 |
| Transformer | 53.22 | 43.88 | 13.12 | 14.43 |
| Informer | 137.72 | 45.47 | 12.85 | 13.88 |
| DilatedRNN | 52.96 | 43.85 | 13.01 | 14.37 |
| TimesNet | 52.48 | 44.08 | 13.89 | 14.46 |

### Lowest full-horizon macro-MAE by task

| Task | Leading method | Macro-MAE (W/m²) |
| --- | --- | ---: |
| `hourly_72_extension` | XGBoost | 50.5025 |
| `daily_30` | DilatedRNN | 43.8520 |
| `monthly_1` | Climatology | 12.5747 |
| `monthly_6` | Climatology | 13.0272 |

All values come from the local protocol. Numbers published for other
datasets are outside this comparison. Interpretation should also consider
RMSE, MSE, nRMSE, R², variation across seeds, and site-level differences.

### Extension records

The full path to the macro-level metrics was
`resultados/avaliacao_baselines_revisao_20260912/consolidado/metricas_macro.csv`.
The table lists paths relative to the extension directory.

| Path within the extension | Contents |
| --- | --- |
| `consolidado/metricas_macro.csv` | All metrics and evaluation horizons, both cumulative and at exact leads |
| `consolidado/metricas_por_localidade.csv` | Ten sites, models, evaluation horizons, and individual and ensemble estimates |
| `consolidado/variabilidade_sementes.csv` | Mean and sample standard deviation by metric and horizon. A single seed has no artificial zero standard deviation. |
| Task and model directories | Run specifications, hashes, refitted models, training histories, raw and postprocessed forecasts, and run status |
| `consolidado/auditoria_consolidacao.json` | Checks on the preservation of earlier results and the definition of the new MSE column |
