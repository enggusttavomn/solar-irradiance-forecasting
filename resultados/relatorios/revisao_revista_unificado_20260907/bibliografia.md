> This report records an earlier audit. The [subsequent scope revision](ajuste_de_foco.md) removed the two XGBoost entries added here and narrowed the scope of the pseudocode.

# Reference and citation audit for the unified paper — 2026-09-07

The audit covered `artigos/revista_unificado/references.bib` and citations in the LaTeX sections, tables and appendices. It left the experimental results unchanged. Synchronization with Overleaf was a separate step.

## Findings at the time of the audit

- The review covered all 52 original records. All 38 original DOIs resolved to metadata deposited with Crossref.
- The reviewers corrected six author records, standardized the initials for Ahmed et al. (2020), completed the IRENA (2014) title, replaced the Ford URL with a stable official source and corrected the publication type for TimesNet. Adding two XGBoost sources brought the total to 54.
- At that stage the manuscript cited 51 distinct keys. All citations resolved, and no keys were duplicated. Three uncited entries remained in the bibliography, `ajith2023`, `salinas2020` and `iea2023lowemissions`.
- The review used local copies of the original metadata, bibliography fields and a JSON index of citations by file and line.
- Metadata verification alone cannot establish that the reviewers read each paper in full. The inventory records which claims the available texts, abstracts and publisher records support.

## Changes to `references.bib`

| Key | Correction |
|---|---|
| `voyant2022` | Removed names from an unrelated paper. The correct authors are Cyril Voyant, Gilles Notton, Jean-Laurent Duchaud, Luis Antonio García Gutiérrez, Jamie M. Bright and Dazhi Yang. |
| `jung2020` | Corrected four given names. The authors are Yoonhwa Jung, Jaehoon Jung, Byungil Kim and SangUk Han. |
| `ozoegwu2019` | Replaced Chigbo G. Ozoegwu with Chigbogu Godwin Ozoegwu. |
| `guariso2020` | Replaced Maurizio Sangiorgio with Matteo Sangiorgio. |
| `zhu2024` | Replaced Xiaojun Ma and Rania H. E. Hassanien with Xun Ma and Reda Hassanien Emam Hassanien. |
| `yang2020verification` | Corrected the spelling of Âzeddine Frimane, including the circumflex on the initial A, to match the authors’ deposit and Crossref. |
| `wu2023` | Adopted `@inproceedings` and `booktitle` from the authors’ BibTeX and protected the capitalization of TimesNet and 2D. |
| `chen2016xgboost` | Added the original paper by Chen and Guestrin, KDD 2016, pp. 785–794, DOI 10.1145/2939672.2939785. |
| `xgboostmultioutput` | Added the official XGBoost 3.2 documentation on vector-valued leaves and the `multi_output_tree` strategy. |

## Editorial recommendations sent to the lead reviewer

