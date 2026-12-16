"""Rebuild the five-model comparison from the archived metric tables."""

from __future__ import annotations

import csv
import hashlib
import io
from collections.abc import Iterator
from pathlib import Path

from analysis import HORIZONTES, MODELOS, VARIANTES, Dados, validar

METRICAS = ("MAE_wm2", "MSE_w2m4", "RMSE_wm2", "nRMSE", "R2")


def ler(arquivo: Path) -> Iterator[dict[str, str]]:
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        yield from csv.DictReader(entrada, strict=True)


def _locais(pasta: Path) -> Iterator[dict[str, str]]:
    """Read the verified site metrics for each task, model and input precision."""
    vistos = set()
    for fonte in ler(pasta / "sources.csv"):
        tarefa, modelo, variante = fonte["tarefa"], fonte["modelo"], fonte["variante"]
        chave = (tarefa, modelo, variante)
        if chave in vistos:
            raise ValueError(f"Duplicate source for {chave}")
        vistos.add(chave)
        caminho = (pasta / fonte["arquivo"]).resolve()
        if not caminho.is_relative_to((pasta / "sites").resolve()):
            raise ValueError(f"Source outside the site metrics directory for {chave}")
        if hashlib.sha256(caminho.read_bytes()).hexdigest() != fonte["sha256"]:
            raise ValueError(f"Contents differ from the original file {caminho.name} for {chave}")
        for linha in ler(caminho):
            # Exclude validation rows, individual lead times and single ensemble members.
            if linha["particao"] not in ("teste", "teste_2024"):
                continue
            if linha.get("tipo_horizonte", "cumulativo") != "cumulativo":
                continue
            if linha.get("tipo_estimativa", "ensemble") != "ensemble":
                continue
            if (linha["tarefa"], linha["modelo"].removesuffix(" otimizada"),
                    linha.get("variante", variante)) != chave:
                raise ValueError(f"Source record does not match the index for {chave}")
            valores = {k: float(linha[k]) for k in METRICAS if k in linha}
            if "MSE_w2m4" not in valores:
                # Only the monthly TimesNet exports omit site MSE. Recover it from site RMSE.
                if modelo != "TimesNet" or not tarefa.startswith("monthly_"):
                    raise ValueError(f"Missing MSE for {chave}")
                valores["MSE_w2m4"] = valores["RMSE_wm2"] ** 2
            yield {
                "regime": "atual", "particao": "teste", "variante": variante,
                "tarefa": tarefa, "modelo": modelo, "horizonte": linha["horizonte"],
                "localidade": linha["localidade"], "tipo_horizonte": "cumulativo",
                **{k: str(valores[k]) for k in METRICAS}, "fonte": fonte["fonte"],
            }


def _csv(linhas: list[dict[str, str]]) -> bytes:
    # Preserve the UTF-8 byte order mark and CRLF line endings for bytewise comparison.
    saida = io.StringIO(newline="")
    escritor = csv.DictWriter(saida, fieldnames=list(linhas[0]), lineterminator="\r\n")
    escritor.writeheader()
    escritor.writerows(linhas)
    return saida.getvalue().encode("utf-8-sig")


def reconstruir(raiz: Path, destino: Path | None = None) -> Dados:
    """Validate the selected records and require a bytewise match with both published CSVs."""
    pasta = raiz / "data/evidence"
    macro = [
        r for r in ler(pasta / "macro_current.csv")
        if r["regime"] == "atual" and r["particao"] == "teste"
        and r["modelo"] in MODELOS and r["variante"] in VARIANTES
    ]
    locais = list(_locais(pasta))
    dados = validar(macro, locais)
    arquivos = {"macro_metrics.csv": _csv(macro), "site_metrics.csv": _csv(locais)}
    for nome, conteudo in arquivos.items():
        if conteudo != (raiz / "results" / nome).read_bytes():
            raise ValueError(f"The subset in {nome} differs from the source metrics")
    if destino is not None:
        destino.mkdir(parents=True, exist_ok=True)
        for nome, conteudo in arquivos.items():
            (destino / nome).write_bytes(conteudo)
    return dados


def historico(pasta: Path) -> dict[str, tuple[float, float, float]]:
    """Compare training histories for Table 10 separately from the main 2024 test."""
    tratamentos = (("short", "historico_curto_pareado"), ("long", "historico_1998_2022"))
    erros: dict[str, list[float]] = {t: [] for t in HORIZONTES}
    for nome, regime in tratamentos:
        vistas = set()
        for r in ler(pasta / f"macro_{nome}.csv"):
            if (r["regime"], r["particao"], r["variante"], r["modelo"]) != (
                regime, "teste", "sem_quantizacao", "TimesNet"
            ):
                continue
            tarefa = r["tarefa"]
            if int(r["horizonte"]) != HORIZONTES[tarefa][-1]:
                continue
            if tarefa in vistas:
                raise ValueError(f"Duplicate training history for {tarefa}")
            vistas.add(tarefa)
            erros[tarefa].append(float(r["MAE_wm2"]))
        if vistas != set(HORIZONTES):
            raise ValueError(f"Incomplete training history in {nome}")
    # A positive reduction means that the longer training history lowered MAE.
    return {t: (a, b, 100 * (1 - b / a)) for t, (a, b) in erros.items()}
