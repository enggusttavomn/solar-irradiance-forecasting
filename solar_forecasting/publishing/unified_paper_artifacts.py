"""Generate traceable tables and figures for the unified paper.

Accept only completed publication runs. Verify the task contract and all file hashes
listed in the manifest, then recompute summaries from the primary CSVs. Exclude smoke
tests and incomplete runs.

Use NASA POWER data only after forecasts are available. Classify adverse weather using
precipitation and cloud cover independently of observed or predicted GHI.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import time
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator, Mapping, Sequence

import matplotlib

matplotlib.use("Agg", force=True)
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from solar_forecasting.utils.sharded_artifacts import ArtefatoFragmentadoError, materializar_arquivo_fragmentado


SEMENTES_CANONICAS = (11, 23, 42, 67, 89)
TAREFA_HORARIA = "hourly_72_extension"
MODELOS_APRENDIDOS = {"XGBoost", "LSTM", "TimesNet", "DilatedRNN"}
MODELOS_COMPARADOS = ("TimesNet", "DilatedRNN")
TOLERANCIA_EMPATE_WM2 = 1e-12
RAIZ_PROJETO = Path(__file__).resolve().parents[2]

ARQUIVOS_COMUNS_OBRIGATORIOS = {
    "status_execucao.json",
    "contrato_execucao.json",
    "metricas_macro.csv",
    "metricas_por_localidade.csv",
    "previsoes_validacao.csv.gz",
    "previsoes_teste.csv.gz",
    "comparacao_pareada_localidades.csv",
    "comparacao_pareada_resumo.csv",
    "epocas_selecionadas.csv",
    "historico_treinamento.csv",
    "escalas_minmax_pre_corte.csv",
    "protocolo_temporal.csv",
    "hiperparametros_e_metodo.json",
}

COLUNAS_METRICAS = {
    "tarefa",
    "resolucao",
    "particao",
    "modelo",
    "tipo_estimativa",
    "semente",
    "tipo_horizonte",
    "horizonte",
    "N_origens",
    "N_pontos",
    "MAE_wm2",
    "RMSE_wm2",
    "nRMSE",
    "R2",
}

COLUNAS_CONTEXTO = {
    "data_local",
    "localidade",
    "precipitacao_corrigida_mm_dia",
    "nebulosidade_percentual",
    "irradiacao_all_sky_kwh_m2_dia",
    "irradiacao_clear_sky_kwh_m2_dia",
    "indice_all_sky_clear_sky",
    "chuva_relevante",
    "muito_nublado",
    "condicao_adversa_independente",
    "fonte_contexto",
    "time_standard",
}


class ArtefatoNaoPublicavelError(ValueError):
    """Signal that an input fails the publication requirements."""


def caminho_portatil(caminho: str | Path) -> str:
    """Represent a project file independently of the local machine's root path."""

    resolvido = Path(caminho).resolve()
    try:
        return resolvido.relative_to(RAIZ_PROJETO).as_posix()
    except ValueError:
        return str(resolvido)


@dataclass(frozen=True)
class EntradaValidada:
    pasta: Path
    tarefa: str
    resolucao: str
    status: Mapping[str, object]
    manifesto: Mapping[str, object]

    @property
    def uma_semente(self) -> bool:
        return self.tarefa == TAREFA_HORARIA

    @property
    def limitacao_sementes(self) -> str:
        if self.uma_semente:
            return (
                "extensao_horaria_com_uma_semente_seed_42;"
                "sem_variabilidade_entre_sementes"
            )
        return "nenhuma;ensemble_de_cinco_sementes_para_modelos_aprendidos"


@dataclass(frozen=True)
class EsquemaPrevisoes:
    caminho: Path
    colunas_leitura: tuple[str, ...]
    particao: str
    localidade: str
    origem: str
    alvo_local: str
    passo: str
    real: str
    timesnet: str
    dilatedrnn: str
    elevacao: str | None = None
    periodo_diurno: str | None = None


