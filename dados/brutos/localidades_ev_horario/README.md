# Hourly GHI at the EV manufacturing sites

This dataset was prepared for the IEEE paper's TimesNet experiment.
The daily CSV files used by the earlier protocol remain available separately.

| Property | Value |
| --- | --- |
| Source | Public NLR/NSRDB bucket on AWS Open Data |
| Product | GOES Aggregated PSM v4, HDF5 version 4.0.0 |
| Coverage | 2019-01-01 00:00 UTC through 2024-12-31 23:00 UTC |
| Sites | The same ten `site_id_nsrdb` values verified in the daily CSV files |
| Native resolution | 30 minutes |
| Model input | Hourly mean of the two observations in each hour |
| Unit | W/m² |
| Number of values | 526,080 in total, 52,608 per site |

The collector stores compressed annual files so it can resume a download
and reuse validated data. `manifesto_horario.json` records SHA-256 checksums.

## Reproducing the collection

```bash
python -m codigo_fonte.coleta_e_preparacao.coletar_dados_horarios_nsrdb --inicio 2019 --fim 2024
```

The collector reads only the HDF5 blocks for the ten sites. Each complete
annual file would require a download of approximately 1.6 TB.
