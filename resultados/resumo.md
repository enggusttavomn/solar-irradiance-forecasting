# Previsão de irradiância solar · teste de 2024

Cada métrica inclui todos os passos da tarefa e dá o mesmo peso a cada uma das dez localidades. MAE e RMSE em W/m². Os cálculos usam os valores sem arredondamento.

O ganho do líder compara seu MAE ao do segundo colocado. A outra redução compara a TimesNet à melhor das duas referências determinísticas pelo MAE médio. As vitórias contam as localidades em que a TimesNet teve o menor MAE dos cinco modelos.

## Sem quantização

| Tarefa | Líder e MAE | Segundo e MAE | Ganho do líder | Referência | Redução da TimesNet | Vitórias da TimesNet | Líder e RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 h | TimesNet (47,91) | Transformer (53,21) | 9,95% | Persistência | 17,54% | 10/10 | TimesNet (102,98) |
| 30 dias | TimesNet (42,17) | Transformer (43,88) | 3,90% | Sazonal ingênuo anual | 28,25% | 9/10 | Transformer (55,12) |
| 1 mês | Transformer (13,12) | TimesNet (13,86) | 5,32% | Sazonal ingênuo anual | 18,22% | 2/10 | Transformer (16,50) |
| 6 meses | TimesNet (14,20) | Transformer (14,43) | 1,61% | Sazonal ingênuo anual | 21,13% | 3/10 | Transformer (17,69) |

## 64 níveis

| Tarefa | Líder e MAE | Segundo e MAE | Ganho do líder | Referência | Redução da TimesNet | Vitórias da TimesNet | Líder e RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 h | TimesNet (47,93) | Transformer (53,21) | 9,93% | Persistência | 17,78% | 10/10 | TimesNet (102,91) |
| 30 dias | TimesNet (42,17) | Transformer (43,88) | 3,90% | Sazonal ingênuo anual | 28,35% | 9/10 | Transformer (55,12) |
| 1 mês | Transformer (13,04) | TimesNet (13,79) | 5,44% | Sazonal ingênuo anual | 18,14% | 2/10 | Transformer (16,32) |
| 6 meses | TimesNet (14,08) | Transformer (14,40) | 2,23% | Sazonal ingênuo anual | 21,27% | 3/10 | Transformer (17,62) |

## 128 níveis

| Tarefa | Líder e MAE | Segundo e MAE | Ganho do líder | Referência | Redução da TimesNet | Vitórias da TimesNet | Líder e RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 h | TimesNet (47,90) | Transformer (53,22) | 9,98% | Persistência | 17,62% | 10/10 | TimesNet (103,01) |
| 30 dias | TimesNet (42,17) | Transformer (43,88) | 3,90% | Sazonal ingênuo anual | 28,26% | 9/10 | Transformer (55,12) |
| 1 mês | Transformer (13,15) | TimesNet (13,94) | 5,72% | Sazonal ingênuo anual | 17,98% | 2/10 | Transformer (16,53) |
| 6 meses | TimesNet (14,22) | Transformer (14,49) | 1,86% | Sazonal ingênuo anual | 21,26% | 3/10 | Transformer (17,73) |

## 256 níveis

| Tarefa | Líder e MAE | Segundo e MAE | Ganho do líder | Referência | Redução da TimesNet | Vitórias da TimesNet | Líder e RMSE |
|---|---|---|---:|---|---:|---:|---|
| 72 h | TimesNet (47,92) | LSTM (53,18) | 9,90% | Persistência | 17,55% | 10/10 | TimesNet (102,91) |
| 30 dias | TimesNet (42,17) | Transformer (43,89) | 3,90% | Sazonal ingênuo anual | 28,26% | 9/10 | Transformer (55,12) |
| 1 mês | Transformer (13,10) | TimesNet (13,92) | 5,87% | Sazonal ingênuo anual | 17,97% | 2/10 | Transformer (16,45) |
| 6 meses | TimesNet (14,21) | Transformer (14,43) | 1,58% | Sazonal ingênuo anual | 21,20% | 3/10 | Transformer (17,67) |

A tarefa de seis meses é exploratória, com sete origens de teste por localidade. Resultados preliminares de 2024 orientaram ajustes da TimesNet. Esta comparação retrospectiva descreve as configurações avaliadas e não isola o efeito da arquitetura.
