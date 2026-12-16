"""Test the published metrics and reject corrupted or incompatible inputs."""

import csv
import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from analysis import VARIANTES, carregar, resumir, validar
from analysis.__main__ import main
from analysis.summary import gravar

PASTA = Path(__file__).resolve().parents[1] / "results"


def _linhas(nome: str) -> list[dict[str, str]]:
    with (PASTA / nome).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


class TestAuditoria(unittest.TestCase):
    """Check full coverage of the study design and the aggregation of site metrics."""

    @classmethod
    def setUpClass(cls):
        cls.macro = _linhas("macro_metrics.csv")
        cls.locais = _linhas("site_metrics.csv")

    def test_grade_e_horizontes_mensais_distintos(self):
        """Keep the one-month task separate from the first step of the six-month task."""
        dados = validar(self.macro, self.locais)
        self.assertEqual((len(dados.macro), len(dados.locais)), (240, 2400))
        mes = dados.macro["sem_quantizacao", "monthly_1", 1, "TimesNet"]
        primeiro_passo = dados.macro["sem_quantizacao", "monthly_6", 1, "TimesNet"]
        self.assertNotEqual(mes.mae, primeiro_passo.mae)
        self.assertNotAlmostEqual(mes.rmse**2, mes.mse)

    def test_rejeita_chaves_ausentes_e_duplicadas(self):
        for nome, tabela in (("macro", self.macro), ("locais", self.locais)):
            for erro, alterada in (
                ("Incomplete grid", tabela[:-1]),
                ("Duplicate key", [tabela[1], *tabela[1:]]),
            ):
                with self.subTest(nome=nome, erro=erro), self.assertRaisesRegex(ValueError, erro):
                    entradas = {"macro": self.macro, "locais": self.locais, nome: alterada}
                    validar(**entradas)

    def test_rejeita_mistura_de_protocolos(self):
        for campo, valor in (
            ("regime", "historico"),
            ("particao", "validacao"),
            ("modelo", "Informer"),
            ("tarefa", "monthly_12"),
            ("variante", "q8"),
            ("horizonte", "99"),
            ("N_localidades", "9"),
            ("N_pontos", "1"),
            ("N_origens", "1"),
        ):
            with self.subTest(campo=campo), self.assertRaisesRegex(ValueError, "macro_metrics.csv"):
                validar([self.macro[0] | {campo: valor}, *self.macro[1:]], self.locais)

    def test_rejeita_localidade_horizonte_ou_fonte_invalidos(self):
        for campo, valor in (
            ("tipo_horizonte", "lead_exato"),
            ("localidade", "Outra localidade"),
            ("fonte", "arquivo_incompativel.csv"),
            ("MAE_wm2", "-1.0"),
            ("MSE_w2m4", "0.0"),
            ("R2", "1.02"),
        ):
            with self.subTest(campo=campo), self.assertRaisesRegex(ValueError, "site_metrics.csv"):
                validar(self.macro, [self.locais[0] | {campo: valor}, *self.locais[1:]])

    def test_rejeita_valores_nao_finitos(self):
        for valor in ("NaN", "inf", "-inf"):
            with self.subTest(valor=valor), self.assertRaisesRegex(ValueError, "Non-finite metric"):
                validar([self.macro[0] | {"RMSE_wm2": valor}, *self.macro[1:]], self.locais)

    def test_recalcula_cada_metrica_macro(self):
        for campo in ("MAE_wm2", "MSE_w2m4", "RMSE_wm2", "nRMSE", "R2"):
            linha = self.macro[0]
            adulterada = linha | {campo: str(float(linha[campo]) - 0.01)}
            with self.subTest(campo=campo), self.assertRaisesRegex(
                ValueError, f"{campo} differs from the site mean"
            ):
                validar([adulterada, *self.macro[1:]], self.locais)

    def test_rejeita_cabecalho_com_coluna_duplicada(self):
        with TemporaryDirectory() as pasta:
            cabecalho = ",".join(self.macro[0]) + ",modelo\n"
            (Path(pasta) / "macro_metrics.csv").write_text(cabecalho, encoding="utf8")
            with self.assertRaisesRegex(ValueError, "Unexpected header"):
                carregar(Path(pasta))

    def test_ordem_das_linhas_nao_altera_relatorios(self):
        original = resumir(carregar(PASTA))
        invertido = resumir(validar(reversed(self.macro), reversed(self.locais)))
        with TemporaryDirectory() as pasta:
            a, b = Path(pasta) / "a", Path(pasta) / "b"
            gravar(original, a)
            gravar(invertido, b)
            for nome in ("summary.md", "summary.csv"):
                self.assertEqual((a / nome).read_bytes(), (b / nome).read_bytes())
            with (a / "summary.csv").open(encoding="utf8") as arquivo:
                self.assertEqual(len(list(csv.DictReader(arquivo))), 16)
            texto = (a / "summary.md").read_text(encoding="utf8")
            self.assertEqual(texto.count("\n## "), 4)
            self.assertIn("17.54%", texto)


