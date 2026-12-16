"""Protect the link between the English checkout and the original evidence."""

from importlib import import_module
from pathlib import Path

import pandas as pd
import pytest

from solar_forecasting.data_preparation.preprocessing import validar_proveniencia_localidades_ev
from solar_forecasting.utils.config import PROJECT_ROOT
from solar_forecasting.utils.helpers import localizar_arquivo_dados
from solar_forecasting.utils.paths import directory_name, project_path


def test_archived_paths_resolve_without_changing_the_stored_run_id():
    recorded = Path("dados/brutos/localidades_ev/manifesto_nsrdb.csv")
    current = Path("data/raw/ev_sites/nsrdb_manifest.csv")
    assert project_path(recorded) == current
    assert project_path(PROJECT_ROOT / recorded) == PROJECT_ROOT / current
    assert project_path(current) == current
    assert (PROJECT_ROOT / current).is_file()
    assert directory_name("atual") == "current"
    assert directory_name("sem_quantizacao") == "unquantized"
    assert directory_name("custom_run") == "custom_run"


def test_external_absolute_paths_are_left_alone():
    external = PROJECT_ROOT.parent / "dados" / "brutos" / "external.csv"
    assert project_path(external) == external


def test_legacy_import_uses_the_same_module_as_the_current_package():
    current = import_module("solar_forecasting.utils.atomic_json")
    legacy = import_module("codigo_fonte.utilitarios")
    assert legacy.localizar_arquivo_dados is localizar_arquivo_dados
    assert import_module("codigo_fonte.utilitarios.json_atomico") is current
    assert current.__name__ == "solar_forecasting.utils.atomic_json"


@pytest.mark.parametrize("folder", ["ev_sites", "localidades_ev"])
def test_missing_source_metadata_is_rejected_under_both_site_names(folder):
    incomplete = pd.DataFrame({"ghi": [42.0]})
    with pytest.raises(ValueError, match="NSRDB"):
        validar_proveniencia_localidades_ev(incomplete, Path(folder) / "site.csv")
    validar_proveniencia_localidades_ev(incomplete, Path("external") / "site.csv")


def test_raw_site_data_remains_the_preferred_default(tmp_path):
    site = tmp_path / "raw" / "ev_sites" / "site.csv"
    for path in (tmp_path / "processed" / "ghi.csv", tmp_path / "raw" / "other.csv", site):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    assert localizar_arquivo_dados((tmp_path,)) == site
