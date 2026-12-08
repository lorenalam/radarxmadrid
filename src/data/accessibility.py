"""Códigos de accesibilidad del portal (`1`, `1,6`, `1,5,6`...)."""
import pandas as pd

ACCESIBLE = "1"  # 0 no accesible, 1 accesible, 2 parcial, 3 sin información
LENGUA_SIGNOS = "4"
PODOTACTIL = "5"
BUCLE_INDUCCION = "6"


def has_code(codes: pd.Series, code: str) -> pd.Series:
    """True si la lista de códigos (separados por coma) incluye `code`."""
    return codes.astype("string").str.split(",").map(lambda xs: isinstance(xs, list) and code in [x.strip() for x in xs]).astype(bool)
