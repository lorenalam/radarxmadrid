# Eventos de barrio de Madrid

App de visualización de datos sobre la agenda cultural y de ocio del Ayuntamiento de Madrid, enriquecida con datos del territorio (padrón, equipamientos).

## Descripción
Dos públicos:
- **Vecinos**: ¿qué hay cerca de mí esta semana?
- **Ayuntamiento**: ¿qué barrios tienen menos oferta de la que les corresponde y para qué público?

## Objetivos
1. Mapa de barrios con eventos y filtros (fecha, categoría, distrito, público).
2. Indicador de déficit de oferta por barrio, apoyado en un modelo de scikit-learn.
3. App desplegada en Render con diseño de producto real.

## Plan
1. Base y despliegue (app mínima en Render).
2. Pipeline de datos (limpieza, cruce evento-barrio, indicadores).
3. Vista vecino.
4. Vista Ayuntamiento.
5. Modelo de predicción.
6. Diseño, README final y presentación.

## Datos
Portal datos.madrid.es (CC BY 4.0). Detalle en [docs/DATA.md](docs/DATA.md). Descargas en `data/raw/` (ver `LEEME_descargas.md`).

## Ejecutar en local
```bash
python3 -m venv venv
venv/bin/pip install -r requirements-dev.txt
venv/bin/python app.py
```
