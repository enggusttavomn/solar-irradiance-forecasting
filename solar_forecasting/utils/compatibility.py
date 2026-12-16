"""Resolve historical pickle and joblib imports lazily.

Real packages take priority. An alias reuses the current module object so
classes loaded through both paths retain the same identity.
"""

from __future__ import annotations

import importlib
from importlib.abc import Loader, MetaPathFinder
from importlib.util import spec_from_loader
import json
from pathlib import Path
import sys


REGISTRO_MIGRACAO = (
    Path(__file__).resolve().parents[2]
    / "docs/organization/code_migration_20261027.json"
)


class _CarregadorAlias(Loader):
    def __init__(self, origem: str, destino: str) -> None:
        self.origem = origem
        self.destino = destino
        self.atributos = {}

    def create_module(self, spec):
        modulo = importlib.import_module(self.destino)
        # Import machinery can assign the alias name to the loaded module. Restore the
        # canonical metadata for other callers.
        self.atributos = {
            atributo: getattr(modulo, atributo, None)
            for atributo in ("__spec__", "__loader__", "__package__", "__name__")
        }
        return modulo

    def exec_module(self, modulo) -> None:
        for atributo, valor in self.atributos.items():
            setattr(modulo, atributo, valor)
        sys.modules[self.origem] = modulo


class _CarregadorPacoteVirtual(Loader):
    """Expose legacy package paths without changing the live modules' metadata."""

    def __init__(self, target: str | None = None) -> None:
        self.target = target

    def create_module(self, spec):
        return None

    def exec_module(self, modulo) -> None:
        modulo.__doc__ = "Compatibility namespace for archived imports."
        if self.target:
            # A historical module later became a package. Allow its children to
            # resolve while forwarding the earlier functions on first access.
            def lookup(name):
                return getattr(importlib.import_module(self.target), name)

            modulo.__getattr__ = lookup


class _AliasesHistoricos(MetaPathFinder):
    def __init__(self, registro: Path, aliases: dict[str, str]) -> None:
        self._registro_aliases_codigo_fonte = str(registro.resolve())
        self.aliases = {origem: destino for origem, destino in aliases.items()
                        if origem != destino}
        self.pacotes = set()
        for nome in self.aliases:
            partes = nome.split(".")
            self.pacotes.update(".".join(partes[:i]) for i in range(1, len(partes)))

    def find_spec(self, fullname, path=None, target=None):
        if fullname in self.pacotes:
            return spec_from_loader(
                fullname, _CarregadorPacoteVirtual(self.aliases.get(fullname)),
                origin="legacy package", is_package=True,
            )
        if fullname in self.aliases:
            return spec_from_loader(
                fullname, _CarregadorAlias(fullname, self.aliases[fullname]),
                origin="legacy alias", is_package=False,
            )
        return None


def instalar_aliases() -> _AliasesHistoricos | None:
    """Install one finder per local registry and defer imports until requested."""
    if not REGISTRO_MIGRACAO.is_file():
        return None
    identificador = str(REGISTRO_MIGRACAO.resolve())
    for finder in sys.meta_path:
        if getattr(finder, "_registro_aliases_codigo_fonte", None) == identificador:
            return finder
    registro = json.loads(REGISTRO_MIGRACAO.read_text(encoding="utf-8"))
    aliases = registro.get("modulos", {})
    if not isinstance(aliases, dict) or any(
        not isinstance(origem, str) or not isinstance(destino, str)
        for origem, destino in aliases.items()
    ):
        raise ValueError("Invalid module aliases in the migration registry.")
    finder = _AliasesHistoricos(REGISTRO_MIGRACAO, aliases)
    sys.meta_path.append(finder)
    return finder
