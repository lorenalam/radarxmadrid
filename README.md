# 📡 RadarXmadrid

**Qué pasa en tu barrio esta semana, y dónde falta oferta cultural en Madrid** 🗺️🎭

🌐 **App:** https://radarxmadrid.onrender.com

🎓 Proyecto final · Desarrollo de Aplicaciones para la Visualización de Datos · curso 2026-27

---

## 🎯 El problema

La agenda cultural y de ocio del Ayuntamiento de Madrid tiene casi 1.500 actividades en unas cinco semanas, repartidas en un listado que no dice **dónde** pasan las cosas ni **a quién** le tocan.

- 🧑‍🤝‍🧑 Un vecino quiere saber qué hay cerca de él y de su gusto, no leer 1.467 filas.
- 🏛️ El Ayuntamiento quiere saber qué barrios quedan desatendidos, y para qué público.
- 📍 La oferta se concentra en pocas sedes: 33 de los 131 barrios no tienen ninguna actividad.

## 💡 La solución

Una app web con los datos abiertos del Ayuntamiento cruzados con el territorio (población por edad, renta, equipamientos de los 131 barrios):

- 🗺️ un mapa de barrios con los eventos y filtros, para los vecinos
- 📉 cuántas actividades faltan o sobran en cada barrio y de qué tipo, para el Ayuntamiento
- 🧩 tipos de barrio y un planificador para decidir dónde programar actividades nuevas
- 🏷️ cada cifra marcada como real, orientativa o simulada

---

## ✅ Objetivos

- 🗺️ Mostrar la oferta cultural real de Madrid barrio a barrio, con filtros útiles
- 📉 Medir el déficit de oferta por barrio con un modelo de scikit-learn
- 🛠️ Dar al Ayuntamiento herramientas para actuar: comparar barrios parecidos, simular cambios de población y planificar actuaciones
- 🏷️ Separar con claridad lo real de lo simulado
- ☁️ Publicarla en una URL con diseño de producto real

---

## 🖥️ La app, página a página

### 🧑‍🤝‍🧑 Vecinos
¿Qué hay cerca de mí esta semana? El mapa es la pieza central.

- 🗺️ Mapa de barrios coloreado por número de eventos, con un punto de color por cada actividad según su tipo
- 🔎 Filtros: cuándo (hoy, esta semana, fin de semana, 30 días), tipo, distrito, público, gratis, accesible y «en cartel»
- 📍 Un clic en un barrio acerca el mapa y filtra la lista
- 🗂️ Lista de actividades con fecha, hora, sede, precio, accesibilidad y afluencia prevista
- 🖼️ Exposiciones y actividades de larga duración, en su propia sección

`dcc.Checklist` · `dcc.Dropdown` · `go.Choroplethmap` · `go.Scattermap` · callbacks encadenados

### 🏛️ Ayuntamiento
¿Dónde falta oferta y de qué tipo?

- 🔢 Cifras clave: barrios con déficit, actividades mal repartidas, tipo que más falta y barrio más desatendido
- 🟨 Rejilla de los barrios con más déficit por tipo de actividad, mapa de la brecha y ranking de dónde actuar primero
- 🎚️ Simulador: qué le corresponde a un barrio según su población por edad, y qué pasa si esa población cambia
- 🧩 Tipos de barrio: mapa, ficha de cada tipo, qué tipo sale peor parado y comparación con los cinco barrios más parecidos
- 🧭 Planificador: cuántas actividades programar, de qué tipo y con qué criterio; muestra el reparto, el coste estimado y cuántos barrios salen del déficit, con descarga en CSV

`go.Heatmap` · `go.Choroplethmap` · `go.Bar` apilado y con patrón · `go.Scatter` · `dcc.Slider` · `dcc.Download`

### 📚 Metodología
¿Qué es real y qué no?

- 🏷️ Los cuatro tipos de dato y su marca
- 📡 Fuentes y para qué se usa cada una
- 🔧 Pasos del pipeline
- 🧠 Los tres modelos con sus métricas y sus límites
- 🚧 Lo que se probó y se descartó

---

## 🧠 Modelos

