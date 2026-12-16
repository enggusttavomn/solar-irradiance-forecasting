"""Run the baseline review, including ARIMA's convergence fallback.

Use CPython 3.14 with requirements-extra-baselines.txt. The default
smoke mode checks execution only. From the repository root, run the
full review with

    python -m solar_forecasting.experiments.run_review_baselines --modo completa --workers 3

Wait for active workers to finish before reusing a destination.
"""
import argparse
import concurrent.futures
import os
from pathlib import Path
import subprocess
import sys

RAIZ = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--modo", choices=["smoke", "completa"], default="smoke")
    ap.add_argument("--workers", type=int, choices=[1, 2, 3, 4], default=1)
    args = ap.parse_args()
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

    def executar(modelo):
        if modelo == "ARIMA":
            cmd = [sys.executable, "-u", "-m", "solar_forecasting.experiments.robust_arima_experiment", "--modo", args.modo]
        else:
            cmd = [sys.executable, "-u", "-m", "solar_forecasting.experiments.extra_baselines_experiment", "--modelo", modelo, "--modo", args.modo]
        retorno = subprocess.run(cmd, cwd=RAIZ, env=env, creationflags=flags)
        if retorno.returncode:
            raise RuntimeError(f"{modelo} falhou; consultar status e logs, sem substituir resultados.")

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        resultados = [pool.submit(executar, modelo) for modelo in ("GRU", "Transformer", "Informer", "ARIMA")]
        for resultado in concurrent.futures.as_completed(resultados):
            resultado.result()
    if args.modo == "completa":
        subprocess.run([sys.executable, "-m", "solar_forecasting.reporting.consolidate_extra_baselines"], cwd=RAIZ, env=env, check=True)
        subprocess.run([sys.executable, "-m", "solar_forecasting.publishing.generate_extra_baseline_tables"], cwd=RAIZ, env=env, check=True)


if __name__ == "__main__":
    main()
