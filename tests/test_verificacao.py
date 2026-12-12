"""Casos de controle para a cadeia de evidências, sem rede e sem GPU."""

import gzip
import hashlib
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from analise import carregar, resumir
from analise.resumo import gravar
from codigo_fonte.verificar_referencias import conferir
from verificacao.evidencias import reconstruir
from verificacao.integridade import conferir_hashes
from verificacao.series import _ano_horario, conferir_protocolo, conferir_series

RAIZ = Path(__file__).resolve().parents[1]


class Integridade(unittest.TestCase):
    def test_manifesto_de_referencia(self):
        self.assertEqual(conferir_hashes(RAIZ), 190)

    def test_hash_alterado_duplicado_ou_fora_da_raiz(self):
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            (raiz / "teste").write_bytes(b"frase")
            sha = hashlib.sha256(b"frase").hexdigest()
            linha = f"{sha}  teste\n"
            for manifesto in (linha * 2, f"{sha}  ../teste\n", f"{'0'*64}  teste\n", ""):
                (raiz / "SHA256SUMS").write_text(manifesto, encoding="utf-8")
                with self.subTest(manifesto=manifesto), self.assertRaises(ValueError):
                    conferir_hashes(raiz)

    def test_cortes_origens_e_escalas(self):
        conferir_protocolo(RAIZ)
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            shutil.copytree(RAIZ / "protocolo", raiz / "protocolo")
            escala = raiz / "protocolo/escalas/daily_30/escalas_refit.csv"
            escala.write_bytes(escala.read_bytes().replace(b"2024-01-01", b"2025-01-01", 1))
            with self.assertRaisesRegex(ValueError, "Janela de escala"):
                conferir_protocolo(raiz)

    def test_anos_bissextos_e_series_integrais(self):
        self.assertEqual(conferir_series(RAIZ), (21920, 526080))

    def test_serie_horaria_invalida(self):
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "teste.csv.gz"
            for linha, mensagem in (
                ("00:00:00Z,1,0,A", "Sequência horária"),
                ("02:00:00Z,1,0,A", "Sequência horária"),
                ("01:00:00Z,2,0,A", "Identificador"),
                ("01:00:00Z,1,nan,A", "GHI inválida"),
                ("01:00:00Z,1,-1,A", "GHI inválida"),
                ("01:00:00Z,1,0,A", "incompleta"),
            ):
                with gzip.open(arquivo, "wt", encoding="utf-8") as saida:
                    saida.write("timestamp_utc,site_id_nsrdb,ghi,localidade\n")
                    saida.write("2020-01-01T00:00:00Z,1,0,A\n")
                    saida.write("2020-01-01T" + linha + "\n")
                with self.subTest(linha=linha), self.assertRaisesRegex(ValueError, mensagem):
                    _ano_horario(arquivo, 2020, {"A": "1"})


class Reproducao(unittest.TestCase):
    def test_arquivos_derivados(self):
        with TemporaryDirectory() as pasta:
            saida = Path(pasta)
            dados = reconstruir(RAIZ, saida)
            self.assertEqual(dados, carregar(RAIZ / "resultados"))
            gravar(resumir(dados), saida)
            for nome in ("metricas_locais.csv", "metricas_macro.csv", "resumo.csv", "resumo.md"):
                with self.subTest(nome=nome):
                    self.assertEqual((saida / nome).read_bytes(), (RAIZ / "resultados" / nome).read_bytes())

    def test_fonte_alterada(self):
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            shutil.copytree(RAIZ / "dados/evidencias", raiz / "dados/evidencias")
            arquivo = next((raiz / "dados/evidencias/locais").rglob("*.csv"))
            arquivo.write_bytes(arquivo.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "original"):
                reconstruir(raiz)

    def test_referencias_faltantes_e_divergentes(self):
        dados = carregar(RAIZ / "resultados")
        tarefa = "monthly_1"
        recorte = type(dados)(*(
            {k: v for k, v in tabela.items()
             if k[1] == tarefa and k[3] in {"Persistencia", "Sazonal ingenuo"}}
            for tabela in dados
        ))
        conferir(tarefa, dados, recorte)
        chave = next(iter(recorte.locais))
        recorte.locais[chave] = recorte.locais[chave]._replace(mae=999.0)
        with self.assertRaisesRegex(ValueError, "recalculado"):
            conferir(tarefa, dados, recorte)
        del recorte.locais[chave]
        with self.assertRaisesRegex(ValueError, "ausente"):
            conferir(tarefa, dados, recorte)


if __name__ == "__main__":
    unittest.main()
