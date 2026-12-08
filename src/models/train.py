"""Entrena los dos modelos y guarda modelos (models/) y salidas para la app (data/synthetic/).

Uso:  python -m src.models.train [--hoy AAAA-MM-DD]
Requiere haber ejecutado antes src.data.pipeline y src.synthetic.generate.
"""
import argparse
import json

import joblib
import pandas as pd

from src import config
from src.models import attendance, needs
from src.synthetic import rules

MODELS_DIR = config.ROOT / "models"
SYNTHETIC = config.ROOT / "data" / "synthetic"


def run(today: pd.Timestamp) -> dict:
    eventos = pd.read_csv(config.PROCESSED / "eventos.csv", parse_dates=["fecha_inicio", "fecha_fin"])
    indicadores = pd.read_csv(config.PROCESSED / "barrios_indicadores.csv")
    ocupacion = pd.read_csv(SYNTHETIC / "ocupacion_eventos.csv")
    demanda = pd.read_csv(SYNTHETIC / "demanda_barrio.csv")
    historico = pd.read_csv(SYNTHETIC / "historico_semanal.csv")

    # Modelo 1: afluencia prevista
    tabla = attendance.build_features(eventos, ocupacion, indicadores)
    modelo_afluencia, prediccion, met_afluencia = attendance.train(tabla)

    # Modelo 2: actividades que corresponden a cada barrio
    modelo_needs, grid, met_needs = needs.train(indicadores, demanda, historico)
    renta = tuple(met_needs.pop("_renta_media_std"))
    corresponden = needs.predict(modelo_needs, indicadores, renta)
    brecha = needs.gap_with_real(corresponden, eventos, today)

    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(modelo_afluencia, MODELS_DIR / "afluencia.joblib")
    joblib.dump({"modelo": modelo_needs, "renta_media_std": renta}, MODELS_DIR / "necesidades.joblib")
    (MODELS_DIR / "metricas.json").write_text(
        json.dumps({"afluencia": met_afluencia, "necesidades": met_needs, "fecha": str(today.date())}, indent=2, ensure_ascii=False)
    )
    prediccion.assign(origen=rules.ORIGEN).to_csv(SYNTHETIC / "afluencia_prevista.csv", index=False)
    corresponden.round({"corresponden": 3}).assign(origen=rules.ORIGEN).to_csv(SYNTHETIC / "necesidades_barrio.csv", index=False)
    brecha.assign(origen="mixto").to_csv(SYNTHETIC / "brecha_actual.csv", index=False)
    return {"afluencia": met_afluencia, "necesidades": met_needs}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hoy", default=str(pd.Timestamp.today().date()), help="fecha de referencia (AAAA-MM-DD)")
    print(json.dumps(run(pd.Timestamp(parser.parse_args().hoy)), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
