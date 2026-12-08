# RadarXmadrid

App web de **eventos de barrio de Madrid**, enriquecida con datos del territorio (población, renta, equipamientos) para responder a dos preguntas:

- **Vecinos:** ¿qué hay cerca de mí esta semana?
- **Ayuntamiento:** ¿qué barrios tienen menos oferta de la que les corresponde, y de qué tipo?

**App en producción:** https://radarxmadrid.onrender.com
(Render gratuito: si lleva un rato sin visitas, la primera carga puede tardar unos segundos en despertar.)

Proyecto de la asignatura *Desarrollo de Aplicaciones para la Visualización de Datos* (curso 2026-27). Es una maqueta: usa datos abiertos reales y algunas capas simuladas, siempre etiquetadas como tales.

## Objetivos

1. Mapa de barrios con eventos y filtros (fecha, tipo, distrito, público, gratis, accesible).
2. Indicador de déficit de oferta por barrio, apoyado en un modelo de scikit-learn.
3. Herramientas para el Ayuntamiento: comparar barrios parecidos, planificar actuaciones y simular cambios de población.
4. App desplegada en Render, con diseño de producto real y datos honestos sobre qué es real y qué es simulado.

## Qué contiene

| Página | Qué responde | Contenido principal |
|---|---|---|
| **Vecinos** | ¿Qué hay cerca de mí? | Mapa de barrios con los eventos, lista de actividades, filtros, eventos «en cartel» de larga duración, afluencia prevista |
| **Ayuntamiento** | ¿Dónde falta oferta y de qué tipo? | Cifras clave, rejilla barrio por tipo, mapa de la brecha, ranking, simulador de población, tipos de barrio y planificador de actuaciones con descarga en CSV |
| **Metodología** | ¿Qué es real y qué no? | Cuatro tipos de dato con su marca, fuentes, pasos del pipeline, modelos con sus métricas y límites |

### Honestidad con los datos

Cada cifra lleva una etiqueta: **Real** (sin marca), **Orientativo** (`~`, borde discontinuo), **Simulado** (borde discontinuo y rayado) o **Real + simulado**. La oferta de eventos es real; la demanda y la ocupación son simuladas con reglas fijas y semilla. Detalle en [docs/SINTETICOS.md](docs/SINTETICOS.md).

## Modelos (scikit-learn)

| Modelo | Para qué | Datos |
|---|---|---|
| Afluencia prevista | Estimar cuánto se llena un evento | Ocupación simulada |
| Actividades que corresponden | Reparto equitativo de la oferta por barrio, edad y tipo; alimenta la brecha y el simulador | Demanda simulada |
| Tipos de barrio (K-Means) | Agrupar los 131 barrios por perfil social y comparar su oferta con la de barrios parecidos | Padrón, renta, paro y estudios reales |

Los dos primeros se entrenan en el pipeline y se validan agrupando por sede o por barrio. Métricas y avisos en [docs/MODELOS.md](docs/MODELOS.md) y en la página Metodología.

## Datos

Portal [datos.madrid.es](https://datos.madrid.es) (licencia CC BY 4.0): agenda de actividades culturales y de ocio (conjunto 206974), límites de barrios, padrón por barrio y edad, renta, paro y estudios, y equipamientos (centros culturales, bibliotecas y centros de mayores). Solo datos abiertos y agregados; no se guarda ningún dato personal. Campos y cruces en [docs/DATA.md](docs/DATA.md).

## Tecnologías

Python 3.13 · Dash y Dash Pages · Plotly · pandas · scikit-learn · gunicorn · Render.

## Estructura

```
app.py              punto de entrada de Dash
pages/              una página por vista (vecinos, ayuntamiento, metodología)
src/components/     piezas de interfaz reutilizables
src/logic/          filtros, brecha, planificador y tipos de barrio
src/viz/            mapas, gráficos y tema de Plotly
src/data/           pipeline: limpieza, cruce evento-barrio e indicadores
src/models/         entrenamiento y modelos
src/synthetic/      capas simuladas, con semilla
assets/             estilos y tokens de diseño
data/               raw (originales), processed (limpios) y synthetic
models/             modelos entrenados y métricas
tests/              pruebas con pytest
docs/               datos, diseño, modelos, simulación y auditorías
```

## Ejecutar en local

```bash
python3 -m venv venv
venv/bin/pip install -r requirements-dev.txt
venv/bin/python app.py
```

Los datos procesados y los modelos ya están en el repositorio. Para regenerarlos hay que descargar los ficheros indicados en [data/raw/LEEME_descargas.md](data/raw/LEEME_descargas.md) y ejecutar, en este orden:

```bash
venv/bin/python -m src.data.pipeline
venv/bin/python -m src.synthetic.generate
PYTHONPATH=. venv/bin/python -m src.models.train
```

## Pruebas

```bash
venv/bin/python -m pytest
```

## Despliegue

Servicio web de Python en Render (`render.yaml`), con `gunicorn app:server`. Cada push a `main` lo redespliega.

## Plan de trabajo

- [x] Base y despliegue de una app mínima
- [x] Pipeline de datos (limpieza, cruce evento-barrio, indicadores)
- [x] Vista de vecinos
- [x] Vista del Ayuntamiento
- [x] Modelos de predicción
- [x] Diseño, metodología y README
- [ ] Presentación de 5 minutos
- [ ] Actualización automática de la agenda y pruebas en cada push

## Limitaciones

- La agenda es una foto del día de la descarga (unas 5 semanas de oferta); no se actualiza sola.
- Solo cuenta la programación municipal: «menos oferta» significa menos oferta municipal.
- El 11 % de los eventos no tiene coordenadas y no aparece en el mapa.
- La brecha del Ayuntamiento depende de una demanda simulada: demuestra el método, no descubre nada sobre Madrid.
