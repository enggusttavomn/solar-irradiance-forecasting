"""Confere os valores, as colunas e os destaques das tabelas 6 a 10 em PT e EN."""

import re
from collections.abc import Iterator
from pathlib import Path

from analise import HORIZONTES, VARIANTES, Dados
from analise.resumo import REFERENCIAS

from .evidencias import historico

_MODELOS = ("TimesNet", "Transformer", "LSTM", "Persistencia", "Sazonal ingenuo")
_NOMES = {
    "pt": {"Persistencia": "Persistência", "Sazonal ingenuo": "Sazonal ingênuo"},
    "en": {"Persistencia": "Persistence", "Sazonal ingenuo": r'Seasonal na\"ive'},
}
_TAREFAS = ("hourly_72_extension", "daily_30", "monthly_1", "monthly_6")
_HORIZONTES = {
    "pt": dict(zip(_TAREFAS, ("72 h", "30 dias", "1 mês", "6 meses"), strict=True)),
    "en": dict(zip(_TAREFAS, ("72 h", "30 d", "1 mo", "6 mo"), strict=True)),
}


def _numero(valor: float, idioma: str, casas: int) -> str:
    texto = f"{valor:.{casas}f}".replace("-", "$-$")
    return texto.replace(".", ",") if idioma == "pt" else texto


def _grupo(texto: str) -> str:
    return r"\multicolumn{3}{c}{" + texto + "}"


def _colunas(dados: Dados, idioma: str, variante: str, tarefa: str) -> dict[str, list[str]]:
    """Classifica antes de arredondar e usa o horizonte final de cada tarefa."""
    chave = (variante, tarefa, HORIZONTES[tarefa][-1])
    valores = {m: dados.macro[(*chave, m)] for m in _MODELOS}
    ordem = sorted(_MODELOS, key=lambda m: valores[m].mae)
    colunas = {}
    for modelo, metricas in valores.items():
        mae = _numero(metricas.mae, idioma, 4)
        if modelo == ordem[0]:
            mae = r"\textbf{" + mae + "}"
        elif variante == "sem_quantizacao" and modelo == ordem[1]:
            mae = r"\underline{" + mae + "}"
        colunas[modelo] = [mae, _numero(metricas.rmse, idioma, 4), _numero(metricas.r2, idioma, 4)]
    if variante == "sem_quantizacao":
        referencia = min(valores[m].mae for m in REFERENCIAS)
        reducao = 100 * (1 - valores["TimesNet"].mae / referencia)
        colunas["reducao"] = [_grupo(_numero(reducao, idioma, 2) + r"\%")]
    return colunas


def _atuais(dados: Dados, idioma: str, variante: str) -> Iterator[tuple[list[str], int]]:
    for a, b in (_TAREFAS[:2], _TAREFAS[2:]):
        yield ["", _grupo(_HORIZONTES[idioma][a]), _grupo(_HORIZONTES[idioma][b])], 0
        yield ["Modelo" if idioma == "pt" else "Model"] + ["MAE", "RMSE", "$R^2$"] * 2, 0
        esquerda = _colunas(dados, idioma, variante, a)
        direita = _colunas(dados, idioma, variante, b)
        for modelo in _MODELOS:
            nome = _NOMES[idioma].get(modelo, modelo)
            yield [nome, *esquerda[modelo], *direita[modelo]], 6
        if variante == "sem_quantizacao":
            nome = "Redução do MAE" if idioma == "pt" else "MAE reduction"
            yield [nome, *esquerda["reducao"], *direita["reducao"]], 2


def _pareada(
    pares: dict[str, tuple[float, float, float]], idioma: str
) -> Iterator[tuple[list[str], int]]:
    if idioma == "pt":
        yield ["Tarefa", "5 anos", "21 anos e 3 meses", r"Redução (\%)"], 0
    else:
        yield ["Task", "5 years", "21 years 3 months", r"Reduction (\%)"], 0
    for tarefa, nome in _HORIZONTES[idioma].items():
        yield [nome, *(_numero(x, idioma, 2) for x in pares[tarefa])], 3


def _tabelas(arquivo: Path, rotulos: list[str]) -> Iterator[str]:
    """Lê apenas os ambientes table das fontes, ignorando comentários LaTeX."""
    texto = re.sub(r"(?<!\\)%[^\n]*", "", arquivo.read_text(encoding="utf-8-sig"))
    blocos = re.findall(r"\\begin\{table\}(.*?)\\end\{table\}", texto, re.DOTALL)
    if len(blocos) != len(rotulos):
        raise ValueError(f"{arquivo.name} contém {len(blocos)} tabelas, esperadas {len(rotulos)}")
    for bloco, rotulo in zip(blocos, rotulos, strict=True):
        if re.findall(r"\\label\{tab:([^}]+)\}", bloco) != [rotulo]:
            raise ValueError(f"{arquivo.name} deveria conter a tabela {rotulo}")
        if rotulo.startswith("precision_"):
            niveis = rotulo.removeprefix("precision_q")
            if not re.search(rf"\b{niveis}\s+(níveis|levels)\b", bloco):
                raise ValueError(f"Legenda divergente na tabela {rotulo}")
        yield bloco


def _conferir(bloco: str, linhas: Iterator[tuple[list[str], int]], origem: str) -> int:
    # Cada linha das tabelas do artigo ocupa uma linha do fonte LaTeX.
    recebidas = [s.strip() for s in bloco.splitlines() if "&" in s]
    esperadas = list(linhas)
    if len(recebidas) != len(esperadas):
        raise ValueError(f"Quantidade de linhas incorreta em {origem}")
    total = 0
    for numero, (linha, (esperada, quantidade)) in enumerate(
        zip(recebidas, esperadas, strict=True), start=1
    ):
        celulas = [x.strip() for x in linha.removesuffix("\\\\").split("&")]
        if not linha.endswith("\\\\") or len(celulas) != len(esperada):
            raise ValueError(f"Linha {numero} malformada em {origem}")
        for coluna, (valor, alvo) in enumerate(zip(celulas, esperada, strict=True), start=1):
            if valor != alvo:
                raise ValueError(
                    f"{origem}, linha {numero}, coluna {coluna} — esperado {alvo}, obtido {valor}"
                )
        total += quantidade
    return total


def conferir_artigos(raiz: Path, dados: Dados) -> int:
    """Retorna a quantidade de valores conferidos, excluindo cabeçalhos."""
    pares = historico(raiz / "dados/evidencias")
    total = 0
    for idioma in ("pt", "en"):
        artigo = raiz / "artigos" / idioma
        tabelas = artigo / "tables"
        (controle,) = _tabelas(tabelas / "terminal_cinco_modelos.tex", ["terminal_five"])
        total += _conferir(
            controle, _atuais(dados, idioma, "sem_quantizacao"), f"{idioma} sem quantização"
        )
        rotulos = [f"precision_{v}" for v in VARIANTES[1:]]
        blocos = _tabelas(tabelas / "metricas_por_precisao.tex", rotulos)
        for variante, bloco in zip(VARIANTES[1:], blocos, strict=True):
            total += _conferir(bloco, _atuais(dados, idioma, variante), f"{idioma} {variante}")
        (tabela,) = _tabelas(artigo / "sections/07_historical_comparison.tex", ["history_pair"])
        total += _conferir(tabela, _pareada(pares, idioma), f"{idioma} histórico")
    return total
