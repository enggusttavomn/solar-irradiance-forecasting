# Data and field definitions

The study forecasts mean global horizontal irradiance (GHI) in W/m².
Each site corresponds to an NSRDB grid cell near a factory. GHI comes from
satellite-based estimates. The study has no on-site sensor readings, factory
electricity consumption records, or photovoltaic generation data.

## Input time series

| Directory | Coverage | How to read the series |
|---|---|---|
| [Daily](raw/ev_sites/) | 10 CSV files, 2,192 days per site | `data` is the calendar date. `ghi` is the daily mean of values from a 60-minute extraction. The monthly value is the arithmetic mean of the daily values in each calendar month. |
| [Hourly](raw/ev_sites_hourly/) | 6 compressed CSV files, 52,608 hours per site | `timestamp_utc` marks the hour in UTC. `ghi` is the mean of two 30-minute values. The models use local time with the fixed UTC offset in `timezone_nsrdb`. |

Both extractions cover 2019–2024, including February 29 in 2020 and 2024.
Differences in sampling intervals and product versions can affect the means.
Use the original daily series to reproduce the daily task.

- `localidade` identifies the factory site. `site_id_nsrdb` identifies the
  grid cell. `lat_grade_nsrdb` and `lon_grade_nsrdb` give the cell coordinates.
  The daily series also records the factory coordinates in `lat` and `lon`.
- The [daily manifest](raw/ev_sites/nsrdb_manifest.csv) and
  [hourly manifest](raw/ev_sites_hourly/hourly_manifest.json)
  record the source and file hashes. CSV files use commas as field separators
  and periods as decimal points. In Python, `encoding="utf-8-sig"` accepts
  files with or without a byte order mark.
- GHI comes from [NSRDB GOES Aggregated PSM v4](https://developer.nlr.gov/docs/solar/nsrdb/nsrdb-GOES-aggregated-v4-0-0-download/).
  The `produto_dados`, `versao_dados`, and `url_hdf5` or `endpoint_api` fields
  identify the product, version, and source of each extraction.

## Site context

| File | Contents and use |
|---|---|
| [Geography](context/geographic_context.csv) | Coordinates for all ten sites, references to company sources and [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), and Köppen–Geiger climate classes with confidence scores. |
| [Weather](context/weather_context_2024.csv) | 3,660 daily records in local solar time (LST). Precipitation, cloud cover, and solar irradiation help explain differences across sites. The [original responses](external/nasa_power/) come from the [NASA POWER Daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/). |
| [Example week](context/baseline_time_series.csv) | 168 hours at Hyundai Metaplant Georgia from August 2 through 8, 2024. The file contains GHI and forecasts from persistence and the annual seasonal naïve method before and after post-processing. It supplies three series in Figure 7. |
| [TimesNet curve](context/hyundai_weekly_timesnet_from_figure.csv) | The same 168 targets with values decoded from the vector plot in the English Overleaf paper. The [provenance record](context/hyundai_weekly_timesnet_provenance.json) records its source and precision. |

The map uses the [0.5° grid and legend](external/koppen_geiger/Beck_KG_V1/)
from [Beck et al. (2018)](https://doi.org/10.1038/sdata.2018.214).
The site classifications come from the 1 km grids. The geographic CSV
preserves the values, hashes, and pixel identifiers. The two 1 km rasters
remain outside this distribution. Climate classes and weather data support
the interpretation of errors after forecasting.

## From archived metrics to the paper

1. [macro_current.csv](evidence/macro_current.csv) contains the broader audit.
   To reproduce the paper, select `regime=atual`, `particao=teste`, the four
   common input conditions, and the five models in
   [audit.py](../analysis/audit.py). The archive also contains
   validation results and models from earlier studies.
2. [sources.csv](evidence/sources.csv) indexes the
   [80 site-level CSV files](evidence/sites/). Paths in `arquivo` are relative
   to `data/evidence/`. The `fonte` field preserves the historical identifier
   used in the final table. Check each copy against its SHA-256 hash.
3. [evidence.py](../verification/evidence.py) selects cumulative horizons
   and uses the ensemble estimate when the files also include individual seeds.
   For the monthly TimesNet files that omit site-level MSE, it computes
   MSE as RMSE² at each site before averaging across sites.
4. The [site-level metrics](../results/site_metrics.csv) and
   [macro averages](../results/macro_metrics.csv) retain the original
   precision. Twelve horizons across four tasks, four input conditions, and
   five models yield 240 combinations, each with ten site-level records.
5. The [short-history audit](evidence/macro_short.csv) and
   [long-history audit](evidence/macro_long.csv) support only the
   retrospective comparison in Table 10
   ([English](../papers/en/sections/07_historical_comparison.tex) ·
   [Portuguese](../papers/pt/sections/07_historical_comparison.tex)).
   The full 1998–2022 NSRDB archive remains outside this distribution.

## Fields in the final tables

| Fields | Meaning |
|---|---|
| `variante`, `tarefa`, `horizonte`, `modelo` | Together these identify a row in the macro table. The site-level key also includes `localidade`. The [task](../protocol/README.md) determines the unit of the horizon. |
| `N_localidades`, `N_origens`, `N_pontos` | Number of sites, forecast origins, and forecast–target pairs in the macro table. Each origin contributes every step through the specified horizon. The same target time can appear in multiple windows. |
| `MAE_wm2`, `RMSE_wm2` | Mean absolute error and root mean squared error in W/m². |
| `MSE_w2m4` | Mean squared error in (W/m²)². |
| `nRMSE`, `R2` | RMSE divided by the site's observed mean, expressed as a ratio, and the coefficient of determination. |

Compute each metric separately for each site, then take the arithmetic mean
of the ten values. For example, macro-RMSE is the mean of the ten site-level
RMSEs. See the equations in [English](../papers/en/sections/06_metrics.tex)
or [Portuguese](../papers/pt/sections/06_metrics.tex) and the corresponding
bibliographies in [English](../papers/en/references.bib) and
[Portuguese](../papers/pt/references.bib).
