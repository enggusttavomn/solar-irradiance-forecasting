"""Resolve relocated files and read archived sources for historical audits.

The lookup uses a local registry and ZIP archive without loading model weights.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import posixpath
import zipfile

from .paths import project_path


RAIZ_PROJETO = Path(__file__).resolve().parents[2]
REGISTRO_MIGRACAO = (
    RAIZ_PROJETO / "docs/organization/code_migration_20261027.json"
)


def _normalizar(caminho: str | os.PathLike[str]) -> str:
    return posixpath.normpath(os.fspath(caminho).replace("\\", "/"))


def _registro() -> dict:
    registro = json.loads(REGISTRO_MIGRACAO.read_text(encoding="utf-8"))
    if not isinstance(registro.get("arquivos"), dict):
        raise ValueError("Registro de migração sem o dicionário 'arquivos'.")
    if not isinstance(registro.get("fontes_arquivadas"), str):
        raise ValueError("Registro de migração sem o caminho 'fontes_arquivadas'.")
    return registro


def _relativo_local(caminho: str | os.PathLike[str]) -> tuple[str | None, bool]:
    """Recognize relative paths and absolute paths within this checkout."""
    texto = _normalizar(caminho)
    raiz = _normalizar(RAIZ_PROJETO)
    comparar = str.casefold if os.name == "nt" else lambda s: s
    texto_comparado, raiz_comparada = comparar(texto), comparar(raiz)
    if texto_comparado == raiz_comparada:
        return ".", True
    if texto_comparado.startswith(raiz_comparada + "/"):
        return texto[len(raiz) + 1 :], True
    if Path(os.fspath(caminho)).is_absolute() or PureWindowsPath(texto).is_absolute():
        return None, True
    return texto, False


def _mapear_relativo(relativo: str, registro: dict) -> str:
    arquivos = {_normalizar(antigo): _normalizar(novo)
                for antigo, novo in registro["arquivos"].items()}
    if relativo in arquivos:
        return arquivos[relativo]
    # Both historical output folders now live under results.
    for antigo, novo in (("relatorios", "results/reports"),
                         ("output/pdf", "results/pdf")):
        if relativo == antigo:
            return novo
        if relativo.startswith(antigo + "/"):
            return novo + relativo[len(antigo) :]
    return project_path(relativo).as_posix()


def caminho_atual(caminho: str | os.PathLike[str]) -> Path:
    """Translate a local path and preserve whether it was absolute or relative.

    Paths outside the checkout pass through unchanged. Join a relative result
    to RAIZ_PROJETO when an absolute path is required.
    """
    relativo, absoluto = _relativo_local(caminho)
    if relativo is None:
        return Path(caminho)
    destino = Path(_mapear_relativo(relativo, _registro()))
    return RAIZ_PROJETO / destino if absoluto else destino


def _membros_historicos(relativo: str | None, registro: dict) -> list[str]:
    if relativo is None:
        return []
    # Prefer the exact member name. Reverse lookup supports new paths, with the same
    # digest check for each candidate.
    candidatos = [relativo]
    for antigo, novo in registro["arquivos"].items():
        if _normalizar(novo) == relativo and _normalizar(antigo) not in candidatos:
            candidatos.append(_normalizar(antigo))
    return candidatos


def _validar_hash(conteudo: bytes, esperado: str | None, origem: str) -> bytes:
    if esperado is not None:
        esperado = esperado.lower()
        if len(esperado) != 64 or any(c not in "0123456789abcdef" for c in esperado):
            raise ValueError("SHA-256 esperado deve conter 64 caracteres hexadecimais.")
        obtido = hashlib.sha256(conteudo).hexdigest()
        if obtido != esperado:
            raise ValueError(
                f"SHA-256 divergente em {origem}: esperado {esperado}, obtido {obtido}."
            )
    return conteudo


def ler_fonte_historica(
    caminho: str | os.PathLike[str], sha256_esperado: str | None = None
) -> bytes:
    """Read historical bytes from the archive without extracting any files.

    When no member exists, the working file is acceptable only if its digest
    matches the supplied SHA-256. Corrupt archives and mismatches raise errors.
    """
    registro = _registro()
    relativo, _ = _relativo_local(caminho)
    arquivo_zip = Path(registro["fontes_arquivadas"])
    if not arquivo_zip.is_absolute():
        arquivo_zip = RAIZ_PROJETO / arquivo_zip
    if arquivo_zip.is_file():
        with zipfile.ZipFile(arquivo_zip) as arquivo:
            nomes = set(arquivo.namelist())
            divergencias = []
            for membro in _membros_historicos(relativo, registro):
                if membro in nomes:
                    try:
                        return _validar_hash(
                            arquivo.read(membro), sha256_esperado,
                            f"{arquivo_zip.name}:{membro}",
                        )
                    except ValueError as erro:
                        divergencias.append(str(erro))
            if divergencias:
                raise ValueError("; ".join(divergencias))
    if sha256_esperado is None:
        raise FileNotFoundError(
            f"Fonte histórica não encontrada no ZIP: {caminho}. "
            "Para consultar um arquivo atual é necessário informar o SHA-256 esperado."
        )
    atual = caminho_atual(caminho)
    if relativo is not None and not atual.is_absolute():
        atual = RAIZ_PROJETO / atual
    return _validar_hash(atual.read_bytes(), sha256_esperado, str(atual))


def verificar_fonte_historica(
    caminho: str | os.PathLike[str], sha256_esperado: str
) -> bool:
    """Return True after verification. Raise on a missing or mismatched source."""
    ler_fonte_historica(caminho, sha256_esperado)
    return True
