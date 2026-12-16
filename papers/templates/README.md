# Parameterized manuscript templates

The [manuscript generator](../../solar_forecasting/publishing/populate_reference_papers.py)
uses these templates as inputs. The `@@...@@` placeholders are intentional.
Do not compile these files directly or upload them to Overleaf.

The generator belongs to the historical monthly workflow. To check it
without overwriting the manuscripts, run the following command from the
repository root and keep its drafts in a separate directory.

```bash
python -m solar_forecasting.publishing.populate_reference_papers \
  --resultados results/canonical_monthly_evaluation \
  --ieee-rascunho papers/templates/IEEE/canonical_short_paper.tex \
  --ieee-saida results/rascunhos_artigos/artigo_ieee.tex \
  --mcsm-rascunho papers/templates/MCSM/canonical_mcsm_paper.tex \
  --mcsm-saida results/rascunhos_artigos/artigo_mcsm.tex
```

Never set the output path to `papers/ieee/paper.tex`. That file contains
the hourly manuscript. The legacy IEEE template covers a monthly experiment.
