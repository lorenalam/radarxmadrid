# RadarXmadrid

Aplicación web de eventos de barrio de Madrid, enriquecida con datos del territorio para que sirva a dos públicos: vecinos y Ayuntamiento.

**Aplicación:** https://radarxmadrid.onrender.com

Proyecto de la asignatura *Desarrollo de Aplicaciones para la Visualización de Datos* (curso 2026-27).

## Descripción

La agenda cultural y de ocio del Ayuntamiento tiene casi 1.500 actividades en unas cinco semanas, pero en forma de listado. RadarXmadrid la sitúa en el mapa de los 131 barrios y la cruza con población por edad, renta y equipamientos para responder a dos preguntas:

| Público | Pregunta | Respuesta en la app |
|---|---|---|
| Vecinos | ¿Qué hay cerca de mí esta semana? | Mapa de barrios, lista y filtros |
| Ayuntamiento | ¿Qué barrios tienen menos oferta de la que les corresponde, y de qué tipo? | Brecha por barrio y tipo, simulador de población, tipos de barrio y planificador de actuaciones |

## Objetivos

1. Mostrar la oferta real de Madrid barrio a barrio, con filtros útiles para el vecino.
2. Medir el déficit de oferta de cada barrio con un modelo de scikit-learn.
3. Dar al Ayuntamiento herramientas para decidir: comparar barrios parecidos, simular cambios de población y planificar actuaciones.
4. Dejar siempre claro qué dato es real y cuál está enriquecido.
5. Publicarla en una URL con diseño de producto real.

## La aplicación

**Vecinos.** Mapa de barrios coloreado por número de eventos, con un punto por actividad según su tipo. Filtros por cuándo (hoy, esta semana, fin de semana, 30 días), tipo, distrito, público, gratis, accesible y «en cartel». Un clic en un barrio acerca el mapa y filtra la lista, que muestra fecha, sede, precio, accesibilidad y afluencia prevista.

**Ayuntamiento.** Cifras clave de déficit, rejilla de barrios por tipo de actividad, mapa de la brecha y ranking de dónde actuar primero. Un simulador calcula qué le corresponde a cada barrio si cambia su población. Una sección de tipos de barrio compara cada uno con los cinco más parecidos, y el planificador reparte actividades nuevas entre barrios y tipos, con coste estimado y descarga en CSV.

**Metodología.** Fuentes, pasos del pipeline, modelos con sus métricas, límites y lo que se probó y se descartó.

## Datos reales y datos enriquecidos

Cada cifra de la app lleva una marca que dice de dónde sale:

| Marca | Significado |
|---|---|
| Real | Dato oficial sin tocar. No lleva marca |
| Orientativo | Estimación a partir de datos reales (borde discontinuo y «~») |
| Enriquecido | Generado con reglas fijas y semilla a partir de datos reales; no es una observación (borde discontinuo y rayado) |
| Real + enriquecido | Mezcla de ambos, como la brecha del Ayuntamiento |

Datos reales, de [datos.madrid.es](https://datos.madrid.es) (CC BY 4.0): agenda de actividades (conjunto 206974), límites de barrios (300496), padrón por barrio y edad (200076), renta, paro y estudios por barrio, y equipamientos (centros culturales, bibliotecas y centros de mayores). Solo datos abiertos y agregados; no se guarda ningún dato personal. Campos y cruces en [docs/DATA.md](docs/DATA.md).

Datos enriquecidos: ocupación de eventos, demanda vecinal por barrio y edad, e histórico semanal. Las reglas están en [docs/ENRIQUECIDOS.md](docs/ENRIQUECIDOS.md).

## Modelos

| Modelo | Para qué | Datos |
|---|---|---|
| Afluencia prevista | Estimar cuánto se llena un evento | Ocupación enriquecida |
| Actividades que corresponden | Reparto equitativo de la oferta por barrio, edad y tipo; alimenta la brecha y el simulador | Demanda enriquecida |
| Tipos de barrio (K-Means) | Agrupar los 131 barrios por perfil social y compararlos | Padrón, renta, paro y estudios reales |

Los dos primeros se entrenan en el pipeline, validando por sede o por barrio. Los tipos de barrio no usan la oferta para agruparse: se compara después. Como los dos primeros aprenden de datos enriquecidos, demuestran el método, no descubren nada sobre Madrid. Métricas y avisos en [docs/MODELOS.md](docs/MODELOS.md).

## Estructura del proyecto

```
app.py              punto de entrada de Dash
pages/              una página por vista
src/components/     piezas de interfaz
src/logic/          filtros, brecha, planificador y tipos de barrio
src/viz/            mapas, gráficos y tema de Plotly
src/data/           pipeline: limpieza, cruce evento-barrio e indicadores
src/enriched/       generación de los datos enriquecidos
src/models/         entrenamiento y modelos
assets/             estilos y tokens de diseño
data/               originales (raw), limpios (processed) y enriquecidos (enriched)
models/             modelos entrenados y métricas
tests/              pruebas con pytest
docs/               datos, diseño, modelos y enriquecimiento
```

## Puesta en marcha

```bash
python3 -m venv venv
venv/bin/pip install -r requirements-dev.txt
venv/bin/python app.py
```

La aplicación queda en http://127.0.0.1:8050. Los datos procesados y los modelos ya están en el repositorio. Para regenerarlos hacen falta los ficheros de [data/raw/LEEME_descargas.md](data/raw/LEEME_descargas.md):

```bash
venv/bin/python -m src.data.pipeline
venv/bin/python -m src.enriched.generate
PYTHONPATH=. venv/bin/python -m src.models.train
```

Pruebas:

```bash
venv/bin/python -m pytest
```

## Despliegue

Servicio web de Python en Render (`render.yaml`) con `gunicorn app:server`. Cada push a `main` lo redespliega. En el plan gratuito, la primera visita tras un rato de inactividad tarda unos segundos.

## Limitaciones

- La agenda es una foto del día de la descarga (unas 5 semanas de oferta) y no se actualiza sola.
- Solo cuenta la programación municipal: «menos oferta» significa menos oferta municipal.
- El 11 % de los eventos no tiene coordenadas y no sale en el mapa.
- La brecha del Ayuntamiento se apoya en una demanda enriquecida: es una maqueta, no sirve para tomar decisiones reales.
