# Extended NSRDB dataset · Data sources and aggregation

This English translation describes the preparation of the 1998–2022
dataset for the thesis. The [approved audit](auditoria_contextos_historicos_aprovada.json)
records the SHA-256 hash of the [Portuguese original](PROVENIENCIA_E_AGREGACAO.md).
Use that file for integrity checks.

## Status at the end of data preparation

Data collection, aggregation, and independent verification were complete
and approved. The [collection record](status_coleta.json) reports
`status: concluido`, and the [independent audit](auditoria_historico_independente.json)
reports `ok: true`. The [paired-history contract](contrato_historico_pareado.json)
records `ok: true` and `aprovado: true`, along with the time cutoffs and
hashes of all inputs.

Historical training had yet to begin. The protocol called for delivering
the initial model results on the 2019–2024 dataset before starting the
historical runs.

| Resolution | Records per site | Records across all ten sites |
|---|---:|---:|
| Hourly | 219,144 | 2,191,440 |
| Daily | 9,131 | 91,310 |
| Monthly | 300 | 3,000 |

All 17 original files checked during the audit remained unchanged.

## Source and coverage

- The project retained the same ten sites, NSRDB identifiers, grid
  coordinates, and fixed time offsets from UTC−8 to UTC−3.
- The source was the GOES Aggregated PSM v4 product in the public
  `GOES/aggregated/v4.0.0` directory. The requested period covered
  1998–2022 inclusive, a total of 25 years.
- Probes of all 25 annual files returned HTTP 200. Each of the 25 partial
  reads returned HTTP 206 with the expected HDF5 signature.
- The complete source amounted to approximately 40 TB. The collection
  process read only the blocks containing the ten sites and downloaded
  no complete annual HDF5 file.
- The first smoke test took 159 seconds and transferred 283 MB. Cache
  optimization reduced these figures to about 80 seconds and 194 MB
  per year.
- The four annual hourly files for 2019–2022 were referenced in their
  original directory. Their hashes were verified, and the files were
  neither copied nor replaced.

