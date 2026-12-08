"""Textos de la interfaz: precio y etiquetas con el código de honestidad (docs/DESIGN.md)."""
import pandas as pd


def precio(row) -> tuple[str, bool]:
    """(texto, es_orientativo). Lo orientativo lleva '~' y se dibuja con borde discontinuo."""
    if bool(row["gratuito"]):
        return "Gratis", False
    if row["precio_origen"] == "texto" and pd.notna(row["precio_eur"]):
        return f"{row['precio_eur']:g} €".replace(".", ","), False
    clase = row["precio_clase"]
    if clase == "probable_gratuito":
        return "Gratis · orientativo", True
    if clase == "probable_pago" and pd.notna(row["precio_orientativo_eur"]):
        return f"~{row['precio_orientativo_eur']:.0f} € · orientativo", True
    return "Precio sin confirmar", True


def fecha_corta(fecha: pd.Timestamp) -> str:
    return fecha.strftime("%d/%m")


def hora(row) -> str:
    h = row["hora"]
    return str(h)[:5] if pd.notna(h) else "Sin hora"


def dias_apertura(codigos) -> str:
    """«Todos los días» o «Abre: M X J…» a partir de los códigos L,M,X,J,V,S,D."""
    if not isinstance(codigos, str) or not codigos:
        return ""
    dias = codigos.split(",")
    return "Todos los días" if len(dias) == 7 else "Abre: " + " ".join(dias)
