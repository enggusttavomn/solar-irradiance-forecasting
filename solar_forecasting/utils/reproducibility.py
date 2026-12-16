"""Record the inputs, environment and random seeds behind a scientific run.

Read installed package metadata without importing training libraries. Hashing
each input and the canonical configuration ties the manifest to a specific run.

Example at the start of training

    seed = 42
    definir_seed_global(seed)
    salvar_manifesto(
        "results/manifesto_execucao.json",
        arquivos_entrada=["data/raw/local.csv", "requirements.txt"],
        configuracao={"frequencia": "mensal", "horizonte": 1},
        seed=seed,
        raiz_projeto=".",
    )

Pass the same seed to each estimator that exposes random_state, including
scikit-learn and XGBoost estimators.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import platform
import random
import sys
import warnings
from datetime import date, datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence


VERSAO_ESQUEMA_MANIFESTO = 1

# Map each manifest label to the installed distribution that can affect numerical
# results or generated artifacts.
DEPENDENCIAS_CIENTIFICAS: Mapping[str, str] = {
    "numpy": "numpy",
    "pandas": "pandas",
    "scipy": "scipy",
    "pvlib": "pvlib",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "scikit-learn": "scikit-learn",
    "xgboost": "xgboost",
    "joblib": "joblib",
    "tensorflow": "tensorflow",
    "keras": "keras",
    "torch": "torch",
    "gluonts": "gluonts",
    "lightning": "lightning",
    "pytorch-lightning": "pytorch-lightning",
}


def _valor_json(valor: Any) -> Any:
    """Convert common scientific types to a stable JSON representation."""

    if dataclasses.is_dataclass(valor) and not isinstance(valor, type):
        return dataclasses.asdict(valor)
    if isinstance(valor, Path):
        return valor.as_posix()
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    if isinstance(valor, set):
        return sorted(valor, key=str)

    # Use the conversion protocol to handle scalar values without importing NumPy.
    if hasattr(valor, "item") and callable(valor.item):
        try:
            return valor.item()
        except (TypeError, ValueError):
            pass
    if hasattr(valor, "tolist") and callable(valor.tolist):
        try:
            return valor.tolist()
        except (TypeError, ValueError):
            pass

    raise TypeError(
        f"Objeto do tipo {type(valor).__name__!r} nao e serializavel em JSON"
    )


def json_canonico(valor: Any) -> str:
    """Sort keys and remove optional spaces to hash equivalent dictionaries identically."""

    return json.dumps(
        valor,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
        default=_valor_json,
    )


def sha256_configuracao(configuracao: Any) -> str:
    """Hash the canonical JSON representation of an experiment configuration."""

    return hashlib.sha256(json_canonico(configuracao).encode("utf-8")).hexdigest()


def sha256_arquivo(caminho: str | Path, tamanho_bloco: int = 1024 * 1024) -> str:
    """Read large files in chunks while computing their SHA-256."""

    if tamanho_bloco <= 0:
        raise ValueError("tamanho_bloco deve ser positivo")

    arquivo = Path(caminho)
    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo de entrada inexistente: {arquivo}")

    digest = hashlib.sha256()
    with arquivo.open("rb") as fluxo:
        for bloco in iter(lambda: fluxo.read(tamanho_bloco), b""):
            digest.update(bloco)
    return digest.hexdigest()


def versoes_dependencias(
    dependencias: Mapping[str, str] | None = None,
) -> dict[str, str | None]:
    """Read installed versions by distribution name. Missing packages map to None."""

    selecionadas = (
        DEPENDENCIAS_CIENTIFICAS if dependencias is None else dependencias
    )
    versoes: dict[str, str | None] = {}
    for nome_exibido, distribuicao in selecionadas.items():
        try:
            versoes[nome_exibido] = version(distribuicao)
        except PackageNotFoundError:
            versoes[nome_exibido] = None
    return dict(sorted(versoes.items()))


def definir_seed_global(
    seed: int = 42,
    *,
    configurar_tensorflow: bool = True,
    operacoes_tensorflow_deterministicas: bool = True,
    configurar_pytorch: bool = False,
    operacoes_pytorch_deterministicas: bool = True,
) -> dict[str, Any]:
    """Seed the requested libraries and report the settings actually applied.

    Set PYTHONHASHSEED before starting Python to control hash randomization
    in this process. Changes here affect future subprocesses. TensorFlow and
    PyTorch load only when explicitly enabled by the corresponding options.
    """

    if (
        isinstance(seed, bool)
        or not isinstance(seed, int)
        or not 0 <= seed < 2**32
    ):
        raise ValueError("seed deve ser um inteiro no intervalo [0, 2**32)")

    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)

    import numpy as np

    np.random.seed(seed)
    estado: dict[str, Any] = {
        "seed": seed,
        "python_random": True,
        "numpy": True,
        "tensorflow": False,
        "tensorflow_deterministico": False,
        "pytorch": False,
        "pytorch_deterministico": False,
    }

    if configurar_tensorflow:
        if operacoes_tensorflow_deterministicas:
            # The library reads this variable during import.
            os.environ["TF_DETERMINISTIC_OPS"] = "1"

        try:
            import tensorflow as tf
        except ImportError:
            warnings.warn(
                "TensorFlow nao esta instalado; sua semente nao foi configurada.",
                RuntimeWarning,
                stacklevel=2,
            )
        else:
            tf.keras.utils.set_random_seed(seed)
            estado["tensorflow"] = True

            if operacoes_tensorflow_deterministicas:
                try:
                    tf.config.experimental.enable_op_determinism()
                    estado["tensorflow_deterministico"] = True
                except (AttributeError, RuntimeError) as erro:
                    warnings.warn(
                        "Nao foi possivel ativar determinismo no TensorFlow: "
                        f"{erro}",
                        RuntimeWarning,
                        stacklevel=2,
                    )

    if configurar_pytorch:
        try:
            import torch
        except ImportError:
            warnings.warn(
                "PyTorch nao esta instalado; sua semente nao foi configurada.",
                RuntimeWarning,
                stacklevel=2,
            )
        else:
            torch.manual_seed(seed)
            if torch.cuda.is_available():
                torch.cuda.manual_seed_all(seed)
            estado["pytorch"] = True

            if operacoes_pytorch_deterministicas:
                try:
                    torch.use_deterministic_algorithms(True)
                    if hasattr(torch.backends, "cudnn"):
                        torch.backends.cudnn.benchmark = False
                        torch.backends.cudnn.deterministic = True
                    estado["pytorch_deterministico"] = True
                except (AttributeError, RuntimeError) as erro:
                    warnings.warn(
                        "Nao foi possivel ativar determinismo no PyTorch: "
                        f"{erro}",
                        RuntimeWarning,
                        stacklevel=2,
                    )
    return estado


def _nome_portavel(caminho: Path, raiz_projeto: Path | None) -> str:
    """Prefer a repository-relative path when the input belongs to this checkout."""

    if raiz_projeto is not None:
        try:
            return caminho.resolve().relative_to(raiz_projeto.resolve()).as_posix()
        except ValueError:
            pass
    return caminho.as_posix()


def metadados_arquivos(
    caminhos: Iterable[str | Path],
    *,
    raiz_projeto: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Record each input path, size and SHA-256 in a reproducible order."""

    raiz = Path(raiz_projeto) if raiz_projeto is not None else None
    arquivos: list[dict[str, Any]] = []
    for caminho_original in caminhos:
        caminho = Path(caminho_original)
        if not caminho.is_file():
            raise FileNotFoundError(f"Arquivo de entrada inexistente: {caminho}")
        arquivos.append(
            {
                "caminho": _nome_portavel(caminho, raiz),
                "tamanho_bytes": caminho.stat().st_size,
                "sha256": sha256_arquivo(caminho),
            }
        )
    return sorted(arquivos, key=lambda item: item["caminho"])