The original report cited the [GOES Aggregated PSM v4 documentation](https://developer.nlr.gov/docs/solar/nsrdb/nsrdb-GOES-aggregated-v4-0-0-download/)
for coverage beginning in 1998, the 4 km grid, and 30-minute sampling.
It cited the [NSRDB entry in the AWS Registry of Open Data](https://registry.opendata.aws/nrel-pds-nsrdb/)
for public bucket access without an AWS account.

## Aggregation at each resolution

### Hourly

For each UTC hour, the hourly value was the mean of the samples at
minutes 00 and 30. The series included nighttime hours. This preserved
the existing hourly protocol.

### Daily

The original API request used `intervalo_minutos=60` and `utc=False`.
In the overlapping 2019 data, the mean of 24 samples taken at minute 30
of each hour in fixed local time reproduced the original daily series.
Averaging all 48 half-hourly samples or selecting observations at
minute 00 failed to reproduce that series.

The 2019–2022 check covered 14,610 observations. The maximum difference
was 2.84e-14 W/m² in float64. The values matched exactly in float32,
the precision used by the models.

The historical daily series was therefore reconstructed directly from
the 30-minute data by selecting minute 30 of each hour. Averaging the
hourly values would combine samples from minutes 00 and 30. Keeping the two aggregation
procedures separate preserved the original sampling definition for
each study.

### Monthly

Each monthly value was the arithmetic mean of the complete days in the
calendar month, using the daily series reconstructed to match the API.
This produced 300 months per site.

## Year boundaries and fixed local time

The observed API behavior shifted UTC timestamps to local time by
wrapping samples within each calendar year. For a site at UTC−8, the
samples from January 1 at 00:30–07:30 UTC were reused under the local
timestamps for December 31 of the **same year**, from 16:30 to 23:30.
For UTC−3, three samples received local timestamps from 21:30 to 23:30.

This convention reproduces the daily data used previously. A continuous
local-time calculation across consecutive annual files can produce
different means. The procedure used no daylight saving adjustment.

The report recorded all 250 year boundaries (25 years × 10 sites), the
source timestamps, and the difference from the continuous daily mean
whenever the following year was available. Of the 240 comparable
boundaries in 1998–2021, 49 showed a difference. The largest difference
in the December 31 daily mean was 1.5833 W/m². The ten December 31, 2022
boundaries were explicitly marked as unavailable for comparison because
the study excluded the 30-minute records for 2023.

All UTC offsets were negative. The samples used to complete December
therefore came from January of the same year and preceded the target.
The procedure used no observations from the following year and did
not interpolate or generate GHI values.

## Integrity checks and the initial cache correction

The annual checks on the 30-minute source and hourly series covered exact
dates, leap years, continuity, duplicates, finite and nonnegative GHI,
grid coordinates, and time offsets. The collection process verified
SHA-256 hashes for caches and original files and stopped on a mismatch
to avoid silently overwriting data.

The first resume test detected that pandas 3 had serialized microseconds
in a cache field named `timestamp_ns`. The correction specified nanoseconds
explicitly. The three initial caches were preserved in
`cache_inicial_microsegundos/`. The [timestamp correction report](correcao_unidade_temporal_cache.json)
confirmed that all GHI values remained identical bit for bit. No original
file was modified. The suite contained 14 tests, including regression
coverage for millisecond, microsecond, and nanosecond precision
(`ms/us/ns`).

The final independent audit reconstructed the aggregations with modular
UTC indices and daily sums, without calling the production aggregation
routine. The maximum differences were zero for hourly values, 2.84e-14 W/m²
for daily values, and 5.68e-14 W/m² for monthly values. The 30-minute
GHI samples ranged from 0 to 1157 W/m². The audit found no `uint16`
sentinel values, missing observations, or negative values.

## Comparing training history lengths

The model evaluation protocol reserved April 2019 through December 2022
for testing, covering 45 of the 300 months (15% of the dataset). The
validation period ran from April 2018 through March 2019, within the
85% preceding the test.

Training on the long history began in January 1998. Training on the
matched short history began in April 2014. Both used the same validation
and test dates. The paired comparison therefore assessed the effect of
providing more historical data while holding the evaluation targets
fixed. The effective number of examples still depended on each model's
input window and forecast horizon. The comparison alone cannot establish
a climatic cause.

## Model cutoffs and available windows

The hourly files store UTC timestamps. At all resolutions, forecast
origins and model cutoffs use the fixed local time offset supplied by
the NSRDB, with no daylight saving adjustment. The `IntervaloParticao`
fields describe the theoretical calendar grid. The metrics include only
complete windows constructed from the available data.

The hourly series ends at `2022-12-31 23:00 UTC`. Across the offsets
from −8 to −3, this corresponds to local times from 15:00 to 20:00.
The theoretical origin at `2022-12-29 00:00` local time requires a full
72 hours through `2022-12-31 23:00` local time. The source ends too
early, so the standard window builder excluded this origin.

| Hourly test coverage | Value |
|---|---|
| Theoretical origins per site | 1369 |
| Available origins per site | 1368 |
| Last available origin | `2022-12-28 00:00` local time |
| Last target | `2022-12-30 23:00` local time |

No data from 2023 were added and no missing values were imputed.
Both history lengths and all models used the same evaluation windows.

The structural audit built 32 contexts without training. These covered
four tasks, two phases, two training histories, and two model groups
(TimesNet and the comparison models). All eight long-versus-short
evaluation comparisons and all 16 comparisons between model groups within
each history matched exactly on forecast origins, raw inputs, and
targets. Each phase recalculated its scalers using only that phase's
training data. No input window began before its history's start date.

TimesNet retained the 336-hour, 365-day, and 12-month input windows
selected for direct GHI forecasting. For the short history, the hourly
scaler metadata could show January 2014. The series had already been
filtered to start in April before fitting. The audit checked both the
scaler values and the actual observation count.

The raw report preserved four warnings about the theoretical counts.
The [final audit decision](auditoria_contextos_historicos_aprovada.json)
classified them as limits on data availability and recorded the previous
and revised protocol hashes. The review changed documentation only.
It involved no retraining or changes to the engine or data.

Before any training run, verify the hashes of the files on disk against
the `entradas` field in the collection contract.
