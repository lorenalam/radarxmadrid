"""Orquestador: lee data/raw, limpia, cruza y escribe data/processed.

Uso:  python -m src.data.pipeline [--hoy AAAA-MM-DD]
"""
import argparse

import pandas as pd

from src import config
from src.data import events, geo, indicators, loaders, pricing, socioeconomic


def run(today: pd.Timestamp) -> dict[str, int]:
    barrios = geo.prepare_barrios(loaders.load_barrios())

    eventos = pricing.add_price_estimates(events.clean_events(loaders.load_events(), today))
    eventos["cod_barrio"] = geo.assign_barrio(eventos, barrios)

    equip_raw = {n: loaders.load_equipamiento(n) for n in config.TIPOS_EQUIPAMIENTO}
    equipamientos = indicators.prepare_equipamientos(equip_raw, barrios)

    poblacion = indicators.population_by_barrio(loaders.load_padron())
    socio = socioeconomic.build_socioeconomic(loaders.load_panel(), barrios)
    tabla = indicators.build_indicators(barrios, poblacion, equipamientos, eventos, socio)

    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    eventos.to_csv(config.PROCESSED / "eventos.csv", index=False)
    equipamientos.to_csv(config.PROCESSED / "equipamientos.csv", index=False)
    tabla.to_csv(config.PROCESSED / "barrios_indicadores.csv", index=False)
    geo.barrios_for_web(barrios)[["cod_barrio", "barrio", "distrito", "geometry"]].to_file(
        config.PROCESSED / "barrios.geojson", driver="GeoJSON"
    )
    return {"eventos": len(eventos), "equipamientos": len(equipamientos), "barrios": len(tabla)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hoy", default=str(pd.Timestamp.today().date()), help="fecha de referencia (AAAA-MM-DD)")
    args = parser.parse_args()
    resumen = run(pd.Timestamp(args.hoy))
    print("Pipeline completado:", resumen)


if __name__ == "__main__":
    main()
