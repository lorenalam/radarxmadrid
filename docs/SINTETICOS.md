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
| Precio de los eventos no marcados como gratuitos | **No se estima.** `GRATUITO = 0` significa "no marcado", no "de pago". Si el texto de precio dice "gratuito" se recupera como gratuito; si trae importe se usa; si no, queda `sin_dato` (1.107 `gratuito`, 74 `texto`, 286 `sin_dato`) | `precio_origen` |
| 163 eventos sin ubicación | No inventar sede: quedan fuera del mapa y se cuentan como "sin sede" | - |

### Por qué no se imputa el público (resultado negativo, medido)
Se entrenó un clasificador (TF-IDF + regresión logística, validación cruzada) con los 570 eventos que declaran público. Sale una métrica excelente (F1 0,92-0,97), pero **es engañosa**: el 92 % de los declarados son de infancia o familias, así que cualquier umbral "acierta". Al aplicarlo a los vacíos etiquetaba como familiares exposiciones de pintura y un podcast. La causa es que `AUDIENCIA` solo la rellenan los eventos con un público específico: el vacío significa "sin público específico", no "dato perdido" (datos no ausentes al azar). Las reglas por palabras clave tampoco sirven (recall 51 %, falsos positivos como "Concierto de Navidad"). Se mantiene el dato real y se explica la limitación en la app.

### Precio orientativo (decidido tras medirlo)
La mediana por categoría fallaba, pero la **sede** sí informa: ninguno de los 730 eventos conocidos en centros culturales, socioculturales o bibliotecas es de pago; Conde Duque, Matadero o "Programación destacada" (61 %) sí. `src/data/pricing.py` estima `p_pago` con una jerarquía suavizada (mismo título -> sede -> categoría -> global) y lo traduce a `precio_clase`:

| `precio_clase` | Eventos | Qué muestra la app |
|---|---|---|
| `probable_gratuito` (p < 0,15) | 175 | "Probablemente gratuito" |
| `probable_pago` (p >= 0,60) | 65 | "Probablemente de pago, ~X €" |
| `incierto` | 46 | "Por confirmar" (+ `precio_si_pago_eur` si se quiere orientar) |

Validación ocultando uno a uno los 1.181 eventos con precio conocido: AUC 0,984; solo 1 de 74 eventos de pago se clasifica como probable gratuito; el 82 % de los "probable pago" lo son; error mediano del precio 3,5 € (precio mediano real 15 €). **Límite**: se valida sobre eventos que ya traen información de precio, y los que no la traen pueden comportarse distinto; por eso es *orientativo* y va en columnas aparte (`p_pago`, `precio_clase`, `precio_orientativo_eur`, `precio_si_pago_eur`) sin tocar `precio_origen` ni `precio_final_eur`.

### Por qué la mediana por categoría no sirve
Se probó primero la mediana por categoría y daba un precio a una cabalgata o a un coro de navidad en un centro sociocultural (casi seguro gratuitos), mientras otros sin importe (Teatro Circo Price, Cineteca) son claramente de pago. Ni "todo gratis" ni "mediana" es correcto; hace falta mirar la sede (ver arriba).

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

---

# Estado: capas generadas (2026-12-08)

Se generan con `PYTHONPATH=. venv/bin/python -m src.synthetic.generate [--hoy AAAA-MM-DD]` (semilla 42; mismo comando = mismos datos). Todos los parámetros están en [`src/synthetic/rules.py`](../src/synthetic/rules.py). Cada fila lleva `origen = "simulado"`.

| Fichero (`data/synthetic/`) | Filas | Una fila por |
|---|---|---|
| `historico_semanal.csv` | 8.311 | semana x barrio x grupo de actividad (solo semanas con eventos) |
| `ocupacion_eventos.csv` | 1.467 | evento real (`id`) |
| `demanda_barrio.csv` | 4.192 | barrio x grupo x tramo de edad |
| `personas.csv` | 6 | persona ficticia |

## Reglas de generación
**C1 Histórico semanal** (104 semanas hasta el lunes anterior a hoy)
- Reparto territorial y por grupo: heredado de los eventos puntuales reales por barrio (suavizado con +1 evento para no dar tasa 0 exacta). *Consecuencia: el histórico no puede mostrar que un barrio "mejora"; refleja el mismo reparto que hoy.*
- Estacionalidad mensual suavizada (mínimo en agosto 0,45, máximo en mayo 1,30; "Fiestas y Navidad" con su propio calendario, 5x en diciembre).
- Tendencia lineal de +8 % en dos años. Ruido gamma-Poisson (semanas irregulares).
- **Calibración**: se escala para que la semana típica de las próximas 5 semanas coincida con la foto real (201 eventos puntuales/semana).

**C2 Ocupación y valoración** (por evento real): aforo = base del grupo x ruido x 1,8 si la sede acoge 15 o más eventos. La ocupación sale de un logit con efectos explícitos (gratuito +0,50, hora punta 17-20 h +0,35, fin de semana +0,30, familiar +0,40, fiestas +0,25, larga duración -0,30, renta del barrio +0,15 por desviación típica) más ruido. Valoración = 3,9 + 0,5 x (ocupación - 0,5) + ruido, entre 1 y 5.

**C3 Demanda vecinal**: `interés = habitantes del tramo x preferencia (tramo, grupo) x 0,02 x efecto renta x ruido lognormal`. Matriz de preferencias en `rules.PREFERENCIAS` (p. ej. 0-14 años: lo familiar pesa 3,0 y las letras 0,3; 65+: letras 1,6, lo familiar 0,3).

**C4 Personas**: seis perfiles escritos a mano (familia, estudiante, jubilada, remoto, madre soltera, jubilado con movilidad reducida).

## Cómo leerlas (y cómo NO)
- La demanda y la ocupación responden a las reglas de arriba: un modelo que las "descubra" solo recupera mis supuestos. Sirve para demostrar la app, no para concluir nada sobre Madrid.
- El indicador del Ayuntamiento (demanda simulada - oferta real) es un **ejemplo de método**; hay que decirlo en pantalla.
- Fuera de lo simulado, lo real sigue intacto en `data/processed/`.