def construir_manifesto(
    *,
    arquivos_entrada: Sequence[str | Path] = (),
    configuracao: Any | None = None,
    seed: int = 42,
    raiz_projeto: str | Path | None = None,
    metadados: Mapping[str, Any] | None = None,
    dependencias: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Build the manifest to store alongside the experiment results."""

    if (
        isinstance(seed, bool)
        or not isinstance(seed, int)
        or not 0 <= seed < 2**32
    ):
        raise ValueError("seed deve ser um inteiro no intervalo [0, 2**32)")

    config = {} if configuracao is None else configuracao
    manifesto: dict[str, Any] = {
        "versao_esquema": VERSAO_ESQUEMA_MANIFESTO,
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "seed": seed,
        "ambiente": {
            "python": platform.python_version(),
            "implementacao_python": platform.python_implementation(),
            "plataforma": platform.platform(),
            "executavel": Path(sys.executable).name,
            "dependencias": versoes_dependencias(dependencias),
        },
        "configuracao": config,
        "configuracao_sha256": sha256_configuracao(config),
        "arquivos_entrada": metadados_arquivos(
            arquivos_entrada,
            raiz_projeto=raiz_projeto,
        ),
    }
    if metadados:
        manifesto["metadados"] = dict(metadados)
    return manifesto


def salvar_json(valor: Any, caminho: str | Path) -> Path:
    """Atomically write a human-readable UTF-8 JSON file with stable formatting."""

    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_name(f".{destino.name}.tmp")
    try:
        conteudo = json.dumps(
            valor,
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
            allow_nan=False,
            default=_valor_json,
        )
        temporario.write_text(f"{conteudo}\n", encoding="utf-8")
        os.replace(temporario, destino)
    finally:
        if temporario.exists():
            temporario.unlink()
    return destino


def salvar_manifesto(
    caminho: str | Path,
    **parametros: Any,
) -> dict[str, Any]:
    """Save the manifest and return its persisted JSON values."""

    manifesto = construir_manifesto(**parametros)
    # Normalize tuples, paths and scientific scalars so callers receive the same types
    # they would read from disk.
    manifesto_persistido = json.loads(json_canonico(manifesto))
    salvar_json(manifesto_persistido, caminho)
    return manifesto_persistido
