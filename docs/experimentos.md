# Experimentos de previsão de irradiância solar

O [verificador](../codigo_fonte/verificar_referencias.py) reconstrói as previsões de
**persistência e sazonal ingênuo anual** a partir dos arquivos NSRDB de 2019 a 2024.
Ele compara as métricas com as [tabelas locais](../resultados/metricas_locais.csv)
e [macro](../resultados/metricas_macro.csv) do artigo. A execução usa CPU, dispensa
acesso à rede após a instalação e mantém intactos os dados e os resultados.

## Como conferir os resultados

Na raiz do repositório, use um ambiente virtual ativo com Python 3.12. A primeira
tarefa mensal serve como verificação rápida. O último comando abrange as quatro tarefas.

```sh
python -m pip install -r requirements/experimentos.txt
python -m codigo_fonte.verificar_referencias --tarefa monthly_1
python -m codigo_fonte.verificar_referencias
```

| Valor de `--tarefa` | Histórico das redes | Horizontes cumulativos | Origens por local em 2024 |
| --- | --- | --- | ---: |
| `hourly_72_extension` | 336 horas | 24, 48 e 72 horas | 363 |
| `daily_30` | 365 dias | 1, 3, 7, 14 e 30 dias | 337 |
| `monthly_1` | 12 meses | 1 mês | 12 |
| `monthly_6` | 12 meses | 1, 3 e 6 meses | 7 |

A execução completa confere **5.280 valores**. Os 12 horizontes, quatro condições de
entrada e duas referências produzem 96 combinações. Cada combinação tem dez linhas
locais e uma linha macro, com cinco métricas por linha. O verificador retorna código
de saída diferente de zero se faltar uma combinação, houver duplicatas ou surgir
uma diferença acima das tolerâncias absoluta e relativa de `1e-12` de `math.isclose`.

O teste local usou Windows, CPython 3.12.14 e PyTorch 2.6.0 para CPU. As
[dependências](../requirements/experimentos.txt) incluem bibliotecas importadas
por módulos compartilhados com outros experimentos, como PyTorch, scikit-learn e
XGBoost. As versões indicam o ambiente de verificação das referências. A instalação
do PyTorch pode variar conforme a plataforma.

## Dos dados às métricas

1. A [leitura horária](../codigo_fonte/coleta_e_preparacao/dados_horarios_nsrdb.py)
   usa [arquivos horários](../dados/brutos/localidades_ev_horario/). As
   [rotinas diárias e mensais](../codigo_fonte/experimentos/experimento_multirresolucao.py)
   usam a [base diária](../dados/brutos/localidades_ev/). Os dados climáticos externos
   entram apenas na interpretação dos resultados.
2. O código ajusta a escala de GHI por localidade com dados até 2023 para o teste
   de 2024. O controle `sem_quantizacao` preserva o histórico original das referências.
   Em `q64`, `q128` e `q256`, a [quantização](../codigo_fonte/experimentos/quantizacao_timesnet.py)
   limita a entrada normalizada a [0, 1] e arredonda para o nível uniforme mais
   próximo. Os alvos permanecem contínuos.
3. As [referências](../codigo_fonte/experimentos/quantizacao_referencias.py) usam
   apenas observações disponíveis na origem da previsão. A persistência repete as
   últimas 24 horas na tarefa horária e o último valor nas demais. O sazonal ingênuo
   busca a hora local, o dia ou o mês correspondente do ano anterior. Para 29 de
   fevereiro, usa 28 de fevereiro do ano anterior.
4. O pós-processamento elimina previsões negativas e zera as previsões horárias
   noturnas. Cada horizonte reúne todos os passos até o limite indicado. A média
   macro atribui o mesmo peso às dez localidades para cada indicador, inclusive o
   RMSE. Os indicadores são MAE, MSE, RMSE, nRMSE e R². O nRMSE divide o RMSE pela
   média observada e é expresso como razão.

## Onde localizar o código do artigo

Os 43 arquivos originais em [`codigo_fonte/`](../codigo_fonte/) incluem cinco
programas e os módulos locais dos quais dependem. A cópia foi conferida por SHA-256
com o inventário de transferência do acervo. O verificador é um módulo adicional.

| Programa original | Aplicação no artigo |
| --- | --- |
| [Referências estatísticas](../codigo_fonte/experimentos/experimento_quantizacao_estatisticos.py) | Persistência e sazonal ingênuo anual nas quatro tarefas |
| [TimesNet horária e diária](../codigo_fonte/experimentos/experimento_quantizacao_resolucoes.py) | Previsões de 72 horas e 30 dias |
| [TimesNet mensal](../codigo_fonte/experimentos/experimento_quantizacao_timesnet.py) | Previsões de um e seis meses |
| [Concorrentes](../codigo_fonte/experimentos/experimento_quantizacao_concorrentes.py) | LSTM, Transformer mensal, preparação das janelas e cálculo das métricas |
| [Atenção determinística](../codigo_fonte/experimentos/experimento_atencao_deterministica_v1.py) | Transformer nas tarefas horária e diária com CUDA |

As redes estão implementadas em
[`TimesNetHorario`](../codigo_fonte/modelos/timesnet_horario.py),
[`LSTMEncoderDireto`](../codigo_fonte/experimentos/experimento_horario_timesnet.py)
e [`TransformerDireto`](../codigo_fonte/modelos/modelos_baselines_adicionais.py).
Alguns módulos também contêm modelos de estudos anteriores. As tabelas do artigo
abrangem apenas as três redes e as duas referências acima.

## Limites da reprodução

O verificador recalcula as duas referências. Para as três redes, a
[auditoria das tabelas](../analise/) permite conferir a cobertura e as médias.
A revisão aqui descrita não envolveu retreino nem carregamento de pesos.

Os programas originais preservam as rotinas de escrita em `resultados/`. Algumas
etapas de treinamento dependem de CUDA, configurações selecionadas em buscas
anteriores, registros de execução e previsões intermediárias. Entre as pastas
históricas que os programas consultam estão `busca_timesnet_resolucoes_20260922`,
`busca_timesnet_mensal_20260920`, `avaliacao_multirresolucao_corrigida_v2` e
`avaliacao_baselines_revisao_20260912`. Esses artefatos ficam fora desta distribuição.
Para examinar as opções dos programas sem iniciar um experimento, use a opção
`--help` a partir da raiz.

```sh
python -m codigo_fonte.experimentos.experimento_quantizacao_concorrentes --help
```
