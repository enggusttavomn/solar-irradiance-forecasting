"""Contrato das métricas cumulativas do teste retrospectivo de 2024."""

import csv
from collections.abc import Iterable, Mapping
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path
from typing import NamedTuple

MODELOS = ("TimesNet", "Persistencia", "Sazonal ingenuo", "Transformer", "LSTM")
VARIANTES = ("sem_quantizacao", "q64", "q128", "q256")
HORIZONTES = {
    "hourly_72_extension": (24, 48, 72),
    "daily_30": (1, 3, 7, 14, 30),
    "monthly_1": (1,),
    "monthly_6": (1, 3, 6),
}
ORIGENS_POR_LOCAL = {
    "hourly_72_extension": 363,
    "daily_30": 337,
    "monthly_1": 12,
    "monthly_6": 7,
}
LOCALIDADES = (
    "BMW San Luis Potosi",
    "BYD Camacari",
    "Ford Rouge Electric Vehicle Center",
    "GM Factory Zero",
    "Hyundai Metaplant Georgia",
    "Lucid AMP 1 Casa Grande",
    "Rivian Normal",
    "Tesla Fremont Factory",
    "Tesla Gigafactory Nevada",
    "Tesla Gigafactory Texas",
)
RAIZ = Path(__file__).resolve().parents[1]
_METRICAS = ("MAE_wm2", "MSE_w2m4", "RMSE_wm2", "nRMSE", "R2")
_COMUNS = {"tarefa", "horizonte", "variante", "modelo", "regime", "particao", *_METRICAS}
_MACRO = _COMUNS | {"N_localidades", "N_pontos", "N_origens"}
_LOCAIS = _COMUNS | {"localidade", "tipo_horizonte", "fonte"}

Linha = Mapping[str, str]
Chave = tuple[str, str, int, str]  # variante, tarefa, horizonte, modelo
ChaveLocal = tuple[str, str, int, str, str]  # mais a localidade


class Metricas(NamedTuple):
    mae: float
    mse: float
    rmse: float
    nrmse: float
    r2: float


class Dados(NamedTuple):
    macro: dict[Chave, Metricas]
    locais: dict[ChaveLocal, Metricas]


def _chave(linha: Linha, campos: set[str]) -> Chave:
    if linha.keys() != campos or any(not valor for valor in linha.values()):
        raise ValueError("campos ausentes, vazios ou excedentes")
    if linha["regime"] != "atual" or linha["particao"] != "teste":
        raise ValueError("esperado regime atual na partição de teste")
    variante, tarefa, modelo = linha["variante"], linha["tarefa"], linha["modelo"]
    horizonte = int(linha["horizonte"])
    if (
        variante not in VARIANTES
        or modelo not in MODELOS
        or horizonte not in HORIZONTES.get(tarefa, ())
    ):
        raise ValueError(f"combinação fora do protocolo {(variante, tarefa, horizonte, modelo)}")
    return variante, tarefa, horizonte, modelo


def _metricas(linha: Linha) -> Metricas:
    m = Metricas(*(float(linha[nome]) for nome in _METRICAS))
    if not all(map(isfinite, m)):
        raise ValueError("métrica não finita")
    # R² pode ser negativo e o nRMSE é uma razão, não uma porcentagem.
    if min(m.mae, m.mse, m.rmse, m.nrmse) < 0 or m.r2 > 1 or m.mae > m.rmse:
        raise ValueError("métrica fora do domínio")
    return m


def _conferir_contagens(linha: Linha, chave: Chave) -> None:
    _, tarefa, horizonte, _ = chave
    n = len(LOCALIDADES)
    origens = ORIGENS_POR_LOCAL[tarefa] * n
    esperado = {"N_localidades": n, "N_origens": origens, "N_pontos": horizonte * origens}
    for campo, valor in esperado.items():
        if int(linha[campo]) != valor:
            raise ValueError(f"{campo} deveria ser {valor} para {chave}")


def _conferir_local(linha: Linha, chave: Chave, m: Metricas) -> None:
    if linha["localidade"] not in LOCALIDADES or linha["tipo_horizonte"] != "cumulativo":
        raise ValueError("localidade desconhecida ou horizonte não cumulativo")
    if not isclose(m.rmse, sqrt(m.mse), rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError("RMSE local divergente da raiz do MSE")
    # O campo fonte identifica o arquivo histórico. Não é um caminho a abrir.
    variante, tarefa, _, modelo = chave
    grupo = "variantes" if modelo == "TimesNet" else modelo.lower().replace(" ", "_")
    if f"/{tarefa}/{grupo}/{variante}/" not in linha["fonte"]:
        raise ValueError(f"fonte incompatível com {chave}")


def validar(macro: Iterable[Linha], locais: Iterable[Linha]) -> Dados:
    """Valida duas sequências de registros CSV em memória sem modificar as entradas.

    Cada célula macro agrega dez localidades com o mesmo peso. A comparação
    usa as cinco métricas separadamente, inclusive para a média dos RMSEs.
    """
    medias: dict[Chave, Metricas] = {}
    pontos: dict[ChaveLocal, Metricas] = {}
    for numero, linha in enumerate(macro, start=2):
        try:
            chave = _chave(linha, _MACRO)
            if chave in medias:
                raise ValueError(f"chave duplicada {chave}")
            _conferir_contagens(linha, chave)
            medias[chave] = _metricas(linha)
        except ValueError as erro:
            raise ValueError(f"metricas_macro.csv, linha {numero} — {erro}") from erro

    for numero, linha in enumerate(locais, start=2):
        try:
            chave = _chave(linha, _LOCAIS)
            local = (*chave, linha["localidade"])
            if local in pontos:
                raise ValueError(f"chave duplicada {local}")
            valores = _metricas(linha)
            _conferir_local(linha, chave, valores)
            pontos[local] = valores
        except ValueError as erro:
            raise ValueError(f"metricas_locais.csv, linha {numero} — {erro}") from erro

    # Chaves válidas e únicas + cardinalidade total garantem a grade completa.
    esperadas = len(MODELOS) * len(VARIANTES) * sum(map(len, HORIZONTES.values()))
    if len(medias) != esperadas or len(pontos) != esperadas * len(LOCALIDADES):
        raise ValueError(
            f"grade incompleta com {len(medias)}/{esperadas} linhas macro e "
            f"{len(pontos)}/{esperadas * len(LOCALIDADES)} linhas locais"
        )
    for chave, publicado in medias.items():
        valores_locais = [pontos[(*chave, lugar)] for lugar in LOCALIDADES]
        for i, coluna in enumerate(_METRICAS):
            media = fsum(m[i] for m in valores_locais) / len(LOCALIDADES)
            if not isclose(media, publicado[i], rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"{coluna} divergente da média local para {chave}")
    return Dados(medias, pontos)


def _ler(arquivo: Path, campos: set[str]) -> Iterable[Linha]:
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        leitor = csv.DictReader(entrada, strict=True)
        nomes = leitor.fieldnames or []
        if len(nomes) != len(campos) or set(nomes) != campos:
            raise ValueError(f"cabeçalho inesperado em {arquivo.name}")
        yield from leitor


def carregar(pasta: Path = RAIZ / "resultados") -> Dados:
    """Lê e valida as duas tabelas de resultados do artigo."""
    return validar(
        _ler(pasta / "metricas_macro.csv", _MACRO),
        _ler(pasta / "metricas_locais.csv", _LOCAIS),
    )
