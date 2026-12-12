# Dados e dicionário de campos

A variável prevista é a irradiância global horizontal média (GHI), em W/m². Cada localidade identifica uma célula da grade da NSRDB próxima a uma fábrica. Os valores são estimativas por satélite. O estudo não dispõe de medições de sensores da fábrica, consumo elétrico ou geração fotovoltaica.

## Séries de entrada

| Pasta | Cobertura | Como ler |
|---|---|---|
| [Diárias](brutos/localidades_ev/) | 10 CSVs, 2.192 dias por localidade | `data` é o dia civil. `ghi` é a média diária de uma extração de 60 minutos. A média aritmética dos dias do mês produz a série mensal. |
| [Horárias](brutos/localidades_ev_horario/) | 6 CSVs compactados, 52.608 horas por localidade | `timestamp_utc` é a hora em UTC. `ghi` agrega duas observações de 30 minutos. A modelagem converte os horários usando o deslocamento fixo `timezone_nsrdb`. |

As duas extrações cobrem 2019–2024 e incluem 29 de fevereiro de 2020 e de 2024. Diferenças de resolução ou de versão do produto podem alterar as médias. Para refazer a tarefa diária, use a base diária original.

- `localidade` identifica a fábrica. `site_id_nsrdb` identifica a célula da grade. `lat_grade_nsrdb` e `lon_grade_nsrdb` indicam a posição da célula. As coordenadas da fábrica aparecem em `lat` e `lon` na base diária.
- Os manifestos [diário](brutos/localidades_ev/manifesto_nsrdb.csv) e [horário](brutos/localidades_ev_horario/manifesto_horario.json) registram a procedência e os hashes. Os CSVs usam vírgula como separador e ponto decimal. Leia com `encoding="utf-8-sig"` para aceitar arquivos com ou sem BOM.
- Fonte da GHI — [NSRDB, GOES Aggregated PSM v4](https://developer.nlr.gov/docs/solar/nsrdb/nsrdb-GOES-aggregated-v4-0-0-download/). Os campos `produto_dados`, `versao_dados` e `url_hdf5` ou `endpoint_api` registram os detalhes de cada extração.

## Contexto das localidades

| Arquivo | Uso |
|---|---|
| [Geografia](contexto/contexto_geografico.csv) | Dez coordenadas, fontes das empresas e dos [colaboradores do OpenStreetMap](https://www.openstreetmap.org/copyright), classes e confiança de Köppen–Geiger. |
| [Meteorologia](contexto/contexto_meteorologico_2024.csv) | 3.660 registros diários em hora solar local (LST). Precipitação, nebulosidade e irradiação ajudam a interpretar as diferenças entre localidades. As [respostas originais](externos/nasa_power/) vêm da [NASA POWER Daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/). |
| [Semana ilustrativa](contexto/contexto_temporal_baselines.csv) | 168 horas de 2 a 8 de agosto de 2024 na Hyundai Metaplant Georgia. Contém GHI, persistência e sazonal ingênuo anual antes e depois do pós-processamento. A Figura 7 usa esses dados no painel temporal. |

O mapa usa a [grade de 0,5° e a legenda](externos/koppen_geiger/Beck_KG_V1/) de [Beck et al. (2018)](https://doi.org/10.1038/sdata.2018.214). As classes de cada ponto foram extraídas das grades de 1 km. O CSV preserva valores, hashes e identificação dos pixels. Os dois rasters de 1 km ficaram fora do pacote. As classes e a meteorologia servem à interpretação posterior dos erros.

## Caminho das métricas até o artigo

1. [macro_atual.csv](evidencias/macro_atual.csv) mantém a auditoria mais ampla. Para reproduzir o artigo, selecione o regime `atual`, a partição `teste`, as quatro variantes comuns e os cinco modelos definidos em [auditoria.py](../analise/auditoria.py). Os modelos adicionais e a validação pertencem ao acervo histórico.
2. [origens.csv](evidencias/origens.csv) indexa os [80 CSVs locais](evidencias/locais/). A coluna `arquivo` é relativa a `dados/evidencias/`. A coluna `fonte` mantém o identificador histórico usado na tabela final. O SHA-256 permite verificar cada cópia.
3. [evidencias.py](../verificacao/evidencias.py) usa os horizontes cumulativos e seleciona a estimativa conjunta quando há linhas por semente. Somente nos arquivos mensais da TimesNet em que o MSE local foi omitido, calcula esse valor como RMSE² antes da agregação.
4. [Métricas locais](../resultados/metricas_locais.csv) e [médias macro](../resultados/metricas_macro.csv) preservam a precisão original. Há 12 horizontes distribuídos pelas quatro tarefas, quatro condições de entrada e cinco modelos. São 240 combinações e dez registros locais por combinação.
5. As auditorias [curta](evidencias/macro_curto.csv) e [longa](evidencias/macro_longo.csv) sustentam apenas a comparação retrospectiva da [Tabela 10](../artigos/pt/sections/07_historical_comparison.tex). O arquivo completo da NSRDB de 1998–2022 não integra este pacote.

### Campos das tabelas finais

| Campos | Interpretação |
|---|---|
| `variante`, `tarefa`, `horizonte`, `modelo` | Chave das médias. A tabela local acrescenta `localidade`. A unidade do horizonte depende da [tarefa](../protocolo/README.md). |
| `N_localidades`, `N_origens`, `N_pontos` | Totais da tabela macro. Cada origem contribui com todos os passos até o horizonte. Um alvo pode entrar em mais de uma janela. |
| `MAE_wm2`, `RMSE_wm2` | Erro absoluto médio e raiz do erro quadrático médio em W/m². |
| `MSE_w2m4` | Erro quadrático médio em (W/m²)². |
| `nRMSE`, `R2` | RMSE dividido pela média observada, em razão, e coeficiente de determinação. |

Primeiro calcula-se cada métrica por localidade. A média macro é a média aritmética dos dez valores daquela métrica. Para obter o RMSE macro, faça a média dos dez RMSEs locais. Consulte as [equações do artigo](../artigos/pt/sections/06_metrics.tex) e as [referências bibliográficas](../artigos/pt/references.bib).