1. The draft lacked the original XGBoost citation. Cite `chen2016xgboost` when introducing the model and `xgboostmultioutput` for `hist` and `multi_output_tree`, which the 2016 paper does not cover.
2. The R² formula in `sections/06_metrics.tex` is mathematically correct. The review found no explicit definition of it in Yang et al. (2020). Cite a specific source or state that the formula is the study's operational definition. The [scikit-learn documentation](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html) covers constant predictions, negative scores and constant targets.
3. In the same section, cite equation 19 of Voyant et al. (2022) for normalizing RMSE by the mean. Instability as the mean approaches zero follows algebraically from the definition. The paper discusses denominators in the context of MASE, so attribute only the normalization to that source.
4. In the Huang (2021) row of `tables/literature_review.tex`, include forecasts of temperature, humidity and wind for T+1 alongside historical inputs. See the [publisher's article](https://www.sciencedirect.com/science/article/pii/S0960148121003402).
5. Cite Hochreiter and Schmidhuber (1997) for LSTM and Chang et al. (2017) for the choice of RNN, GRU or LSTM cells within a DilatedRNN. The paragraph already cites Chang et al. at the start. Repeating that citation next to the claim would make its scope clear.

## Technical check of XGBoost

Sections 2.1–2.3, equations 2–7, of [Chen and Guestrin (2016)](https://arxiv.org/pdf/1603.02754) give the scalar model with an L2 penalty. Here `g` and `h` are the first and second derivatives of the loss with respect to the current score.

```text
Omega(f) = gamma*T + (lambda/2)*sum(w_j^2)
w_j = -G_j/(H_j + lambda)
Net gain = 0.5*[G_L^2/(H_L+lambda) + G_R^2/(H_R+lambda)
                - (G_L+G_R)^2/(H_L+H_R+lambda)] - gamma
```

Once the formula subtracts `gamma`, compare the resulting gain with zero. Apply the shrinkage factor `eta` only once. A complete description of vector-valued leaves would also need to explain how the scalar equations extend to multiple targets.

The [XGBoost 3.2 documentation](https://xgboost.readthedocs.io/en/release_3.2.0/tutorials/multioutput.html) specifies one component per target in each leaf for `multi_output_tree`. Training one model per target is a separate strategy. The documentation describes this functionality as experimental. Record that limitation where relevant to reproducibility and avoid assuming that the 2016 paper guarantees equivalent behavior.

## Inventory of the 54 records

Each DOI identifies the publication and its registered metadata. The source column also lists additional primary evidence where available. The local JSON citation index recorded each use by file and line.

| Key | Sources | Findings and limitations |
|---|---|---|
| `antonanzas2016` | [DOI](https://doi.org/10.1016/j.solener.2016.06.069) | Metadata verified. This review distinguishes forecast horizons, tasks and inputs. It supplies context only and cannot establish the performance of the models in this study. |
| `voyant2017` | [DOI](https://doi.org/10.1016/j.renene.2016.12.095) | Metadata verified. The review covers the methods discussed in the background section. |
| `yang2018` | [DOI](https://doi.org/10.1016/j.solener.2017.11.023) | Metadata verified. The issue appeared in 2018, although the DOI contains 2017. |
| `wu2023` | [Official page](https://openreview.net/forum?id=ju_Uqw384Oq), [Primary source](https://github.com/thuml/TimesNet) | The authors’ repository confirms the authors and ICLR 2023. The entry type changed to `inproceedings`, and the key stayed the same. |
| `chang2017` | [Official page](https://proceedings.neurips.cc/paper_files/paper/2017/hash/32bb90e8976aab5298d5da10fe66f21d-Abstract.html) | The NeurIPS proceedings confirm volume 30, the authors and pages 77–87. The paper supports dilated recurrence and the choice of cell type. |
| `duffie2013` | [Primary source](https://sel.me.wisc.edu/publications.shtml) | Wiley and the authors’ laboratory confirm the authors, fourth edition and April 2013 publication date. |
| `sengupta2018` | [DOI](https://doi.org/10.1016/j.rser.2018.03.003) | Metadata verified. This paper describes the physical models behind NSRDB estimates. The separate entry `nlr2026` documents version 4. |
| `voyant2022` | [DOI](https://doi.org/10.1016/j.renene.2022.04.065), [Primary source](https://arxiv.org/abs/2203.14959) | **Authorship corrected.** The authors’ preprint and the publisher confirm five simple baselines and their combination, with performance varying by horizon. |
| `montero2021` | [DOI](https://doi.org/10.1016/j.ijforecast.2021.03.004) | Metadata verified. The paper covers local and global forecasting models. Sharing information across sites cannot guarantee a gain at each site. |
| `hyndman2006` | [DOI](https://doi.org/10.1016/j.ijforecast.2006.03.001) | Metadata verified. The paper covers MAE, RMSE and the limitations of percentage measures. |
| `diagne2013` | [DOI](https://doi.org/10.1016/j.rser.2013.06.042) | Metadata verified. This review supports classification by forecast horizon and input type. |
| `inman2013` | [DOI](https://doi.org/10.1016/j.pecs.2013.06.002) | Metadata verified. This review covers the integration of solar forecasting and operational time horizons. |
| `ahmed2020` | [DOI](https://doi.org/10.1016/j.rser.2020.109792), [Primary source](https://research-repository.uwa.edu.au/en/publications/a-review-and-evaluation-of-the-state-of-the-art-in-pv-solar-power) | The UWA repository confirms the metadata and abstract. The revised record uses the published names R. Ahmed, V. Sreeram, Y. Mishra and M. D. Arif. Unverified expansions of initials were removed. |
| `chu2021` | [DOI](https://doi.org/10.1016/j.isci.2021.103136) | Metadata verified. The review of intra-hour forecasting fits the scope of the general discussion. |
| `lin2023` | [DOI](https://doi.org/10.1016/j.ijforecast.2021.11.002) | Metadata verified. The issue appeared in 2023, although the DOI contains 2021. The paper focuses on sky images. |
| `ajith2023` | [DOI](https://doi.org/10.1016/j.rser.2023.113362) | Metadata verified. Retained as an uncited entry in this version of the LaTeX files. |
| `cheng2021` | [DOI](https://doi.org/10.1016/j.renene.2021.08.038) | Publisher metadata and the abstract confirm CNN/LSTM, horizons from one day to one week, and observed or forecast temperature, humidity and rainfall. Full-text verification of the architecture details and limited-data experiment was unavailable. |
| `huang2021` | [DOI](https://doi.org/10.1016/j.renene.2021.02.161), [Primary source](https://www.sciencedirect.com/science/article/pii/S0960148121003402) | Publisher metadata and methods confirm WPD/CNN/LSTM/MLP, Denver, Clark and Folsom, 24 hours of history and a one-hour horizon. The table should include the T+1 weather forecasts. |
| `zhao2024timesnet` | [DOI](https://doi.org/10.1016/j.renene.2023.119706) | Metadata and the abstract confirm ICEEMDAN with TimesNet and hourly forecasts for one week. The issue appeared in 2024, although the DOI contains 2023. |
| `yang2020verification` | [DOI](https://doi.org/10.1016/j.solener.2020.04.019), [Primary source](https://escholarship.org/content/qt6w14r65n/qt6w14r65n.pdf) | **Frimane's given name corrected.** The authors’ full text confirms verification practices, baselines, MSE and correlation. The reviewers found no explicit R² definition. |
| `hochreiter1997` | [DOI](https://doi.org/10.1162/neco.1997.9.8.1735) | Metadata verified. The original LSTM paper does not by itself support a claim about GRU. |
| `hewamalage2021` | [DOI](https://doi.org/10.1016/j.ijforecast.2020.06.008) | Metadata verified. The review covers recurrent networks and the design of time series forecasting studies. |
| `salinas2020` | [DOI](https://doi.org/10.1016/j.ijforecast.2019.07.001) | Metadata verified. Retained as an uncited entry in this version of the LaTeX files. |
| `jung2020` | [DOI](https://doi.org/10.1016/j.jclepro.2019.119476) | **Four given names corrected.** The source and metadata confirm forecasts of photovoltaic power from monthly sequences. The target differs from GHI. |
| `ozoegwu2019` | [DOI](https://doi.org/10.1016/j.jclepro.2019.01.096) | **Author's name corrected.** The abstract confirms NAR, NARX, a hybrid and the month number. The target is the monthly mean of daily radiation. |
| `guariso2020` | [DOI](https://doi.org/10.3390/en13153987), [Primary source](https://www.mdpi.com/1996-1073/13/15/3987/notes) | **Sangiorgio's given name corrected.** The publisher confirms feedforward networks and LSTM, recursive, multi-model and multi-output strategies, and horizons of 1–12 hours. |
| `zhu2024` | [DOI](https://doi.org/10.1016/j.enconman.2024.118758), [Primary source](https://www.sciencedirect.com/science/article/abs/pii/S019689042400699X) | **Two names corrected.** The publisher confirms TimesNet, Informer, Transformer and Pyraformer, nine horizons from 10 minutes to 24 hours, seasonal comparisons and different training set sizes. |
| `cabral2026` | [DOI](https://doi.org/10.1016/j.solener.2026.114964) | Publisher metadata and available text confirm GPT-Neo, GHI and 40 sites. Volume 317 was scheduled for October 2026. The article already had a DOI and online text at the time of the review, supporting the 2026 date. |
| `anderson2023` | [DOI](https://doi.org/10.21105/joss.05994) | JOSS metadata verified. This entry documents the pvlib update. |
| `nlr2026` | [Official page](https://developer.nlr.gov/docs/solar/nsrdb/nsrdb-GOES-aggregated-v4-0-0-download/) | The official page confirms GOES Aggregated PSM v4.0.0, a 4 km grid, 30-minute base data and a 60-minute download option. |
| `chow2011` | [DOI](https://doi.org/10.1016/j.solener.2011.08.025), [Primary source](https://escholarship.org/content/qt5813b9j0/qt5813b9j0.pdf) | The authors’ manuscript confirms 30-second imagery, six pyranometers and four partly cloudy days. Retain the caveat about the small validation sample. |
| `chen2020cloudramps` | [DOI](https://doi.org/10.1016/j.apenergy.2020.114980) | Metadata verified. The paper covers PV power ramps during cloud passages. It provides no basis for inferring precipitation from GHI. |
| `hersbach2020` | [DOI](https://doi.org/10.1002/qj.3803) | Metadata verified. The paper explains the nature and limitations of the ERA5 reanalysis. |
| `copernicus2026era5` | [Official page](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels-timeseries) | The catalog confirms the title, 2025-03-17 publication date and 0.25° atmospheric grid. On 2026-09-07 the page showed an update dated 2026-09-07. An older note may reflect an earlier snapshot. An additional DOI is available, 10.24381/1cf1ad76. |
| `beck2018` | [DOI](https://doi.org/10.1038/sdata.2018.214) | Metadata verified. The paper supports the nominal 1 km map resolution. Classifying the ten sites requires an audit of the local files. |
| `ipcc2022energy` | [DOI](https://doi.org/10.1017/9781009157926.008) | DOI, title and pages verified. Crossref dates the Cambridge edition to 2023. The entry keeps 2022, the year recommended for citing the report. |
| `iea2023lowemissions` | [Official page](https://www.iea.org/reports/low-emissions-sources-of-electricity) | The official page confirms the title, 2023-09-26 date and recommended citation. This version of the LaTeX files did not cite the entry. |
| `irena2024weto` | [Official page](https://www.irena.org/publications/2024/Nov/World-Energy-Transitions-Outlook-2024) | The indexed official page confirms the title, ISBN 978-92-9260-634-3, November 2024 publication and discussion of electrification and efficiency. Direct access returned HTTP 403. |
| `nijsse2023` | [DOI](https://doi.org/10.1038/s41467-023-41971-7) | Metadata verified. The paper presents scenario outcomes. The manuscript already distinguishes these from deterministic guarantees. |
| `luderer2022` | [DOI](https://doi.org/10.1038/s41560-021-00937-z) | Metadata verified. Volume 7 dates to 2022. The article appeared online in November 2021. |
| `ipcc2022industry` | [DOI](https://doi.org/10.1017/9781009157926.013) | DOI, title and pages verified. As with the energy chapter, the entry keeps the report year of 2022. The Cambridge edition appeared in 2023. |
| `rissman2020` | [DOI](https://doi.org/10.1016/j.apenergy.2020.114848) | Metadata verified. The paper covers a range of industrial strategies. Use caution when expanding or reversing author names in metadata. |
| `madeddu2020` | [DOI](https://doi.org/10.1088/1748-9326/abbd02) | Metadata verified. The paper addresses direct electrification of industrial heat. It cannot support replacing all energy use with PV. |
| `padmanathan2018` | [DOI](https://doi.org/10.1016/j.jii.2018.01.003) | Metadata verified. The paper covers industrial and commercial solar integration. The reviewers preserved the published Indian names without inferring a different order. |
| `dhingra2023` | [DOI](https://doi.org/10.1016/j.solener.2023.02.056) | Metadata verified. The study examines barriers in India. The manuscript describes site-specific barriers without extrapolating quantitative results. |
| `irena2014manufacturing` | [Official page](https://www.irena.org/publications/2014/Jun/Renewable-Energy-in-Manufacturing) | The reviewers downloaded and checked the official 36-page PDF. They added the subtitle *A technology roadmap for REmap 2030*. The title page confirms June 2014. |
| `eu2024epbd` | [Official page](https://eur-lex.europa.eu/eli/dir/2024/1275/oj), [Primary source](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32024L1275) | The official text confirms Article 10, phased implementation and conditions of technical, economic and functional suitability. The manuscript correctly limits the claim to the EU. |
| `nestle2024biometano` | [Official page](https://www.nestle.com.br/media/pressreleases/allpressreleases/nestle-inicia-utilizacao-de-biometano-em-operacoes-no-brasil) | The official source confirms that KitKat production in Caçapava relies mainly on solar power. The reference keeps the header date of 29 November 2024. The body gives 13 November. |
| `mercedesfactory56` | [Official page](https://group.mercedes-benz.com/company/mercedes-benz-energy/news/factory-56.html) | The official source confirms the title *The future of production*, rooftop PV and storage. No clear publication date was available, so the entry retains “n.d.” |
| `tesla2021impact` | [Official page](https://www.tesla.com/ns_videos/2021-tesla-impact-report.pdf) | The 2021 report appeared on Tesla's website in 2022. An indexed excerpt from “Covering roof space with solar panels” confirms rooftop PV at facilities in Nevada, New York and California. HTTP 403 prevented a full PDF download and full-text verification. |
| `ford2023valencia` | [Official page](https://www.fordpresse.be/fr/nouvelles/ford-announces-new-solar-power-plant-as-further-step-towards-achieving-ambitious-sustainability-targets-5768/) | The replacement URL points to the same English announcement on Ford Press Belux (Ford Motor Company Belgium). The page and the downloaded two-page official PDF confirm the Almussafes/Valencia solar plant. The page header confirms 17 January 2023. |
| `nasapowerdaily` | [Official page](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) | The documentation confirms the daily API and the choice of local solar time or UTC. NASA supplies the data. The study authors selected the thresholds of 1 mm/day and 80%. |
| `chen2016xgboost` | [DOI](https://doi.org/10.1145/2939672.2939785), [Primary source](https://github.com/dmlc/xgboost/blob/master/CITATION) | **Added.** The official `CITATION` file confirms Chen and Guestrin, KDD 2016, pp. 785–794 and the DOI. The paper predates the `multi_output_tree` strategy. |
| `xgboostmultioutput` | [Official page](https://xgboost.readthedocs.io/en/release_3.2.0/tutorials/multioutput.html) | **Added.** The official release 3.2 documentation explains `hist` with `multi_output_tree` and vector-valued leaves, distinguishing it from `one_output_per_tree`. |

## Limits of verification

- Direct requests for some Elsevier, MDPI, IPCC, IRENA, Tesla and OpenReview documents returned HTTP 403, triggered a browser check or failed during extraction. The reviewers used registered metadata, author repositories and indexed excerpts from primary sources where available. They could not confirm full-text review of all 52 original entries.
- The Ahmed entry uses the initials in the primary source without inferring full names.
- The revised Ford link points to a stable official page. The reviewers kept local copies of the PDF and HTML.
- The ERA5 catalog's 2025 publication date and 2026 update refer to different events. A BibTeX key containing 2026 is compatible with `year=2025`. The previous access date, 2026-08-25, records an earlier visit and remained unchanged.
- A separate code and data audit covered the exact architectures, data, windows, protocols and results of this study. The bibliography alone cannot establish those details.

## Final checks of institutional sources

- **Ahmed et al. (2020).** The updated record reproduces the initials published by the [University of Western Australia repository](https://research-repository.uwa.edu.au/en/publications/a-review-and-evaluation-of-the-state-of-the-art-in-pv-solar-power).
- **IRENA (2014).** The updated title includes the full subtitle on the title page of the [official PDF](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2014/IRENA_REmap-2030-Renewable-Energy-in-Manufacturing.pdf).
- **Ford.** The key `ford2023valencia` now points to the [official English announcement](https://www.fordpresse.be/fr/nouvelles/ford-announces-new-solar-power-plant-as-further-step-towards-achieving-ambitious-sustainability-targets-5768/). The reviewers downloaded the [official PDF](https://www.fordpresse.be/content/documents/news/2023/2023_01_17_valencia_solar_plant_en.pdf) and checked its account of the solar plant. The HTML page gives the date as 17 January 2023. The PDF still contains the placeholder “Jan. XX,” so the precise date comes from the HTML.
- **Tesla.** An indexed excerpt from “Covering roof space with solar panels” in the [official PDF](https://www.tesla.com/ns_videos/2021-tesla-impact-report.pdf) supports the manuscript's statement about rooftop PV at the named factories. HTTP 403 prevented a full PDF download, limiting full-text review.
