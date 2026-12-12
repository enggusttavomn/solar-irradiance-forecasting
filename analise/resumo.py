"""Comparações de MAE e RMSE por tarefa, no horizonte cumulativo final."""

import csv
from pathlib import Path
from typing import NamedTuple

from .auditoria import HORIZONTES, LOCALIDADES, MODELOS, VARIANTES, Dados

REFERENCIAS = ("Persistencia", "Sazonal ingenuo")
_TAREFAS = {
    "hourly_72_extension": "72 h",
    "daily_30": "30 dias",
    "monthly_1": "1 mês",
    "monthly_6": "6 meses",
}
_ENTRADAS = {
    "sem_quantizacao": "Sem quantização",
    "q64": "64 níveis",
    "q128": "128 níveis",
    "q256": "256 níveis",
}
_NOMES = {"Persistencia": "Persistência", "Sazonal ingenuo": "Sazonal ingênuo anual"}


class Resumo(NamedTuple):
    variante: str
    tarefa: str
    horizonte: int
    lider_mae: str
    mae_lider_wm2: float
    segundo_mae: str
    mae_segundo_wm2: float
    reducao_lider_vs_segundo_pct: float
    mae_timesnet_wm2: float
    referencia_mae: str
    mae_referencia_wm2: float
    reducao_timesnet_vs_referencia_pct: float
    vitorias_locais_timesnet_mae: int
    lider_rmse: str
    rmse_lider_wm2: float


def _ordem(erros: dict[str, float]) -> list[str]:
    # Não usar a ordem dos modelos para desempatar resultados.
    if len(set(erros.values())) != len(erros):
        raise ValueError(f"empate sem regra de classificação em {erros}")
    return sorted(erros, key=erros.__getitem__)


def _reducao(erro: float, comparador: float) -> float:
    if comparador == 0:
        raise ValueError("redução percentual indefinida para comparador com erro zero")
    return 100 * (1 - erro / comparador)


def _comparar(dados: Dados, variante: str, tarefa: str, horizonte: int) -> Resumo:
    chave = (variante, tarefa, horizonte)
    mae = {m: dados.macro[(*chave, m)].mae for m in MODELOS}
    rmse = {m: dados.macro[(*chave, m)].rmse for m in MODELOS}
    lider, segundo = _ordem(mae)[:2]
    referencia = min(REFERENCIAS, key=mae.__getitem__)
    lider_rmse = _ordem(rmse)[0]
    vitorias = 0
    for local in LOCALIDADES:
        erros = {m: dados.locais[(*chave, m, local)].mae for m in MODELOS}
        if _ordem(erros)[0] == "TimesNet":
            vitorias += 1

    return Resumo(
        variante=variante,
        tarefa=tarefa,
        horizonte=horizonte,
        lider_mae=lider,
        mae_lider_wm2=mae[lider],
        segundo_mae=segundo,
        mae_segundo_wm2=mae[segundo],
        reducao_lider_vs_segundo_pct=_reducao(mae[lider], mae[segundo]),
        mae_timesnet_wm2=mae["TimesNet"],
        referencia_mae=referencia,
        mae_referencia_wm2=mae[referencia],
        reducao_timesnet_vs_referencia_pct=_reducao(mae["TimesNet"], mae[referencia]),
        vitorias_locais_timesnet_mae=vitorias,
        lider_rmse=lider_rmse,
        rmse_lider_wm2=rmse[lider_rmse],
    )


def resumir(dados: Dados) -> list[Resumo]:
    """Compara os cinco modelos sob o mesmo tratamento de entrada, sem arredondar."""
    return [
        _comparar(dados, variante, tarefa, horizontes[-1])
        for variante in VARIANTES
        for tarefa, horizontes in HORIZONTES.items()
    ]


def _pt(numero: float) -> str:
    return f"{numero:.2f}".replace(".", ",")


def markdown(linhas: list[Resumo]) -> str:
    """Gera a versão legível das 16 comparações terminais."""
    texto = [
        "# Previsão de irradiância solar · teste de 2024",
        "",
        "Cada métrica inclui todos os passos da tarefa e dá o mesmo peso a cada uma "
        "das dez localidades. MAE e RMSE em W/m². Os cálculos usam os valores sem arredondamento.",
        "",
        "O ganho do líder compara seu MAE ao do segundo colocado. A outra redução compara "
        "a TimesNet à melhor das duas referências determinísticas pelo MAE médio. "
        "As vitórias contam as localidades em que a TimesNet teve o menor MAE dos cinco modelos.",
        "",
    ]
    for variante in VARIANTES:
        texto.extend(
            [
                f"## {_ENTRADAS[variante]}",
                "",
                "| Tarefa | Líder e MAE | Segundo e MAE | Ganho do líder | Referência | "
                "Redução da TimesNet | Vitórias da TimesNet | Líder e RMSE |",
                "|---|---|---|---:|---|---:|---:|---|",
            ]
        )
        for r in linhas:
            if r.variante != variante:
                continue
            texto.append(
                f"| {_TAREFAS[r.tarefa]} | {r.lider_mae} ({_pt(r.mae_lider_wm2)}) "
                f"| {r.segundo_mae} ({_pt(r.mae_segundo_wm2)}) "
                f"| {_pt(r.reducao_lider_vs_segundo_pct)}% | {_NOMES[r.referencia_mae]} "
                f"| {_pt(r.reducao_timesnet_vs_referencia_pct)}% "
                f"| {r.vitorias_locais_timesnet_mae}/{len(LOCALIDADES)} "
                f"| {r.lider_rmse} ({_pt(r.rmse_lider_wm2)}) |"
            )
        texto.append("")
    texto.append(
        "A tarefa de seis meses é exploratória, com sete origens de teste por localidade. "
        "Resultados preliminares de 2024 orientaram ajustes da TimesNet. Esta comparação "
        "retrospectiva descreve as configurações avaliadas e não isola o efeito da arquitetura."
    )
    return "\n".join(texto) + "\n"


def gravar(linhas: list[Resumo], pasta: Path) -> None:
    """Escreve apenas os dois relatórios derivados em UTF-8 com quebras LF."""
    pasta.mkdir(parents=True, exist_ok=True)
    with (pasta / "resumo.csv").open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(Resumo._fields)
        escritor.writerows(linhas)
    (pasta / "resumo.md").write_text(markdown(linhas), encoding="utf-8", newline="\n")