class TestResumo(unittest.TestCase):
    """Check model rankings, site wins and percentage reductions at the final horizons."""

    @classmethod
    def setUpClass(cls):
        cls.resumo = {(r.variante, r.tarefa): r for r in resumir(carregar(PASTA))}

    def test_liderancas_por_metrica_e_por_variante(self):
        esperado = (
            ("hourly_72_extension", "TimesNet", "TimesNet", 10),
            ("daily_30", "TimesNet", "Transformer", 9),
            ("monthly_1", "Transformer", "Transformer", 2),
            ("monthly_6", "TimesNet", "Transformer", 3),
        )
        self.assertEqual(len(self.resumo), 16)
        for variante in VARIANTES:
            for tarefa, mae, rmse, vitorias in esperado:
                with self.subTest(variante=variante, tarefa=tarefa):
                    r = self.resumo[variante, tarefa]
                    self.assertEqual((r.lider_mae, r.lider_rmse), (mae, rmse))
                    self.assertEqual(r.vitorias_locais_timesnet_mae, vitorias)
                    self.assertGreater(r.reducao_timesnet_vs_referencia_pct, 0)
        self.assertEqual(self.resumo["q256", "hourly_72_extension"].segundo_mae, "LSTM")

    def test_comparadores_e_ganhos_nao_se_confundem(self):
        """Distinguish the lead over the runner-up from the gain over a deterministic baseline."""
        for tarefa, ganho_lider, ganho_timesnet in (
            ("hourly_72_extension", 9.95, 17.54),
            ("daily_30", 3.90, 28.25),
            ("monthly_1", 5.32, 18.22),
            ("monthly_6", 1.61, 21.13),
        ):
            with self.subTest(tarefa=tarefa):
                r = self.resumo["sem_quantizacao", tarefa]
                self.assertEqual(round(r.reducao_lider_vs_segundo_pct, 2), ganho_lider)
                self.assertEqual(round(r.reducao_timesnet_vs_referencia_pct, 2), ganho_timesnet)
                referencia = (
                    "Persistencia" if tarefa == "hourly_72_extension" else "Sazonal ingenuo"
                )
                self.assertEqual(r.referencia_mae, referencia)


class TestLinhaDeComando(unittest.TestCase):
    """Check when the analysis command may write reports."""

    def test_verificar_nao_escreve_e_execucao_normal_gera_dois_arquivos(self):
        with (
            TemporaryDirectory() as pasta,
            patch("analysis.__main__.RAIZ", Path(pasta)),
            redirect_stdout(io.StringIO()),
        ):
            with patch.object(sys, "argv", ["analysis", "--verificar"]):
                self.assertEqual(main(), 0)
            self.assertFalse((Path(pasta) / "build").exists())
            with patch.object(sys, "argv", ["analysis"]):
                self.assertEqual(main(), 0)
            saida = Path(pasta) / "build" / "analysis"
            self.assertEqual({p.name for p in saida.iterdir()}, {"summary.csv", "summary.md"})

    def test_falha_de_validacao_retorna_erro_sem_gravar(self):
        with (
            patch.object(sys, "argv", ["analysis"]),
            patch("analysis.__main__.carregar", side_effect=ValueError("Invalid grid")),
            patch("analysis.__main__.gravar") as escrever,
            redirect_stderr(io.StringIO()) as erros,
        ):
            self.assertEqual(main(), 1)
            escrever.assert_not_called()
            self.assertIn("Invalid grid", erros.getvalue())
