# Figuras do artigo

A partir da raiz do repositório, com o ambiente Python 3.12 ativo, execute

```sh
python -m pip install -r requirements/figuras.txt
python -m figuras
```

O comando lê as [métricas validadas](../analise/auditoria.py) e os arquivos de
[contexto](../dados/contexto/). Após a instalação, roda sem internet, GPU ou
acesso a uma API. Os seis PDFs por idioma são gravados em
`build/figuras/pt/` e `build/figuras/en/`. Novas execuções substituem apenas
essas cópias. Os gráficos incluídos nos manuscritos ficam em
[português](../artigos/pt/figures/) e [inglês](../artigos/en/figures/).

| Figura | Código | O que conferir |
|---|---|---|
| 1 | [mapa.py](mapa.py) | Coordenadas e classes por localidade do CSV geográfico. A grade de 0,5° de Beck et al. compõe o fundo. As classes de 1 km já estão registradas no CSV. |
| 2 e 3 | [Fluxograma](../artigos/pt/figures/pipeline.tex) e [protocolo](../artigos/pt/figures/temporal_protocol.tex) | Os próprios manuscritos desenham esses diagramas em preto e branco com TikZ na compilação LaTeX. |
| 4 | [comparacoes.py](comparacoes.py) | MAE cumulativo sem quantização. A previsão do mês seguinte é uma tarefa separada. |
| 5 | [comparacoes.py](comparacoes.py) | Em cada localidade, MAE da referência determinística menos MAE da TimesNet. A referência é a de menor MAE médio naquela tarefa, comum às dez localidades. |
| 6 | [comparacoes.py](comparacoes.py) | MAE do melhor concorrente menos MAE da TimesNet, com o mesmo tratamento de entrada para os cinco modelos em cada painel. |
| 7 | [semana.py](semana.py) | No painel superior, 168 horas de GHI e as duas referências determinísticas. No inferior, o MAE dos cinco modelos nas 363 origens de 2024 na Hyundai Metaplant Georgia. |
| S1 | [ranking.py](ranking.py) | Classificação por MAE cumulativo sem quantização, com cinco modelos e doze horizontes. |

As cores e os marcadores ficam em [estilo.py](estilo.py). Os limites dos eixos
acompanham os dados do artigo. Caso uma nova série ultrapasse as escalas das
figuras 4 ou 7, o programa solicita uma revisão em vez de recortar os pontos.

Para comparar uma reprodução em outro sistema, confira as escalas, os valores
e os rótulos com os PDFs dos manuscritos. Bibliotecas gráficas e fontes podem
alterar a codificação binária de um PDF mesmo quando a leitura é a mesma.
