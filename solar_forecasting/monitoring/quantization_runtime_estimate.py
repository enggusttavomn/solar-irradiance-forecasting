"""Estimate remaining runtime from local metadata for a single job.

The caller supplies records for one contract, phase, model and case.
The range is a heuristic for the remaining seeds. It excludes audits,
other work and human review.
"""
from __future__ import annotations

from datetime import datetime, timezone
import math
from numbers import Real


def _instante(valor):
    if isinstance(valor, str):
        try:
            valor = datetime.fromisoformat(valor.replace('Z', '+00:00'))
        except ValueError:
            return None
    if not isinstance(valor, datetime) or valor.tzinfo is None:
        return None
    try:
        return valor.astimezone(timezone.utc)
    except (OverflowError, ValueError):
        return None


def _duracao(valor):
    if isinstance(valor, bool) or not isinstance(valor, Real):
        return None
    valor = float(valor)
    return valor if math.isfinite(valor) and valor > 0 else None


def estimar_restante(registros, total, agora, inicio=None,
                     executando=False, encerrando=False):
    """Return a range in seconds for the remaining seeds in this job.

    Every record counts as completed. Use up to eight valid durations,
    ordered by completion time in UTC. Input order breaks ties and orders
    records with missing timestamps. The start time must belong to the
    current attempt.
    """
    if isinstance(total, bool) or not isinstance(total, int) or total < 0:
        raise ValueError('total deve ser um inteiro nao negativo')
    registros = list(registros)
    restantes = max(0, total - len(registros))
    amostras = []
    for indice, registro in enumerate(registros):
        duracao = _duracao(registro.get('duracao_s'))
        if duracao is not None:
            instante = _instante(registro.get('concluido_em_utc'))
            chave = instante.timestamp() if instante else float('-inf')
            amostras.append((chave, indice, duracao))
    duracoes = [item[2] for item in sorted(amostras)[-8:]]
    resposta = {
        'status': 'sem_base', 'min_s': None, 'max_s': None,
        'amostras': len(duracoes), 'restantes': restantes,
        'recalibrado': False, 'tipo': 'faixa_heuristica',
    }
    if encerrando or (executando and restantes == 0):
        resposta['status'] = 'finalizando'
        return resposta
    if restantes == 0:
        resposta.update(status='concluido', min_s=0.0, max_s=0.0)
        return resposta
    if not duracoes:
        return resposta

    # Widen the observed range further when fewer than three durations are available.
    # Estimate each phase and model from its own observations.
    fator_min, fator_max = (0.5, 2.0) if len(duracoes) < 3 else (0.65, 1.5)
    por_seed_min = min(duracoes) * fator_min
    por_seed_max = max(duracoes) * fator_max
    atual_min, atual_max = por_seed_min, por_seed_max
    agora_utc, inicio_utc = _instante(agora), _instante(inicio)
    if executando and agora_utc and inicio_utc and inicio_utc <= agora_utc:
        ancoras = [inicio_utc]
        for registro in registros:
            fim = _instante(registro.get('concluido_em_utc'))
            if fim and inicio_utc <= fim <= agora_utc:
                ancoras.append(fim)
        decorrido = (agora_utc - max(ancoras)).total_seconds()
        if decorrido >= por_seed_max:
            # This seed has exceeded the upper estimate. Retain a positive range
            # to convey that its completion time is still uncertain.
            resposta['recalibrado'] = True
            atual_min = max(por_seed_min * 0.25, decorrido * 0.1)
            atual_max = max(por_seed_max, decorrido * 0.5, atual_min)
        else:
            atual_min = max(por_seed_min * 0.15, por_seed_min - decorrido)
            atual_max = max(por_seed_max * 0.3, por_seed_max - decorrido)

    resposta.update(
        status='estimado',
        min_s=atual_min + (restantes - 1) * por_seed_min,
        max_s=atual_max + (restantes - 1) * por_seed_max,
    )
    return resposta