| Modelo | Para qué | Datos | Validación |
|---|---|---|---|
| **Afluencia prevista** | Estimar cuánto se llena un evento | Ocupación simulada | 5 bloques agrupados por sede; frente a la media por tipo |
| **Actividades que corresponden** | Reparto equitativo de la oferta por barrio, edad y tipo; alimenta la brecha y el simulador | Demanda simulada | 5 bloques agrupados por barrio |
| **Tipos de barrio (K-Means)** | Agrupar los 131 barrios por perfil social y compararlos | Padrón, renta, paro y estudios reales | Silhouette para elegir k |

- 🎯 Los dos primeros se entrenan en el pipeline, no en la app, así que cada página abre rápido
- 🧪 Los tipos de barrio no usan la oferta para agruparse: se compara después
- ⚠️ Los dos primeros aprenden de datos simulados: demuestran el método, no descubren nada sobre Madrid

Métricas y avisos en [docs/MODELOS.md](docs/MODELOS.md).

---

## 📡 Datos

| Qué | Fuente | Conjunto |
|---|---|---|
| 🎭 Agenda de actividades culturales y de ocio | datos.madrid.es | 206974 |
| 🗺️ Límites de los 131 barrios | datos.madrid.es | 300496 |
| 👥 Padrón por barrio y edad | datos.madrid.es | 200076 |
| 💶 Renta, paro y estudios por barrio | datos.madrid.es, indicadores de barrios | |
| 🏛️ Centros culturales, bibliotecas y centros de mayores | datos.madrid.es | 200304, 201747 y 200337 |
| 🎲 Ocupación, demanda e histórico | Simulados con reglas fijas y semilla | [docs/SINTETICOS.md](docs/SINTETICOS.md) |

Licencia CC BY 4.0. Solo datos abiertos y agregados: no se guarda ningún dato personal. Descargados el 8 de diciembre de 2026. Campos y cruces en [docs/DATA.md](docs/DATA.md).

---

## ⚙️ Cómo funciona

```
datos.madrid.es ──► src/data (pipeline) ──► data/processed ──┐
                                                             ▼
reglas con semilla ──► src/synthetic ──► src/models ──► models/ ──► app Dash en Render
```

- 🧹 El **pipeline** limpia los eventos, asigna cada uno a su barrio por coordenadas y calcula los indicadores
- 🎲 Las **capas simuladas** se generan con semilla fija, así que siempre salen igual
- 🧠 Los **modelos** se entrenan antes de abrir la app
- ☁️ **Render** sirve la app con gunicorn y la redespliega en cada push
- ⚡ La web solo lee ficheros ya procesados

---

## 🚀 Ejecutarla

```bash
python3 -m venv venv
venv/bin/pip install -r requirements-dev.txt
venv/bin/python app.py
```

👉 http://127.0.0.1:8050

| | |
|---|---|
| 🔄 Regenerar los datos (necesita los ficheros de [data/raw/LEEME_descargas.md](data/raw/LEEME_descargas.md)) | `python -m src.data.pipeline` |
| 🎲 Regenerar las capas simuladas | `python -m src.synthetic.generate` |
| 🧠 Reentrenar los modelos | `PYTHONPATH=. python -m src.models.train` |
| 🧪 Pruebas | `pytest -q` |

## 🗂️ Estructura

```
app.py              punto de entrada de Dash
pages/              una página por vista
src/components/     piezas de interfaz
src/logic/          filtros, brecha, planificador y tipos de barrio
src/viz/            mapas, gráficos y tema de Plotly
src/data/           pipeline de datos
src/models/         entrenamiento y modelos
src/synthetic/      capas simuladas
assets/             estilos y tokens de diseño
data/               originales, procesados y simulados
models/             modelos entrenados y métricas
tests/              pytest
docs/               datos, diseño, modelos y simulación
```

---

## 🚧 Limitaciones

- 📅 La agenda es una foto del día de la descarga (unas 5 semanas de oferta) y no se actualiza sola
- 🏛️ Solo cuenta la programación municipal: «menos oferta» significa menos oferta municipal
- 📍 El 11 % de los eventos no tiene coordenadas y no sale en el mapa
- 🎲 La brecha del Ayuntamiento se apoya en una demanda simulada

---

⚠️ Proyecto académico con datos abiertos. Las cifras simuladas están marcadas como tales y no sirven para decidir nada real.
