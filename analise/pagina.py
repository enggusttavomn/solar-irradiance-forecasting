"""Gera a página local de leitura com os mesmos valores do resumo."""

from html import escape
from string import Template

from .auditoria import LOCALIDADES, RAIZ, VARIANTES, Dados, carregar
from .resumo import _ENTRADAS, _NOMES, _TAREFAS, Resumo, _pt, resumir

COLUNAS = ("TimesNet", "Transformer", "LSTM", "Persistencia", "Sazonal ingenuo")


def _linha(titulo: str, erros: list[float]) -> str:
    menor = min(erros)
    valores = [
        f"<td><strong>{_pt(n)}</strong></td>" if n == menor else f"<td>{_pt(n)}</td>"
        for n in erros
    ]
    return f'<tr><th scope="row">{escape(titulo)}</th>{"".join(valores)}</tr>'


def _tabela(dados: Dados, r: Resumo) -> str:
    chave = (r.variante, r.tarefa, r.horizonte)
    nomes = "".join(f'<th scope="col">{_NOMES.get(m, m)}</th>' for m in COLUNAS)
    linhas = [
        _linha(local, [dados.locais[(*chave, m, local)].mae for m in COLUNAS])
        for local in LOCALIDADES
    ]
    media = _linha("Média", [dados.macro[(*chave, m)].mae for m in COLUNAS])
    titulo = _TAREFAS[r.tarefa]
    return f"""
<details>
  <summary>MAE por localidade · {titulo}</summary>
  <div class="rolagem" tabindex="0" role="region" aria-label="Localidades · {titulo}">
    <table>
      <caption>MAE cumulativo em W/m² · {_ENTRADAS[r.variante]} · {titulo}</caption>
      <thead><tr><th scope="col">Localidade</th>{nomes}</tr></thead>
      <tbody>{''.join(linhas)}</tbody>
      <tfoot>{media}</tfoot>
    </table>
  </div>
</details>"""


def _bloco(dados: Dados, grupo: list[Resumo]) -> str:
    linhas = []
    for r in grupo:
        mae = f"{r.lider_mae} · {_pt(r.mae_lider_wm2)}"
        rmse = f"{r.lider_rmse} · {_pt(r.rmse_lider_wm2)}"
        linhas.append(
            f'<tr><th scope="row">{_TAREFAS[r.tarefa]}</th>'
            f'<td class="{r.lider_mae}">{mae}</td>'
            f"<td>{r.segundo_mae} · {_pt(r.mae_segundo_wm2)}</td>"
            f"<td>{_pt(r.reducao_lider_vs_segundo_pct)}%</td>"
            f"<td>{r.vitorias_locais_timesnet_mae}/{len(LOCALIDADES)}</td>"
            f"<td>{rmse}</td></tr>"
        )
    return f"""
<section class="painel {grupo[0].variante}">
  <div class="rolagem" tabindex="0" role="region" aria-label="Resultados por tarefa">
    <table>
      <caption>Resultados de 2024 · {_ENTRADAS[grupo[0].variante]}</caption>
      <thead><tr><th scope="col">Tarefa</th><th scope="col">Menor MAE</th>
      <th scope="col">2º em MAE</th><th scope="col">Redução</th>
      <th scope="col">Vitórias da TimesNet</th><th scope="col">Menor RMSE</th></tr></thead>
      <tbody>{''.join(linhas)}</tbody>
    </table>
  </div>
  <p class="nota">A redução compara o menor MAE ao do segundo colocado. As vitórias
  contam em quantas localidades a TimesNet teve o menor MAE entre os cinco modelos.</p>
{''.join(_tabela(dados, r) for r in grupo)}
</section>"""


def pagina(dados: Dados) -> str:
    resumo = resumir(dados)
    opcoes, blocos, regras = [], [], []
    for i, variante in enumerate(VARIANTES):
        selecao = " checked" if i == 0 else ""
        opcoes.append(
            f'<input type="radio" name="entrada" id="{variante}"{selecao}>'
            f'<label for="{variante}">{_ENTRADAS[variante]}</label>'
        )
        blocos.append(_bloco(dados, [r for r in resumo if r.variante == variante]))
        regras.append(f"#{variante}:checked ~ .{variante} {{display:block}}")
    fonte = (RAIZ / "analise/modelo.html").read_text("utf-8")
    return Template(fonte).substitute(
        regras="\n".join(regras), opcoes="\n".join(opcoes), blocos="\n".join(blocos)
    )


if __name__ == "__main__":
    (RAIZ / "index.html").write_text(pagina(carregar()), encoding="utf-8", newline="\n")
    print("Página de leitura atualizada em index.html.")
