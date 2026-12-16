# Data

The datasets in this repository let you reproduce the analyses without
downloading new data. Each source includes metadata, coverage dates, and
checksums alongside the data files.

```text
dados/
├── brutos/
│   ├── localidades_ev/          Daily NSRDB means, 2019–2024
│   └── localidades_ev_horario/  Compressed hourly series, 2019–2024
├── externos/
│   ├── koppen_geiger/           Climate classes and spatial confidence estimates
│   └── nasa_power/              Independent meteorological data for context
└── processados/localidades_ev/  Features from earlier monthly analyses
```

## Primary source

Global horizontal irradiance (GHI) comes from the NLR/NSRDB GOES Aggregated
PSM v4 product. The daily CSV files and hourly manifest record the product,
grid point coordinates, sampling interval, aggregation method, units, and
provenance. GHI values are modeled estimates in W/m². The study used no
on-site sensor readings from the factories.

The files in `processados/` come from earlier protocols. When a forecasting
task requires it, the evaluation pipeline reconstructs the inputs directly
from the raw data.

## Collecting fresh data

API access is optional. To query the API, copy `.env.example` to `.env` and set
`NREL_API_KEY` and `NREL_EMAIL`. Keep credentials out of version control.

Read each dataset's README before making changes. If you change the data,
update the manifests and checksums, and check whether the evaluations need
to run again. Preserve the files used to produce published results.
