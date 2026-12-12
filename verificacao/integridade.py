"""Confere os arquivos de referência sem atualizar o manifesto."""

import hashlib
import re
from pathlib import Path


def conferir_hashes(raiz: Path) -> int:
    linhas = (raiz / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    vistos: set[str] = set()
    for linha in linhas:
        entrada = re.fullmatch(r"([0-9a-f]{64})  ([^\\]+)", linha)
        if not entrada:
            raise ValueError("Formato incorreto no manifesto SHA256SUMS")
        sha, nome = entrada.groups()
        arquivo = (raiz / nome).resolve()
        if (nome in vistos or not arquivo.is_relative_to(raiz.resolve())
                or arquivo.relative_to(raiz.resolve()).as_posix() != nome):
            raise ValueError(f"Caminho inválido ou repetido em SHA256SUMS — {nome}")
        with arquivo.open("rb") as fluxo:
            if hashlib.file_digest(fluxo, "sha256").hexdigest() != sha:
                raise ValueError(f"SHA-256 divergente — {nome}")
        vistos.add(nome)
    if not vistos:
        raise ValueError("O manifesto SHA256SUMS está vazio")
    return len(vistos)
