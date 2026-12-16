# EA019 final thesis report · October 29, 2026 archive

This note documents the [October 29, 2026 thesis package](Pacote_Projeto_GPT_TCC_2026-10-29.zip).
It describes the report, evidence, and editorial requests as they stood
on that date. The ZIP preserves the original Portuguese note. Later versions
of the report may differ.

**This record grants no authorization to train models, change scientific
sources, publish, or send files.** It records no new experiments. The
three-model EA019 report and the later [undergraduate research paper](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic)
have separate protocols and results.

## Project and purpose

| Item | Details recorded in the package |
|---|---|
| Student | Gustavo de Melo Nascimento, student ID (RA) 239679 |
| Institution | Universidade Estadual de Campinas, Faculdade de Engenharia Elétrica e de Computação |
| Program | Electrical Engineering, program 41 |
| Course | EA019, second semester of 2026 |
| Supervisor | Gustavo Fraidenraich |
| Co-supervisor | Thales Wulfert Cabral |
| Repository | [Solar irradiance forecasting](https://github.com/enggusttavomn/solar-irradiance-forecasting) |
| Commit consulted before assembly | `6c465a6161899f458fde9a062efeb7117c4ef5de` |

The report studied multiresolution forecasting of global horizontal
irradiance (GHI) at sites associated with electric vehicle manufacturing.
It compared Transformer, Informer, and LSTM under different levels of
input quantization.

The student requested help in Portuguese to understand, revise, and
complete the thesis report. The intended coverage included theoretical
background, reproducible methods, results, charts, tables, discussion,
limitations, and references.

## Report version in the package

The working document was
`01_relatorio_e_modelo/Relatorio_Final_GHI_Transformer_Informer_LSTM_Revisado.docx`.
The accompanying PDF had the same base name and contained 36 pages,
13 figures, 15 tables, and three appendices. The revision consolidated
existing experiments without retraining any model.

The October 28, 2026 layout revision reduced the report from 37 to 36 pages
while retaining the scientific content. Earlier inventories listed 37 pages
and referred to blank fields. The revised report already included the
student's name, student ID, and supervisors.

The original brief called for reading this revised version before editing,
explaining each proposed correction, and preserving the scope and results.
It distinguished editorial corrections from methodological changes that
would require a new analysis or experiment.

## Package contents and reading order

Paths in this section refer to the October 29 ZIP.

1. This context note and `Instrucoes_Projeto_GPT_TCC.txt` explained the
   original request.
2. The revised report was available in PDF for reading and DOCX for editing.
3. The institutional EA019 template, supplied as a DOCX with a PDF export,
   provided the layout used in the report.
4. `02_resultados/quantizacao_ghi_modelos_para_disciplina_legivel.pdf`
   summarized the results for the three models.
5. `02_resultados/metricas_teste_modelos_disciplina.csv`,
   `classificacoes_modelos_disciplina.csv`, and
   `manifesto_resultados_disciplina.json` recorded the values, rankings,
   and choices made during validation.
6. `03_base_tecnica/` contained the paper by Cabral and colleagues,
   the project's multiresolution TimesNet/DilatedRNN paper, and its
   monthly DilatedRNN manuscript. Each study had its own scope and results.
7. `04_exemplos_de_escrita/artigo1.pdf` and `artigo2.pdf` illustrated
   paper layouts. Their topics were electrical transformer diagnostics
   and load recognition, respectively. Neither studied GHI forecasting,
   and the available evidence did not establish whether they directly
   influenced the final writing.
8. `05_auditorias/` included a numerical audit, run contracts, the final
   revision manifest, and a bibliography check. These records supported
   verification of the primary sources.
9. `MANIFESTO_PACOTE.json` listed the files, sources, and SHA-256 hashes
   of the copies. It contained no additional scientific conclusion.

The brief prioritized the CSVs and frozen scientific artifacts for values
and model selection, the institutional template for layout, the revised
report for wording, and verified primary sources for theory. To reconcile
differences, the reviewer was expected to match the model subset, time
split, variant, and horizon and to document any unresolved discrepancies.

## Data and scientific scope

The NSRDB supplied modeled estimates for ten industrial sites. The sample
included one site in Brazil, eight in the United States, and one in Mexico.

| Country | Sites |
|---|---|
| Brazil | BYD Camaçari |
| United States | Tesla Nevada, Tesla Texas, Hyundai Georgia, Rivian Normal, Tesla Fremont, Lucid Casa Grande, GM Factory Zero, Ford Rouge EV Center |
| Mexico | BMW San Luis Potosí |

The site coordinates identified NSRDB grid cells. The GHI values in W/m²
were modeled estimates, with no measurements from sensors at the factories.
The study did not directly forecast photovoltaic output, industrial load,
financial returns, or energy savings.

The networks received only past GHI and a learned site identifier.
The main experiment excluded temperature, cloud cover, weather forecasts,
and images from the inputs. The map provided descriptive climate context.
The networks shared parameters across sites, but this retrospective
experiment did not test generalization to unseen sites.

## Four forecasting tasks

| Task | Input window | Forecast horizon | 2024 test origins per site |
|---|---|---|---:|
| Hourly | 336 hours | 72 hours | 363 |
| Daily | 365 days | 30 days | 337 |
| Monthly, one step | 12 months | One month | 12 |
| Monthly, six steps | 12 months | Six months | 7 |

The six-month task was exploratory. The two monthly tasks used separately
trained networks. The first step of the six-month task therefore differs
from the standalone one-month forecast.

The main scores are cumulative. For example, the 72-hour score includes
steps 1 through 72. Individual leads of 24, 48, or 72 hours can fall at
night. A zero error at hour 72 does not establish perfect daytime accuracy.

## Time splits

| Dataset | Initial training | Validation | Refit before testing | Test |
|---|---|---|---|---|
| 2019–2024 (`atual`) | Jan 2019–Dec 2022 | Jan–Dec 2023 | Jan 2019–Dec 2023 | Jan–Dec 2024 |
| Long history | Jan 1998–Mar 2018 | Apr 2018–Mar 2019 | Jan 1998–Mar 2019 | Apr 2019–Dec 2022 |
| Matched short history | Apr 2014–Mar 2018 | Apr 2018–Mar 2019 | Apr 2014–Mar 2019 | Apr 2019–Dec 2022 |

The last two datasets share validation and test dates, allowing a paired
comparison of training history lengths. Comparing their test errors with
the 2024 errors would confound history length with the change in test period.

## Scaling, quantization, selection, and training

The experiment fitted min–max scalers using only observations available
before each cutoff. It compared a continuous control with Q64, Q128,
and Q256.

For the quantized variants, the transformation of normalized input `u`
was `rint(clip(u, 0, 1) * (N - 1)) / (N - 1)`, where N was 64, 128, or 256.
Only the amplitudes in the GHI history were quantized. The site identifier
bypassed the quantizer. The reconstructed inputs used float32. Weights,
targets, and regression outputs remained continuous.

The continuous control used no clipping. The comparison therefore
combined rounding and saturation. Without a separate clipping-only
control, the effect of discretization alone could not be isolated.

Validation determined the epoch count separately for each variant and
seed. Full-horizon validation macro-MAE determined the input condition.
The selected condition was fixed before testing and retained at shorter
horizons. The lowest observed test error did not determine the choice.

Each refit restarted training with the same seed and used all eligible
pretest data for the selected number of epochs. Hourly runs used only seed
42. For the daily and monthly tasks, predictions were averaged across
seeds 11, 23, 42, 67, and 89. Scoring that average forecast can yield a
different value from averaging individual MAEs.

The report specified the Adam optimizer, a learning rate of 0.001, and
weight decay of 0.00001. The run contracts recorded the configuration
details. Shared settings alone do not imply equal computational costs
or model capacity.

| Tasks | Maximum epochs | Early stopping patience | Batch size | Device |
|---|---:|---:|---:|---|
| Hourly and daily | 30 | 5 | 128 | GPU |
| Monthly | 300 | 30 | 32 | CPU |

After combining predictions, the procedure set negative forecasts to zero.
Hourly postprocessing also set nighttime forecasts to zero using solar
geometry. This step used no weather input.

## Metrics and main findings

The evaluation calculated MAE, MSE, RMSE, nRMSE, and R² separately at
each site and took an equally weighted mean across sites for each metric.
MAE was the primary metric. The denominator of nRMSE was the mean reference
GHI over the evaluated observations. The CSV stores this metric as a
ratio. Percentage tables multiply the ratio by 100. Macro-RMSE can differ
from the square root of macro-MSE.

| Full horizon in the 2024 test | Lowest MAE among the three models after validation selection | Macro-MAE (W/m²) |
|---|---|---:|
| Hourly through 72 h | Transformer, continuous control | 53.2061 |
| Daily through 30 days | Transformer, Q256 | 43.8869 |
| Monthly, one step | Informer, Q128 | 12.7266 |
| Monthly, six steps | Informer, Q128 | 13.6679 |

Transformer's full-horizon MAE was lower than LSTM's by about 0.32 W/m²
for hourly forecasts and 0.30 W/m² for daily forecasts. These small
differences do not establish statistical significance. LSTM led through
1, 3, 7, and 14 days. Transformer led over the full 30 days. Rankings
also varied by site.

Across the 12 model–task combinations, the validation-selected input
condition reduced test MAE relative to the continuous control in five
cases and increased it in four. Validation retained the continuous control
in three cases. Quantization provided no consistent benefit across all
combinations.

In the paired historical comparison of unquantized controls, the longer
history reduced MAE in 11 of 12 combinations. Hourly LSTM was the exception,
with a 14.68% increase. These findings refer to the historical test period
of April 2019 through December 2022, separate from the 2024 results.

## Guide to figures, tables, and appendices

| Report items | Content |
|---|---|
| Figures 1–2 and Table 1 | Sites, map, and NSRDB GHI profiles at three resolutions. The profiles use modeled data. |
| Figures 3–5 and Tables 2–3 | Windows, time splits, and experimental procedure |
| Figure 6 and Table 4 | Quantization and clipping. The eight-level diagram is illustrative. The experiments used 64, 128, and 256 levels. |
| Figure 7 and Table 5 | Network implementations and training parameters |
| Figures 8–9 and Table 6 | Aggregate performance and variation across sites |
| Figure 10 and Table 7 | Sensitivity to quantization and the fixed validation choice |
| Figure 11 and Tables 9–12 | Cumulative metrics by horizon |
| Figure 12 and Table 8 | Matched long and short training histories |
| Figure 13 | TimesNet and DilatedRNN curves from an earlier study, shown only as background. These curves do not represent Transformer, Informer, or LSTM in the main experiment. |
| Tables 13–15 | All input conditions across the three time splits |
| Appendix C | Provenance, artifacts, and reproduction of the consolidated results. It records 432 test rows, 432 validation rows, 36 full-horizon ranking entries, and 48 historical comparisons. |

## Layout and writing references

The student supplied the institutional template
`Modelo Relatório Final - EA019.EA006.docx`. The package used simplified
filenames for the copies. The template informed the A4 page size,
institutional header and logos, 12-point Times New Roman body text,
layout, and section structure. The editorial brief excluded the
template's instructional text from the report.

The paper by Cabral, Fraidenraich, and Capretz, “Can large language models
predict solar irradiance in the long term?”, provided background. It used
GPT-Neo and a different protocol. Its figures and results belong to that
study and cannot serve as a direct comparison with the EA019 results.

The project's TimesNet/DilatedRNN and monthly DilatedRNN manuscripts used
their own comparison models and time windows. Their inclusion in the
package left the three-model scope of the report unchanged.

The two SBrT examples addressed other problems. They supplied no evidence
for solar forecasting. Electrical transformers in the diagnostics paper
are separate from the Transformer neural architecture.

## Open questions and limitations recorded on October 29

These points describe the version in the package. They do not establish
the status of later drafts.

- The video link was blank. The brief called for checking whether the
  submission required it and filling it in if necessary.
- The phrase “continuidade do TCC” in the conclusion needed reconsideration
  if this document was itself the final thesis.
- The rationale for selecting three models needed more detail. A comparison
  with persistence, seasonal behavior, and climatology depended on having
  comparable evidence. The protocol supplied no basis for inventing results
  for missing baselines.
- The discussion needed to address stability and uncertainty. Small mean
  differences alone cannot establish significance. The hourly experiment
  had one seed and the six-month task only seven test origins per site.
- Overlapping windows repeat targets. Origin–lead pairs cannot be treated
  as independent observations.
- The study lacked a clipping-only control.
- The experiment did not measure memory savings, speed gains, weight
  compression, or computational efficiency.
- Differences in irradiance error alone do not establish energy savings,
  economic benefits, or operational gains.
- Critical comments in internal reviews of external papers remained open
  questions until checked against the original papers. The brief called
  for documenting assumptions and uncertainty.
- New citations required verification against primary sources, including
  DOIs, authors, titles, page numbers, and reported results.

## Original editorial workflow

The October 29 brief described the support requested for the revised
Portuguese report. The steps below document that past request.

1. The reviewer was to identify the files actually read and disclose any
   inaccessible repository or attachment.
2. A short assessment of the revised report was to cover completeness,
   coherence, and unresolved issues.
3. Explanations and examples were to help the student understand and
   defend each choice, graph, and table.
4. Proposed edits were to use natural academic Portuguese, section by
   section, with conclusions limited to the evidence.
5. Numerical claims were to identify the source file, table or row,
   time split, task, model, variant, and horizon.
6. The data were to retain full precision, with rounding reserved for
   presentation. The wording had to follow the data.
7. The reviewer was to distinguish the 2024 results, the historical
   comparison, and earlier papers and to disclose uncertainty and
   missing information.
8. The revised report was the working copy. The original was to remain
   intact. Editorial checks covered the table of contents, cross-references,
   equations, fonts, units, and legibility of figures and tables.
9. The brief reserved training, replacement of scientific sources,
   publication, and distribution for a separate request from the student.

## Repository paths for this study

| Path | Role |
|---|---|
| [`codigo_fonte/experimentos/experimento_quantizacao_concorrentes.py`](../../codigo_fonte/experimentos/experimento_quantizacao_concorrentes.py) | Experiment execution, time splits, variants, selection, and refitting |
| [`codigo_fonte/modelos/modelos_baselines_adicionais.py`](../../codigo_fonte/modelos/modelos_baselines_adicionais.py) | Transformer and Informer implementations |
| [`codigo_fonte/experimentos/experimento_baselines_adicionais.py`](../../codigo_fonte/experimentos/experimento_baselines_adicionais.py) | Configuration and execution of comparison models |
| [`codigo_fonte/experimentos/quantizacao_timesnet.py`](../../codigo_fonte/experimentos/quantizacao_timesnet.py) | Scaling and quantization used by the runner |
| [`codigo_fonte/experimentos/experimento_multirresolucao.py`](../../codigo_fonte/experimentos/experimento_multirresolucao.py) | Forecasting tasks and multiresolution evaluation components |
| [`resultados/relatorios/pdfs_resumidos_legiveis_20261027/disciplina/`](../../resultados/relatorios/pdfs_resumidos_legiveis_20261027/disciplina/) | Metrics, rankings, and summary manifest |
| [`resultados/relatorios/quantizacao_todos_modelos_20260929/`](../../resultados/relatorios/quantizacao_todos_modelos_20260929/) | Audits of the three time splits and the matched historical comparison |
| [`documentacao/relatorio_final_ea019/`](./) | Report and context material |

The package contained selected documents. Some artifacts available
locally, including generated PDFs in `resultados/pdf/`, were excluded from
Git. When a check required individual forecasts or another missing file,
the original brief called for identifying the specific missing data and
leaving the claim unverified until those data were available.
