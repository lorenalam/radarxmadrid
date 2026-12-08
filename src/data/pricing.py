"""Precio orientativo para los eventos sin información de precio.

No sustituye al dato real: añade columnas aparte (`precio_clase`, `p_pago`,
`precio_orientativo_eur`). Se apoya en lo que sí sabemos de eventos parecidos:
1. mismo título (series), 2. misma sede, 3. misma categoría, 4. media global.
Cada nivel se "encoge" hacia el anterior cuando tiene pocos ejemplos (suavizado bayesiano).
"""
import numpy as np
import pandas as pd

PESO_CATEGORIA = 2.0  # equivale a 2 eventos "virtuales" con la tasa global
PESO_SEDE = 3.0  # equivale a 3 eventos "virtuales" con la tasa de su categoría
UMBRAL_GRATUITO = 0.15  # p_pago por debajo: probablemente gratuito
UMBRAL_PAGO = 0.60  # p_pago por encima: probablemente de pago


class _Tablas:
    """Cuentas de eventos de pago / conocidos por título, sede y categoría."""

    def __init__(self, conocidos: pd.DataFrame):
        self.k = conocidos
        self.pago_global = conocidos["pago"].mean()
        self.precio_global = conocidos.loc[conocidos["pago"], "precio_eur"].median()

    def _grupo(self, columna: str, valor, excluir: int | None) -> pd.DataFrame:
        d = self.k
        if excluir is not None:
            d = d.drop(index=excluir, errors="ignore")
        return d[d[columna] == valor] if pd.notna(valor) else d.iloc[0:0]

    def p_pago(self, fila: pd.Series, excluir: int | None = None) -> float:
        titulo = self._grupo("titulo", fila["titulo"], excluir)
        if len(titulo):  # la misma actividad en otra fecha: manda lo que ya sabemos
            return float(titulo["pago"].mean())
        cat = self._grupo("categoria", fila["categoria"], excluir)
        p_cat = (cat["pago"].sum() + PESO_CATEGORIA * self.pago_global) / (len(cat) + PESO_CATEGORIA)
        sede = self._grupo("instalacion", fila["instalacion"], excluir)
        return float((sede["pago"].sum() + PESO_SEDE * p_cat) / (len(sede) + PESO_SEDE))

    def precio(self, fila: pd.Series, excluir: int | None = None) -> float:
        """Mediana de los precios de pago conocidos: sede (>=2), categoría (>=3) o global."""
        for columna, minimo in (("instalacion", 2), ("categoria", 3)):
            pagos = self._grupo(columna, fila[columna], excluir)
            pagos = pagos[pagos["pago"]]["precio_eur"]
            if len(pagos) >= minimo:
                return float(pagos.median())
        return float(self.precio_global)


def _clase(p: float) -> str:
    if p < UMBRAL_GRATUITO:
        return "probable_gratuito"
    return "probable_pago" if p >= UMBRAL_PAGO else "incierto"


def add_price_estimates(eventos: pd.DataFrame) -> pd.DataFrame:
    """Añade `p_pago`, `precio_clase` y `precio_orientativo_eur`; el dato real no se modifica."""
    df = eventos.copy()
    conocidos = df[df["precio_origen"] != "sin_dato"].assign(pago=lambda d: d["precio_origen"] == "texto")
    tablas = _Tablas(conocidos)
    sin_dato = df["precio_origen"] == "sin_dato"

    df["p_pago"] = np.where(df["precio_origen"] == "gratuito", 0.0, np.where(df["precio_origen"] == "texto", 1.0, np.nan))
    df.loc[sin_dato, "p_pago"] = df[sin_dato].apply(tablas.p_pago, axis=1).round(3)
    df["precio_clase"] = df["precio_origen"].map({"gratuito": "gratuito", "texto": "de_pago"})
    df.loc[sin_dato, "precio_clase"] = df.loc[sin_dato, "p_pago"].map(_clase)

    # precio_si_pago_eur: lo que costaría si fuera de pago (solo eventos sin dato); sirve también para los "inciertos"
    df["precio_si_pago_eur"] = np.nan
    df.loc[sin_dato, "precio_si_pago_eur"] = df[sin_dato].apply(tablas.precio, axis=1)
    # precio_orientativo_eur: una cifra única; vacía si no se puede decidir entre gratis y pago
    df["precio_orientativo_eur"] = df["precio_final_eur"]  # el real, cuando existe
    clase = df.loc[sin_dato, "precio_clase"]
    df.loc[sin_dato, "precio_orientativo_eur"] = np.select(
        [clase == "probable_gratuito", clase == "probable_pago"], [0.0, df.loc[sin_dato, "precio_si_pago_eur"]], default=np.nan
    )
    return df


def evaluate(eventos: pd.DataFrame) -> dict:
    """Valida el método ocultando uno a uno los eventos con precio conocido (leave-one-out)."""
    from sklearn.metrics import roc_auc_score

    conocidos = eventos[eventos["precio_origen"] != "sin_dato"].assign(pago=lambda d: d["precio_origen"] == "texto")
    t = _Tablas(conocidos)
    p = np.array([t.p_pago(f, excluir=i) for i, f in conocidos.iterrows()])
    clases = pd.Series(p, index=conocidos.index).map(_clase)
    pagos = conocidos[conocidos["pago"]]
    error = [abs(t.precio(f, excluir=i) - f["precio_eur"]) for i, f in pagos.iterrows()]
    return {
        "auc_pago": round(roc_auc_score(conocidos["pago"], p), 3),
        "pagos_clasificados_probable_gratuito": int(((clases == "probable_gratuito") & conocidos["pago"]).sum()),
        "gratuitos_clasificados_probable_pago": int(((clases == "probable_pago") & ~conocidos["pago"]).sum()),
        "pagos_totales": int(conocidos["pago"].sum()),
        "probable_pago_total": int((clases == "probable_pago").sum()),
        "probable_pago_acierto": round(float(conocidos.loc[clases == "probable_pago", "pago"].mean()), 3),
        "error_absoluto_mediano_eur": round(float(np.median(error)), 2),
        "precio_mediano_real_eur": round(float(pagos["precio_eur"].median()), 2),
    }
