"""Preserve the previous results and report before extending the four-task study."""
from pathlib import Path
import hashlib
import json
import shutil

RAIZ = Path(__file__).resolve().parents[2]
RELATORIO = RAIZ / "results/reports/four_task_timesnet_quantization_20260927"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


def main():
    RELATORIO.mkdir(parents=True, exist_ok=True)
    destino = RELATORIO / "snapshot_anteriores.json"
    if destino.exists():
        fontes = json.loads(destino.read_text(encoding="utf-8"))
        for nome, esperado in fontes.items():
            if sha(Path(nome)) != esperado:
                raise ValueError(f"Fonte historica alterada: {nome}")
        print(f"Snapshot existente conferido: {len(fontes)} arquivos.")
        return
    arquivos = []
    for pasta in ("results/timesnet_resolution_search_20260922", "results/monthly_timesnet_search_20260920",
                  "results/monthly_timesnet_quantization_20260923", "results/reports/timesnet_quantization_20260923"):
        arquivos.extend(p for p in (RAIZ / pasta).rglob("*") if p.is_file())
    arquivos.extend(RAIZ / "solar_forecasting" / "experiments" / n for n in (
        "multiresolution_experiment.py", "hourly_timesnet_experiment.py", "extra_baselines_experiment.py",
        "multiresolution_timesnet_optimization.py", "multiresolution_timesnet_training.py", "timesnet_quantization.py",
        "timesnet_quantization_experiment.py", "monthly_timesnet_optimization.py", "timesnet_optimization_training.py"))
    pdf = RAIZ / "docs/ghi_results_2024.pdf"
    arquivos.append(pdf)
    fontes = {str(p.resolve()): sha(p) for p in sorted(set(arquivos), key=str)}
    backup = RELATORIO / "fonte_6_paginas.pdf"
    if backup.exists() and sha(backup) != sha(pdf):
        raise ValueError("Backup anterior diferente; nao sobrescrever.")
    if not backup.exists():
        shutil.copy2(pdf, backup)
    from pypdf import PdfReader
    if len(PdfReader(backup).pages) != 6:
        raise ValueError("Esperada a versao anterior com seis paginas.")
    destino.write_text(json.dumps(fontes, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Snapshot salvo: {len(fontes)} arquivos; PDF6p SHA256={sha(backup)}")


if __name__ == "__main__":
    main()
