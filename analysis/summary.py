"""Compare cumulative MAE and RMSE at the final horizon of each task."""

import csv
from pathlib import Path
from typing import NamedTuple

from .audit import HORIZONTES, LOCALIDADES, MODELOS, VARIANTES, Dados

REFERENCIAS = ("Persistencia", "Sazonal ingenuo")
_TAREFAS = {
    "hourly_72_extension": "72 hours",
    "daily_30": "30 days",
    "monthly_1": "1 month",
    "monthly_6": "6 months",
}
_ENTRADAS = {
    "sem_quantizacao": "Unquantized",
    "q64": "64 levels",
    "q128": "128 levels",
    "q256": "256 levels",
}
_NOMES = {"Persistencia": "Persistence", "Sazonal ingenuo": "Annual seasonal naïve"}


class Resumo(NamedTuple):
    """Collect rankings and relative error reductions for one task and input precision."""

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
    # Model order must never break a tie.
    if len(set(erros.values())) != len(erros):
        raise ValueError(f"No tie-breaking rule is defined for {erros}")
    return sorted(erros, key=erros.__getitem__)


def _reducao(erro: float, comparador: float) -> float:
    """Return the percentage reduction in error relative to the comparator."""
    if comparador == 0:
        raise ValueError("Percentage reduction is undefined when the comparator has zero error")
    return 100 * (1 - erro / comparador)


def _comparar(dados: Dados, variante: str, tarefa: str, horizonte: int) -> Resumo:
    """Rank models separately by MAE and RMSE, then count sites where TimesNet leads by MAE."""
    chave = (variante, tarefa, horizonte)
    mae = {m: dados.macro[(*chave, m)].mae for m in MODELOS}
    rmse = {m: dados.macro[(*chave, m)].rmse for m in MODELOS}
    lider, segundo = _ordem(mae)[:2]
    # The strongest deterministic baseline can differ from the overall runner-up.
    referencia = min(REFERENCIAS, key=mae.__getitem__)
    lider_rmse = _ordem(rmse)[0]
    # A model can lead on average without winning at every site.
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
    """Compare all five models at the same input precision using unrounded values."""
    return [
        _comparar(dados, variante, tarefa, horizontes[-1])
        for variante in VARIANTES
        for tarefa, horizontes in HORIZONTES.items()
    ]


def _format_number(numero: float) -> str:
    return f"{numero:.2f}"


def markdown(linhas: list[Resumo]) -> str:
    """Render all 16 comparisons at their final horizons."""
    texto = [
        "# Solar irradiance forecasting · 2024 test results",
        "",
        "Mean absolute error (MAE) and root mean squared error (RMSE) include all forecast "
        "steps for each task. Both metrics are in W/m² and give equal weight to each of the "
        "ten sites. All calculations use unrounded values.",
        "",
        "The first percentage compares the lowest MAE with the second-lowest MAE. "
        "The second shows the reduction in MAE for TimesNet relative to the deterministic "
        "baseline with the lower average MAE. TimesNet earns a site win when it achieves "
        "the lowest MAE among all five models at that site.",
        "",
    ]
    for variante in VARIANTES:
        texto.extend(
            [
                f"## {_ENTRADAS[variante]}",
                "",
                "| Task | Lowest MAE | Second-lowest MAE | Reduction vs. second place | "
                "Best baseline | TimesNet reduction vs. baseline | TimesNet site wins | "
                "Lowest RMSE |",
                "|---|---|---|---:|---|---:|---:|---|",
            ]
        )
        for r in linhas:
            if r.variante != variante:
                continue
            texto.append(
                f"| {_TAREFAS[r.tarefa]} | {r.lider_mae} ({_format_number(r.mae_lider_wm2)}) "
                f"| {r.segundo_mae} ({_format_number(r.mae_segundo_wm2)}) "
                f"| {_format_number(r.reducao_lider_vs_segundo_pct)}% | {_NOMES[r.referencia_mae]} "
                f"| {_format_number(r.reducao_timesnet_vs_referencia_pct)}% "
                f"| {r.vitorias_locais_timesnet_mae}/{len(LOCALIDADES)} "
                f"| {r.lider_rmse} ({_format_number(r.rmse_lider_wm2)}) |"
            )
        texto.append("")
    texto.append(
        "The six-month task is exploratory, with seven forecast origins per site in the test "
        "set. Preliminary 2024 results informed further tuning of TimesNet. This retrospective "
        "comparison describes the configurations tested and cannot isolate the effect of "
        "model architecture."
    )
    return "\n".join(texto) + "\n"


def gravar(linhas: list[Resumo], pasta: Path) -> None:
    """Write the two derived reports in UTF-8 with LF line endings."""
    pasta.mkdir(parents=True, exist_ok=True)
    with (pasta / "summary.csv").open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(Resumo._fields)
        escritor.writerows(linhas)
    (pasta / "summary.md").write_text(markdown(linhas), encoding="utf-8", newline="\n")
