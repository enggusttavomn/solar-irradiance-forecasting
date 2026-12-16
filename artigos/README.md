# Manuscripts and publication files

The `main` branch preserves the papers and supporting materials from the
undergraduate thesis (TCC). For the current five-model study in English and
Portuguese, see the [`ic` branch](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic).

Each paper keeps its own figures and build files so it can compile
independently of other submissions.

| Manuscript or resource | Entry point | Scope |
| --- | --- | --- |
| Unified journal paper | [`revista_unificado/main.tex`](revista_unificado/main.tex) | Historical comparison of TimesNet and DilatedRNN across resolutions |
| IEEE paper | [`ieee/artigo.tex`](ieee/artigo.tex) | Hourly TimesNet forecasts |
| BTSym'26 paper | [`btsym26/main.tex`](btsym26/main.tex) | Monthly DilatedRNN forecasts |
| MCSM paper | [`mcsm/artigo_ghi_iii_mcsm.tex`](mcsm/artigo_ghi_iii_mcsm.tex) | Historical manuscript |
| Parameterized templates | [`templates/`](templates/) | Inputs to the manuscript generators |

The [Overleaf workflow](../.github/workflows/sincronizar-overleaf.yml) runs
manually on `main` and publishes only the files required by the unified TCC
manuscript and supplement. The two language versions of the current study
have a separate publication process.

The files in `templates/` contain placeholders. Process them with the
appropriate generator before submission. Regenerate results and numerical
values from the corresponding reference runs in [`resultados/`](../resultados/).
Avoid copying values by hand from earlier runs.
