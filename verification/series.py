"""Verify calendar coverage, NSRDB site identifiers and the timing of each evaluation."""

import csv
import gzip
import hashlib
import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path

from analysis import HORIZONTES, LOCALIDADES
from analysis.audit import ORIGENS_POR_LOCAL

from .evidence import ler

INICIO = date(2019, 1, 1)
FIM = date(2025, 1, 1)


def _ghi(valor: str, onde: str) -> None:
    """Require finite, nonnegative global horizontal irradiance (GHI)."""
    numero = float(valor)
    if not math.isfinite(numero) or numero < 0:
        raise ValueError(f"Invalid GHI at {onde}")


def _hash(arquivo: Path, esperado: str) -> None:
    if hashlib.sha256(arquivo.read_bytes()).hexdigest() != esperado:
        raise ValueError(f"File differs from the collection manifest — {arquivo.name}")


def _diarias(pasta: Path) -> dict[str, str]:
    """Verify daily coverage for 2019–2024 and map each site to its unique NSRDB identifier."""
    sites = {}
    for registro in ler(pasta / "nsrdb_manifest.csv"):
        nome, site = registro["localidade"], registro["site_id_nsrdb"]
        if nome in sites or site in sites.values() or nome not in LOCALIDADES:
            raise ValueError(f"Duplicate or unknown site — {nome}")
        sites[nome] = site
        arquivo = pasta / Path(registro["arquivo"]).name
        _hash(arquivo, registro["sha256"])
        proximo = INICIO
        for linha in ler(arquivo):
            if (linha["data"], linha["localidade"], linha["site_id_nsrdb"]) != (
                proximo.isoformat(), nome, site
            ):
                raise ValueError(f"Unexpected daily record at {nome} for expected date {proximo}")
            _ghi(linha["ghi"], nome)
            proximo += timedelta(days=1)
        if proximo != FIM or (FIM - INICIO).days != int(registro["registros"]):
            raise ValueError(f"Incorrect daily coverage at {nome}")
    if set(sites) != set(LOCALIDADES):
        raise ValueError("Incomplete daily manifest")
    return sites


def _ano_horario(arquivo: Path, ano: int, sites: dict[str, str]) -> int:
    """Require one observation per site for every UTC hour, including leap days."""
    inicio = datetime(ano, 1, 1)
    n = (datetime(ano + 1, 1, 1) - inicio).days * 24
    horas = [(inicio + timedelta(hours=i)).isoformat() + "Z" for i in range(n)]
    contagem = dict.fromkeys(sites, 0)
    with gzip.open(arquivo, "rt", encoding="utf-8-sig", newline="") as entrada:
        linhas = csv.reader(entrada, strict=True)
        cabecalho = next(linhas, [])
        indices = [cabecalho.index(c) for c in ("timestamp_utc", "site_id_nsrdb", "ghi", "localidade")]
        for linha in linhas:
            if len(linha) != len(cabecalho):
                raise ValueError(f"Invalid columns in {arquivo.name}, line {linhas.line_num}")
            instante, site, ghi, nome = (linha[i] for i in indices)
            if sites.get(nome) != site:
                raise ValueError(f"Unexpected NSRDB identifier for {nome}")
            i = contagem[nome]
            if i >= n or horas[i] != instante:
                raise ValueError(f"Invalid hourly sequence at {nome}, position {i + 1} in {ano}")
            _ghi(ghi, instante)
            contagem[nome] += 1
    if any(total != n for total in contagem.values()):
        raise ValueError(f"Incomplete hourly coverage in {ano}")
    return sum(contagem.values())


def conferir_series(raiz: Path) -> tuple[int, int]:
    """Check the original file hashes and return the daily and hourly record counts."""
    brutos = raiz / "data/raw"
    sites = _diarias(brutos / "ev_sites")
    pasta = brutos / "ev_sites_hourly"
    manifesto = json.loads((pasta / "hourly_manifest.json").read_text("utf-8-sig"))
    anos = list(range(INICIO.year, FIM.year))
    if manifesto["anos"] != anos or manifesto["localidades"] != len(sites):
        raise ValueError("Inconsistent coverage in the hourly manifest")
    total = 0
    for ano in anos:
        arquivo = pasta / f"nsrdb_ghi_hourly_{ano}.csv.gz"
        # The collection manifest retains the original Portuguese filenames.
        _hash(arquivo, manifesto["arquivos"][arquivo.name.replace("_hourly_", "_horaria_")]["sha256"])
        total += _ano_horario(arquivo, ano, sites)
    return (FIM - INICIO).days * len(sites), total


def conferir_protocolo(raiz: Path) -> None:
    """Check the horizons, forecast origins, split dates and scaling windows for each task."""
    pasta = raiz / "protocol"
    tarefas = json.loads((pasta / "tasks.json").read_text("utf-8-sig"))
    if set(tarefas) != set(HORIZONTES):
        raise ValueError("Unexpected set of forecast tasks")
    for tarefa, horizontes in HORIZONTES.items():
        config = tarefas[tarefa]
        if (tuple(config["horizontes"]) != horizontes or
                config["teste"]["origens_esperadas_por_localidade"] != ORIGENS_POR_LOCAL[tarefa]):
            raise ValueError(f"Incorrect horizons or forecast origin count for {tarefa}")
        for etapa, ano in (("ajuste", 2022), ("validacao", 2023), ("refit", 2023), ("teste", 2024)):
            if config[etapa]["fim_alvo"] != f"{ano}-12-31":
                raise ValueError(f"Incorrect cutoff date for {tarefa}/{etapa}")
        # Model selection uses scales fitted before the 2023 validation year.
        # The final refit may include 2023 but must stop before the 2024 test.
        for ajuste, ano in (("selecao", 2023), ("refit", 2024)):
            linhas = list(ler(pasta / "scales" / tarefa / ("selection_scales.csv" if ajuste == "selecao" else "refit_scales.csv")))
            if sorted(r["localidade"] for r in linhas) != sorted(LOCALIDADES):
                raise ValueError(f"Incorrect sites in the scaling records for {tarefa}/{ajuste}")
            dias = (date(ano, 1, 1) - INICIO).days
            esperado = {"hora": 24 * dias, "dia": dias, "mês": 12 * (ano - INICIO.year)}
            for r in linhas:
                fim = r.get("fim_exclusivo", r.get("fim_local_exclusivo"))
                n = r.get("N_observacoes") or r["N_horas_ajuste"]
                if (r["ajuste"] != ajuste or fim != f"{ano}-01-01T00:00:00"
                        or int(n) != esperado[config["unidade"]]):
                    raise ValueError(f"Incorrect scaling window for {tarefa}/{ajuste}")
