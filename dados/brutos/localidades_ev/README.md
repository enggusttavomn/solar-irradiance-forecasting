# Daily GHI at the EV manufacturing sites

Verify the NLR/NSRDB provenance of every CSV file in this directory before
training. The study covers 2019-01-01 through 2024-12-31. As of June 2026,
the GOES Aggregated PSM v4 product had yet to release data for 2025.

## CSV format

```csv
data,ghi,localidade,pais,lat,lon,ano,fonte_dados,produto_dados,versao_dados,endpoint_api,intervalo_minutos,agregacao,unidade_ghi,lat_grade_nsrdb,lon_grade_nsrdb
2019-01-01,304.98,BYD Camacari,Brasil,-12.6977,-38.324,2019,NLR/NSRDB,GOES Aggregated PSM v4,4.1.2,https://developer.nlr.gov/api/nsrdb/v2/solar/nsrdb-GOES-aggregated-v4-0-0-download.csv,60,media_diaria,W/m2,-12.7,-38.32
```

Reject files with a `localidade` value of the form `lat_*_lon_*`, incomplete
coverage, GHI values inconsistent with the declared unit, or missing
NLR/NSRDB metadata.

## Validation and download

Run the validation command from the repository root.

```bash
python -m codigo_fonte.experimentos.treinar_todas_localidades --validar-dados
```

To force a new download without training, run the following command.

```bash
python -m codigo_fonte.experimentos.treinar_todas_localidades --somente-download --forcar-download
```
