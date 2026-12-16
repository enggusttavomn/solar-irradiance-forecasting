"""Keep the offline results page and local guide links usable after ZIP extraction."""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from analysis import VARIANTES, carregar
from analysis.page import pagina

RAIZ = Path(__file__).resolve().parents[1]


class Leitor(HTMLParser):
    """Collect file links, input precision choices and expandable sections from the HTML."""

    def __init__(self):
        super().__init__()
        self.arquivos = []
        self.opcoes = []
        self.selecionadas = []
        self.detalhes = 0

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)
        if tag in {"a", "img"}:
            self.arquivos.append(atributos["href" if tag == "a" else "src"])
        if tag == "input":
            self.opcoes.append(atributos["id"])
            if "checked" in atributos:
                self.selecionadas.append(atributos["id"])
        if tag == "details":
            self.detalhes += 1


class Leitura(unittest.TestCase):
    """Check the default comparison and the local targets of links in the page and guides."""

    def test_pagina_e_links_sem_rede(self):
        conteudo = (RAIZ / "index.html").read_text(encoding="utf-8")
        self.assertEqual(conteudo, pagina(carregar()))
        leitor = Leitor()
        leitor.feed(conteudo)
        self.assertEqual(tuple(leitor.opcoes), VARIANTES)
        self.assertEqual(leitor.selecionadas, ["sem_quantizacao"])
        self.assertEqual(leitor.detalhes, 16)
        self.assertEqual(sum(a.startswith("papers/pdf/") for a in leitor.arquivos), 5)
        for destino in leitor.arquivos:
            self.assertTrue((RAIZ / destino).is_file(), destino)

    def test_links_relativos_dos_guias(self):
        documentos = [*RAIZ.glob("*.md"), *RAIZ.glob("*/*.md")]
        for doc in documentos:
            if doc.parent.name == "build":
                continue
            links = re.findall(r"\]\(([^)\n]+)\)", doc.read_text(encoding="utf-8"))
            for destino in links:
                url = urlsplit(destino)
                if url.scheme in {"https", "http"}:
                    continue
                alvo = (doc.parent / unquote(url.path)).resolve()
                with self.subTest(guia=doc.name, destino=destino):
                    self.assertTrue(alvo.is_relative_to(RAIZ))
                    self.assertTrue(alvo.exists(), str(alvo))
