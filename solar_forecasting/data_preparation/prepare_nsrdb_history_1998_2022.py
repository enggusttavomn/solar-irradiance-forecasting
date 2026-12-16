"""Collect and audit the 1998–2022 NSRDB history with resumable annual runs."""
from __future__ import annotations

import json
import os
import time
import traceback

import aiohttp
import requests

from solar_forecasting.data_preparation.extended_nsrdb_history import ANOS, PASTA_ATUAL, PASTA_HISTORICO, PASTA_RELATORIO, RAIZ, agora, coletar, salvar_json, sha256
from solar_forecasting.data_preparation.nsrdb_history_aggregation import agregar


def executar() -> None:
    """Track yearly progress and verify that the code and original series stay intact."""
    caminhos_codigo = [RAIZ / "solar_forecasting/data_preparation/extended_nsrdb_history.py", RAIZ / "solar_forecasting/data_preparation/nsrdb_history_aggregation.py",
                       RAIZ / "solar_forecasting/reporting/audit_historical_aggregation.py", RAIZ / "solar_forecasting/data_preparation/prepare_nsrdb_history_1998_2022.py"]
    caminhos_anteriores = sorted(PASTA_ATUAL.glob("*.csv.gz")) + sorted((RAIZ / "data/raw/ev_sites").glob("*.csv"))
    codigo = {p.relative_to(RAIZ).as_posix(): sha256(p) for p in caminhos_codigo}
    originais = {p.relative_to(RAIZ).as_posix(): sha256(p) for p in caminhos_anteriores}
    estado = {"status": "em_execucao", "inicio_utc": agora(), "pid": os.getpid(), "codigo_sha256": codigo,
              "originais_sha256": originais, "anos_objetivo": list(ANOS), "anos_processados": []}
    destino = PASTA_RELATORIO / "status_coleta.json"
    salvar_json(estado, destino)
    try:
        for ano in ANOS:
            estado.update({"ano_atual": ano, "etapa": "coleta_e_validacao_anual", "atualizado_utc": agora()})
            salvar_json(estado, destino)
            for tentativa in range(1, 4):
                try:
                    coletar((ano,))
                    break
                except (requests.RequestException, aiohttp.ClientError, TimeoutError, ConnectionError) as exc:
                    if tentativa == 3:
                        raise
                    print(json.dumps({"ano": ano, "tentativa": tentativa, "erro_transitorio": str(exc)}), flush=True)
                    time.sleep(tentativa * 5)
            estado["anos_processados"].append(ano)
        estado.update({"etapa": "agregacao_diaria_mensal_e_auditoria", "atualizado_utc": agora()})
        salvar_json(estado, destino)
        resultado = agregar()
        for relativo, esperado in {**codigo, **originais}.items():
            if sha256(RAIZ / relativo) != esperado:
                raise ValueError(f"Arquivo anterior ou codigo mudou durante a coleta: {relativo}")
        estado.update({"status": "concluido", "etapa": "concluida", "fim_utc": agora(),
                       "auditoria_agregacao_ok": resultado["ok"], "originais_preservados": True,
                       "manifesto_historico_sha256": sha256(PASTA_HISTORICO / "history_manifest.json")})
        salvar_json(estado, destino)
        print(json.dumps({"status": "concluido", "anos": len(ANOS), "localidades": 10, "auditoria_ok": resultado["ok"]}), flush=True)
    except Exception as exc:
        estado.update({"status": "falhou", "erro": str(exc), "atualizado_utc": agora()})
        salvar_json(estado, destino)
        traceback.print_exc()
        raise


if __name__ == "__main__":
    executar()
