# Artigos e suplementos

Os PDFs para leitura estão em [pdf/](pdf/). Os dois textos em inglês compartilham as seções, as tabelas, as figuras e a bibliografia de [en/](en/). A versão em português tem fontes próprias em [pt/](pt/).

| Documento | Fonte LaTeX | Páginas | `SOURCE_DATE_EPOCH` |
| --- | --- | ---: | ---: |
| [Artigo em português](pdf/artigo_pt.pdf) | [pt/main.tex](pt/main.tex) | 18 | 1797115352 |
| [Suplemento em português](pdf/suplemento_pt.pdf) | [pt/supplementary_material.tex](pt/supplementary_material.tex) | 12 | 1797113881 |
| [Artigo em inglês](pdf/artigo_en.pdf) | [en/main.tex](en/main.tex) | 18 | 1797115292 |
| [Suplemento em inglês](pdf/suplemento_en.pdf) | [en/supplementary_material.tex](en/supplementary_material.tex) | 11 | 1797113881 |
| [Artigo em inglês no formato IEEE](pdf/artigo_ieee.pdf) | [en/main_ieee.tex](en/main_ieee.tex) | 17 | 1797115292 |

## Recompilação

Use o Tectonic 0.17.0 com o executável `tectonic` disponível no terminal. A primeira compilação pode precisar de internet para baixar pacotes do LaTeX. Com o cache completo, acrescente `--only-cached` após `tectonic` para compilar sem rede.

Execute os comandos na **raiz do repositório**. O primeiro cria os diretórios de saída com Python 3. Se o comando no seu sistema for `python3`, use esse nome na primeira linha.

```sh
python -c "from pathlib import Path; Path('build/latex/pt').mkdir(parents=True, exist_ok=True); Path('build/latex/en').mkdir(parents=True, exist_ok=True)"
tectonic --outdir build/latex/pt artigos/pt/main.tex
tectonic --outdir build/latex/pt artigos/pt/supplementary_material.tex
tectonic --outdir build/latex/en artigos/en/main.tex
tectonic --outdir build/latex/en artigos/en/supplementary_material.tex
tectonic --outdir build/latex/en artigos/en/main_ieee.tex
```

O Tectonic usa o nome da fonte para o PDF de saída. Por exemplo, o artigo em português fica em `build/latex/pt/main.pdf`. Os PDFs de leitura permanecem intactos. Para guardar o registro de uma compilação, acrescente `--keep-logs` ao comando correspondente.

Os gráficos já estão em `pt/figures/` e `en/figures/`. A compilação dispensa o treinamento das redes e a geração dos gráficos. Para reproduzir os gráficos a partir dos dados, consulte [Figuras](../figuras/README.md). O LaTeX desenha as figuras 2 e 3 diretamente em TikZ.

## Verificação dos PDFs

O Tectonic grava a data de compilação no PDF. Para comparar arquivos byte a byte, defina `SOURCE_DATE_EPOCH` com o valor da tabela antes de compilar cada documento. Para o artigo em português, use `$env:SOURCE_DATE_EPOCH = '1797115352'` no PowerShell ou `export SOURCE_DATE_EPOCH=1797115352` no Bash. Faça isso em um terminal dedicado para limitar a alteração a essa sessão.

Na verificação com Tectonic 0.17.0 e o cache local, as cinco compilações com as datas fixadas reproduziram os PDFs de leitura byte a byte. Outras versões de pacotes e fontes podem alterar o resultado. Sem fixar as datas, as 76 páginas tiveram o mesmo texto e a mesma renderização a 144 dpi no pypdfium2 5.13.0.

O registro de compilação da versão IEEE apontou substituição de fontes pela classe `IEEEtran`. Os registros também incluíram avisos de espaçamento e codificação de `algorithm.sty`. Esses avisos não afetaram a comparação com os PDFs incluídos.
