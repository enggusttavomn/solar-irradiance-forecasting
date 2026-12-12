"""Integridade temporal e identificação das séries usadas no estudo."""

import csv
import gzip
import hashlib
import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path

from analise import HORIZONTES, LOCALIDADES
from analise.auditoria import ORIGENS_POR_LOCAL

from .evidencias import ler

INICIO = date(2019, 1, 1)
FIM = date(2025, 1, 1)


def _ghi(valor: str, onde: str) -> None:
    numero = float(valor)
    if not math.isfinite(numero) or numero < 0:
        raise ValueError(f"GHI inválida em {onde}")


def _hash(arquivo: Path, esperado: str) -> None:
    if hashlib.sha256(arquivo.read_bytes()).hexdigest() != esperado:
        raise ValueError(f"Arquivo diferente do manifesto de coleta — {arquivo.name}")


def _diarias(pasta: Path) -> dict[str, str]:
    sites = {}
    for registro in ler(pasta / "manifesto_nsrdb.csv"):
        nome, site = registro["localidade"], registro["site_id_nsrdb"]
        if nome in sites or site in sites.values() or nome not in LOCALIDADES:
            raise ValueError(f"Localidade duplicada ou desconhecida — {nome}")
        sites[nome] = site
        arquivo = pasta / Path(registro["arquivo"]).name
        _hash(arquivo, registro["sha256"])
        proximo = INICIO
        for linha in ler(arquivo):
            if (linha["data"], linha["localidade"], linha["site_id_nsrdb"]) != (
                proximo.isoformat(), nome, site
            ):
                raise ValueError(f"Registro diário inesperado em {nome}, data esperada {proximo}")
            _ghi(linha["ghi"], nome)
            proximo += timedelta(days=1)
        if proximo != FIM or (FIM - INICIO).days != int(registro["registros"]):
            raise ValueError(f"Cobertura diária incorreta em {nome}")
    if set(sites) != set(LOCALIDADES):
        raise ValueError("Manifesto diário incompleto")
    return sites


def _ano_horario(arquivo: Path, ano: int, sites: dict[str, str]) -> int:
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
                raise ValueError(f"Colunas inválidas em {arquivo.name}, linha {linhas.line_num}")
            instante, site, ghi, nome = (linha[i] for i in indices)
            if sites.get(nome) != site:
                raise ValueError(f"Identificador NSRDB inesperado para {nome}")
            i = contagem[nome]
            if i >= n or horas[i] != instante:
                raise ValueError(f"Sequência horária inválida em {nome} na posição {i + 1} de {ano}")
            _ghi(ghi, instante)
            contagem[nome] += 1
    if any(total != n for total in contagem.values()):
        raise ValueError(f"Cobertura horária incompleta em {ano}")
    return sum(contagem.values())


def conferir_series(raiz: Path) -> tuple[int, int]:
    brutos = raiz / "dados/brutos"
    sites = _diarias(brutos / "localidades_ev")
    pasta = brutos / "localidades_ev_horario"
    manifesto = json.loads((pasta / "manifesto_horario.json").read_text("utf-8-sig"))
    anos = list(range(INICIO.year, FIM.year))
    if manifesto["anos"] != anos or manifesto["localidades"] != len(sites):
        raise ValueError("Cobertura incompatível no manifesto horário")
    total = 0
    for ano in anos:
        arquivo = pasta / f"nsrdb_ghi_horaria_{ano}.csv.gz"
        _hash(arquivo, manifesto["arquivos"][arquivo.name]["sha256"])
        total += _ano_horario(arquivo, ano, sites)
    return (FIM - INICIO).days * len(sites), total


def conferir_protocolo(raiz: Path) -> None:
    pasta = raiz / "protocolo"
    tarefas = json.loads((pasta / "tarefas.json").read_text("utf-8-sig"))
    if set(tarefas) != set(HORIZONTES):
        raise ValueError("Conjunto de tarefas incompatível")
    for tarefa, horizontes in HORIZONTES.items():
        config = tarefas[tarefa]
        if (tuple(config["horizontes"]) != horizontes or
                config["teste"]["origens_esperadas_por_localidade"] != ORIGENS_POR_LOCAL[tarefa]):
            raise ValueError(f"Horizontes ou número de origens incorretos em {tarefa}")
        for etapa, ano in (("ajuste", 2022), ("validacao", 2023), ("refit", 2023), ("teste", 2024)):
            if config[etapa]["fim_alvo"] != f"{ano}-12-31":
                raise ValueError(f"Data de corte incorreta em {tarefa}/{etapa}")
        for ajuste, ano in (("selecao", 2023), ("refit", 2024)):
            linhas = list(ler(pasta / "escalas" / tarefa / f"escalas_{ajuste}.csv"))
            if sorted(r["localidade"] for r in linhas) != sorted(LOCALIDADES):
                raise ValueError(f"Localidades incorretas nas escalas de {tarefa}/{ajuste}")
            dias = (date(ano, 1, 1) - INICIO).days
            esperado = {"hora": 24 * dias, "dia": dias, "mês": 12 * (ano - INICIO.year)}
            for r in linhas:
                fim = r.get("fim_exclusivo", r.get("fim_local_exclusivo"))
                n = r.get("N_observacoes") or r["N_horas_ajuste"]
                if (r["ajuste"] != ajuste or fim != f"{ano}-01-01T00:00:00"
                        or int(n) != esperado[config["unidade"]]):
                    raise ValueError(f"Janela de escala incorreta em {tarefa}/{ajuste}")
