# Previsão da irradiância solar

**Em quais tarefas a TimesNet tem o menor erro?** Comparamos TimesNet, Transformer, LSTM, persistência e sazonal ingênuo anual em dez localidades de fábricas de veículos elétricos no Brasil, no México e nos Estados Unidos. O estudo usa estimativas de irradiância global horizontal (GHI) da NSRDB entre 2019 e 2024.

Gustavo de Melo Nascimento · Thales Wulfert Cabral · Gustavo Fraidenraich<br>
Faculdade de Engenharia Elétrica e de Computação · Unicamp

**Iniciação científica** · [Baixar o projeto completo (ZIP)](https://github.com/enggusttavomn/solar-irradiance-forecasting/archive/refs/heads/ic.zip) · [Ver o histórico do IC](https://github.com/enggusttavomn/solar-irradiance-forecasting/commits/ic/) · [Consultar o TCC](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/main)

**Para ler sem instalar nada**, extraia a pasta inteira do ZIP e abra [index.html](index.html) no navegador. Selecione a precisão de entrada e expanda cada tarefa para ver o erro nas dez localidades. No GitHub, use os documentos abaixo ou o [resumo das 16 comparações](resultados/resumo.md).

| Idioma | Artigo | Material suplementar | Fontes |
|---|---|---|---|
| Português | [Artigo em PDF](artigos/pdf/artigo_pt.pdf) | [Suplemento em PDF](artigos/pdf/suplemento_pt.pdf) | [LaTeX](artigos/pt/) |
| English | [Full paper](artigos/pdf/artigo_en.pdf) · [IEEE format](artigos/pdf/artigo_ieee.pdf) | [Supplement](artigos/pdf/suplemento_en.pdf) | [LaTeX](artigos/en/) |

## Resultados do teste de 2024

No controle sem quantização, a TimesNet teve o menor erro absoluto médio (MAE) em três tarefas. O Transformer teve o menor MAE para o mês seguinte e o menor RMSE em três tarefas. As médias dão o mesmo peso a cada localidade.

| Tarefa | Menor MAE (W/m²) | Segundo menor (W/m²) | Redução frente ao segundo | Locais em que a TimesNet liderou |
|---|---:|---:|---:|---:|
| 72 horas | **TimesNet · 47,91** | Transformer · 53,21 | 9,95% | 10 de 10 |
| 30 dias | **TimesNet · 42,17** | Transformer · 43,88 | 3,90% | 9 de 10 |
| 1 mês | **Transformer · 13,12** | TimesNet · 13,86 | 5,32% | 2 de 10 |
| 6 meses | **TimesNet · 14,20** | Transformer · 14,43 | 1,61% | 3 de 10 |

A tarefa de seis meses evidencia a diferença entre o erro médio e a frequência de vitórias locais. A TimesNet teve a menor média e liderou em três localidades. Com sete origens de previsão por localidade, o resultado é exploratório. A comparação é retrospectiva, pois resultados preliminares de 2024 orientaram ajustes da TimesNet.

[![MAE dos cinco modelos por horizonte cumulativo no controle sem quantização](docs/horizontes.png)](artigos/pt/figures/horizontes_cinco_modelos.pdf)

*Figura 4 do artigo. Cada ponto acumula os erros até o horizonte indicado. A tarefa de um mês tem treinamento próprio. Compare os modelos dentro de cada painel.*

## Como verificar o artigo

Se preferir usar Git, clone apenas a branch `ic`. Ela contém o artigo de cinco modelos e tem histórico independente da `main`, que preserva o TCC.

```sh
git clone --single-branch --branch ic https://github.com/enggusttavomn/solar-irradiance-forecasting.git irradiancia-ic
cd irradiancia-ic
```

Use **Python 3.12** na raiz da pasta extraída ou clonada. Os três comandos abaixo usam apenas a biblioteca padrão e funcionam sem internet e sem GPU.

```sh
python -m verificacao
python -m analise
python -m unittest discover -s tests -v
```

| Comando | O que ele permite verificar |
|---|---|
| `python -m verificacao` | Valida [190 arquivos](SHA256SUMS), 21.920 registros diários e 526.080 horários. Confere os cortes e as escalas, reconstrói os dois CSVs em `build/recorte/` e compara 512 valores nas tabelas 6 a 10 das duas versões em LaTeX. |
| `python -m analise` | Confere as médias a partir dos 2.400 registros locais, verifica as 240 linhas macro e grava as 16 comparações em `build/analise/`. Confira as versões em [Markdown](resultados/resumo.md) e [CSV](resultados/resumo.csv). |
| `python -m unittest discover -s tests -v` | Executa os [testes](tests/), inclusive casos com séries incompletas, erros de agregação e divergências entre idiomas. |

Para recalcular as **duas referências determinísticas** desde a GHI ou gerar figuras, crie um ambiente separado com `python -m venv .venv`. Ative-o com `.\.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Bash. Escolha o procedimento de interesse.

| Objetivo | Instalação e execução |
|---|---|
| Conferir os 5.280 valores de persistência e sazonal ingênuo anual | [Experimentos](docs/experimentos.md) · `python -m pip install -r requirements/experimentos.txt` e `python -m codigo_fonte.verificar_referencias` |
| Gerar os 12 PDFs das figuras nos dois idiomas | [Figuras](figuras/README.md) · `python -m pip install -r requirements/figuras.txt` e `python -m figuras` |
| Recompilar os cinco documentos e os diagramas em TikZ | [Artigos e instruções para Tectonic](artigos/README.md) |

**Limite da reprodução das redes.** O repositório inclui as implementações, configurações e métricas da TimesNet, do Transformer e da LSTM. Os pesos, previsões individuais e registros auxiliares de treinamento estão incompletos no acervo. É possível reconstruir as tabelas a partir das métricas arquivadas. A reprodução integral dos treinos exigiria recuperar os artefatos descritos no [guia dos experimentos](docs/experimentos.md#limites-da-reprodução).

## Onde encontrar cada etapa

| Pasta | Conteúdo |
|---|---|
| [dados/](dados/README.md) | Séries da NSRDB, fontes externas, dicionário de dados e evidências que sustentam as tabelas |
| [protocolo/](protocolo/README.md) | Datas, janelas, sementes, hiperparâmetros, escalas e origem dos resultados |
| [codigo_fonte/](codigo_fonte/) | Implementações científicas originais e recálculo das referências |
| [verificacao/](verificacao/) | Integridade, cobertura temporal, reconstrução dos CSVs e comparação com o LaTeX |
| [analise/](analise/) | Cálculo dos indicadores de comparação e geração da página de leitura |
| [resultados/](resultados/) | [Métricas por localidade](resultados/metricas_locais.csv), [médias](resultados/metricas_macro.csv) e resumos |
| [figuras/](figuras/README.md) e [artigos/](artigos/README.md) | Gráficos, mapas, fontes e PDFs de leitura |

Para propor alterações, consulte [CONTRIBUTING.md](CONTRIBUTING.md). As referências de autoria estão em [CITATION.cff](CITATION.cff). Preserve os créditos das [fontes de dados](dados/README.md) ao compartilhar os resultados.
