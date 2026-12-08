# Propuesta: enriquecer los datos (reales, imputados y simulados)

Objetivo: que la app sea un mock-up con contenido suficiente para gráficos, modelo y las dos vistas (vecino y Ayuntamiento), sin engañar sobre qué es real.

## Reglas del juego
1. **Lo real no se toca.** `data/processed/` sigue siendo solo dato oficial.
2. **Lo simulado vive aparte** en `data/synthetic/`, generado por código (`src/synthetic/`) con **semilla fija** (reproducible), y cada fila lleva `origen = "simulado"`.
3. **Se calibra con lo real**: totales, proporciones y distribuciones salen de los datos del portal; solo se inventa lo que el portal no tiene (histórico, asistencia, demanda...).
4. **La app lo muestra**: etiqueta "Datos simulados" en cada gráfico que los use y un interruptor para verlos o no.
5. **Cada regla de generación queda escrita** en este documento. Es lo que se explica en la presentación.
6. Aviso honesto: un modelo entrenado con datos simulados aprende las reglas con las que los generé. Vale para demostrar la app, no para sacar conclusiones sobre Madrid.

## A. Datos reales que aún no uso (gratis, sin inventar)
| Dato | Fichero | Qué permite |
|---|---|---|
| % población extranjera por barrio (5 % a 44 %) | padrón | mapa de diversidad; eventos interculturales |
| Sexo y edad detallada (pirámide) | padrón | pirámide de población por barrio, índice de envejecimiento |
| Hora y día de semana | eventos | "cuándo hay planes": pico sábado (315 puntuales) y 19 h |
| Accesibilidad de sede (códigos 1, 5, 6) | eventos y equipamientos | filtro "accesible" |
| Horarios y transporte | equipamientos | ficha del equipamiento: "abierto ahora", cómo llegar |
| Días de apertura de exposiciones (`DIAS-SEMANA`) | eventos | "qué hay hoy" correcto en larga duración |
| Renta por hogares (a descargar) | portal | contexto socioeconómico real; clave para el análisis del Ayuntamiento |

## B. Imputar huecos
| Hueco | Resultado | Marca |
|---|---|---|
| 60 % de eventos sin público | **Probado y descartado** (ver abajo). Lo vacío se trata como "público general / sin especificar" | `publico_origen = "sin_dato"` |
| 83 % de eventos de pago sin importe | Mediana de su categoría (la global si no hay) | `precio_origen = "estimado"` (74 `texto`, 309 `estimado`, 1.084 `gratuito`) |
| 163 eventos sin ubicación | No inventar sede: quedan fuera del mapa y se cuentan como "sin sede" | - |

### Por qué no se imputa el público (resultado negativo, medido)
Se entrenó un clasificador (TF-IDF + regresión logística, validación cruzada) con los 570 eventos que declaran público. Sale una métrica excelente (F1 0,92-0,97), pero **es engañosa**: el 92 % de los declarados son de infancia o familias, así que cualquier umbral "acierta". Al aplicarlo a los vacíos etiquetaba como familiares exposiciones de pintura y un podcast. La causa es que `AUDIENCIA` solo la rellenan los eventos con un público específico: el vacío significa "sin público específico", no "dato perdido" (datos no ausentes al azar). Las reglas por palabras clave tampoco sirven (recall 51 %, falsos positivos como "Concierto de Navidad"). Se mantiene el dato real y se explica la limitación en la app.

El modelo de scikit-learn que exige la asignatura irá sobre las capas simuladas (previsión semanal y ocupación), documentado como tal.

## C. Capas simuladas (nuevas)
| # | Capa | Qué contiene | Cómo se genera | Qué habilita |
|---|---|---|---|---|
| 1 | **Histórico semanal de oferta** | Eventos por barrio, categoría y semana, 2 años | Total de las últimas semanas = foto real; estacionalidad (Navidad, verano bajo, picos de primavera); tendencia suave; ruido | Líneas temporales, mapa de calor barrio x mes, **previsión** con scikit-learn |
| 2 | **Asistencia y valoración por evento** | Entradas, ocupación %, nota 1-5 | Función de categoría, gratuito, hora, día, tamaño de sede y barrio, más ruido | Ranking "lo más popular", modelo de ocupación, recomendador |
| 3 | **Demanda vecinal** | Interés (búsquedas, guardados) por barrio, categoría y público | Proporcional a la población real por tramo de edad, con perfiles de preferencia (infancia -> cuentacuentos, mayores -> conferencias...) | **Indicador del Ayuntamiento con sentido: demanda - oferta real** (sustituye al modelo de déficit que no se sostenía) |
| 4 | **Perfiles de vecino (personas ficticias)** | 5-8 personas tipo (familia con niños, mayor, joven...) con barrio e intereses | Escritas a mano | Demo de "para ti" y de la vista del vecino sin datos personales |
| 5 | **Presupuesto cultural por distrito** (opcional) | Presupuesto, coste medio por evento | Proporcional a población, con variación | Gráficos de eficiencia para el Ayuntamiento |

**Lo que NO propongo simular**: eventos ni sedes inventados dentro de la oferta real, ni rellenar los 33 barrios sin eventos. Eso falsearía justo el hallazgo que la app quiere mostrar. Si se quiere una agenda vecinal, sería una capa separada con interruptor.

## Qué obtiene cada vista
- **Vecino**: mapa y lista reales + ficha con horario y accesibilidad (A) + "popular en tu barrio" y "para ti" (C2, C4) + público predicho (B).
- **Ayuntamiento**: oferta real por barrio + demanda simulada (C3) + renta real (A) + evolución temporal (C1) + previsión (C1) + coste (C5).
- **Modelo (requisito de la asignatura)**: clasificador de público (B, real y validable) y previsión semanal (C1).

## Orden de trabajo sugerido
1. A: extraer datos reales no usados y descargar renta.
2. B: clasificador de público y precio estimado, con métricas.
3. C1, C2, C3 (y C4): módulo `src/synthetic/` con semilla, tests y documentación de reglas.
4. Regenerar con un solo comando y subir a GitHub.
