"""Share colors, line styles and typography across both language editions."""

CORES = {
    "TimesNet": "#114BA4",
    "Transformer": "#B74406",
    "LSTM": "#007364",
    "Persistencia": "#6B588E",
    "Sazonal ingenuo": "#8D6200",
}
TINTA = "#152538"
MARCADORES = {"TimesNet": "o", "Persistencia": "v", "Sazonal ingenuo": "^", "Transformer": "s", "LSTM": "x"}
TRACOS = {
    "TimesNet": "-",
    "Persistencia": (0, (5, 2)),
    "Sazonal ingenuo": (0, (1, 1)),
    "Transformer": "--",
    "LSTM": ":",
}
PADRAO = {"font.family": "STIXGeneral", "font.size": 9, "pdf.fonttype": 42}
COMPARACOES = {
    **PADRAO,
    "mathtext.fontset": "stix",
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.2,
    "grid.linewidth": 0.5,
    "savefig.dpi": 300,
}
SEMANA = {
    **PADRAO,
    "font.size": 9.5,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8,
}


def nomes(pt: bool) -> dict[str, str]:
    """Localize the two deterministic baseline names while retaining their source identifiers."""
    if pt:
        return {"Persistencia": "Persistência", "Sazonal ingenuo": "Sazonal ingênuo"}
    return {"Persistencia": "Persistence", "Sazonal ingenuo": "Seasonal naïve"}


def numero(valor: float, pt: bool) -> str:
    """Format figure values to two decimal places using the requested decimal separator."""
    texto = f"{valor:.2f}"
    return texto.replace(".", ",") if pt else texto
