"""Run Transformer and Informer on a GPU under the CPU evaluation protocol.

For the full Transformer run with torch==2.12.0+cu126, use

    python -m solar_forecasting.experiments.gpu_baselines_experiment --modelo Transformer --modo completa

Reuse the extra baseline runner's windows, selection, refit, seeds, caches
and status files. Move the network and its inputs to the GPU and return
the outputs to the CPU for loss calculation, early stopping and forecast
handling. Include GPU, CUDA and source hash in the contract to keep CPU
and GPU artifacts separate. Use map_location="cpu" when loading CUDA
checkpoints on a CPU.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

# Fix the cuBLAS workspace before CUDA starts to keep operations deterministic.
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

import torch
from torch import nn

from solar_forecasting.experiments import extra_baselines_experiment as e
from solar_forecasting.experiments import multiresolution_experiment as m

MODELOS_GPU = ("Transformer", "Informer")
TAREFAS_GPU = ("daily_30", "hourly_72_extension")
_contrato_cpu = e.contrato
_criar_baseline_cpu = e.redes.criar_baseline


def no_dispositivo(rede: nn.Module, dispositivo: torch.device) -> nn.Module:
    """Move inputs to the network's device and return its outputs to the CPU."""
    rede.to(dispositivo)
    rede.register_forward_pre_hook(lambda _, entradas: tuple(t.to(dispositivo) for t in entradas))
    rede.register_forward_hook(lambda _, __, saida: saida.cpu())
    return rede


def contrato_gpu(ctx: e.Contexto, modelo: str) -> dict:
    c = _contrato_cpu(ctx, modelo)
    c.pop("sha256_contrato")
    c["execucao"] = {"dispositivo": "cuda", "gpu": torch.cuda.get_device_name(0),
        "cuda": torch.version.cuda, "cudnn": torch.backends.cudnn.version(),
        "cublas_workspace_config": os.environ["CUBLAS_WORKSPACE_CONFIG"]}
    c["arquivos_codigo"].append({"arquivo": str(Path(__file__).resolve()), "sha256": m.sha256_arquivo(Path(__file__))})
    c["sha256_contrato"] = hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()
    return json.loads(json.dumps(c))


def ativar_gpu() -> None:
    """Override network construction and the contract while preserving the CPU training loop."""
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA indisponivel: use o ambiente com torch==2.12.0+cu126.")
    gpu = torch.device("cuda")
    e.redes.criar_baseline = lambda *a, **k: no_dispositivo(_criar_baseline_cpu(*a, **k), gpu)
    e.contrato = contrato_gpu


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tarefa", choices=list(e.TAREFAS), nargs="+", default=list(TAREFAS_GPU))
    ap.add_argument("--modelo", choices=MODELOS_GPU, required=True)
    ap.add_argument("--modo", choices=["smoke", "completa"], default="smoke")
    ap.add_argument("--saida", type=Path)
    args = ap.parse_args()
    saida = args.saida or (e.SAIDA if args.modo == "completa" else e.RAIZ / "tmp/revisao_literatura_20260912/smoke_baselines_gpu")
    ativar_gpu()
    for tarefa in args.tarefa:
        e.executar(e.preparar_contexto(tarefa, args.modo), args.modelo, saida)


if __name__ == "__main__":
    main()
