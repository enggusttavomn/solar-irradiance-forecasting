# Papers and supplements

The [PDF directory](pdf/) contains all five reading copies. The journal and IEEE versions of the English paper share the sections, tables, figures and bibliography in [en/](en/). The Portuguese version has its own sources in [pt/](pt/).

| Document | LaTeX source | Pages | `SOURCE_DATE_EPOCH` |
|---|---|---:|---:|
| [English paper](pdf/artigo_en.pdf) | [en/main.tex](en/main.tex) | 18 | 1797115292 |
| [English supplement](pdf/suplemento_en.pdf) | [en/supplementary_material.tex](en/supplementary_material.tex) | 11 | 1797113881 |
| [English paper in IEEE format](pdf/artigo_ieee.pdf) | [en/main_ieee.tex](en/main_ieee.tex) | 17 | 1797115292 |
| [Portuguese paper](pdf/artigo_pt.pdf) | [pt/main.tex](pt/main.tex) | 18 | 1797115352 |
| [Portuguese supplement](pdf/suplemento_pt.pdf) | [pt/supplementary_material.tex](pt/supplementary_material.tex) | 12 | 1797113881 |

## Build the documents

Use Tectonic 0.17.0 with `tectonic` on your system path. The first build may need an internet connection to download LaTeX packages. Once the cache contains all dependencies, add `--only-cached` immediately after `tectonic` to build offline.

Run these commands from the **repository root**. The first command uses Python 3 to create the output directories. Substitute `python3` for `python` if your system uses that name.

```sh
python -c "from pathlib import Path; Path('build/latex/en').mkdir(parents=True, exist_ok=True); Path('build/latex/pt').mkdir(parents=True, exist_ok=True)"
tectonic --outdir build/latex/en artigos/en/main.tex
tectonic --outdir build/latex/en artigos/en/supplementary_material.tex
tectonic --outdir build/latex/en artigos/en/main_ieee.tex
tectonic --outdir build/latex/pt artigos/pt/main.tex
tectonic --outdir build/latex/pt artigos/pt/supplementary_material.tex
```

Tectonic names each PDF after its source file. For example, the English paper builds to `build/latex/en/main.pdf`. The reading copies remain unchanged. Add `--keep-logs` to retain the log for a particular build.

The [English](en/figures/) and [Portuguese](pt/figures/) source directories already include the plots. You can compile the documents without training any models or regenerating the plots. LaTeX draws Figures 2 and 3 directly in TikZ. The [figure guide](../figuras/README.md) explains how to regenerate the remaining figures from the data.

## Verify the PDFs

Tectonic embeds a build timestamp in each PDF. For a byte-for-byte comparison, set `SOURCE_DATE_EPOCH` to the value in the table **before building each document**. For the English paper, run `$env:SOURCE_DATE_EPOCH = '1797115292'` in PowerShell or `export SOURCE_DATE_EPOCH=1797115292` in Bash. Use a separate terminal to limit the setting to that session.

With the original timestamps, Tectonic 0.17.0 and the local package cache reproduced all five PDFs byte for byte. Different package or font versions can change the output. Without fixed timestamps, all 76 pages still matched the reference text and rendered pixels at 144 dpi using pypdfium2 5.13.0.

The IEEE build log reported font substitutions by the `IEEEtran` class. The logs also contained spacing warnings and an encoding warning from `algorithm.sty`. These warnings did not affect the comparison with the supplied PDFs.
