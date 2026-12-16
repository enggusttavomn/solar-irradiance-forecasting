"""Build the offline results page from the same metrics as the summary."""

from html import escape
from string import Template

from .audit import LOCALIDADES, RAIZ, VARIANTES, Dados, carregar
from .summary import _ENTRADAS, _NOMES, _TAREFAS, Resumo, _format_number, resumir

COLUNAS = ("TimesNet", "Transformer", "LSTM", "Persistencia", "Sazonal ingenuo")


def _linha(titulo: str, erros: list[float]) -> str:
    """Highlight the lowest error before rounding the values for display."""
    menor = min(erros)
    valores = [
        f"<td><strong>{_format_number(n)}</strong></td>"
        if n == menor else f"<td>{_format_number(n)}</td>"
        for n in erros
    ]
    return f'<tr><th scope="row">{escape(titulo)}</th>{"".join(valores)}</tr>'


def _tabela(dados: Dados, r: Resumo) -> str:
    """Show cumulative MAE at each site and the equally weighted mean across sites."""
    chave = (r.variante, r.tarefa, r.horizonte)
    nomes = "".join(f'<th scope="col">{_NOMES.get(m, m)}</th>' for m in COLUNAS)
    linhas = [
        _linha(local, [dados.locais[(*chave, m, local)].mae for m in COLUNAS])
        for local in LOCALIDADES
    ]
    media = _linha("Mean", [dados.macro[(*chave, m)].mae for m in COLUNAS])
    titulo = _TAREFAS[r.tarefa]
    return f"""
<details>
  <summary>MAE by site · {titulo}</summary>
  <div class="rolagem" tabindex="0" role="region" aria-label="Sites · {titulo}">
    <table>
      <caption>Cumulative MAE in W/m² · {_ENTRADAS[r.variante]} · {titulo}</caption>
      <thead><tr><th scope="col">Site</th>{nomes}</tr></thead>
      <tbody>{''.join(linhas)}</tbody>
      <tfoot>{media}</tfoot>
    </table>
  </div>
</details>"""


def _bloco(dados: Dados, grupo: list[Resumo]) -> str:
    """Group the four tasks under one common input precision for all five models."""
    linhas = []
    for r in grupo:
        mae = f"{r.lider_mae} · {_format_number(r.mae_lider_wm2)}"
        rmse = f"{r.lider_rmse} · {_format_number(r.rmse_lider_wm2)}"
        linhas.append(
            f'<tr><th scope="row">{_TAREFAS[r.tarefa]}</th>'
            f'<td class="{r.lider_mae}">{mae}</td>'
            f"<td>{r.segundo_mae} · {_format_number(r.mae_segundo_wm2)}</td>"
            f"<td>{_format_number(r.reducao_lider_vs_segundo_pct)}%</td>"
            f"<td>{r.vitorias_locais_timesnet_mae}/{len(LOCALIDADES)}</td>"
            f"<td>{rmse}</td></tr>"
        )
    return f"""
<section class="painel {grupo[0].variante}">
  <div class="rolagem" tabindex="0" role="region" aria-label="Results by task">
    <table>
      <caption>2024 test results · {_ENTRADAS[grupo[0].variante]}</caption>
      <thead><tr><th scope="col">Task</th><th scope="col">Lowest MAE</th>
      <th scope="col">Second-lowest MAE</th><th scope="col">Reduction</th>
      <th scope="col">TimesNet site wins</th><th scope="col">Lowest RMSE</th></tr></thead>
      <tbody>{''.join(linhas)}</tbody>
    </table>
  </div>
  <p class="nota">The percentage shows the reduction in MAE relative to the runner-up.
  TimesNet earns a site win when it has the lowest MAE among all five models at that site.</p>
{''.join(_tabela(dados, r) for r in grupo)}
</section>"""


def pagina(dados: Dados) -> str:
    """Build the offline results page from the same comparisons as the CSV report."""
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
    fonte = (RAIZ / "analysis/template.html").read_text("utf-8")
    return Template(fonte).substitute(
        regras="\n".join(regras), opcoes="\n".join(opcoes), blocos="\n".join(blocos)
    )


if __name__ == "__main__":
    (RAIZ / "index.html").write_text(pagina(carregar()), encoding="utf-8", newline="\n")
    print("Updated the offline results page in index.html.")
