"""Check the LaTeX tables and detect changes in temporary copies of both manuscripts."""

import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis import carregar
from verification.paper import conferir_artigos

RAIZ = Path(__file__).resolve().parents[1]
CONTROLE = "tables/five_model_full_horizon.tex"
QUANTIZACAO = "tables/metrics_by_precision.tex"
HISTORICO = "sections/07_historical_comparison.tex"


class TestTabelasArtigo(unittest.TestCase):
    """Verify the numeric contents and formatting of the English and Portuguese tables."""

    @classmethod
    def setUpClass(cls):
        cls.dados = carregar(RAIZ / "results")

    def test_tabelas_dos_dois_idiomas(self):
        # Each language has four precisions × four tasks × five models × three metrics.
        # Add four unquantized reductions and four historical rows of three values each.
        self.assertEqual(conferir_artigos(RAIZ, self.dados), 2 * (4 * 4 * 5 * 3 + 4 + 4 * 3))

    def test_divergencias_em_copias_dos_fontes(self):
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            for idioma in ("pt", "en"):
                for nome in (CONTROLE, QUANTIZACAO, HISTORICO):
                    arquivo = Path("papers") / idioma / nome
                    (raiz / arquivo).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(RAIZ / arquivo, raiz / arquivo)
            evidencias = Path("data/evidence")
            (raiz / evidencias).mkdir(parents=True)
            for nome in ("macro_short.csv", "macro_long.csv"):
                shutil.copyfile(RAIZ / evidencias / nome, raiz / evidencias / nome)
            self.assertEqual(conferir_artigos(raiz, self.dados), 512)
            for idioma, nome, valor, falso in (
                ("pt", CONTROLE, "47,9145", "47,9146"),
                ("en", CONTROLE, "17.54", "9.95"),
                ("en", CONTROLE, r"\underline{53.2061}", "53.2061"),
                ("pt", QUANTIZACAO, "64 níveis", "128 níveis"),
                ("pt", QUANTIZACAO, "$-$2,4914", "2,4914"),
                ("en", QUANTIZACAO, "17.6717", "17.6718"),
                ("en", QUANTIZACAO, "MAE & RMSE", "RMSE & MAE"),
                ("pt", HISTORICO, "1 mês & 14,94", "1 mês & 13,86"),
                ("en", HISTORICO, "14.87 & 6.57", "14.87 & 6.56"),
                ("en", HISTORICO, "30 d & 42.71", "%30 d & 42.71"),
            ):
                with self.subTest(idioma=idioma, arquivo=nome, valor=valor):
                    arquivo = raiz / "papers" / idioma / nome
                    original = (RAIZ / "papers" / idioma / nome).read_text(encoding="utf-8")
                    self.assertIn(valor, original)
                    arquivo.write_text(original.replace(valor, falso, 1), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        conferir_artigos(raiz, self.dados)
                    arquivo.write_text(original, encoding="utf-8")
