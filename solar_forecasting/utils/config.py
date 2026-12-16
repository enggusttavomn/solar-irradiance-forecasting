"""Locate project files independently of the working directory."""

from pathlib import Path


# This module lives two directories below the checkout root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Keep source observations separate from intermediate and processed datasets.
PASTA_DADOS = PROJECT_ROOT / "data"
PASTA_DADOS_BRUTOS = PASTA_DADOS / "raw"
PASTA_DADOS_INTERMEDIARIOS = PASTA_DADOS / "interim"
PASTA_DADOS_PROCESSADOS = PASTA_DADOS / "processed"

# Output and support directories used by the experiment scripts.
PASTA_CADERNOS = PROJECT_ROOT / "notebooks"
PASTA_RESULTADOS = PROJECT_ROOT / "results"
PASTA_FIGURAS = PASTA_RESULTADOS / "figures"
PASTA_METRICAS = PASTA_RESULTADOS / "metrics"
PASTA_MODELOS = PASTA_RESULTADOS / "models"
PASTA_RELATORIOS = PROJECT_ROOT / "results/reports"
PASTA_TESTES = PROJECT_ROOT / "tests"
PASTA_TOOLS = PROJECT_ROOT / "tools"

# English aliases point to the same Path objects as the original configuration.
DATA_DIR = PASTA_DADOS
RAW_DATA_DIR = PASTA_DADOS_BRUTOS
INTERIM_DATA_DIR = PASTA_DADOS_INTERMEDIARIOS
PROCESSED_DATA_DIR = PASTA_DADOS_PROCESSADOS
OUTPUTS_DIR = PASTA_RESULTADOS
FIGURES_DIR = PASTA_FIGURAS
METRICS_DIR = PASTA_METRICAS
MODELS_DIR = PASTA_MODELOS
REPORTS_DIR = PASTA_RELATORIOS
TOOLS_DIR = PASTA_TOOLS


def criar_pastas() -> None:
    """Create missing project directories and their parents. Safe to call repeatedly."""
    for directory in [
        PASTA_DADOS_BRUTOS,
        PASTA_DADOS_INTERMEDIARIOS,
        PASTA_DADOS_PROCESSADOS,
        PASTA_CADERNOS,
        PASTA_FIGURAS,
        PASTA_METRICAS,
        PASTA_MODELOS,
        PASTA_RELATORIOS,
        PASTA_TESTES,
        PASTA_TOOLS,
    ]:
        directory.mkdir(parents=True, exist_ok=True)


def garantir_diretorios() -> None:
    """Keep the historical entry point for scripts that predate criar_pastas."""
    criar_pastas()
