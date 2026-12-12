# Protocolo e proveniência

A unidade de comparação é uma tarefa com a mesma precisão de entrada, as mesmas origens e os mesmos alvos para os cinco modelos. O controle principal é `sem_quantizacao`. As outras condições usam 64, 128 ou 256 níveis uniformes (`q64`, `q128` e `q256`). A quantização se aplica às entradas. Os alvos mantêm a precisão original.

| Tarefa | Histórico das redes | Horizontes cumulativos | Origens de teste por localidade |
|---|---:|---|---:|
| `hourly_72_extension` | 336 horas | 24, 48 e 72 horas | 363 |
| `daily_30` | 365 dias | 1, 3, 7, 14 e 30 dias | 337 |
| `monthly_1` | 12 meses | 1 mês | 12 |
| `monthly_6` | 12 meses | 1, 3 e 6 meses | 7 |

O primeiro passo da previsão de seis meses e a previsão do próximo mês pertencem a tarefas diferentes. A [configuração por tarefa](tarefas.json) registra datas, janelas, sementes, parâmetros treináveis e épocas escolhidas no controle. As redes recebem a GHI passada e o identificador da localidade.

## Seleção e teste

1. O treinamento inicial usa alvos até dezembro de 2022. Em 2023, a TimesNet escolhe as épocas pelo MAE macro em W/m², e o Transformer e a LSTM pelo MSE normalizado.
2. O ajuste final reinicia cada rede com a mesma semente e usa os dados até dezembro de 2023 pelo número escolhido de épocas. Os arquivos de [escala](escalas/) registram limites e número de observações por localidade. O fim exclusivo é 1º de janeiro de 2023 na seleção e 1º de janeiro de 2024 no reajuste.
3. Em 2024, pesos e escalas ficam fixos. A tarefa horária usa a semente 42. As demais usam a média das previsões das sementes 11, 23, 42, 67 e 89. Nenhuma previsão pode ser negativa. Para a tarefa horária, as previsões noturnas valem zero.
4. Para cada modelo, o MAE acumulado inclui todos os passos até o horizonte. A redução percentual é `100 × (1 − MAE do modelo / MAE do comparador)`. O [resumo](../resultados/resumo.md) distingue o segundo colocado da melhor referência determinística.

Resultados preliminares de 2024 influenciaram o ajuste da TimesNet. Os valores descrevem as configurações avaliadas em retrospecto. Sete origens por localidade limitam a interpretação do horizonte de seis meses.

A análise da Tabela 10 usa um protocolo anterior. Os históricos de cinco anos e de 21 anos e três meses têm o mesmo período de teste, de abril de 2019 a dezembro de 2022. Esse período integra o treinamento do estudo principal.

## Registros de origem

| Conteúdo | Registro preservado |
|---|---|
| Séries, dados externos e código científico | Cópias conferidas com o inventário de transferência do acervo de 12/11/2026. Os [43 módulos originais](../codigo_fonte/) mantêm as terminações de linha de origem. |
| Métricas da comparação | Auditoria de quantização de 29/09/2026, regime atual. O [índice](../dados/evidencias/origens.csv) vincula a cada combinação o arquivo que forneceu suas métricas locais. |
| Seleção dos cinco modelos | Revisão de 19/11/2026. Os dois CSVs em [resultados](../resultados/) reproduzem os arquivos `metricas_macro_cinco_modelos.csv` e `metricas_locais_cinco_modelos.csv` dessa revisão. |
| Contratos de treinamento | [24 hashes de origem](fontes_metodo.json), referentes a contratos e seleções das três redes em quatro tarefas. As chaves preservam os identificadores do acervo. [tarefas.json](tarefas.json) reúne os campos necessários para leitura, sem caminhos de máquina. Os contratos completos permanecem no acervo. |
| Normalização | As cinco cópias das escalas de cada par de tarefa e etapa eram idênticas. Conservou-se uma cópia por par, oito arquivos ao todo. |
| Manuscritos e gráficos | Revisão bilíngue de 12/12/2026, com fontes, gráficos e cinco PDFs de leitura. Os diagramas 2 e 3 são desenhados pelo LaTeX. |

O [manifesto SHA-256](../SHA256SUMS) cobre os arquivos de referência entregues, incluindo os dados, o protocolo, os CSVs de resultados, os PDFs e o código científico preservado. A verificação compara os arquivos com esse manifesto sem regravá-lo. Consulte o [guia de experimentos](../docs/experimentos.md) para distinguir o recálculo das referências da auditoria das redes.
