"""Verify the reference files against the existing SHA-256 manifest."""

import hashlib
import re
from pathlib import Path


def conferir_hashes(raiz: Path) -> int:
    """Return the number of verified files after checking paths, duplicates and digests."""
    linhas = (raiz / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    vistos: set[str] = set()
    for linha in linhas:
        entrada = re.fullmatch(r"([0-9a-f]{64})  ([^\\]+)", linha)
        if not entrada:
            raise ValueError("Invalid entry format in SHA256SUMS")
        sha, nome = entrada.groups()
        arquivo = (raiz / nome).resolve()
        if (nome in vistos or not arquivo.is_relative_to(raiz.resolve())
                or arquivo.relative_to(raiz.resolve()).as_posix() != nome):
            raise ValueError(f"Invalid or duplicate path in SHA256SUMS — {nome}")
        with arquivo.open("rb") as fluxo:
            if hashlib.file_digest(fluxo, "sha256").hexdigest() != sha:
                raise ValueError(f"SHA-256 mismatch — {nome}")
        vistos.add(nome)
    if not vistos:
        raise ValueError("The SHA256SUMS manifest is empty")
    return len(vistos)
