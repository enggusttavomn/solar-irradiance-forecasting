# Thesis results

This directory contains forecasts, metrics, trained models, figures, PDFs,
analyses, and audits for the undergraduate thesis (TCC) on `main`.
For the current undergraduate research paper in English and Portuguese,
see the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).
The two studies use different evaluation protocols.

| Material | Location |
|---|---|
| Evidence for an individual experiment | Directory named for that run |
| Saved models | [`modelos/`](modelos/) |
| Analyses, audits, and dashboards | [`relatorios/`](relatorios/) |
| Exported PDFs | [`pdf/`](pdf/) |

See the [source code](../codigo_fonte/) for the programs that generate
these files and the [documentation](../documentacao/) for instructions.

## Sources for the thesis papers

The first three entries below refer to the September 7, 2026 revision of
the [multiresolution thesis manuscript](../artigos/revista_unificado/README.md).
Other papers and later experiments have their own records.

| Path | Role |
|---|---|
| `avaliacao_multirresolucao_corrigida_v2/` | Local source for the 72-hour, 30-day, one-month, and six-month tasks |
| [`artigo_revista_unificado/revisao_20260907/`](artigo_revista_unificado/revisao_20260907/) | Selected comparisons, seven-day profiles, and the manifest for the derived materials |
| [`artigo_revista_unificado/auditoria_resultados_20260907/`](artigo_revista_unificado/auditoria_resultados_20260907/) | Numerical audit of forecasts and metrics |
| [`avaliacao_mensal_canonica/`](avaliacao_mensal_canonica/) | Reference monthly evaluation for the earlier papers and website |
| [`avaliacao_horaria_timesnet/`](avaliacao_horaria_timesnet/) | Original hourly run for the IEEE paper, used as the reference for the hourly extension |

**The public repository omits the full forecast package from
`avaliacao_multirresolucao_corrigida_v2/`.** The original study kept the
complete source and derived files locally. A clone alone cannot reproduce
all manuscript metrics from individual forecasts. The supplement identifies
the package and its artifacts. A path in this index describes the role of
a directory and does not guarantee that all its contents are under version
control.

For later experiments, see the [TimesNet optimization protocol](../documentacao/OTIMIZACAO_TIMESNET_QUATRO_CASOS.md)
and the [quantization study](../documentacao/QUANTIZACAO_TODOS_MODELOS.en.md).

## Earlier results

`avaliacao_multirresolucao/` and `artigo_revista_unificado/artefatos_resultados/`
preserve earlier versions of the evaluation and its consolidated results.
The audited consolidation in
`artigo_revista_unificado/artefatos_resultados_corrigidos_FINAL/` predates
the September 7, 2026 revision.

Earlier stages also include the [corrected monthly evaluation](avaliacao_mensal_corrigida/),
the [superseded run with unregistered embeddings](avaliacao_mensal_canonica_legado_sem_embeddings/),
the [exploratory network experiments](experimentos_redes_avancadas/),
`todas_localidades/`, and `todas_localidades_mensal/`. To check the
multiresolution thesis manuscript, use the sources listed for its revision
above.

Treat local `smoke`, `validacao`, correction, and visual review directories
as intermediate work until a validated run is explicitly designated as a
source. A name such as `corrigida` or a Git exclusion alone tells you
nothing about the scientific status of a run. For example, the thesis
uses the local `avaliacao_multirresolucao_corrigida_v2/` package.

## Publication checks

Use a run as publication evidence only when `status_execucao.json` records
completion and eligibility for publication, the manifest and hashes match
the code used, and the run is the designated source for that study.

- Regenerate derived CSVs, JSON files, tables, and figures from their sources.
  Never edit the results by hand.
- Preserve the configuration, seeds, environment, run status, and input hashes.
- Use `smoke` runs only to check the software workflow.
- Record failures and limitations alongside the artifacts. Keep partial
  runs clearly identified.
- Update this index and the tests whenever a new run replaces a designated
  source.
