# Parameterized manuscript templates

The [manuscript generator](../../codigo_fonte/publicacoes/preencher_artigos_canonicos.py)
uses these templates as inputs. The `@@...@@` placeholders are intentional.
Do not compile these files directly or upload them to Overleaf.

The generator belongs to the historical monthly workflow. To check it
without overwriting the manuscripts, run the following command from the
repository root and keep its drafts in a separate directory.

```bash
python -m codigo_fonte.publicacoes.preencher_artigos_canonicos \
  --resultados resultados/avaliacao_mensal_canonica \
  --ieee-rascunho artigos/templates/IEEE/artigo_compacto_canonico.tex \
  --ieee-saida resultados/rascunhos_artigos/artigo_ieee.tex \
  --mcsm-rascunho artigos/templates/MCSM/artigo_mcsm_canonico.tex \
  --mcsm-saida resultados/rascunhos_artigos/artigo_mcsm.tex
```

Never set the output path to `artigos/ieee/artigo.tex`. That file contains
the hourly manuscript. The legacy IEEE template covers a monthly experiment.
