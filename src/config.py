"""Rutas y constantes del proyecto."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# Sistemas de coordenadas
CRS_WGS84 = "EPSG:4326"  # lat/lon (mapas web)
CRS_ETRS89 = "EPSG:25830"  # el que usa el shapefile de barrios

# El shapefile numera Sol como 108 y el padrón como 106 (Centro)
COD_BARRIO_SOL_SHAPEFILE = 108
COD_BARRIO_SOL_PADRON = 106

# Tramos de edad del padrón (años cumplidos)
EDAD_INFANCIA_MAX = 14
EDAD_JOVENES = (15, 29)
EDAD_ADULTOS = (30, 64)
EDAD_MAYORES_MIN = 65

# Nombres de categoría legibles (primer nivel de TIPO)
CATEGORIAS = {
    "FiestasNavidadesReyes": "Fiestas y Navidad",
    "Navidad": "Fiestas y Navidad",
    "Fiestas": "Fiestas y Navidad",
    "Musica": "Música",
    "ProgramacionDestacadaAgendaCultura": "Programación destacada",
    "TeatroPerformance": "Teatro y performance",
    "CursosTalleres": "Cursos y talleres",
    "CuentacuentosTiteresMarionetas": "Cuentacuentos y títeres",
    "Exposiciones": "Exposiciones",
    "CineActividadesAudiovisuales": "Cine y audiovisual",
    "ActividadesCalleArteUrbano": "Calle y arte urbano",
    "ConferenciasColoquios": "Conferencias y coloquios",
    "RecitalesPresentacionesActosLiterarios": "Literatura",
    "ClubesLectura": "Literatura",
    "DanzaBaile": "Danza y baile",
    "ExcursionesItinerariosVisitas": "Excursiones y visitas",
    "ItinerariosOtrasActividadesAmbientales": "Excursiones y visitas",
    "CircoMagia": "Circo y magia",
    "ActividadesDeportivas": "Deporte",
    "Campamentos": "Campamentos",
    "Festivales": "Festivales",
}
CATEGORIA_OTRAS = "Otras"
CATEGORIA_SIN_TIPO = "Sin clasificar"

# Categorías de las que se infiere el público cuando AUDIENCIA viene vacía
PUBLICO_POR_CATEGORIA = {
    "Cuentacuentos y títeres": "infancia",
    "Campamentos": "infancia",
    "Circo y magia": "familias",
}

TIPOS_EQUIPAMIENTO = {
    "centros_culturales": "centro_cultural",
    "bibliotecas": "biblioteca",
    "centros_mayores": "centro_mayores",
}

# Indicadores del panel de barrios que usamos: (texto de `indicador_completo`, nivel2 opcional)
PANEL_RENTA_HOGAR = "Renta neta media anual de los hogares (Urban Audit)"
PANEL_RENTA_PERSONA = "Renta media disponible por persona"
PANEL_PARO = "Tasa absoluta de paro registrado (febrero)"
PANEL_ESTUDIOS_TOTAL = "Nivel de estudios de la población mayor/igual de 25 años"
PANEL_ESTUDIOS_SUPERIORES_PREFIJO = "Población mayor/igual de 25 años con estudios superiores"
