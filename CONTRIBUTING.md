# Como revisar uma mudança

Faça as alterações em uma branch curta, com um objetivo por revisão. Indique o arquivo ou a tabela afetada, a razão da mudança e o resultado dos testes. Use caminhos relativos à raiz do projeto.

## Antes de enviar

Com Python 3.12, na raiz, execute

```sh
python -m unittest discover -s tests -v
python -m verificacao
python -m analise
git status --short
```

O [fluxo de integração contínua](.github/workflows/verificar.yml) repete a auditoria e os testes, compara os resumos e gera as figuras. Não há etapa de publicação.

- **Texto ou gráfico.** Confira os dois idiomas, os suplementos e o formato IEEE. Os guias de [compilação](artigos/README.md) e de [figuras](figuras/README.md) gravam as cópias em `build/`. Compare-as com os PDFs antes de atualizar as versões de leitura.
- **Análise.** Cubra a mudança com um caso em [tests/](tests/). Compare as saídas de `build/analise/` com [resultados](resultados/). Para atualizar a página de leitura a partir das métricas conferidas, execute `python -m analise.pagina`. O modelo visual está em [analise/modelo.html](analise/modelo.html).
- **Novo experimento.** Registre a origem dos dados, protocolo, corte temporal, dependências, dispositivo, sementes e métricas por localidade. Dê um identificador próprio à execução. Os programas científicos originais podem escrever em `resultados/`, por isso faça experimentos novos em uma cópia de trabalho separada.
- **Referências congeladas.** Investigue qualquer divergência no [manifesto](SHA256SUMS). Para substituir uma referência, documente a origem e o motivo, confira o arquivo e atualize apenas a linha correspondente. A contagem no teste de integridade e no README acompanha mudanças de escopo.

Antes de compartilhar, confira `git diff --cached --stat` e os arquivos incluídos. Mantenha fora do Git credenciais, ambientes virtuais, caminhos pessoais, caches e saídas temporárias. Preserve a autoria, os créditos das fontes e a separação entre o teste principal de 2024 e os resultados históricos.