def sha256_arquivo(caminho: str | Path, *, bloco: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with Path(caminho).open("rb") as arquivo:
        while pedaco := arquivo.read(bloco):
            digest.update(pedaco)
    return digest.hexdigest()


def _carregar_json(caminho: Path) -> dict[str, object]:
    try:
        valor = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError as erro:
        raise ArtefatoNaoPublicavelError(f"Arquivo obrigatorio ausente: {caminho}") from erro
    except json.JSONDecodeError as erro:
        raise ArtefatoNaoPublicavelError(f"JSON invalido: {caminho}") from erro
    if not isinstance(valor, dict):
        raise ArtefatoNaoPublicavelError(f"JSON deve conter um objeto: {caminho}")
    return valor


def _json_canonico(valor: Mapping[str, object]) -> bytes:
    return json.dumps(
        valor,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _slug(valor: object) -> str:
    texto = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode()
    return "_".join(texto.casefold().replace("-", " ").split())


def _validar_status(status: Mapping[str, object], pasta: Path) -> None:
    etapa = str(status.get("etapa", "")).casefold()
    if etapa not in {"concluida", "concluido"}:
        raise ArtefatoNaoPublicavelError(
            f"Execucao incompleta em {pasta}: etapa={status.get('etapa')!r}."
        )
    if status.get("modo_execucao") != "completa":
        raise ArtefatoNaoPublicavelError(
            f"Resultado smoke/nao completo recusado em {pasta}."
        )
    if status.get("resultado_smoke_nao_publicavel") is not False:
        raise ArtefatoNaoPublicavelError(
            f"Resultado smoke ou sem marcacao publica recusado em {pasta}."
        )
    if status.get("resultado_publicavel") is not True:
        raise ArtefatoNaoPublicavelError(
            f"Status nao declara resultado_publicavel=true em {pasta}."
        )
    tarefa = str(status.get("tarefa", ""))
    if not tarefa:
        raise ArtefatoNaoPublicavelError(f"Status sem identificador de tarefa em {pasta}.")
    if tarefa == TAREFA_HORARIA:
        if status.get("semente") != 42 or status.get("modelo_adicionado") != "DilatedRNN":
            raise ArtefatoNaoPublicavelError(
                "A extensao horaria deve declarar DilatedRNN e a unica semente 42."
            )
    else:
        sementes = tuple(int(x) for x in status.get("sementes_efetivas", []))
        if sementes != SEMENTES_CANONICAS:
            raise ArtefatoNaoPublicavelError(
                f"{tarefa} nao possui as cinco sementes canonicas {SEMENTES_CANONICAS}."
            )


def _validar_contrato(pasta: Path, status: Mapping[str, object]) -> None:
    contrato = _carregar_json(pasta / "contrato_execucao.json")
    declarado = contrato.get("sha256_contrato")
    if not isinstance(declarado, str) or len(declarado) != 64:
        raise ArtefatoNaoPublicavelError(f"Contrato sem SHA-256 valido em {pasta}.")
    base = dict(contrato)
    base.pop("sha256_contrato", None)
    calculado = hashlib.sha256(_json_canonico(base)).hexdigest()
    if calculado != declarado:
        raise ArtefatoNaoPublicavelError(f"Hash interno do contrato diverge em {pasta}.")
    if status.get("sha256_contrato") != declarado:
        raise ArtefatoNaoPublicavelError(f"Status e contrato divergem em {pasta}.")


def _caminho_manifestado(pasta: Path, relativo: object) -> Path:
    texto = str(relativo).replace("\\", "/")
    rel = Path(texto)
    if rel.is_absolute() or ".." in rel.parts:
        raise ArtefatoNaoPublicavelError(f"Caminho inseguro no manifesto: {texto!r}.")
    raiz = pasta.resolve()
    caminho = (pasta / rel).resolve()
    if caminho != raiz and raiz not in caminho.parents:
        raise ArtefatoNaoPublicavelError(f"Caminho fora da tarefa no manifesto: {texto!r}.")
    return caminho


def _validar_manifesto(pasta: Path, manifesto: Mapping[str, object]) -> None:
    itens = manifesto.get("arquivos")
    if not isinstance(itens, list):
        raise ArtefatoNaoPublicavelError(
            f"Manifesto de {pasta} nao usa a lista auditavel de arquivos."
        )
    if manifesto.get("N_arquivos") != len(itens):
        raise ArtefatoNaoPublicavelError(f"N_arquivos inconsistente em {pasta}.")
    declarados: set[str] = set()
    for item in itens:
        if not isinstance(item, dict):
            raise ArtefatoNaoPublicavelError(f"Entrada invalida no manifesto de {pasta}.")
        relativo = str(item.get("arquivo", "")).replace("\\", "/")
        if not relativo or relativo in declarados:
            raise ArtefatoNaoPublicavelError(
                f"Arquivo vazio ou duplicado no manifesto de {pasta}: {relativo!r}."
            )
        declarados.add(relativo)
        caminho = _caminho_manifestado(pasta, relativo)
        if not caminho.is_file():
            raise ArtefatoNaoPublicavelError(f"Arquivo manifestado ausente: {caminho}.")
        if item.get("bytes") != caminho.stat().st_size:
            raise ArtefatoNaoPublicavelError(f"Tamanho divergente: {caminho}.")
        esperado = item.get("sha256")
        if not isinstance(esperado, str) or len(esperado) != 64:
            raise ArtefatoNaoPublicavelError(f"SHA-256 invalido para {caminho}.")
        if sha256_arquivo(caminho) != esperado:
            raise ArtefatoNaoPublicavelError(f"SHA-256 divergente: {caminho}.")
    fragmentados = manifesto.get("arquivos_fragmentados", [])
    if not isinstance(fragmentados, list):
        raise ArtefatoNaoPublicavelError(
            f"arquivos_fragmentados deve ser uma lista em {pasta}."
        )
    declarados_fragmentados: set[str] = set()
    for especificacao in fragmentados:
        if not isinstance(especificacao, Mapping):
            raise ArtefatoNaoPublicavelError(
                f"Especificacao fragmentada invalida em {pasta}."
            )
        relativo = str(especificacao.get("arquivo", "")).replace("\\", "/")
        _caminho_manifestado(pasta, relativo)
        if (
            not relativo
            or relativo in declarados
            or relativo in declarados_fragmentados
        ):
            raise ArtefatoNaoPublicavelError(
                f"Artefato fragmentado vazio ou duplicado: {relativo!r}."
            )
        partes = especificacao.get("partes")
        if not isinstance(partes, list) or not partes:
            raise ArtefatoNaoPublicavelError(
                f"Artefato fragmentado sem partes: {relativo!r}."
            )
        partes_declaradas = {
            str(parte.get("arquivo", "")).replace("\\", "/")
            for parte in partes
            if isinstance(parte, Mapping)
        }
        if len(partes_declaradas) != len(partes) or not partes_declaradas <= declarados:
            raise ArtefatoNaoPublicavelError(
                f"Partes nao manifestadas ou duplicadas para {relativo!r}."
            )
        try:
            materializar_arquivo_fragmentado(pasta, especificacao)
        except (ArtefatoFragmentadoError, OSError) as erro:
            raise ArtefatoNaoPublicavelError(
                f"Falha ao validar artefato fragmentado {relativo!r}: {erro}"
            ) from erro
        declarados_fragmentados.add(relativo)
    obrigatorios = set(ARQUIVOS_COMUNS_OBRIGATORIOS)
    if (pasta / "status_execucao.json").is_file():
        status = _carregar_json(pasta / "status_execucao.json")
        if status.get("tarefa") == TAREFA_HORARIA:
            obrigatorios.add("vinculo_artefatos_oficiais.json")
        else:
            obrigatorios |= {"variabilidade_sementes.csv", "auditoria_entradas.csv"}
    faltantes = obrigatorios - declarados - declarados_fragmentados
    if faltantes:
        raise ArtefatoNaoPublicavelError(
            f"Arquivos obrigatorios nao manifestados em {pasta}: {sorted(faltantes)}."
        )


def _validar_metricas_basicas(
    quadro: pd.DataFrame,
    *,
    entrada: EntradaValidada | None,
    caminho: Path,
    local: bool,
) -> tuple[str, str]:
    faltantes = COLUNAS_METRICAS - set(quadro.columns)
    if local:
        faltantes |= {"localidade"} - set(quadro.columns)
    else:
        faltantes |= {"N_localidades", "agregacao"} - set(quadro.columns)
    if faltantes:
        raise ArtefatoNaoPublicavelError(
            f"Colunas ausentes em {caminho}: {sorted(faltantes)}."
        )
    tarefas = quadro["tarefa"].dropna().astype(str).unique()
    resolucoes = quadro["resolucao"].dropna().astype(str).unique()
    if len(tarefas) != 1 or len(resolucoes) != 1:
        raise ArtefatoNaoPublicavelError(f"Tarefa/resolucao ambiguas em {caminho}.")
    if entrada is not None and tarefas[0] != entrada.tarefa:
        raise ArtefatoNaoPublicavelError(
            f"Status ({entrada.tarefa}) e metricas ({tarefas[0]}) divergem em {caminho}."
        )
    for coluna in ("MAE_wm2", "RMSE_wm2"):
        valores = pd.to_numeric(quadro[coluna], errors="coerce")
        if valores.isna().any() or (~np.isfinite(valores)).any() or (valores < 0).any():
            raise ArtefatoNaoPublicavelError(f"Valores invalidos em {caminho}:{coluna}.")
    for coluna in ("N_origens", "N_pontos", "horizonte"):
        valores = pd.to_numeric(quadro[coluna], errors="coerce")
        if valores.isna().any() or (valores < 1).any():
            raise ArtefatoNaoPublicavelError(f"Contagens invalidas em {caminho}:{coluna}.")
    return str(tarefas[0]), str(resolucoes[0])


def validar_pasta_tarefa(pasta: str | Path) -> EntradaValidada:
    raiz = Path(pasta)
    if not raiz.is_dir():
        raise ArtefatoNaoPublicavelError(f"Pasta de tarefa ausente: {raiz}.")
    status = _carregar_json(raiz / "status_execucao.json")
    _validar_status(status, raiz)
    _validar_contrato(raiz, status)
    manifesto = _carregar_json(raiz / "manifesto_artefatos.json")
    _validar_manifesto(raiz, manifesto)
    macro = pd.read_csv(raiz / "metricas_macro.csv")
    tarefa, resolucao = _validar_metricas_basicas(
        macro, entrada=None, caminho=raiz / "metricas_macro.csv", local=False
    )
    if tarefa != status.get("tarefa"):
        raise ArtefatoNaoPublicavelError(
            f"Status ({status.get('tarefa')}) e metricas ({tarefa}) divergem em {raiz}."
        )
    entrada = EntradaValidada(raiz, tarefa, resolucao, status, manifesto)
    local = pd.read_csv(raiz / "metricas_por_localidade.csv")
    _validar_metricas_basicas(
        local, entrada=entrada, caminho=raiz / "metricas_por_localidade.csv", local=True
    )
    return entrada


def descobrir_pastas_tarefa(caminhos: Iterable[str | Path]) -> list[Path]:
    encontrados: list[Path] = []
    for bruto in caminhos:
        caminho = Path(bruto)
        if (caminho / "status_execucao.json").is_file():
            encontrados.append(caminho)
            continue
        if caminho.is_dir():
            encontrados.extend(
                filho
                for filho in sorted(caminho.iterdir())
                if filho.is_dir()
                and (filho / "status_execucao.json").is_file()
                and (filho / "manifesto_artefatos.json").is_file()
            )
    unicos: dict[Path, Path] = {}
    for caminho in encontrados:
        unicos[caminho.resolve()] = caminho
    if not unicos:
        raise ArtefatoNaoPublicavelError("Nenhuma pasta de tarefa foi encontrada.")
    return [unicos[chave] for chave in sorted(unicos, key=str)]


def _validar_sementes_estimativas(
    grupo: pd.DataFrame,
    *,
    esperado: tuple[int, ...],
    identificador: object,
) -> tuple[int, ...]:
    """Require one estimate per seed and reject IDs that would require rounding."""

    valores = pd.to_numeric(grupo["semente"], errors="coerce")
    if (
        valores.isna().any()
        or (~np.isfinite(valores)).any()
        or (valores % 1 != 0).any()
    ):
        raise ArtefatoNaoPublicavelError(
            f"Identificadores de sementes invalidos em {identificador}."
        )
    sementes = tuple(sorted(valores.astype(int)))
    if sementes != esperado:
        raise ArtefatoNaoPublicavelError(
            f"Sementes incompletas ou duplicadas em {identificador}: "
            f"esperado {esperado}, recebido {sementes}."
        )
    return sementes


def _selecionar_estimativas_publicacao(
    quadro: pd.DataFrame,
    entrada: EntradaValidada,
    *,
    local: bool,
) -> pd.DataFrame:
    base = quadro.loc[
        quadro["particao"] == "teste_2024"
    ].copy()
    if base.empty:
        raise ArtefatoNaoPublicavelError(
            f"{entrada.tarefa} nao contem metricas de teste_2024."
        )
    chaves = ["tarefa", "resolucao", "tipo_horizonte", "horizonte", "modelo"]
    if local:
        chaves.append("localidade")
    selecionadas: list[pd.DataFrame] = []
    for identificador, grupo in base.groupby(chaves, dropna=False, sort=True):
        modelo = str(identificador[4])
        ensemble = grupo.loc[grupo["tipo_estimativa"] == "ensemble"]
        deterministica = grupo.loc[grupo["tipo_estimativa"] == "deterministica"]
        sementes = grupo.loc[grupo["tipo_estimativa"] == "semente"]
        if not ensemble.empty:
            if len(ensemble) != 1:
                raise ArtefatoNaoPublicavelError(
                    f"Ensemble duplicado para {identificador} em {entrada.tarefa}."
                )
            if modelo in MODELOS_APRENDIDOS:
                efetivas = _validar_sementes_estimativas(
                    sementes,
                    esperado=SEMENTES_CANONICAS,
                    identificador=identificador,
                )
            else:
                efetivas = tuple(sorted(pd.to_numeric(sementes["semente"]).astype(int)))
            escolhida = ensemble.copy()
            escolhida["N_sementes"] = len(efetivas)
        elif not deterministica.empty:
            if len(deterministica) != 1:
                raise ArtefatoNaoPublicavelError(
                    f"Estimativa deterministica duplicada para {identificador}."
                )
            escolhida = deterministica.copy()
            escolhida["N_sementes"] = pd.NA
        elif entrada.uma_semente and not sementes.empty:
            semente_esperada = int(entrada.status["semente"])
            _validar_sementes_estimativas(
                sementes, esperado=(semente_esperada,), identificador=identificador
            )
            escolhida = sementes.copy()
            escolhida["N_sementes"] = 1
        else:
            raise ArtefatoNaoPublicavelError(
                f"Nao ha estimativa publicavel para {identificador}."
            )
        selecionadas.append(escolhida)
    resultado = pd.concat(selecionadas, ignore_index=True)
    return resultado


def construir_desempenho_macro(entradas: Sequence[EntradaValidada]) -> pd.DataFrame:
    tabelas: list[pd.DataFrame] = []
    for entrada in entradas:
        bruto = pd.read_csv(entrada.pasta / "metricas_macro.csv")
        _validar_metricas_basicas(
            bruto,
            entrada=entrada,
            caminho=entrada.pasta / "metricas_macro.csv",
            local=False,
        )
        tabela = _selecionar_estimativas_publicacao(bruto, entrada, local=False)
        tabela["carater_tarefa"] = (
            "exploratorio"
            if entrada.status.get("carater_exploratorio") is True
            else "principal"
        )
        tabela["limitacao_sementes"] = np.where(
            tabela["tipo_estimativa"] == "deterministica",
            "nao_aplicavel_modelo_deterministico",
            entrada.limitacao_sementes,
        )
        tabelas.append(tabela)
    desempenho = pd.concat(tabelas, ignore_index=True)
    desempenho["semente"] = pd.to_numeric(
        desempenho["semente"], errors="coerce"
    ).astype("Int64")
    desempenho["N_sementes"] = pd.to_numeric(
        desempenho["N_sementes"], errors="coerce"
    ).astype("Int64")
    desempenho["posicao_MAE"] = (
        desempenho.groupby(["tarefa", "tipo_horizonte", "horizonte"])["MAE_wm2"]
        .rank(method="min", ascending=True)
        .astype("Int64")
    )
    colunas = [
        "tarefa",
        "resolucao",
        "carater_tarefa",
        "tipo_horizonte",
        "horizonte",
        "posicao_MAE",
        "modelo",
        "tipo_estimativa",
        "semente",
        "N_sementes",
        "limitacao_sementes",
        "N_localidades",
        "N_origens",
        "N_pontos",
        "MAE_wm2",
        "RMSE_wm2",
        "nRMSE",
        "R2",
        "agregacao",
    ]
    return desempenho[colunas].sort_values(
        [
            "tarefa",
            "tipo_horizonte",
            "horizonte",
            "MAE_wm2",
            "RMSE_wm2",
            "modelo",
        ],
        kind="mergesort",
        ignore_index=True,
    )


def construir_comparacao_timesnet_dilatedrnn(
    entradas: Sequence[EntradaValidada],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    tabelas: list[pd.DataFrame] = []
    for entrada in entradas:
        bruto = pd.read_csv(entrada.pasta / "metricas_por_localidade.csv")
        _validar_metricas_basicas(
            bruto,
            entrada=entrada,
            caminho=entrada.pasta / "metricas_por_localidade.csv",
            local=True,
        )
        tabelas.append(_selecionar_estimativas_publicacao(bruto, entrada, local=True))
    base = pd.concat(tabelas, ignore_index=True)
    base = base.loc[base["modelo"].isin(MODELOS_COMPARADOS)].copy()
    chaves = ["tarefa", "resolucao", "tipo_horizonte", "horizonte", "localidade"]
    pivot = base.pivot(index=chaves, columns="modelo", values="MAE_wm2").reset_index()
    faltantes = set(MODELOS_COMPARADOS) - set(pivot.columns)
    if faltantes or pivot[list(MODELOS_COMPARADOS)].isna().any().any():
        raise ArtefatoNaoPublicavelError(
            f"Comparacao local incompleta; modelos ausentes: {sorted(faltantes)}."
        )
    pivot = pivot.rename(
        columns={
            "TimesNet": "MAE_timesnet_wm2",
            "DilatedRNN": "MAE_dilatedrnn_wm2",
        }
    )
    pivot["diferenca_MAE_timesnet_menos_dilatedrnn_wm2"] = (
        pivot["MAE_timesnet_wm2"] - pivot["MAE_dilatedrnn_wm2"]
    )
    diferenca = pivot["diferenca_MAE_timesnet_menos_dilatedrnn_wm2"]
    empate = np.isclose(diferenca, 0.0, rtol=0.0, atol=TOLERANCIA_EMPATE_WM2)
    pivot["vencedor_local_MAE"] = np.select(
        [empate, diferenca < 0], ["Empate", "TimesNet"], default="DilatedRNN"
    )
    pivot["unidade_pareamento"] = "localidade"
    pivot["janelas_alvo_sobrepostas"] = pivot["tarefa"] != "monthly_1"
    pivot["inferencia"] = np.where(
        pivot["janelas_alvo_sobrepostas"],
        "descritiva;janelas_alvo_sobrepostas_nao_tratadas_como_iid",
        "descritiva;origens_mensais_de_um_passo_sem_sobreposicao_de_alvos",
    )
    pivot = pivot.sort_values(chaves, ignore_index=True)

    linhas: list[dict[str, object]] = []
    agrupamento = ["tarefa", "resolucao", "tipo_horizonte", "horizonte"]
    for valores, grupo in pivot.groupby(agrupamento, sort=True):
        diferencas = grupo["diferenca_MAE_timesnet_menos_dilatedrnn_wm2"]
        linha = dict(zip(agrupamento, valores, strict=True))
        sobrepostas = str(linha["tarefa"]) != "monthly_1"
        linha.update(
            {
                "N_localidades": int(grupo["localidade"].nunique()),
                "diferenca_MAE_media_wm2": float(diferencas.mean()),
                "diferenca_MAE_mediana_wm2": float(diferencas.median()),
                "vitorias_locais_timesnet": int(
                    (grupo["vencedor_local_MAE"] == "TimesNet").sum()
                ),
                "vitorias_locais_dilatedrnn": int(
                    (grupo["vencedor_local_MAE"] == "DilatedRNN").sum()
                ),
                "empates_locais": int((grupo["vencedor_local_MAE"] == "Empate").sum()),
                "unidade_pareamento": "localidade",
                "janelas_alvo_sobrepostas": sobrepostas,
                "inferencia": (
                    "descritiva;janelas_alvo_sobrepostas_nao_tratadas_como_iid"
                    if sobrepostas
                    else "descritiva;origens_mensais_de_um_passo_sem_sobreposicao_de_alvos"
                ),
            }
        )
        linhas.append(linha)
    return pivot, pd.DataFrame(linhas).sort_values(
        ["tarefa", "horizonte"], ignore_index=True
    )


def construir_variabilidade_sementes(
    entradas: Sequence[EntradaValidada],
) -> pd.DataFrame:
    linhas: list[dict[str, object]] = []
    chaves = ["tarefa", "resolucao", "tipo_horizonte", "horizonte", "modelo"]
    for entrada in entradas:
        macro = pd.read_csv(entrada.pasta / "metricas_macro.csv")
        sementes = macro.loc[
            (macro["particao"] == "teste_2024")
            & (macro["tipo_estimativa"] == "semente")
        ].copy()
        for valores, grupo in sementes.groupby(chaves, sort=True):
            esperado = (42,) if entrada.uma_semente else SEMENTES_CANONICAS
            seeds = _validar_sementes_estimativas(
                grupo, esperado=esperado, identificador=valores
            )
            linha = dict(zip(chaves, valores, strict=True))
            linha["N_sementes"] = len(seeds)
            linha["sementes"] = ";".join(map(str, seeds))
            linha["limitacao_sementes"] = entrada.limitacao_sementes
            for metrica in ("MAE_wm2", "RMSE_wm2", "nRMSE", "R2"):
                serie = pd.to_numeric(grupo[metrica], errors="coerce")
                linha[f"{metrica}_media"] = float(serie.mean())
                linha[f"{metrica}_desvio_padrao"] = (
                    float(serie.std(ddof=1)) if len(serie) > 1 else pd.NA
                )
                linha[f"{metrica}_minimo"] = float(serie.min())
                linha[f"{metrica}_maximo"] = float(serie.max())
            linhas.append(linha)
    if not linhas:
        raise ArtefatoNaoPublicavelError("Nenhuma estimativa por semente foi encontrada.")
    return pd.DataFrame(linhas).sort_values(
        ["tarefa", "horizonte", "modelo"], ignore_index=True
    )


def _coagir_booleano(serie: pd.Series, nome: str) -> pd.Series:
    mapa = {
        True: True,
        False: False,
        1: True,
        0: False,
        "true": True,
        "false": False,
        "1": True,
        "0": False,
    }
    convertido = serie.map(
        lambda x: mapa.get(x if isinstance(x, (bool, int)) else str(x).casefold())
    )
    if convertido.isna().any():
        raise ArtefatoNaoPublicavelError(f"Booleano invalido no contexto NASA: {nome}.")
    return convertido.astype(bool)


def _resolver_arquivo_proveniencia(texto: str, manifesto: Path) -> Path | None:
    caminho = Path(texto)
    if caminho.is_absolute():
        return caminho if caminho.is_file() else None
    candidatos = [Path.cwd() / caminho]
    candidatos.extend(ancestral / caminho for ancestral in manifesto.parent.parents)
    for candidato in candidatos:
        if candidato.is_file():
            return candidato
    return None


def validar_contexto_nasa(
    caminho_csv: str | Path,
    caminho_manifesto: str | Path,
) -> tuple[pd.DataFrame, dict[str, object]]:
    csv = Path(caminho_csv)
    manifesto_path = Path(caminho_manifesto)
    manifesto = _carregar_json(manifesto_path)
    if manifesto.get("sha256_csv") != sha256_arquivo(csv):
        raise ArtefatoNaoPublicavelError("SHA-256 do CSV NASA POWER diverge do manifesto.")
    parametros = set(manifesto.get("parametros", []))
    esperados = {
        "PRECTOTCORR",
        "CLOUD_AMT",
        "ALLSKY_SFC_SW_DWN",
        "CLRSKY_SFC_SW_DWN",
    }
    if parametros != esperados:
        raise ArtefatoNaoPublicavelError(
            f"Parametros NASA POWER divergentes: {sorted(parametros)}."
        )
    if manifesto.get("uso_no_modelo") is not False:
        raise ArtefatoNaoPublicavelError(
            "O contexto NASA deve ser declarado como pos-hoc e fora do modelo."
        )
    criterios = manifesto.get("criterios_predeclarados")
    if not isinstance(criterios, dict):
        raise ArtefatoNaoPublicavelError("Manifesto NASA sem criterios predeclarados.")
    limiar_chuva = float(criterios.get("chuva_relevante_mm_dia", math.nan))
    limiar_nuvens = float(criterios.get("muito_nublado_percentual", math.nan))
    if not math.isfinite(limiar_chuva) or not math.isfinite(limiar_nuvens):
        raise ArtefatoNaoPublicavelError("Limiares meteorologicos invalidos.")
    quadro = pd.read_csv(csv)
    faltantes = COLUNAS_CONTEXTO - set(quadro.columns)
    if faltantes:
        raise ArtefatoNaoPublicavelError(
            f"Colunas ausentes no contexto NASA: {sorted(faltantes)}."
        )
    if manifesto.get("linhas") != len(quadro):
        raise ArtefatoNaoPublicavelError("Quantidade de linhas NASA diverge do manifesto.")
    quadro["data_local"] = pd.to_datetime(quadro["data_local"], errors="coerce")
    if quadro["data_local"].isna().any():
        raise ArtefatoNaoPublicavelError("Datas invalidas no contexto NASA.")
    if not (quadro["time_standard"].astype(str) == "LST").all():
        raise ArtefatoNaoPublicavelError("Contexto NASA deve usar time_standard=LST.")
    for coluna in ("precipitacao_corrigida_mm_dia", "nebulosidade_percentual"):
        valores = pd.to_numeric(quadro[coluna], errors="coerce")
        if valores.isna().any() or (~np.isfinite(valores)).any():
            raise ArtefatoNaoPublicavelError(
                f"Contexto NASA sem medicao finita para classificar {coluna}."
            )
        quadro[coluna] = valores
    for coluna in ("chuva_relevante", "muito_nublado", "condicao_adversa_independente"):
        quadro[coluna] = _coagir_booleano(quadro[coluna], coluna)
    chuva = pd.to_numeric(
        quadro["precipitacao_corrigida_mm_dia"], errors="coerce"
    ) >= limiar_chuva
    nublado = pd.to_numeric(quadro["nebulosidade_percentual"], errors="coerce") >= limiar_nuvens
    if not chuva.equals(quadro["chuva_relevante"]):
        raise ArtefatoNaoPublicavelError("Indicador de chuva diverge de PRECTOTCORR.")
    if not nublado.equals(quadro["muito_nublado"]):
        raise ArtefatoNaoPublicavelError("Indicador de nuvens diverge de CLOUD_AMT.")
    if not (chuva | nublado).equals(quadro["condicao_adversa_independente"]):
        raise ArtefatoNaoPublicavelError("Indicador adverso NASA e inconsistente.")
    quadro["_local_key"] = quadro["localidade"].map(_slug)
    quadro["_data_key"] = quadro["data_local"].dt.strftime("%Y-%m-%d")
    if quadro.duplicated(["_local_key", "_data_key"]).any():
        raise ArtefatoNaoPublicavelError("Contexto NASA possui local/data duplicado.")
    for consulta in manifesto.get("consultas", []):
        if not isinstance(consulta, dict):
            raise ArtefatoNaoPublicavelError("Consulta invalida no manifesto NASA.")
        cache = _resolver_arquivo_proveniencia(
            str(consulta.get("arquivo_cache", "")), manifesto_path
        )
        if cache is None:
            raise ArtefatoNaoPublicavelError(
                f"Cache NASA manifestado nao encontrado: {consulta.get('arquivo_cache')}."
            )
        if sha256_arquivo(cache) != consulta.get("sha256"):
            raise ArtefatoNaoPublicavelError(f"SHA-256 divergente no cache NASA: {cache}.")
    return quadro, manifesto


def _esquema_previsoes(entrada: EntradaValidada) -> EsquemaPrevisoes:
    caminho = entrada.pasta / "previsoes_teste.csv.gz"
    colunas = set(pd.read_csv(caminho, nrows=0).columns)
    if entrada.uma_semente:
        mapa = {
            "particao": "particao",
            "localidade": "localidade",
            "origem": "origem_utc",
            "alvo_local": "timestamp_alvo_local_fixo",
            "passo": "passo_h",
            "real": "ghi_real_wm2",
            "timesnet": "previsao_pos_timesnet_wm2",
            "dilatedrnn": "previsao_pos_dilatedrnn_wm2",
        }
        elevacao = "elevacao_solar_graus" if "elevacao_solar_graus" in colunas else None
        diurno = "periodo_diurno" if "periodo_diurno" in colunas else None
    else:
        mapa = {
            "particao": "particao",
            "localidade": "localidade",
            "origem": "origem",
            "alvo_local": "data_alvo",
            "passo": "passo",
            "real": "ghi_real_wm2",
            "timesnet": "previsao_pos_timesnet_ensemble_wm2",
            "dilatedrnn": "previsao_pos_dilatedrnn_ensemble_wm2",
        }
        elevacao = None
        diurno = None
    faltantes = set(mapa.values()) - colunas
    if faltantes:
        raise ArtefatoNaoPublicavelError(
            f"Previsoes {entrada.tarefa} sem colunas publicaveis: {sorted(faltantes)}."
        )
    opcionais = tuple(x for x in (elevacao, diurno) if x is not None)
    return EsquemaPrevisoes(
        caminho=caminho,
        colunas_leitura=tuple(mapa.values()) + opcionais,
        elevacao=elevacao,
        periodo_diurno=diurno,
        **mapa,
    )


def _iterar_previsoes_normalizadas(
    entrada: EntradaValidada,
    *,
    chunksize: int,
) -> Iterator[pd.DataFrame]:
    esquema = _esquema_previsoes(entrada)
    for bruto in pd.read_csv(
        esquema.caminho,
        usecols=list(dict.fromkeys(esquema.colunas_leitura)),
        chunksize=chunksize,
    ):
        if not (bruto[esquema.particao].astype(str) == "teste_2024").all():
            raise ArtefatoNaoPublicavelError(
                f"Particao estranha em {esquema.caminho}; esperado teste_2024."
            )
        alvo = pd.to_datetime(bruto[esquema.alvo_local], errors="coerce")
        if alvo.isna().any():
            raise ArtefatoNaoPublicavelError(f"Alvos temporais invalidos em {esquema.caminho}.")
        numericas: dict[str, pd.Series] = {}
        for destino, origem in (
            ("passo", esquema.passo),
            ("ghi_real_wm2", esquema.real),
            ("previsao_timesnet_wm2", esquema.timesnet),
            ("previsao_dilatedrnn_wm2", esquema.dilatedrnn),
        ):
            numericas[destino] = pd.to_numeric(bruto[origem], errors="coerce")
        if any(serie.isna().any() or (~np.isfinite(serie)).any() for serie in numericas.values()):
            raise ArtefatoNaoPublicavelError(f"Previsoes nao finitas em {esquema.caminho}.")
        normalizado = pd.DataFrame(
            {
                "tarefa": entrada.tarefa,
                "resolucao": entrada.resolucao,
                "limitacao_sementes": entrada.limitacao_sementes,
                "localidade": bruto[esquema.localidade].astype(str),
                "origem": bruto[esquema.origem].astype(str),
                "data_hora_alvo_local": alvo.dt.strftime("%Y-%m-%d %H:%M:%S"),
                "data_local_nasa_power": alvo.dt.strftime("%Y-%m-%d"),
                **numericas,
            }
        )
        normalizado["passo"] = normalizado["passo"].astype(int)
        normalizado["_local_key"] = normalizado["localidade"].map(_slug)
        normalizado["_data_key"] = normalizado["data_local_nasa_power"]
        normalizado["arquivo_previsoes_entrada"] = caminho_portatil(esquema.caminho)
        if esquema.elevacao:
            normalizado["elevacao_solar_graus"] = pd.to_numeric(
                bruto[esquema.elevacao], errors="coerce"
            )
        if esquema.periodo_diurno:
            normalizado["periodo_diurno"] = _coagir_booleano(
                bruto[esquema.periodo_diurno], esquema.periodo_diurno
            )
        yield normalizado


def _horizontes_publicados(entrada: EntradaValidada) -> tuple[int, ...]:
    metricas = pd.read_csv(
        entrada.pasta / "metricas_macro.csv",
        usecols=["particao", "tipo_horizonte", "horizonte"],
    )
    valores = metricas.loc[
        (metricas["particao"] == "teste_2024")
        & (metricas["tipo_horizonte"] == "cumulativo"),
        "horizonte",
    ]
    horizontes = tuple(sorted(pd.to_numeric(valores).astype(int).unique()))
    if not horizontes:
        raise ArtefatoNaoPublicavelError(
            f"No cumulative test horizons were found for {entrada.tarefa}."
        )
    return horizontes


def _agregar_contrastes_por_origem(
    entrada: EntradaValidada,
    *,
    chunksize: int,
) -> tuple[pd.DataFrame, set[tuple[str, str]]]:
    """Aggregates absolute errors by site, forecast origin, and horizon."""

    parciais: list[pd.DataFrame] = []
    suporte_meteorologico: set[tuple[str, str]] = set()
    horizontes = _horizontes_publicados(entrada)
    for previsoes in _iterar_previsoes_normalizadas(entrada, chunksize=chunksize):
        if entrada.resolucao != "mensal":
            suporte_meteorologico.update(
                zip(previsoes["_local_key"], previsoes["_data_key"], strict=True)
            )
        previsoes = previsoes.assign(
            _erro_abs_timesnet=(
                previsoes["ghi_real_wm2"] - previsoes["previsao_timesnet_wm2"]
            ).abs(),
            _erro_abs_dilatedrnn=(
                previsoes["ghi_real_wm2"]
                - previsoes["previsao_dilatedrnn_wm2"]
            ).abs(),
        )
        chaves = [
            "tarefa",
            "resolucao",
            "limitacao_sementes",
            "localidade",
            "origem",
        ]
        for horizonte in horizontes:
            recorte = previsoes.loc[previsoes["passo"] <= horizonte]
            if recorte.empty:
                continue
            parcial = (
                recorte.groupby(chaves, as_index=False, sort=False)
                .agg(
                    soma_erro_abs_timesnet_wm2=("_erro_abs_timesnet", "sum"),
                    soma_erro_abs_dilatedrnn_wm2=("_erro_abs_dilatedrnn", "sum"),
                    N_pontos=("passo", "size"),
                    primeiro_alvo_local=("data_hora_alvo_local", "min"),
                    ultimo_alvo_local=("data_hora_alvo_local", "max"),
                )
            )
            parcial["horizonte"] = horizonte
            parciais.append(parcial)
    if not parciais:
        raise ArtefatoNaoPublicavelError(
            f"No forecast-origin contrasts could be computed for {entrada.tarefa}."
        )
    chaves_finais = [
        "tarefa",
        "resolucao",
        "limitacao_sementes",
        "localidade",
        "origem",
        "horizonte",
    ]
    agregado = (
        pd.concat(parciais, ignore_index=True)
        .groupby(chaves_finais, as_index=False, sort=False)
        .agg(
            soma_erro_abs_timesnet_wm2=("soma_erro_abs_timesnet_wm2", "sum"),
            soma_erro_abs_dilatedrnn_wm2=(
                "soma_erro_abs_dilatedrnn_wm2",
                "sum",
            ),
            N_pontos=("N_pontos", "sum"),
            primeiro_alvo_local=("primeiro_alvo_local", "min"),
            ultimo_alvo_local=("ultimo_alvo_local", "max"),
        )
    )
    agregado["MAE_timesnet_wm2"] = (
        agregado["soma_erro_abs_timesnet_wm2"] / agregado["N_pontos"]
    )
    agregado["MAE_dilatedrnn_wm2"] = (
        agregado["soma_erro_abs_dilatedrnn_wm2"] / agregado["N_pontos"]
    )
    agregado["ganho_timesnet_vs_dilatedrnn_wm2"] = (
        agregado["MAE_dilatedrnn_wm2"] - agregado["MAE_timesnet_wm2"]
    )
    return agregado.drop(
        columns=[
            "soma_erro_abs_timesnet_wm2",
            "soma_erro_abs_dilatedrnn_wm2",
        ]
    ), suporte_meteorologico


def _selecionar_extremo_global(
    contrastes: pd.DataFrame,
    *,
    maior: bool,
) -> dict[str, object]:
    coluna = "ganho_timesnet_vs_dilatedrnn_wm2"
    ordenado = contrastes.sort_values(
        [coluna, "tarefa", "localidade", "origem", "horizonte"],
        ascending=[not maior, True, True, True, True],
        kind="mergesort",
    )
    return ordenado.iloc[0].to_dict()


def _anexar_contexto_pos_hoc(
    caso: dict[str, object],
    *,
    entradas: Sequence[EntradaValidada],
    contexto: pd.DataFrame,
    chunksize: int,
) -> dict[str, object]:
    caso = dict(caso)
    caso["contexto_usado_na_selecao"] = False
    caso["alegacao_causal"] = False
    if caso["resolucao"] == "mensal":
        caso.update(
            {
                "contexto_meteorologico_disponivel": False,
                "motivo_contexto_indisponivel": (
                    "Daily weather is not assigned to a monthly irradiance target."
                ),
            }
        )
        return caso
    trajetoria = _trajetoria_caso(caso, entradas, chunksize=chunksize)
    trajetoria = trajetoria.loc[trajetoria["passo"] <= int(caso["horizonte"])]
    chaves = trajetoria[["_local_key", "_data_key"]].drop_duplicates()
    contexto_caso = chaves.merge(
        contexto,
        on=["_local_key", "_data_key"],
        how="left",
        validate="one_to_one",
        indicator=True,
    )
    if not (contexto_caso["_merge"] == "both").all():
        raise ArtefatoNaoPublicavelError(
            "NASA POWER context is missing for a globally selected contrast case."
        )
    contexto_caso = contexto_caso.drop(columns="_merge")
    caso.update(
        {
            "contexto_meteorologico_disponivel": True,
            "N_dias_contexto": int(len(contexto_caso)),
            "datas_contexto_inicio": contexto_caso["_data_key"].min(),
            "datas_contexto_fim": contexto_caso["_data_key"].max(),
            "precipitacao_total_mm": float(
                contexto_caso["precipitacao_corrigida_mm_dia"].sum()
            ),
            "nebulosidade_media_percentual": float(
                contexto_caso["nebulosidade_percentual"].mean()
            ),
            "dias_com_chuva_relevante": int(
                contexto_caso["chuva_relevante"].sum()
            ),
            "dias_muito_nublados": int(contexto_caso["muito_nublado"].sum()),
            "dias_com_condicao_adversa": int(
                contexto_caso["condicao_adversa_independente"].sum()
            ),
            "condicao_adversa_independente": bool(
                contexto_caso["condicao_adversa_independente"].any()
            ),
            "fonte_contexto": "NASA POWER Daily API",
            "time_standard": "LST",
            "interpretacao_contexto": (
                "Post-hoc descriptive context only; no causal attribution."
            ),
        }
    )
    return caso


def _selecionar_caso_meteorologico_independente(
    contexto: pd.DataFrame,
    suporte: set[tuple[str, str]],
) -> dict[str, object] | None:
    if not suporte:
        return None
    chaves_suportadas = pd.DataFrame(
        sorted(suporte), columns=["_local_key", "_data_key"]
    )
    candidatos = contexto.merge(
        chaves_suportadas,
        on=["_local_key", "_data_key"],
        how="inner",
        validate="one_to_one",
    )
    candidatos = candidatos.loc[candidatos["condicao_adversa_independente"]]
    if candidatos.empty:
        return None
    escolhido = candidatos.sort_values(
        [
            "precipitacao_corrigida_mm_dia",
            "nebulosidade_percentual",
            "localidade",
            "data_local",
        ],
        ascending=[False, False, True, True],
        kind="mergesort",
    ).iloc[0]
    caso = escolhido.drop(labels=["_local_key", "_data_key"]).to_dict()
    caso.update(
        {
            "caso": "caso_meteorologico_independente",
            "data_local": pd.Timestamp(escolhido["data_local"]).strftime("%Y-%m-%d"),
            "regra_selecao": (
                "Among independently confirmed adverse dates with forecast support, "
                "maximize corrected precipitation; break ties by cloud amount, site, "
                "and date. Model errors are not consulted."
            ),
            "erros_modelos_usados_na_selecao": False,
            "alegacao_causal": False,
            "interpretacao_contexto": (
                "Descriptive meteorological example selected independently of errors."
            ),
        }
    )
    return caso


def selecionar_casos_contrastantes(
    entradas: Sequence[EntradaValidada],
    contexto: pd.DataFrame,
    manifesto_contexto: Mapping[str, object],
    *,
    chunksize: int = 200_000,
) -> tuple[pd.DataFrame, dict[str, object], pd.DataFrame]:
    if chunksize < 1:
        raise ValueError("chunksize deve ser positivo.")
    tabelas: list[pd.DataFrame] = []
    suporte_meteorologico: set[tuple[str, str]] = set()
    for entrada in entradas:
        tabela, suporte = _agregar_contrastes_por_origem(
            entrada, chunksize=chunksize
        )
        tabelas.append(tabela)
        suporte_meteorologico |= suporte
    if not tabelas:
        raise ArtefatoNaoPublicavelError(
            "No forecast-origin contrasts are available for case selection."
        )
    contrastes = pd.concat(tabelas, ignore_index=True).sort_values(
        ["tarefa", "horizonte", "localidade", "origem"], ignore_index=True
    )
    ganho = _selecionar_extremo_global(contrastes, maior=True)
    deficit = _selecionar_extremo_global(contrastes, maior=False)
    ganho["caso"] = "maior_ganho_timesnet"
    deficit["caso"] = "maior_deficit_timesnet"
    regra_texto = (
        "For every site, forecast origin, and declared cumulative horizon, compute "
        "MAE(DilatedRNN)-MAE(TimesNet). Select the global maximum and minimum "
        "before joining weather context; break ties lexically by task, site, origin, "
        "and horizon."
    )
    for linha in (ganho, deficit):
        linha["universo_selecao"] = (
            "All available sites, forecast origins, and declared cumulative horizons; "
            "meteorology excluded from selection."
        )
        linha["regra_selecao"] = regra_texto
        valor = float(linha["ganho_timesnet_vs_dilatedrnn_wm2"])
        if linha["caso"] == "maior_ganho_timesnet":
            linha["interpretacao_extremo"] = (
                "Largest TimesNet gain" if valor >= 0 else "Smallest available deficit"
            )
        else:
            linha["interpretacao_extremo"] = (
                "Largest TimesNet deficit"
                if valor < 0
                else "Smallest available gain; no deficit was observed"
            )
    ganho = _anexar_contexto_pos_hoc(
        ganho, entradas=entradas, contexto=contexto, chunksize=chunksize
    )
    deficit = _anexar_contexto_pos_hoc(
        deficit, entradas=entradas, contexto=contexto, chunksize=chunksize
    )
    registros = [ganho, deficit]
    caso_meteorologico = _selecionar_caso_meteorologico_independente(
        contexto, suporte_meteorologico
    )
    if caso_meteorologico is not None:
        registros.append(caso_meteorologico)
    casos = pd.DataFrame(registros)
    colunas_frente = [
        "caso",
        "interpretacao_extremo",
        "universo_selecao",
        "regra_selecao",
        "tarefa",
        "resolucao",
        "limitacao_sementes",
        "localidade",
        "origem",
        "horizonte",
        "N_pontos",
        "primeiro_alvo_local",
        "ultimo_alvo_local",
        "MAE_timesnet_wm2",
        "MAE_dilatedrnn_wm2",
        "ganho_timesnet_vs_dilatedrnn_wm2",
    ]
    casos = casos[
        [c for c in colunas_frente if c in casos.columns]
        + [c for c in casos.columns if c not in colunas_frente]
    ]
    criterios = manifesto_contexto["criterios_predeclarados"]
    regra = {
        "versao": 2,
        "unidade_extremo": "site_forecast_origin_cumulative_horizon",
        "formula": "MAE(DilatedRNN)-MAE(TimesNet) within each origin/horizon",
        "maior_ganho": "global argmax before meteorological annotation",
        "maior_deficit": "global argmin before meteorological annotation",
        "desempate": "lexical order by task, site, origin, and horizon",
        "meteorologia_usada_na_selecao_dos_extremos": False,
        "ordem_operacoes": [
            "aggregate absolute errors by origin and cumulative horizon",
            "select global maximum and minimum model contrasts",
            "attach NASA POWER context post hoc when the temporal scale supports it",
        ],
        "adverso": criterios.get("adverso"),
        "limiar_chuva_mm_dia": criterios.get("chuva_relevante_mm_dia"),
        "limiar_muito_nublado_percentual": criterios.get(
            "muito_nublado_percentual"
        ),
        "parametros_contexto": manifesto_contexto.get("parametros"),
        "time_standard_contexto": "LST",
        "ghi_usado_para_classificar_chuva_ou_nuvens": False,
        "contexto_usado_no_modelo": False,
        "alegacao_causal": False,
        "caso_meteorologico_independente_disponivel": caso_meteorologico is not None,
        "regra_caso_meteorologico": (
            "maximize corrected precipitation among independently confirmed adverse "
            "NASA POWER dates with daily/hourly forecast support; model errors excluded"
        ),
        "observacao_mensal": (
            "Monthly contrasts remain eligible globally, but daily weather is not "
            "assigned to a selected monthly target."
        ),
        "N_origens_horizontes_avaliados": int(len(contrastes)),
    }
    return casos, regra, contrastes


def _hiperparametros_modelo(
    modelo: str,
    resolucao: str,
    documento: Mapping[str, object],
) -> dict[str, object]:
    configuracao = documento.get("configuracao", documento)
    if not isinstance(configuracao, Mapping):
        return {}
    prefixos = {
        "TimesNet": ("timesnet_",),
        "DilatedRNN": ("dilated_",),
        "LSTM": ("lstm_",),
        "XGBoost": ("xgb_",),
    }.get(modelo, ())
    comuns = {"taxa_aprendizado", "peso_decay"}
    if resolucao == "diaria":
        comuns |= {"batch_size_diario", "max_epocas_diario", "paciencia_diario"}
    elif resolucao == "mensal":
        comuns |= {"batch_size_mensal", "max_epocas_mensal", "paciencia_mensal"}
    elif resolucao == "horaria":
        comuns |= {"batch_size", "max_epocas", "paciencia"}
    selecionados = {
        str(chave): valor
        for chave, valor in configuracao.items()
        if str(chave) in comuns or any(str(chave).startswith(p) for p in prefixos)
    }
    if modelo == "DilatedRNN":
        for chave in (
            "dilatacoes",
            "unidades_por_camada",
            "unidades_densas",
            "embedding_localidade",
            "dropout",
            "batch_size",
            "max_epocas",
            "paciencia",
            "taxa_aprendizado",
        ):
            if chave in documento:
                selecionados[chave] = documento[chave]
    return selecionados


def construir_tabela_execucao(
    entradas: Sequence[EntradaValidada],
    desempenho: pd.DataFrame,
) -> pd.DataFrame:
    """Summarizes recorded training configuration without inventing measurements."""

    linhas: list[dict[str, object]] = []
    for entrada in entradas:
        epocas = pd.read_csv(entrada.pasta / "epocas_selecionadas.csv")
        metodo = _carregar_json(entrada.pasta / "hiperparametros_e_metodo.json")
        modelos = sorted(
            set(
                desempenho.loc[
                    desempenho["tarefa"] == entrada.tarefa, "modelo"
                ].unique()
            )
            & MODELOS_APRENDIDOS
        )
        for modelo in modelos:
            registros = (
                epocas.loc[epocas["modelo"].astype(str) == modelo].copy()
                if "modelo" in epocas.columns
                else pd.DataFrame()
            )
            if registros.empty:
                if modelo in MODELOS_APRENDIDOS and not entrada.uma_semente:
                    raise ArtefatoNaoPublicavelError(
                        f"Epocas/iteracoes ausentes para {modelo}/{entrada.tarefa}."
                    )
            parametros = _hiperparametros_modelo(modelo, entrada.resolucao, metodo)
            parametros_texto = (
                json.dumps(parametros, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                if parametros
                else "Not recorded in this task artifact"
            )
            coluna_epocas = next(
                (
                    nome
                    for nome in (
                        "epocas_selecionadas_em_2023",
                        "epocas_selecionadas",
                        "epocas",
                    )
                    if nome in registros.columns
                ),
                None,
            )
            valores_epocas = (
                pd.to_numeric(registros[coluna_epocas], errors="coerce").dropna()
                if coluna_epocas
                else pd.Series(dtype=float)
            )
            valores_epocas = valores_epocas.loc[valores_epocas > 0]
            if not valores_epocas.empty:
                resumo_epocas = (
                    f"min={int(valores_epocas.min())}; "
                    f"median={float(valores_epocas.median()):g}; "
                    f"max={int(valores_epocas.max())}"
                )
            elif modelo == "XGBoost":
                resumo_epocas = "Not applicable; tree count is a hyperparameter"
            else:
                resumo_epocas = "Not recorded in this task artifact"
            sementes = (
                sorted(pd.to_numeric(registros["semente"], errors="coerce").dropna().astype(int))
                if "semente" in registros.columns
                else []
            )
            linhas.append(
                {
                    "tarefa": entrada.tarefa,
                    "resolucao": entrada.resolucao,
                    "modelo": modelo,
                    "sementes_execucao": (
                        ";".join(map(str, sementes))
                        if sementes
                        else str(entrada.status.get("semente", "Not recorded"))
                    ),
                    "epocas_selecionadas_resumo": resumo_epocas,
                    "hiperparametros_declarados": parametros_texto,
                    "fonte_configuracao": (
                        "epocas_selecionadas.csv;hiperparametros_e_metodo.json"
                    ),
                    "limitacao_sementes": entrada.limitacao_sementes,
                }
            )
    return pd.DataFrame(linhas).sort_values(
        ["tarefa", "modelo"], ignore_index=True
    )


_CAMPOS_MEDICOES_COMPUTACIONAIS = {
    "trainable_parameter_count": (
        "N_parametros_treinaveis",
        "parametros_treinaveis",
        "numero_parametros",
    ),
    "training_runtime_seconds": (
        "tempo_treinamento_s",
        "duracao_treinamento_s",
    ),
    "inference_runtime_seconds": (
        "tempo_inferencia_s",
        "duracao_inferencia_s",
    ),
}


def detectar_medicoes_computacionais(
    entradas: Sequence[EntradaValidada],
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Returns only explicitly instrumented measurements and an audit declaration."""

    linhas: list[dict[str, object]] = []
    fontes_inspecionadas: list[str] = []
    disponibilidade: dict[str, dict[str, object]] = {}
    for metrica, candidatos in _CAMPOS_MEDICOES_COMPUTACIONAIS.items():
        disponibilidade[metrica] = {
            "available": False,
            "accepted_explicit_columns": list(candidatos),
            "policy": "not inferred from architecture, file size, epoch count, or timestamps",
        }
    for entrada in entradas:
        for nome_arquivo in ("epocas_selecionadas.csv", "historico_treinamento.csv"):
            caminho = entrada.pasta / nome_arquivo
            quadro = pd.read_csv(caminho)
            fontes_inspecionadas.append(caminho_portatil(caminho))
            for metrica, candidatos in _CAMPOS_MEDICOES_COMPUTACIONAIS.items():
                for coluna in candidatos:
                    if coluna not in quadro.columns:
                        continue
                    valores = pd.to_numeric(quadro[coluna], errors="coerce")
                    for indice in valores.loc[valores.notna()].index:
                        linhas.append(
                            {
                                "tarefa": entrada.tarefa,
                                "resolucao": entrada.resolucao,
                                "modelo": (
                                    quadro.at[indice, "modelo"]
                                    if "modelo" in quadro.columns
                                    else "Not recorded"
                                ),
                                "semente": (
                                    quadro.at[indice, "semente"]
                                    if "semente" in quadro.columns
                                    else pd.NA
                                ),
                                "medicao": metrica,
                                "valor": float(valores.at[indice]),
                                "unidade": (
                                    "count"
                                    if metrica == "trainable_parameter_count"
                                    else "s"
                                ),
                                "fonte": caminho_portatil(caminho),
                                "coluna_fonte": coluna,
                            }
                        )
                        disponibilidade[metrica]["available"] = True
    relatorio = {
        "versao": 1,
        "instrumentacao_computacional_disponivel": bool(linhas),
        "medicoes": disponibilidade,
        "fontes_inspecionadas": sorted(set(fontes_inspecionadas)),
        "declaracao": (
            "Runtime and trainable-parameter counts are omitted from article tables "
            "unless an explicit instrumented field is present."
        ),
    }
    return pd.DataFrame(linhas), relatorio


_CABECALHOS_ARTIGO = {
    "tarefa": "Task",
    "resolucao": "Resolution",
    "tipo_horizonte": "Horizon definition",
    "horizonte": "Horizon",
    "modelo": "Model",
    "posicao_MAE": "MAE rank",
    "N_sementes": "Seeds",
    "N_localidades": "Sites",
    "N_pontos": "Points",
    "MAE_wm2": "MAE (W/m2)",
    "RMSE_wm2": "RMSE (W/m2)",
    "nRMSE": "nRMSE",
    "nRMSE_percentual": "nRMSE (%)",
    "R2": "R-squared",
    "MAE_timesnet_wm2": "TimesNet MAE (W/m2)",
    "MAE_dilatedrnn_wm2": "DilatedRNN MAE (W/m2)",
    "diferenca_MAE_timesnet_menos_dilatedrnn_wm2": (
        "MAE difference (W/m2)"
    ),
    "diferenca_MAE_media_wm2": "Mean MAE difference (W/m2)",
    "diferenca_MAE_mediana_wm2": "Median MAE difference (W/m2)",
    "vitorias_locais_timesnet": "TimesNet site wins",
    "vitorias_locais_dilatedrnn": "DilatedRNN site wins",
    "empates_locais": "Ties",
    "janelas_alvo_sobrepostas": "Overlapping targets",
    "localidade": "Site",
    "origem": "Forecast origin",
    "primeiro_alvo_local": "First target",
    "ultimo_alvo_local": "Last target",
    "ganho_timesnet_vs_dilatedrnn_wm2": "DilatedRNN MAE - TimesNet MAE (W/m2)",
    "interpretacao_extremo": "Contrast interpretation",
    "contexto_meteorologico_disponivel": "Weather context available",
    "precipitacao_total_mm": "Total precipitation (mm)",
    "nebulosidade_media_percentual": "Mean cloud amount (%)",
    "dias_com_condicao_adversa": "Adverse-context days",
    "data_local": "Local date",
    "precipitacao_corrigida_mm_dia": "Corrected precipitation (mm/day)",
    "nebulosidade_percentual": "Cloud amount (%)",
    "chuva_relevante": "Relevant precipitation",
    "muito_nublado": "Very cloudy",
    "condicao_adversa_independente": "Independent adverse condition",
    "interpretacao_contexto": "Interpretation",
    "sementes_execucao": "Execution seeds",
    "epocas_selecionadas_resumo": "Selected epochs",
    "hiperparametros_declarados": "Declared hyperparameters",
    "limitacao_sementes": "Seed limitation",
    "campo": "Field",
    "valor": "Value",
    "caso": "Case",
}

_VALORES_ARTIGO = {
    "horaria": "Hourly",
    "daily_30": "Daily 365--30",
    "hourly_72_extension": "Hourly 336--72",
    "monthly_1": "Monthly 12--1",
    "monthly_6": "Monthly 12--6",
    "Climatologia": "Climatology",
    "Persistencia": "Persistence",
    "Sazonal ingenuo": "Seasonal naive",
    "SazonalIngenuo": "Seasonal naive",
    "diaria": "Daily",
    "mensal": "Monthly",
    "cumulativo": "Cumulative",
    "lead_exato": "Exact lead",
    "Empate": "Tie",
    "maior_ganho_timesnet": "Largest TimesNet gain",
    "maior_deficit_timesnet": "Largest TimesNet deficit",
    "caso_meteorologico_independente": "Independent meteorological case",
    "True": "Yes",
    "False": "No",
    "extensao_horaria_com_uma_semente_seed_42;sem_variabilidade_entre_sementes": (
        "Hourly extension uses seed 42 only; seed variability unavailable"
    ),
}


def _ordenar_tabela_tarefas(
    tabela: pd.DataFrame,
    *colunas_secundarias: str,
) -> pd.DataFrame:
    resultado = tabela.copy()
    resultado["_ordem_tarefa"] = (
        resultado["tarefa"]
        .map(_ORDEM_TAREFAS_ARTIGO)
        .fillna(len(_ORDEM_TAREFAS_ARTIGO))
        .astype(int)
    )
    return (
        resultado.sort_values(
            ["_ordem_tarefa", *colunas_secundarias],
            ignore_index=True,
        )
        .drop(columns="_ordem_tarefa")
    )


def _tabela_desempenho_compacta(desempenho: pd.DataFrame) -> pd.DataFrame:
    base = desempenho.loc[desempenho["tipo_horizonte"] == "cumulativo"].copy()
    indice = ["tarefa", "horizonte"]
    tabela = base.pivot(index=indice, columns="modelo", values="MAE_wm2").reset_index()
    sementes = (
        base.loc[base["tipo_estimativa"] != "deterministica"]
        .groupby(indice, as_index=False)["N_sementes"]
        .max()
    )
    tabela = _ordenar_tabela_tarefas(
        tabela.merge(sementes, on=indice, how="left"),
        "horizonte",
    )
    unidades = {
        "hourly_72_extension": "h",
        "daily_30": "d",
        "monthly_1": "month",
        "monthly_6": "month",
    }
    tabela["horizonte"] = [
        f"{int(horizonte)} {unidades[tarefa]}"
        + ("s" if unidades[tarefa] == "month" and int(horizonte) != 1 else "")
        for tarefa, horizonte in zip(tabela["tarefa"], tabela["horizonte"], strict=True)
    ]
    return tabela


def _tabela_variabilidade_compacta(variabilidade: pd.DataFrame) -> pd.DataFrame:
    base = variabilidade.loc[
        variabilidade["tipo_horizonte"] == "cumulativo"
    ].copy()

    def formatar(linha: pd.Series) -> str:
        media = float(linha["MAE_wm2_media"])
        desvio = pd.to_numeric(
            pd.Series([linha["MAE_wm2_desvio_padrao"]]), errors="coerce"
        ).iloc[0]
        if pd.isna(desvio):
            return f"{media:.2f} (n=1)"
        return f"{media:.2f} ({float(desvio):.2f})"

    base["MAE_mean_SD"] = base.apply(formatar, axis=1)
    tabela = base.pivot(
        index=["tarefa", "horizonte"],
        columns="modelo",
        values="MAE_mean_SD",
    ).reset_index()
    return _ordenar_tabela_tarefas(tabela, "horizonte")


def _tabela_metricas_terminais(desempenho: pd.DataFrame) -> pd.DataFrame:
    """Summarize four metrics for both models at the final horizon."""

    base = desempenho.loc[
        (desempenho["tipo_horizonte"] == "cumulativo")
        & desempenho["modelo"].isin(["TimesNet", "DilatedRNN"])
    ].copy()
    terminais = base.groupby("tarefa")["horizonte"].transform("max")
    tabela = base.loc[
        base["horizonte"] == terminais,
        ["tarefa", "horizonte", "modelo", "MAE_wm2", "RMSE_wm2", "nRMSE", "R2"],
    ].copy()
    tabela["nRMSE_percentual"] = 100.0 * pd.to_numeric(tabela.pop("nRMSE"))
    tabela = tabela[
        [
            "tarefa",
            "horizonte",
            "modelo",
            "MAE_wm2",
            "RMSE_wm2",
            "nRMSE_percentual",
            "R2",
        ]
    ]
    tabela["_ordem_modelo"] = tabela["modelo"].map(
        {"TimesNet": 0, "DilatedRNN": 1}
    )
    return _ordenar_tabela_tarefas(
        tabela,
        "horizonte",
        "_ordem_modelo",
    ).drop(columns="_ordem_modelo")


_LATEX = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def escapar_latex(valor: object) -> str:
    if pd.isna(valor):
        return "NA"
    if isinstance(valor, (float, np.floating)):
        if not math.isfinite(float(valor)):
            return "NA"
        return f"{float(valor):.2f}"
    if isinstance(valor, (int, np.integer)) and not isinstance(valor, bool):
        return str(int(valor))
    texto_original = str(valor)
    texto = _CABECALHOS_ARTIGO.get(
        texto_original, _VALORES_ARTIGO.get(texto_original, texto_original)
    )
    escapado = "".join(_LATEX.get(caractere, caractere) for caractere in texto)
    return escapado.replace("W/m2", r"W/m$^2$")


def _gravar_csv(quadro: pd.DataFrame, caminho: Path) -> None:
    quadro.to_csv(caminho, index=False, encoding="utf-8", na_rep="NA", lineterminator="\n")


def _gravar_latex(
    quadro: pd.DataFrame,
    caminho: Path,
    *,
    legenda: str,
    rotulo: str,
    largura_total: bool = False,
    destacar_minimos_em: Sequence[str] = (),
) -> None:
    alinhamento = "l" + "r" * max(0, len(quadro.columns) - 1)
    rotulo_seguro = rotulo.replace("_", "-")
    if not all(c.isalnum() or c in ":.-" for c in rotulo_seguro):
        raise ValueError(f"Rotulo LaTeX inseguro: {rotulo!r}.")
    ambiente = "table*" if largura_total else "table"
    largura = r"\textwidth" if largura_total else r"\linewidth"
    linhas = [
        f"\\begin{{{ambiente}}}[htbp]",
        r"\centering",
        f"\\caption{{{escapar_latex(legenda)}}}",
        f"\\label{{{rotulo_seguro}}}",
        r"\small",
        f"\\resizebox{{{largura}}}{{!}}{{%",
        f"\\begin{{tabular}}{{{alinhamento}}}",
        r"\toprule",
        " & ".join(escapar_latex(c) for c in quadro.columns) + r" \\",
        r"\midrule",
    ]
    indices_destaque = [quadro.columns.get_loc(c) for c in destacar_minimos_em]
    for valores in quadro.itertuples(index=False, name=None):
        candidatos = [float(valores[i]) for i in indices_destaque if pd.notna(valores[i])]
        minimo = min(candidatos) if candidatos else None
        celulas = [
            r"\textbf{" + escapar_latex(valor) + "}"
            if i in indices_destaque and pd.notna(valor) and float(valor) == minimo
            else escapar_latex(valor)
            for i, valor in enumerate(valores)
        ]
        linhas.append(" & ".join(celulas) + r" \\")
    linhas.extend(
        [r"\bottomrule", r"\end{tabular}%", r"}", f"\\end{{{ambiente}}}", ""]
    )
    caminho.write_text("\n".join(linhas), encoding="utf-8", newline="\n")


def _gravar_desempenho_latex(desempenho: pd.DataFrame, caminho: Path) -> None:
    tabela = _tabela_desempenho_compacta(desempenho)
    modelos = [c for c in tabela.columns if c not in {"tarefa", "horizonte", "N_sementes"}]
    _gravar_latex(
        tabela,
        caminho,
        legenda=(
            "Macro test MAE (W/m2) at cumulative horizons in native time units. "
            "Bold marks the lowest unrounded MAE in each row. Seeds refer to learned "
            "models; deterministic baselines use no random seed. "
            "NA denotes hourly climatology, which was not evaluated. "
            "Complete metrics and exact-lead results are available in the CSV artifact."
        ),
        rotulo="tab:desempenho_macro_auditavel",
        largura_total=True,
        destacar_minimos_em=modelos,
    )


def _gravar_caso_latex(
    quadro: pd.DataFrame,
    caminho: Path,
    *,
    legenda: str,
    rotulo: str,
) -> None:
    registro = quadro.iloc[0]
    if registro.get("caso") == "caso_meteorologico_independente":
        preferidos = [
            "localidade",
            "data_local",
            "precipitacao_corrigida_mm_dia",
            "nebulosidade_percentual",
            "chuva_relevante",
            "muito_nublado",
            "condicao_adversa_independente",
            "interpretacao_contexto",
        ]
    else:
        preferidos = [
            "tarefa",
            "localidade",
            "origem",
            "horizonte",
            "MAE_timesnet_wm2",
            "MAE_dilatedrnn_wm2",
            "ganho_timesnet_vs_dilatedrnn_wm2",
            "contexto_meteorologico_disponivel",
            "precipitacao_total_mm",
            "nebulosidade_media_percentual",
            "dias_com_condicao_adversa",
            "interpretacao_contexto",
        ]
    campos = [
        campo
        for campo in preferidos
        if campo in quadro.columns and pd.notna(registro[campo])
    ]
    rotulo_seguro = rotulo.replace("_", "-")
    linhas = [
        r"\begin{table}[htbp]",
        r"\centering",
        r"\footnotesize",
        f"\\caption{{{escapar_latex(legenda)}}}",
        f"\\label{{{rotulo_seguro}}}",
        r"\begin{tabular}{@{}p{0.38\linewidth}p{0.56\linewidth}@{}}",
        r"\toprule",
        r"\textbf{Field} & \textbf{Value} \\",
        r"\midrule",
    ]
    for campo in campos:
        cabecalho = _CABECALHOS_ARTIGO.get(campo, campo)
        linhas.append(
            f"{escapar_latex(cabecalho)} & {escapar_latex(registro[campo])} " + r"\\"
        )
    linhas.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
    caminho.write_text("\n".join(linhas), encoding="utf-8", newline="\n")


def _salvar_figura(figura: plt.Figure, base: Path) -> None:
    metadados = {"Creator": "unified_paper_artifacts.py"}
    figura.savefig(
        base.with_suffix(".png"),
        dpi=360,
        bbox_inches="tight",
        pad_inches=0.04,
        facecolor="white",
        metadata={"Software": "unified_paper_artifacts.py"},
    )
    figura.savefig(
        base.with_suffix(".pdf"),
        bbox_inches="tight",
        pad_inches=0.04,
        facecolor="white",
        metadata={
            **metadados,
            "CreationDate": None,
            "ModDate": None,
        },
    )
    figura.savefig(
        base.with_suffix(".svg"),
        bbox_inches="tight",
        pad_inches=0.04,
        facecolor="white",
        metadata={
            **metadados,
            "Description": "Vector source generated for the unified article.",
        },
    )
    caminho_svg = base.with_suffix(".svg")
    conteudo_svg = caminho_svg.read_text(encoding="utf-8")
    caminho_svg.write_text(
        "\n".join(linha.rstrip() for linha in conteudo_svg.splitlines()) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    plt.close(figura)


_CORES_MODELOS = {
    "Climatologia": "#7A7A7A",
    "Persistencia": "#CC79A7",
    "Sazonal ingenuo": "#E69F00",
    "SazonalIngenuo": "#E69F00",
    "XGBoost": "#009E73",
    "LSTM": "#56B4E9",
    "TimesNet": "#0072B2",
    "DilatedRNN": "#D55E00",
}
_MARCADORES_MODELOS = {
    "Climatologia": "D",
    "Persistencia": "v",
    "Sazonal ingenuo": "<",
    "SazonalIngenuo": "<",
    "XGBoost": "o",
    "LSTM": "^",
    "TimesNet": "s",
    "DilatedRNN": "X",
}
_ORDEM_MODELOS = (
    "Climatologia",
    "Persistencia",
    "Sazonal ingenuo",
    "SazonalIngenuo",
    "XGBoost",
    "LSTM",
    "TimesNet",
    "DilatedRNN",
)
_ORDEM_TAREFAS_ARTIGO = {
    "hourly_72_extension": 0,
    "daily_30": 1,
    "monthly_1": 2,
    "monthly_6": 3,
}
_ESPECIFICACOES_TAREFAS_FIGURA = {
    "hourly_72_extension": {
        "titulo": "Hourly | 336 h context $\\rightarrow$ 72 h output",
        "unidade": "h",
    },
    "daily_30": {
        "titulo": "Daily | 365 d context $\\rightarrow$ 30 d output",
        "unidade": "d",
    },
    "monthly_1": {
        "titulo": "Monthly | 12 mo context $\\rightarrow$ 1 mo output",
        "unidade": "mo",
    },
    "monthly_6": {
        "titulo": "Monthly | 12 mo context $\\rightarrow$ 6 mo output",
        "unidade": "mo",
    },
}
_ROTULOS_PAINEIS = tuple("abcdefghijklmnopqrstuvwxyz")
_ROTULOS_LOCAIS_CURTOS = {
    "BMW San Luis Potosi": "BMW San Luis Potosí",
    "BYD Camacari": "BYD Camaçari",
    "Ford Rouge Electric Vehicle Center": "Ford Rouge EV Center",
    "GM Factory Zero": "GM Factory Zero",
    "Hyundai Metaplant Georgia": "Hyundai Metaplant",
    "Lucid AMP 1 Casa Grande": "Lucid AMP-1",
    "Rivian Normal": "Rivian Normal",
    "Tesla Fremont Factory": "Tesla Fremont",
    "Tesla Gigafactory Nevada": "Tesla Giga Nevada",
    "Tesla Gigafactory Texas": "Tesla Giga Texas",
}


def _configurar_eixo_tarefa(
    eixo: plt.Axes,
    *,
    tarefa: str,
    horizontes: Iterable[object],
    indice_painel: int,
) -> None:
    """Set panel titles, ticks and type sizes for the final printed dimensions."""

    especificacao = _ESPECIFICACOES_TAREFAS_FIGURA.get(
        tarefa,
        {
            "titulo": _VALORES_ARTIGO.get(tarefa, tarefa),
            "unidade": "",
        },
    )
    valores = sorted(
        {
            int(float(valor))
            for valor in horizontes
            if pd.notna(valor) and math.isfinite(float(valor))
        }
    )
    painel = _ROTULOS_PAINEIS[indice_painel]
    eixo.set_title(
        f"({painel}) {especificacao['titulo']}",
        loc="left",
        fontsize=8.6,
        fontweight="semibold",
        pad=5,
    )
    unidade = str(especificacao["unidade"])
    eixo.set_xlabel(
        f"Forecast horizon ({unidade})" if unidade else "Forecast horizon",
        fontsize=8.1,
    )
    if valores:
        indices = np.linspace(0, len(valores) - 1, min(len(valores), 7), dtype=int)
        ticks = [valores[indice] for indice in sorted(set(indices.tolist()))]
        eixo.set_xticks(ticks)
        if len(valores) == 1:
            centro = float(valores[0])
            eixo.set_xlim(centro - 0.5, centro + 0.5)
        else:
            eixo.margins(x=0.05)
    eixo.grid(axis="y", color="#D7DCE2", linewidth=0.65, alpha=0.9)
    eixo.set_axisbelow(True)
    eixo.spines["top"].set_visible(False)
    eixo.spines["right"].set_visible(False)
    eixo.tick_params(labelsize=7.4, length=3)


def _criar_grade_tarefas(tarefas: Sequence[str]) -> tuple[plt.Figure, np.ndarray]:
    """Arrange one panel per task in a compact grid for a wide figure."""

    if not tarefas:
        raise ValueError("A figura requer pelo menos uma tarefa.")
    colunas = 1 if len(tarefas) == 1 else 2
    linhas = math.ceil(len(tarefas) / colunas)
    figura, eixos = plt.subplots(
        linhas,
        colunas,
        figsize=(7.25, max(2.9, 2.45 * linhas)),
        squeeze=False,
    )
    return figura, eixos.ravel()

def _grafico_ranking(desempenho: pd.DataFrame, pasta: Path) -> None:
    desempenho = desempenho.loc[desempenho["tipo_horizonte"] == "cumulativo"].copy()
    tarefas = sorted(
        dict.fromkeys(desempenho["tarefa"].astype(str)),
        key=lambda tarefa: _ORDEM_TAREFAS_ARTIGO.get(
            tarefa, len(_ORDEM_TAREFAS_ARTIGO)
        ),
    )
    figura, eixos = _criar_grade_tarefas(tarefas)
    linhas_legenda: dict[str, object] = {}
    for indice_painel, (eixo, tarefa) in enumerate(zip(eixos, tarefas)):
        grupo = desempenho.loc[desempenho["tarefa"] == tarefa]
        for modelo, dados in grupo.groupby("modelo", sort=True):
            modelo = str(modelo)
            dados = dados.sort_values("horizonte")
            destaque = modelo in MODELOS_COMPARADOS
            linha = eixo.plot(
                dados["horizonte"],
                dados["posicao_MAE"],
                color=_CORES_MODELOS.get(modelo),
                marker=_MARCADORES_MODELOS.get(modelo, "o"),
                markersize=4.8 if destaque else 3.9,
                markeredgewidth=0.7,
                linewidth=1.8 if destaque else 1.05,
                alpha=1.0 if destaque else 0.82,
                zorder=3 if destaque else 2,
                label=_VALORES_ARTIGO.get(modelo, modelo),
            )[0]
            linhas_legenda.setdefault(modelo, linha)
        _configurar_eixo_tarefa(
            eixo,
            tarefa=tarefa,
            horizontes=grupo["horizonte"],
            indice_painel=indice_painel,
        )
        n_modelos = int(grupo["modelo"].nunique())
        eixo.set_yticks(range(1, n_modelos + 1))
        eixo.set_ylim(n_modelos + 0.35, 0.65)
        eixo.set_ylabel("Macro-MAE rank (1 = best)", fontsize=8.2)
        if "uma_semente" in " ".join(grupo["limitacao_sementes"].astype(str)):
            eixo.text(
                0.98,
                0.06,
                "one seed",
                transform=eixo.transAxes,
                ha="right",
                va="bottom",
                fontsize=7.2,
                color="#444444",
                bbox={
                    "boxstyle": "round,pad=0.22",
                    "facecolor": "white",
                    "edgecolor": "#B8BEC6",
                    "linewidth": 0.6,
                },
            )
    for eixo in eixos[len(tarefas) :]:
        eixo.set_visible(False)
    ordem = [modelo for modelo in _ORDEM_MODELOS if modelo in linhas_legenda]
    figura.legend(
        [linhas_legenda[modelo] for modelo in ordem],
        [_VALORES_ARTIGO.get(modelo, modelo) for modelo in ordem],
        ncol=4,
        fontsize=7.5,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.005),
        frameon=False,
        columnspacing=1.25,
        handlelength=1.8,
    )
    figura.tight_layout(rect=(0.0, 0.0, 1.0, 0.875), h_pad=1.05, w_pad=0.9)
    _salvar_figura(figura, pasta / "ranking_by_task")


def _grafico_variabilidade(variabilidade: pd.DataFrame, pasta: Path) -> None:
    variabilidade = variabilidade.loc[
        variabilidade["tipo_horizonte"] == "cumulativo"
    ].copy()
    tarefas = sorted(
        dict.fromkeys(variabilidade["tarefa"].astype(str)),
        key=lambda tarefa: _ORDEM_TAREFAS_ARTIGO.get(
            tarefa, len(_ORDEM_TAREFAS_ARTIGO)
        ),
    )
    figura, eixos = _criar_grade_tarefas(tarefas)
    linhas_legenda: dict[str, object] = {}
    for indice_painel, (eixo, tarefa) in enumerate(zip(eixos, tarefas)):
        grupo = variabilidade.loc[variabilidade["tarefa"] == tarefa]
        for modelo, dados in grupo.groupby("modelo", sort=True):
            modelo = str(modelo)
            dados = dados.sort_values("horizonte")
            y = pd.to_numeric(dados["MAE_wm2_media"])
            desvio = pd.to_numeric(dados["MAE_wm2_desvio_padrao"], errors="coerce")
            sem_desvio = desvio.isna().all()
            linha = eixo.errorbar(
                dados["horizonte"],
                y,
                yerr=None if sem_desvio else desvio.to_numpy(dtype=float),
                color=_CORES_MODELOS.get(modelo),
                marker=_MARCADORES_MODELOS.get(modelo, "o"),
                markerfacecolor="white",
                markeredgewidth=0.9,
                markersize=4.8,
                capsize=0 if sem_desvio else 2.5,
                elinewidth=0.9,
                linewidth=1.5,
                linestyle="-" if len(dados) > 1 else "none",
                label=_VALORES_ARTIGO.get(modelo, modelo),
                zorder=3,
            )
            linhas_legenda.setdefault(modelo, linha)
        _configurar_eixo_tarefa(
            eixo,
            tarefa=tarefa,
            horizontes=grupo["horizonte"],
            indice_painel=indice_painel,
        )
        if (grupo["N_sementes"] == 1).all():
            eixo.text(
                0.02,
                0.94,
                "n = 1 | SD unavailable",
                transform=eixo.transAxes,
                ha="left",
                va="top",
                fontsize=7.0,
                color="#444444",
                bbox={
                    "boxstyle": "round,pad=0.22",
                    "facecolor": "white",
                    "edgecolor": "#B8BEC6",
                    "linewidth": 0.6,
                },
            )
        eixo.set_ylabel("Macro MAE (W m$^{-2}$)", fontsize=8.2)
        eixo.margins(y=0.12)
    for eixo in eixos[len(tarefas) :]:
        eixo.set_visible(False)
    ordem = [modelo for modelo in _ORDEM_MODELOS if modelo in linhas_legenda]
    figura.legend(
        [linhas_legenda[modelo] for modelo in ordem],
        [_VALORES_ARTIGO.get(modelo, modelo) for modelo in ordem],
        ncol=4,
        fontsize=7.6,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.005),
        frameon=False,
        columnspacing=1.4,
        handlelength=1.8,
    )
    figura.tight_layout(rect=(0.0, 0.0, 1.0, 0.89), h_pad=1.05, w_pad=0.9)
    _salvar_figura(figura, pasta / "seed_variability")


def _grafico_heterogeneidade_local(
    comparacao_local: pd.DataFrame,
    pasta: Path,
) -> None:
    """Show the final TimesNet minus DilatedRNN contrast by site and task."""

    base = comparacao_local.loc[
        comparacao_local["tipo_horizonte"] == "cumulativo"
    ].copy()
    terminais = base.groupby("tarefa")["horizonte"].transform("max")
    base = base.loc[base["horizonte"] == terminais].copy()
    if base.empty:
        raise ArtefatoNaoPublicavelError(
            "A comparacao por localidade nao possui horizontes cumulativos terminais."
        )

    tarefas = sorted(
        dict.fromkeys(base["tarefa"].astype(str)),
        key=lambda tarefa: _ORDEM_TAREFAS_ARTIGO.get(
            tarefa, len(_ORDEM_TAREFAS_ARTIGO)
        ),
    )
    locais = sorted(dict.fromkeys(base["localidade"].astype(str)))
    matriz = (
        base.pivot(
            index="localidade",
            columns="tarefa",
            values="diferenca_MAE_timesnet_menos_dilatedrnn_wm2",
        )
        .reindex(index=locais, columns=tarefas)
        .astype(float)
    )
    valores = matriz.to_numpy()
    finitos = valores[np.isfinite(valores)]
    limite = max(1.0, float(np.max(np.abs(finitos)))) if finitos.size else 1.0
    mapa_cores = matplotlib.colors.LinearSegmentedColormap.from_list(
        "timesnet_dilatedrnn",
        ("#2166AC", "#F7F7F7", "#B2182B"),
    )
    normalizacao = matplotlib.colors.TwoSlopeNorm(
        vmin=-limite,
        vcenter=0.0,
        vmax=limite,
    )

    altura = max(3.3, 0.28 * len(locais) + 1.35)
    figura, eixo = plt.subplots(figsize=(7.25, altura))
    imagem = eixo.imshow(
        valores,
        cmap=mapa_cores,
        norm=normalizacao,
        aspect="auto",
        interpolation="nearest",
    )
    rotulos_tarefa = {
        "hourly_72_extension": "Hourly\n72 h",
        "daily_30": "Daily\n30 d",
        "monthly_1": "Monthly\n1 mo",
        "monthly_6": "Monthly\n6 mo",
    }
    eixo.set_xticks(range(len(tarefas)))
    eixo.set_xticklabels(
        [rotulos_tarefa.get(tarefa, _VALORES_ARTIGO.get(tarefa, tarefa)) for tarefa in tarefas],
        fontsize=7.5,
    )
    eixo.xaxis.tick_top()
    eixo.xaxis.set_label_position("top")
    eixo.set_xlabel("Task and terminal cumulative horizon", fontsize=8.2, labelpad=7)
    eixo.set_yticks(range(len(locais)))
    eixo.set_yticklabels(
        [_ROTULOS_LOCAIS_CURTOS.get(local, local) for local in locais],
        fontsize=7.3,
    )
    eixo.tick_params(which="major", length=0)
    eixo.set_xticks(np.arange(-0.5, len(tarefas), 1), minor=True)
    eixo.set_yticks(np.arange(-0.5, len(locais), 1), minor=True)
    eixo.grid(which="minor", color="white", linewidth=1.25)
    eixo.tick_params(which="minor", bottom=False, left=False)

    for linha in range(valores.shape[0]):
        for coluna in range(valores.shape[1]):
            valor = valores[linha, coluna]
            if not np.isfinite(valor):
                texto, cor = "NA", "#333333"
            else:
                texto = f"{valor:+.2f}"
                cor = "white" if abs(float(valor)) > 0.58 * limite else "#202020"
            eixo.text(
                coluna,
                linha,
                texto,
                ha="center",
                va="center",
                fontsize=7.2,
                fontweight="semibold",
                color=cor,
            )

    barra = figura.colorbar(
        imagem,
        ax=eixo,
        orientation="horizontal",
        fraction=0.06,
        pad=0.045,
        aspect=40,
    )
    barra.set_label(
        "$\\Delta$MAE = TimesNet $-$ DilatedRNN (W m$^{-2}$)",
        fontsize=8.0,
    )
    barra.ax.tick_params(labelsize=7.1, length=2.5)
    figura.tight_layout(pad=0.35)
    _salvar_figura(figura, pasta / "site_mae_differences")

def _trajetoria_caso(
    caso: Mapping[str, object],
    entradas: Sequence[EntradaValidada],
    *,
    chunksize: int,
) -> pd.DataFrame:
    entrada = next(e for e in entradas if e.tarefa == caso["tarefa"])
    partes: list[pd.DataFrame] = []
    for quadro in _iterar_previsoes_normalizadas(entrada, chunksize=chunksize):
        recorte = quadro.loc[
            (quadro["localidade"] == caso["localidade"])
            & (quadro["origem"] == caso["origem"])
        ]
        if not recorte.empty:
            partes.append(recorte)
    if not partes:
        raise ArtefatoNaoPublicavelError("Nao foi possivel reconstruir a trajetoria do caso.")
    return pd.concat(partes, ignore_index=True).sort_values("passo", ignore_index=True)


def _grafico_casos(
    casos: pd.DataFrame,
    entradas: Sequence[EntradaValidada],
    pasta: Path,
    *,
    chunksize: int,
) -> None:
    casos = casos.loc[
        casos["caso"].isin(["maior_ganho_timesnet", "maior_deficit_timesnet"])
    ]
    if len(casos) != 2:
        raise ArtefatoNaoPublicavelError(
            "Exactly two globally selected model-contrast cases are required."
        )
    ordem_casos = {"maior_ganho_timesnet": 0, "maior_deficit_timesnet": 1}
    casos = (
        casos.assign(_ordem=casos["caso"].map(ordem_casos))
        .sort_values("_ordem")
        .drop(columns="_ordem")
    )
    figura, eixos = plt.subplots(
        1,
        2,
        figsize=(7.25, 3.6),
        squeeze=False,
        sharey=True,
    )
    valores_ghi: list[float] = []
    for indice_painel, (eixo, (_, caso)) in enumerate(
        zip(eixos[0], casos.iterrows(), strict=True)
    ):
        trajetoria = _trajetoria_caso(caso, entradas, chunksize=chunksize)
        trajetoria = trajetoria.loc[
            trajetoria["passo"] <= int(caso["horizonte"])
        ]
        for coluna_ghi in (
            "ghi_real_wm2",
            "previsao_timesnet_wm2",
            "previsao_dilatedrnn_wm2",
        ):
            valores_ghi.extend(
                pd.to_numeric(trajetoria[coluna_ghi], errors="coerce")
                .dropna()
                .astype(float)
                .tolist()
            )
        x = pd.to_datetime(trajetoria["data_hora_alvo_local"])
        eixo.plot(
            x,
            trajetoria["ghi_real_wm2"],
            color="#222222",
            linewidth=1.8,
            marker="o",
            markersize=2.4,
            markevery=3,
            label="Observed",
            zorder=4,
        )
        eixo.plot(
            x,
            trajetoria["previsao_timesnet_wm2"],
            color=_CORES_MODELOS["TimesNet"],
            linewidth=1.55,
            marker=_MARCADORES_MODELOS["TimesNet"],
            markersize=2.8,
            markevery=3,
            label="TimesNet",
            zorder=3,
        )
        eixo.plot(
            x,
            trajetoria["previsao_dilatedrnn_wm2"],
            color=_CORES_MODELOS["DilatedRNN"],
            linewidth=1.55,
            marker=_MARCADORES_MODELOS["DilatedRNN"],
            markersize=3.0,
            markevery=3,
            label="DilatedRNN",
            zorder=2,
        )
        if bool(caso.get("contexto_meteorologico_disponivel", False)):
            estado_contexto = (
                "adverse"
                if bool(caso.get("condicao_adversa_independente", False))
                else "not adverse"
            )
            contexto = (
                f"Post-hoc: cloud {float(caso['nebulosidade_media_percentual']):.1f}% | "
                f"rain {float(caso['precipitacao_total_mm']):.2f} mm | {estado_contexto}"
            )
        else:
            contexto = "Daily post-hoc weather context unavailable"
        ganho = float(caso["ganho_timesnet_vs_dilatedrnn_wm2"])
        nome_caso = (
            "Largest TimesNet gain"
            if str(caso["caso"]) == "maior_ganho_timesnet"
            else "Largest TimesNet deficit"
        )
        painel = _ROTULOS_PAINEIS[indice_painel]
        local_curto = _ROTULOS_LOCAIS_CURTOS.get(
            str(caso["localidade"]),
            str(caso["localidade"]),
        )
        eixo.set_title(
            f"({painel}) {nome_caso}\n{local_curto}",
            loc="left",
            fontsize=8.8,
            fontweight="semibold",
            pad=5,
        )
        resumo = (
            f"MAE: TN {float(caso['MAE_timesnet_wm2']):.2f} | "
            f"DRNN {float(caso['MAE_dilatedrnn_wm2']):.2f} W m$^{{-2}}$\n"
            f"DRNN $-$ TN: {ganho:+.2f} W m$^{{-2}}$\n"
            f"{contexto}"
        )
        # Anchor the box below the axes so tight_layout reserves only the space it needs.
        eixo.annotate(
            resumo,
            xy=(0.0, 0.0),
            xycoords="axes fraction",
            xytext=(0, -34),
            textcoords="offset points",
            ha="left",
            va="top",
            fontsize=6.7,
            linespacing=1.22,
            annotation_clip=False,
            bbox={
                "boxstyle": "round,pad=0.28",
                "facecolor": "#F8F9FA",
                "edgecolor": "#B8BEC6",
                "linewidth": 0.6,
            },
        )
        eixo.set_ylabel("GHI (W m$^{-2}$)", fontsize=8.2)
        eixo.set_xlabel("Local target time", fontsize=8.2)
        localizador = mdates.AutoDateLocator(minticks=4, maxticks=7)
        eixo.xaxis.set_major_locator(localizador)
        eixo.xaxis.set_major_formatter(
            mdates.ConciseDateFormatter(localizador, show_offset=False)
        )
        eixo.grid(axis="y", color="#D7DCE2", linewidth=0.65, alpha=0.9)
        eixo.set_axisbelow(True)
        eixo.spines["top"].set_visible(False)
        eixo.spines["right"].set_visible(False)
        eixo.tick_params(labelsize=7.4, length=3)
    limite_superior = max(1.0, max(valores_ghi, default=1.0))
    eixos[0, 0].set_ylim(
        bottom=-0.02 * limite_superior,
        top=1.08 * limite_superior,
    )
    alcas, rotulos = eixos[0, 0].get_legend_handles_labels()
    figura.legend(
        alcas,
        rotulos,
        ncol=3,
        fontsize=7.8,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.995),
        frameon=False,
        columnspacing=1.6,
        handlelength=2.2,
    )
    figura.tight_layout(rect=(0.0, 0.0, 1.0, 0.95), w_pad=1.0)
    _salvar_figura(figura, pasta / "contrasting_case_forecasts")


def _manifesto_saida(pasta: Path, gerado_em: str) -> dict[str, object]:
    arquivos = []
    for caminho in sorted(pasta.rglob("*")):
        if not caminho.is_file() or caminho.name == "manifesto_sha256.json":
            continue
        arquivos.append(
            {
                "arquivo": caminho.relative_to(pasta).as_posix(),
                "bytes": caminho.stat().st_size,
                "sha256": sha256_arquivo(caminho),
            }
        )
    return {
        "versao_esquema": 1,
        "gerado_em_utc": gerado_em,
        "algoritmo": "SHA-256",
        "N_arquivos": len(arquivos),
        "arquivos": arquivos,
        "observacao": "O manifesto nao inclui o proprio arquivo para evitar autorreferencia.",
    }


_ATRASOS_PROMOCAO_WINDOWS_S = (0.10, 0.25, 0.50, 1.00, 2.00)
_WINERRORS_BLOQUEIO_TRANSITORIO = {5, 32, 33}


def _promover_pasta_com_retry(temporaria: Path, destino: Path) -> None:
    """Rename the directory atomically, retrying only known Windows lock errors."""

    if destino.exists():
        raise FileExistsError(
            f"A pasta de saida ja existe e nao sera sobrescrita: {destino}."
        )
    for tentativa in range(len(_ATRASOS_PROMOCAO_WINDOWS_S) + 1):
        if destino.exists():
            raise FileExistsError(
                "A pasta de saida surgiu durante a promocao e nao sera "
                f"sobrescrita: {destino}."
            )
        try:
            os.replace(temporaria, destino)
            return
        except OSError as erro:
            winerror = getattr(erro, "winerror", None)
            esgotou = tentativa == len(_ATRASOS_PROMOCAO_WINDOWS_S)
            if winerror not in _WINERRORS_BLOQUEIO_TRANSITORIO or esgotou:
                raise
            time.sleep(_ATRASOS_PROMOCAO_WINDOWS_S[tentativa])


def gerar_artefatos_artigo_unificado(
    *,
    pastas_tarefas: Sequence[str | Path],
    caminho_contexto_nasa: str | Path,
    caminho_manifesto_contexto_nasa: str | Path,
    pasta_saida: str | Path,
    chunksize: int = 200_000,
) -> dict[str, object]:
    """Validate the inputs and build the publication files in a new directory.

    Complete the manifest in a temporary sibling directory before renaming it to the
    final destination. An existing destination is never overwritten.
    """

    if chunksize < 1:
        raise ValueError("chunksize deve ser positivo.")
    entradas = [validar_pasta_tarefa(p) for p in descobrir_pastas_tarefa(pastas_tarefas)]
    tarefas = [e.tarefa for e in entradas]
    if len(tarefas) != len(set(tarefas)):
        raise ArtefatoNaoPublicavelError(f"Tarefas duplicadas nas entradas: {tarefas}.")
    contexto, manifesto_contexto = validar_contexto_nasa(
        caminho_contexto_nasa, caminho_manifesto_contexto_nasa
    )
    desempenho = construir_desempenho_macro(entradas)
    comparacao_local, comparacao_resumo = construir_comparacao_timesnet_dilatedrnn(entradas)
    variabilidade = construir_variabilidade_sementes(entradas)
    casos, regra_casos, contrastes_origem = selecionar_casos_contrastantes(
        entradas, contexto, manifesto_contexto, chunksize=chunksize
    )
    configuracao_treinamento = construir_tabela_execucao(entradas, desempenho)
    medicoes_computacionais, disponibilidade_medicoes = (
        detectar_medicoes_computacionais(entradas)
    )

    destino = Path(pasta_saida)
    if destino.exists():
        raise FileExistsError(
            f"A pasta de saida ja existe e nao sera sobrescrita: {destino}."
        )
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporaria = destino.parent / f".{destino.name}.tmp-{uuid.uuid4().hex}"
    temporaria.mkdir()
    gerado_em = datetime.now(timezone.utc).isoformat()
    try:
        _gravar_csv(desempenho, temporaria / "desempenho_macro.csv")
        _gravar_desempenho_latex(desempenho, temporaria / "macro_performance.tex")
        metricas_terminais = _tabela_metricas_terminais(desempenho)
        _gravar_csv(metricas_terminais, temporaria / "metricas_terminais.csv")
        _gravar_latex(
            metricas_terminais,
            temporaria / "full_horizon_metrics.tex",
            legenda=(
                "Terminal cumulative metrics for TimesNet and DilatedRNN. "
                "MAE and RMSE are in W/m2; nRMSE is reported as a percentage."
            ),
            rotulo="tab:metricas_terminais",
            largura_total=True,
        )

        _gravar_csv(
            comparacao_local, temporaria / "comparacao_timesnet_dilatedrnn_por_localidade.csv"
        )
        _gravar_csv(
            comparacao_resumo, temporaria / "comparacao_timesnet_dilatedrnn_resumo.csv"
        )
        comparacao_resumo_tex = comparacao_resumo.loc[
            comparacao_resumo["tipo_horizonte"] == "cumulativo",
            [
                "tarefa",
                "horizonte",
                "N_localidades",
                "diferenca_MAE_media_wm2",
                "diferenca_MAE_mediana_wm2",
                "vitorias_locais_timesnet",
                "vitorias_locais_dilatedrnn",
                "empates_locais",
            ],
        ]
        _gravar_latex(
            comparacao_resumo_tex,
            temporaria / "timesnet_dilatedrnn_summary.tex",
            legenda=(
                "Descriptive paired comparison of TimesNet and DilatedRNN across sites. "
                "Overlapping target windows are not treated as independent observations."
            ),
            rotulo="tab:vitorias_timesnet_dilatedrnn",
            largura_total=True,
        )

        _gravar_csv(variabilidade, temporaria / "variabilidade_sementes.csv")
        _gravar_latex(
            _tabela_variabilidade_compacta(variabilidade),
            temporaria / "seed_variability.tex",
            legenda=(
                "Macro test MAE across independent seeds (mean and standard deviation). "
                "Single-seed extensions are identified explicitly."
            ),
            rotulo="tab:variabilidade_sementes",
            largura_total=True,
        )
        _gravar_csv(
            configuracao_treinamento,
            temporaria / "configuracao_treinamento.csv",
        )
        _gravar_latex(
            configuracao_treinamento[
                [
                    "tarefa",
                    "modelo",
                    "sementes_execucao",
                    "epocas_selecionadas_resumo",
                    "hiperparametros_declarados",
                ]
            ],
            temporaria / "training_configuration.tex",
            legenda=(
                "Recorded training configuration and selected epochs. Runtime and "
                "trainable-parameter counts are reported only when explicitly instrumented."
            ),
            rotulo="tab:configuracao_treinamento",
        )
        (temporaria / "disponibilidade_medicoes_computacionais.json").write_text(
            json.dumps(
                disponibilidade_medicoes,
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
            newline="\n",
        )
        if not medicoes_computacionais.empty:
            _gravar_csv(
                medicoes_computacionais,
                temporaria / "medicoes_computacionais.csv",
            )
            medicoes_resumo = (
                medicoes_computacionais.groupby(
                    ["tarefa", "resolucao", "modelo", "medicao", "unidade"],
                    as_index=False,
                    dropna=False,
                )["valor"]
                .agg(N_registros="size", minimo="min", mediana="median", maximo="max")
            )
            _gravar_latex(
                medicoes_resumo,
                temporaria / "medicoes_computacionais.tex",
                legenda=(
                    "Explicitly instrumented computational measurements. No values are "
                    "inferred from architecture, file size, epoch counts, or timestamps."
                ),
                rotulo="tab:medicoes_computacionais",
            )

        _gravar_csv(
            contrastes_origem,
            temporaria / "contrastes_por_origem_horizonte.csv",
        )

        # Historical CSV names and LaTeX labels stay stable across the file migration.
        for identificador, nome_arquivo, arquivo_tex, legenda in (
            (
                "maior_ganho_timesnet",
                "caso_maior_ganho_timesnet",
                "largest_timesnet_gain.tex",
                "Largest global TimesNet gain relative to DilatedRNN",
            ),
            (
                "maior_deficit_timesnet",
                "caso_maior_deficit_timesnet",
                "largest_timesnet_deficit.tex",
                "Largest global TimesNet deficit relative to DilatedRNN",
            ),
            (
                "caso_meteorologico_independente",
                "caso_meteorologico_independente",
                "independent_weather_case.tex",
                "Meteorological case selected independently of model errors",
            ),
        ):
            caso = casos.loc[casos["caso"] == identificador]
            if caso.empty:
                if identificador == "caso_meteorologico_independente":
                    continue
                raise ArtefatoNaoPublicavelError(
                    f"Required model-contrast case is missing: {identificador}."
                )
            _gravar_csv(caso, temporaria / f"{nome_arquivo}.csv")
            _gravar_caso_latex(
                caso,
                temporaria / arquivo_tex,
                legenda=legenda,
                rotulo=f"tab:{nome_arquivo}",
            )
        (temporaria / "regra_selecao_casos.json").write_text(
            json.dumps(regra_casos, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )

        _grafico_ranking(desempenho, temporaria)
        _grafico_variabilidade(variabilidade, temporaria)
        _grafico_heterogeneidade_local(comparacao_local, temporaria)
        _grafico_casos(casos, entradas, temporaria, chunksize=chunksize)

        proveniencia = {
            "versao_esquema": 1,
            "gerado_em_utc": gerado_em,
            "gerador": {
                "arquivo": caminho_portatil(__file__),
                "sha256": sha256_arquivo(__file__),
            },
            "tarefas": [
                {
                    "tarefa": e.tarefa,
                    "resolucao": e.resolucao,
                    "pasta": caminho_portatil(e.pasta),
                    "sha256_status": sha256_arquivo(e.pasta / "status_execucao.json"),
                    "sha256_manifesto": sha256_arquivo(e.pasta / "manifesto_artefatos.json"),
                    "sha256_contrato": e.status["sha256_contrato"],
                    "limitacao_sementes": e.limitacao_sementes,
                }
                for e in entradas
            ],
            "contexto_nasa_power": {
                "csv": caminho_portatil(caminho_contexto_nasa),
                "sha256_csv": sha256_arquivo(caminho_contexto_nasa),
                "manifesto": caminho_portatil(caminho_manifesto_contexto_nasa),
                "sha256_manifesto": sha256_arquivo(caminho_manifesto_contexto_nasa),
                "uso": "pos_hoc;fora_do_modelo",
            },
            "ordenacao_desempenho": (
                "MAE crescente por tarefa/tipo_horizonte/horizonte; empate por RMSE/modelo"
            ),
            "inferencia_comparacao": "descritiva_pareada_por_localidade",
            "selecao_casos": {
                "unidade": regra_casos["unidade_extremo"],
                "meteorologia_usada_na_selecao_dos_extremos": False,
                "alegacao_causal": False,
            },
            "medicoes_computacionais": disponibilidade_medicoes["declaracao"],
        }
        (temporaria / "proveniencia_entradas.json").write_text(
            json.dumps(proveniencia, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        manifesto_saida = _manifesto_saida(temporaria, gerado_em)
        (temporaria / "manifesto_sha256.json").write_text(
            json.dumps(manifesto_saida, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        _promover_pasta_com_retry(temporaria, destino)
    except Exception:
        shutil.rmtree(temporaria, ignore_errors=True)
        raise
    return {
        "pasta_saida": str(destino),
        "tarefas": tarefas,
        "artefatos_manifestados": manifesto_saida["N_arquivos"],
        "limitacoes": [e.limitacao_sementes for e in entradas if e.uma_semente],
    }


__all__ = [
    "ArtefatoNaoPublicavelError",
    "EntradaValidada",
    "construir_comparacao_timesnet_dilatedrnn",
    "construir_desempenho_macro",
    "construir_tabela_execucao",
    "construir_variabilidade_sementes",
    "descobrir_pastas_tarefa",
    "escapar_latex",
    "gerar_artefatos_artigo_unificado",
    "selecionar_casos_contrastantes",
    "sha256_arquivo",
    "validar_contexto_nasa",
    "validar_pasta_tarefa",
]
