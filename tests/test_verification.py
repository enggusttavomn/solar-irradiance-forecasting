"""Exercise the evidence checks offline without a GPU."""

import gzip
import hashlib
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis import carregar, resumir
from analysis.summary import gravar
from solar_forecasting.verify_baselines import conferir
from verification.evidence import reconstruir
from verification.integrity import conferir_hashes
from verification.series import _ano_horario, conferir_protocolo, conferir_series

RAIZ = Path(__file__).resolve().parents[1]


class Integridade(unittest.TestCase):
    """Check the manifest, series coverage and temporal boundaries of the protocol."""

    def test_manifesto_de_referencia(self):
        self.assertEqual(conferir_hashes(RAIZ), 194)

    def test_hash_alterado_duplicado_ou_fora_da_raiz(self):
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            (raiz / "test").write_bytes(b"frase")
            sha = hashlib.sha256(b"frase").hexdigest()
            linha = f"{sha}  test\n"
            for manifesto in (linha * 2, f"{sha}  ../test\n", f"{'0'*64}  test\n", ""):
                (raiz / "SHA256SUMS").write_text(manifesto, encoding="utf-8")
                with self.subTest(manifesto=manifesto), self.assertRaises(ValueError):
                    conferir_hashes(raiz)

    def test_cortes_origens_e_escalas(self):
        """Reject a refit scale that includes observations from the 2024 test year."""
        conferir_protocolo(RAIZ)
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            shutil.copytree(RAIZ / "protocol", raiz / "protocol")
            escala = raiz / "protocol/scales/daily_30/refit_scales.csv"
            escala.write_bytes(escala.read_bytes().replace(b"2024-01-01", b"2025-01-01", 1))
            with self.assertRaisesRegex(ValueError, "Incorrect scaling window"):
                conferir_protocolo(raiz)

    def test_anos_bissextos_e_series_integrais(self):
        self.assertEqual(conferir_series(RAIZ), (21920, 526080))

    def test_serie_horaria_invalida(self):
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "teste.csv.gz"
            for linha, mensagem in (
                ("00:00:00Z,1,0,A", "Invalid hourly sequence"),
                ("02:00:00Z,1,0,A", "Invalid hourly sequence"),
                ("01:00:00Z,2,0,A", "Unexpected NSRDB identifier"),
                ("01:00:00Z,1,nan,A", "Invalid GHI"),
                ("01:00:00Z,1,-1,A", "Invalid GHI"),
                ("01:00:00Z,1,0,A", "Incomplete hourly coverage"),
            ):
                with gzip.open(arquivo, "wt", encoding="utf-8") as saida:
                    saida.write("timestamp_utc,site_id_nsrdb,ghi,localidade\n")
                    saida.write("2020-01-01T00:00:00Z,1,0,A\n")
                    saida.write("2020-01-01T" + linha + "\n")
                with self.subTest(linha=linha), self.assertRaisesRegex(ValueError, mensagem):
                    _ano_horario(arquivo, 2020, {"A": "1"})


class Reproducao(unittest.TestCase):
    """Verify the derived files and detect missing or altered evidence."""

    def test_arquivos_derivados(self):
        """Require byte-for-byte reproduction of the two metric tables and both summaries."""
        with TemporaryDirectory() as pasta:
            saida = Path(pasta)
            dados = reconstruir(RAIZ, saida)
            self.assertEqual(dados, carregar(RAIZ / "results"))
            gravar(resumir(dados), saida)
            for nome in ("site_metrics.csv", "macro_metrics.csv", "summary.csv", "summary.md"):
                with self.subTest(nome=nome):
                    self.assertEqual((saida / nome).read_bytes(), (RAIZ / "results" / nome).read_bytes())

    def test_fonte_alterada(self):
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            shutil.copytree(RAIZ / "data/evidence", raiz / "data/evidence")
            arquivo = next((raiz / "data/evidence/sites").rglob("*.csv"))
            arquivo.write_bytes(arquivo.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "original"):
                reconstruir(raiz)

    def test_referencias_faltantes_e_divergentes(self):
        dados = carregar(RAIZ / "results")
        tarefa = "monthly_1"
        recorte = type(dados)(*(
            {k: v for k, v in tabela.items()
             if k[1] == tarefa and k[3] in {"Persistencia", "Sazonal ingenuo"}}
            for tabela in dados
        ))
        conferir(tarefa, dados, recorte)
        chave = next(iter(recorte.locais))
        recorte.locais[chave] = recorte.locais[chave]._replace(mae=999.0)
        with self.assertRaisesRegex(ValueError, "recomputed"):
            conferir(tarefa, dados, recorte)
        del recorte.locais[chave]
        with self.assertRaisesRegex(ValueError, "missing"):
            conferir(tarefa, dados, recorte)


if __name__ == "__main__":
    unittest.main()
