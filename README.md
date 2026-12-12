# Previsão multirresolução de irradiância solar (GHI)

[![CI](https://github.com/enggusttavomn/solar-irradiance-forecasting/actions/workflows/testes.yml/badge.svg)](https://github.com/enggusttavomn/solar-irradiance-forecasting/actions/workflows/testes.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Status: pesquisa acadêmica](https://img.shields.io/badge/status-pesquisa%20acad%C3%AAmica-5B5BD6)](#escopo-e-limitações)

Repositório de pesquisa para previsão de Irradiância Global Horizontal (GHI)
em dez localidades associadas a fábricas de veículos elétricos. O projeto
compara modelos de aprendizado de máquina e redes neurais em resoluções
horária, diária e mensal, com protocolo temporal reproduzível e artefatos de
auditoria.

**Repositório oficial:** <https://github.com/enggusttavomn/solar-irradiance-forecasting><br>
**Visibilidade:** público · **branch padrão:** `main`

## Iniciação científica · artigo e dados

O [projeto de iniciação científica](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic)
compara TimesNet, Transformer, LSTM, persistência e sazonal ingênuo anual em
dez localidades. A branch `ic` reúne os dados, o código, as métricas, os testes e
as versões em português e inglês do artigo.

| Para revisar | Acesso direto |
|---|---|
| Artigo | [Português](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/artigos/pdf/artigo_pt.pdf) · [English](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/artigos/pdf/artigo_en.pdf) |
| Resultados | [16 comparações](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/resultados/resumo.md) · [Protocolo](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic/protocolo) · [Dados](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic/dados) |
| Reprodução | [Instruções e testes](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic#como-verificar-o-artigo) · [Código dos experimentos](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/docs/experimentos.md) |

Para explorar as tabelas por localidade sem instalar programas,
[baixe o ZIP do IC](https://github.com/enggusttavomn/solar-irradiance-forecasting/archive/refs/heads/ic.zip),
extraia a pasta completa e abra `index.html` no navegador.

## TCC e estudos anteriores

O restante desta página descreve os experimentos da branch `main`. A seleção
de modelos e os protocolos do TCC diferem dos usados no artigo do IC.

> Os dados da NSRDB são estimativas modeladas, não medições realizadas nas
> fábricas. Os resultados são retrospectivos e não constituem uma previsão
> solar operacional.

## Visão geral

O estudo avalia quatro tarefas alinhadas por origem temporal:

| Resolução | Horizonte | Papel no estudo |
|---|---:|---|
| Horária | até 72 h | extensão com uma semente (`42`) |
| Diária | até 30 dias | avaliação principal com cinco sementes |
| Mensal | 1 mês | avaliação principal com cinco sementes |
| Mensal | até 6 meses | análise exploratória com cinco sementes |

Os modelos comparados incluem TimesNet, DilatedRNN, LSTM, XGBoost,
persistência, sazonal ingênuo e climatologia. O protocolo usa divisões
temporais, ajuste sem acesso aos alvos de teste e métricas calculadas por
localidade antes da agregação macro.

Os resultados apresentados, as ressalvas estatísticas e a proveniência estão no
[manuscrito unificado](artigos/revista_unificado/README.md). A fonte atual é o
arquivo local `resultados/avaliacao_multirresolucao_corrigida_v2/`, descrito no
[índice de resultados](resultados/README.md). O pacote completo de previsões
não integra o snapshot público; um clone do repositório, por si só, não permite
recalcular as métricas do artigo a partir das previsões individuais. Não copie
números de diretórios históricos para artigos ou apresentações.

## Revisão rápida do projeto

| O que revisar | Caminho |
|---|---|
| Implementação dos modelos | [codigo_fonte/modelos/](codigo_fonte/modelos/) |
| Protocolo e execução dos experimentos | [codigo_fonte/experimentos/](codigo_fonte/experimentos/) |
| Testes e critérios de validação | [testes/](testes/) |
| Contexto e resultados documentados | [artigos/revista_unificado/README.md](artigos/revista_unificado/README.md) |

É possível ler o código, os testes e os manuscritos no GitHub. O pacote
completo de previsões da avaliação atual permanece local, conforme detalhado
abaixo; o clone público não permite recalcular todas as métricas do artigo.

## Comece por aqui

Abra o [mapa do projeto](MAPA_DO_PROJETO.md) ou o
[panorama visual](resultados/relatorios/panorama_projeto_ghi.html).

| Objetivo | Caminho |
|---|---|
| Ler o manuscrito principal | [`artigos/revista_unificado/`](artigos/revista_unificado/) |
| Encontrar código ou executar uma tarefa | [`codigo_fonte/`](codigo_fonte/) e [catálogo de comandos](codigo_fonte/COMANDOS.md) |
| Consultar dados de entrada | [`dados/`](dados/) |
| Conferir experimentos, métricas e modelos treinados | [`resultados/`](resultados/) |
| Ler análises ou consultar painéis | [`resultados/relatorios/`](resultados/relatorios/) |
| Abrir PDFs exportados | [`resultados/pdf/`](resultados/pdf/) |
| Consultar instruções e materiais do TCC | [`documentacao/`](documentacao/) |
| Entender onde salvar um arquivo | [Guia da estrutura](documentacao/estrutura_do_projeto.md) |

## Estrutura do repositório

```text
.
├── codigo_fonte/                 todo o código e os comandos por tarefa
│   ├── coleta_e_preparacao/      coleta, limpeza e montagem de bases
│   ├── modelos/                 implementações dos modelos de previsão
│   ├── experimentos/            treinamento, avaliação, otimização e quantização
│   ├── analises_e_relatorios/   métricas, auditorias, gráficos e PDFs
│   ├── acompanhamento/         filas, processos, painéis e retomadas
│   ├── publicacoes/            artigos, apresentações e sincronização
│   └── utilitarios/            configurações e funções comuns
├── dados/                        entradas brutas, externas e preparadas
├── resultados/                   tudo o que as execuções produzem
│   ├── <experimento>/           previsões, métricas e manifestos
│   ├── modelos/                 modelos treinados preservados
│   ├── relatorios/              análises, auditorias e painéis
│   └── pdf/                     PDFs exportados
├── artigos/                      manuscritos, figuras e templates LaTeX
├── documentacao/                 guias, plano, referências e entregas
├── testes/                       testes científicos e operacionais
└── tmp/                          trabalho provisório e recuperação local
```

O código da mesma tarefa fica junto em `codigo_fonte/`, incluindo funções e
comandos. Arquivos gerados ficam em `resultados/`. Instruções e protocolos
ficam em `documentacao/`; materiais de publicação ficam em `artigos/`.
Configurações, dependências, metadados e o atalho do painel permanecem na raiz.

A [reorganização](documentacao/organizacao/reorganizacao_codigo_20261027.json)
registra os caminhos anteriores. Um ZIP preserva as fontes originais usadas
pelas auditorias históricas, sem manter implementações duplicadas na árvore
ativa. Os manifestos anteriores continuam registrando a execução da época.

## Instalação

O ambiente de referência usa **CPython 3.12**. A instalação completa inclui
bibliotecas pesadas de aprendizado profundo e foi validada para CPU.

```bash
git clone https://github.com/enggusttavomn/solar-irradiance-forecasting.git
cd solar-irradiance-forecasting
python -m venv .venv
```

Ative o ambiente:

```bash
# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Instale as dependências e valide o checkout:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -q
```

Para executar somente a suíte usada na integração contínua, pode-se instalar o
conjunto menor:

```bash
python -m pip install -r requirements-test.txt
python -m pytest -q
```

## Uso

Execute os módulos a partir da raiz. Consulte a ajuda antes de iniciar
avaliações longas:

```bash
python -m codigo_fonte.experimentos.experimento_multirresolucao --help
python -m codigo_fonte.experimentos.experimento_mensal_canonico --help
python -m codigo_fonte.publicacoes.gerar_artefatos_artigo_unificado --help
python -m codigo_fonte.experimentos.rodar_quantizacao_todos_modelos --help
python -m codigo_fonte.analises_e_relatorios.auditar_quantizacao_todos_modelos --help
python -m codigo_fonte.acompanhamento.painel_progresso_quantizacao --help
```

O [catálogo](codigo_fonte/COMANDOS.md) reúne os demais comandos.
No Windows, o atalho `Abrir painel de progresso.cmd` inicia o painel local.
Sua implementação está em `codigo_fonte/acompanhamento/abrir_painel_progresso.ps1`.
A interface está em
[`resultados/relatorios/painel_treinamentos.html`](resultados/relatorios/painel_treinamentos.html).
Consulte o [índice de relatórios](resultados/relatorios/README.md) para distinguir
os painéis e as evidências de cada execução.

### Coleta opcional de dados

O repositório contém dados e artefatos de diferentes etapas do estudo, mas o
pacote completo da avaliação atual do artigo unificado permanece local.
Reproduzir suas métricas a partir das previsões individuais requer acesso ao
arquivo `resultados/avaliacao_multirresolucao_corrigida_v2/` identificado no
suplemento. Uma nova coleta não substitui o arquivo original, pois revisões
dos produtos podem alterar os dados.

Para uma nova coleta, copie `.env.example` para `.env`, configure
`NREL_API_KEY` e `NREL_EMAIL` e mantenha o arquivo `.env` somente na máquina
local.

## Reprodutibilidade e governança dos resultados

- `resultados/avaliacao_multirresolucao_corrigida_v2/` é a fonte atual local
  das quatro tarefas do artigo unificado; o pacote completo não está versionado.
- `resultados/avaliacao_multirresolucao/` preserva a avaliação multirresolução
  anterior e não fornece os números do manuscrito atual.
- `resultados/avaliacao_mensal_canonica/` preserva a avaliação mensal
  canônica anterior e seus manifestos.
- Outros diretórios de correção, legado, `smoke` ou `validacao` servem para
  rastreabilidade e não são fonte automática de conclusões. A fonte atual deve
  ser identificada explicitamente no manuscrito e no índice de resultados.
- Configurações, sementes, hashes SHA-256 e status de execução acompanham os
  artefatos científicos relevantes.
- O modo `smoke` verifica apenas o fluxo de software; ele não produz evidência
  científica publicável.

## Qualidade de software

A suíte automatizada cobre preparação dos dados, baselines, modelos, métricas,
reprodutibilidade, geração de figuras, integridade dos manuscritos e contratos
da estrutura pública. O comando padrão descobre todos os testes em `testes/`, incluindo
os testes operacionais. Pull requests executam a CI em Python 3.12.

Antes de contribuir, leia [`CONTRIBUTING.md`](.github/CONTRIBUTING.md). Falhas de
segurança devem seguir [`SECURITY.md`](.github/SECURITY.md).

## Escopo e limitações

- As dez localidades não formam uma amostra aleatória de todos os climas.
- A NSRDB fornece irradiância modelada; não há sensores de solo nas fábricas.
- O repositório não contém dados de carga, produção industrial ou geração
  fotovoltaica das empresas citadas.
- Horizontes sobrepostos reduzem a independência entre observações; as
  comparações devem ser interpretadas com essa ressalva.
- A extensão horária usa uma única semente e não estima variabilidade entre
  inicializações.
- Resultados históricos descrevem o recorte avaliado e não estabelecem
  superioridade universal de uma arquitetura.

## Citação

Use os metadados de [`CITATION.cff`](CITATION.cff). O GitHub também oferece a
opção **Cite this repository** na página do projeto.

## Licenciamento

Este repositório ainda não declara uma licença de reutilização. A visibilidade
pública permite consulta e colaboração pelo GitHub, mas não concede
automaticamente permissão para redistribuir código, dados ou manuscritos.
Consulte os autores antes de reutilizar o material até que um arquivo
`LICENSE` seja definido.
