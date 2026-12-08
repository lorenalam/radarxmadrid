"""Genera las capas simuladas en data/synthetic a partir de data/processed.

Uso:  python -m src.synthetic.generate [--hoy AAAA-MM-DD]
Misma semilla -> mismos datos.
"""
import argparse

import pandas as pd

from src import config
from src.synthetic import attendance, demand, history, personas

SYNTHETIC = config.ROOT / "data" / "synthetic"


def run(today: pd.Timestamp) -> dict[str, int]:
    eventos = pd.read_csv(config.PROCESSED / "eventos.csv", parse_dates=["fecha_inicio", "fecha_fin"])
    indicadores = pd.read_csv(config.PROCESSED / "barrios_indicadores.csv")

    capas = {
        "historico_semanal": history.generate_history(eventos, pd.Index(indicadores["cod_barrio"]), today),
        "ocupacion_eventos": attendance.generate_attendance(eventos, indicadores),
        "demanda_barrio": demand.generate_demand(indicadores),
        "personas": personas.generate_personas(indicadores),
    }
    SYNTHETIC.mkdir(parents=True, exist_ok=True)
    for nombre, df in capas.items():
        df.to_csv(SYNTHETIC / f"{nombre}.csv", index=False)
    return {nombre: len(df) for nombre, df in capas.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hoy", default=str(pd.Timestamp.today().date()), help="fecha de referencia (AAAA-MM-DD)")
    print("Capas simuladas generadas:", run(pd.Timestamp(parser.parse_args().hoy)))


if __name__ == "__main__":
    main()
