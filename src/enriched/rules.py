"""Reglas de la enriquecimiento. Todo lo inventado está aquí y se explica en docs/ENRIQUECIDOS.md."""
import numpy as np

SEMILLA = 42
ORIGEN = "enriquecido"
ENRICHED_DIR_NAME = "enriched"

# --- Agrupación de categorías reales en 8 grupos (para que las tablas sean manejables)
GRUPOS = [
    "Música",
    "Escena",
    "Familiar e infantil",
    "Fiestas y Navidad",
    "Exposiciones y cine",
    "Cursos y talleres",
    "Letras y debate",
    "Otras",
]
GRUPO_DE_CATEGORIA = {
    "Música": "Música",
    "Festivales": "Música",
    "Teatro y performance": "Escena",
    "Danza y baile": "Escena",
    "Circo y magia": "Escena",
    "Cuentacuentos y títeres": "Familiar e infantil",
    "Campamentos": "Familiar e infantil",
    "Fiestas y Navidad": "Fiestas y Navidad",
    "Exposiciones": "Exposiciones y cine",
    "Cine y audiovisual": "Exposiciones y cine",
    "Cursos y talleres": "Cursos y talleres",
    "Deporte": "Cursos y talleres",
    "Excursiones y visitas": "Cursos y talleres",
    "Literatura": "Letras y debate",
    "Conferencias y coloquios": "Letras y debate",
}
GRUPO_POR_DEFECTO = "Otras"

# --- Histórico semanal (C1)
N_SEMANAS = 104
VENTANA_CALIBRACION_DIAS = 35  # la foto real cubre ~5 semanas desde hoy
DISPERSION = 6.0  # forma de la gamma: menor = semanas más irregulares
SUAVIZADO_EVENTOS = 1.0  # evita tasa 0 exacta en barrios sin eventos en la foto
TENDENCIA = (0.92, 1.0)  # factor al inicio y al final de los 2 años
# Estacionalidad general por mes (índice relativo)
ESTACION_MES = {1: 0.90, 2: 0.95, 3: 1.05, 4: 1.15, 5: 1.30, 6: 1.20, 7: 0.80, 8: 0.45, 9: 0.85, 10: 1.15, 11: 1.20, 12: 1.30}
# Fiestas y Navidad sigue su propio calendario
ESTACION_FIESTAS = {1: 1.5, 2: 0.2, 3: 0.2, 4: 0.3, 5: 1.5, 6: 0.6, 7: 0.3, 8: 0.8, 9: 0.6, 10: 0.2, 11: 0.4, 12: 5.0}

# --- Ocupación y valoración (C2)
AFORO_BASE = {
    "Música": 220, "Escena": 180, "Familiar e infantil": 90, "Fiestas y Navidad": 300,
    "Exposiciones y cine": 120, "Cursos y talleres": 25, "Letras y debate": 60, "Otras": 100,
}
UMBRAL_SEDE_GRANDE = 15  # eventos en la misma sede
FACTOR_SEDE_GRANDE = 1.8
# Efectos sobre el logit de ocupación
EFECTO_OCUPACION = {"gratuito": 0.50, "hora_punta": 0.35, "fin_de_semana": 0.30, "familiar": 0.40, "fiestas": 0.25, "larga_duracion": -0.30, "renta_z": 0.15}
OCUPACION_BASE_LOGIT = -0.10
OCUPACION_RUIDO = 0.60
VALORACION_MEDIA = 3.9
VALORACION_EFECTO_OCUPACION = 0.50
VALORACION_RUIDO = 0.35

# --- Demanda vecinal (C3): interés relativo de cada tramo de edad por grupo de actividad
TRAMOS = ["pob_0_14", "pob_15_29", "pob_30_64", "pob_65_mas"]
PREFERENCIAS = {  #                Mús   Esc   Fam   Fiest ExpCi Curs  Letr  Otras
    "pob_0_14": np.array([0.6, 1.0, 3.0, 1.5, 0.5, 1.5, 0.3, 0.5]),
    "pob_15_29": np.array([1.8, 1.0, 0.2, 0.8, 1.3, 1.0, 0.7, 1.0]),
    "pob_30_64": np.array([1.0, 1.0, 1.2, 1.0, 1.0, 1.0, 1.0, 1.0]),
    "pob_65_mas": np.array([1.0, 1.2, 0.3, 0.8, 1.2, 1.3, 1.6, 0.8]),
}
INTERES_POR_PERSONA_MES = 0.02  # consultas/guardados mensuales por habitante y grupo (escala)
EFECTO_RENTA_DEMANDA = {"Exposiciones y cine": 0.15, "Letras y debate": 0.15, "Escena": 0.10}
DEMANDA_RUIDO = 0.25  # desviación del ruido lognormal
