# Modelos de machine learning

Tres modelos de scikit-learn; los dos primeros se entrenan con `PYTHONPATH=. venv/bin/python -m src.models.train` (tras el pipeline y las capas enriquecidas). Modelos en `models/`, métricas en `models/metricas.json`, salidas para la app en `data/enriched/`. Se entrenan en el pipeline, no en los callbacks de Dash.

> **Aviso para la presentación y para la app:** los dos modelos se apoyan en capas **enriquecidas** (ocupación y demanda). Reproducen las reglas con las que se generaron: demuestran el método, no descubren nada sobre Madrid.

## Modelo 1. Afluencia prevista (`src/models/attendance.py`)
- **Pregunta**: ¿qué porcentaje del aforo se llenará y con qué probabilidad se agotará?
- **Uso**: vecino ("suele llenarse: reserva pronto"); Ayuntamiento (dónde se satura la oferta).
- **Modelo**: `HistGradientBoostingRegressor` (profundidad 3, 250 iteraciones).
- **Variables**: tipo de actividad, hora, día de la semana, gratuito, larga duración, aforo (log), renta del barrio, probabilidad de pago.
- **Objetivo**: `ocupacion_pct` enriquecida.
- **Validación**: 5 bloques agrupados por sede (nunca se predice una sede vista en el entrenamiento). Las predicciones guardadas son *fuera de muestra*.
- **Resultado**: R² 0,26 y error medio 10,9 puntos, frente a R² 0,03 y 12,7 puntos de la línea base (media por tipo). El error residual (13,5 puntos) coincide con el ruido añadido: el modelo ya recupera todo lo aprendible.
- **Probabilidad de llenarse**: P(ocupación >= 80 %) suponiendo error normal con la desviación de validación. Niveles: alta (>= 75 %), media (50-75 %), baja (< 50 %).
- **Salida**: `afluencia_prevista.csv` (id, ocupacion_prevista_pct, prob_llenarse, nivel).

## Modelo 2. Actividades que le corresponden a cada barrio (`src/models/needs.py`)
- **Pregunta**: si la oferta total de Madrid se repartiera según la necesidad de cada barrio, ¿cuántas actividades de cada tipo le tocarían a cada grupo de edad en cada mes?
- **No es una previsión**: estima bajo un **criterio de reparto equitativo**. No hay "verdad" observable de lo que haría falta; la oferta real casi no depende de la población (correlación 0,05).
- **Entradas**: población del tramo de edad, tramo (0-14, 15-29, 30-64, 65+), tipo de actividad (8), mes y renta del barrio.
- **Objetivo**: `total_ciudad(tipo, mes) x cuota de demanda del barrio y tramo`. El total viene del histórico enriquecido calibrado con la oferta real; la cuota, de la demanda enriquecida.
- **Modelo**: regresión de Poisson (`PoissonRegressor`) con interacciones tramo x tipo, tipo x mes y renta x tipo. Interpretable: la elasticidad respecto a la población es 0,999 (proporcional).
- **Validación**: 5 bloques agrupados por barrio (barrios no vistos). R² 0,91 y error medio 0,024 actividades por celda, frente a R² 0,86 y 0,036 de repartir solo por población. La mejora es modesta porque la población ya explica casi todo; el valor está en las preferencias por edad/tipo y en los **escenarios**.
- **Escenarios**: `needs.escenario_poblacion(...)` cambia la población de un barrio y tramo (+15 % de población infantil da x1,15 de actividades necesarias).
- **Brecha actual** (`brecha_actual.csv`): eventos puntuales reales de las próximas 5 semanas por barrio y tipo, menos lo que le corresponde con el mismo total real. Suma 0 por tipo por construcción. **Hallazgo**: la correlación entre lo que hay y lo que corresponde es 0,10.
- **Límites**: la comparación con lo real solo existe para el periodo de la foto (no hay oferta real de otros meses) y no se desglosa por edad porque los eventos reales casi no declaran público.
- **Salidas**: `necesidades_barrio.csv` (barrio x tramo x tipo x mes) y `brecha_actual.csv`.

## Lo que se ha descartado y por qué
Ver `docs/AUDITORIA.md` (la oferta no sigue a la población, por lo que un "déficit" predicho no es defendible) y `docs/ENRIQUECIDOS.md` (el clasificador de público falla por datos no ausentes al azar). El precio orientativo (`src/data/pricing.py`) es una estimación jerárquica validada con datos reales (AUC 0,98), no un modelo de aprendizaje.


## Tercer modelo: tipos de barrio (K-Means)

`src/models/typology.py`. Agrupa los 131 barrios por perfil real: % de 0-14, 15-29 y 65+, renta por persona, paro, estudios superiores, % de población extranjera y densidad (estandarizados). El número de tipos (3 a 6) se elige por silhouette, descartando agrupamientos con algún tipo de menos de 8 barrios; sale k = 5 con silhouette 0,29. Los tipos se numeran de más a menos renta y se nombran por su nivel de renta y su rasgo no económico más marcado.

- La oferta de eventos **no** entra en el agrupamiento: se compara después (brecha mediana por tipo y barrios más parecidos).
- Es una simplificación: una silhouette de 0,29 indica que los barrios forman un continuo, no grupos separados.
- Datos de entrada reales (padrón, renta); la brecha que se compara mezcla eventos reales con demanda enriquecida.
- No se guarda en disco: se calcula al arrancar la app (131 filas, milisegundos, semilla fija).
