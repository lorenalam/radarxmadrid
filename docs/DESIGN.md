# DESIGN.md: diseño de la app

Estado: **dirección Placa con color y fuentes Bricolage Grotesque + Public Sans decididas (2026-12-08)**; layouts por defecto V1 y C1; nombre **RadarXmadrid** (sección 6). Todo lo demás es fijo salvo que se cambie aquí.
Se ha elaborado con las skills `visual-style` (proyecto), `dashboard-design`, `visualization` y `frontend-design`.

## 1. Decisiones fijas

### Qué es y cómo debe sentirse
App de eventos de barrio de Madrid con datos del territorio, para dos públicos. Debe parecer un **producto real de una administración que cuida los detalles**: clara, directa, cercana. Un solo elemento memorable por pantalla (el mapa); el resto, sobrio.

| Vista | Pregunta que responde al primer vistazo | Para quién |
|---|---|---|
| **Vecinos** | ¿Qué hay cerca de mí esta semana? | Cualquier vecino, desde el móvil |
| **Ayuntamiento** | ¿Qué barrios tienen menos oferta de la que les corresponde, y de qué tipo? | Técnicos de cultura, desde el portátil |
| **Metodología** | ¿De dónde salen los datos y qué es real? | Quien dude de un número |

### Honestidad de los datos (lo que más nos diferencia)
Cada número se ve como lo que es, siempre con el mismo código visual:

| Tipo | Cómo se ve | Dónde |
|---|---|---|
| **Real** (portal de datos abiertos) | Sin marca; es lo normal | eventos, población, renta, equipamientos |
| **Orientativo** (estimación con datos reales) | Prefijo `~` y etiqueta "Orientativo" | precio de eventos sin dato (`precio_clase`) |
| **Simulado** | Etiqueta "Simulado" con borde discontinuo y **relleno rayado** en barras y áreas | ocupación, demanda, histórico, afluencia prevista, personas |
| **Mixto** (real + simulado) | Etiqueta "Real + simulado" | brecha de oferta (`brecha_actual`) |

- Un número aparece igual en todas partes (no hay dos cifras para lo mismo).
- Sin dato se escribe `Sin información`, nunca `0` ni `0 €`.
- Las estimaciones y el criterio de reparto se explican en un tooltip y en Metodología; en pantalla, solo la etiqueta.
- Pie de página siempre: "Datos: Ayuntamiento de Madrid, licencia CC BY 4.0" (la licencia obliga a citar la fuente).

### Estructura de la app
- Cabecera con nombre del producto, navegación (Vecinos, Ayuntamiento, Metodología) y la frase de propuesta.
- Dash Pages: una página por vista. Mapa = control principal: clic en un barrio filtra todo lo demás.
- Barra de filtros siempre visible (se pliega en móvil): **cuándo** (hoy, esta semana, fin de semana, rango), **categoría**, **distrito y barrio**, **público**, y dos interruptores: **gratuito** y **accesible**.
- Vecinos añade "Ver como…" (6 personas ficticias) para demostrar la personalización; Ayuntamiento añade mes, tipo de actividad, tramo de edad y el deslizador de escenario de población.

### Estados (todos se diseñan; ninguna pantalla en blanco)
- **Carga**: esqueleto con la forma final (nunca un aro girando sobre el vacío).
- **Vacío**: "No hay eventos con estos filtros" + botón "Quitar filtros". Un vacío explica y ofrece salida.
- **Error**: dice qué falló y qué hacer ("No hemos podido cargar el mapa. Recarga la página"). Sin disculpas vagas.
- **Pocos datos**: un barrio de menos de 5.000 habitantes lleva aviso "Pocos habitantes: las tasas varían mucho" en vez de un ranking engañoso.

### Accesibilidad y responsive
- Contraste AA mínimo en texto y datos; foco de teclado visible; objetivos táctiles de 40 px o más; textos alternativos.
- Rojo y verde nunca como único contraste. Categorías con paleta Okabe-Ito y **máximo 6 series** (el resto en gris o en gráficos pequeños múltiples; tenemos 8 tipos de actividad).
- Probar siempre a **390 px** (móvil) y **1440 px** (portátil), sin scroll horizontal. En móvil: mapa arriba, lista debajo, filtros en una hoja desplegable.
- `prefers-reduced-motion` respetado. Movimiento solo cuando responde a una acción (filtrar, seleccionar barrio): nada de entradas animadas por sección.

### Gráficos (Plotly)
- Plantilla propia en `src/viz/theme.py` basada en la skill `visualization`: sin rejilla pesada, etiquetas directas, `hovertemplate` cuidado, números con `.1f` o enteros, ordenar barras por valor. **Sin** la nota "Chart created"; sin 3D; sin tartas de más de 5 porciones; sin ejes duales.
- `autosize=True` y tamaño del contenedor (la plantilla de la skill fija 700×400, que anulamos).
- Cada gráfico: título-pregunta, una frase que anota lo importante, unidad y fuente.
- Escala **secuencial** (grises) para cantidades; color de tipo solo para tipos de actividad; **divergente** solo para la brecha (déficit frente a exceso, con 0 como punto medio).

### Tono de los textos
Español, frase en minúscula inicial salvo la primera palabra, verbos sencillos, voz activa. Los botones dicen lo que hacen ("Guardar filtros", no "Enviar"). Sin mayúsculas sostenidas en etiquetas ni flechas decorativas en los enlaces.

### Lo que evitamos a propósito
Tarjetas idénticas con la misma sombra y degradados de adorno; etiquetas en mayúsculas sobre cada título; numeración 01/02/03 donde no hay secuencia; resaltar una sola palabra del titular; fondo crema con terracota; el azul genérico de dashboard. Un solo gran gesto (el mapa), el resto discreto.

## 2. Dirección visual: Placa con color (decidida 2026-12-08)

Inspirada en la placa de calle: contornos gruesos, rectángulos rectos, rotulación clara. Sobre ella, **una regla de color**: el **gris indica cantidad** y el **color indica tipo de actividad**. Nunca se mezclan en el mismo gráfico. Maqueta de referencia: `docs/mockups/direccion_4_placa_color.html`.

### Tokens base
| Token | Valor | Uso | Contraste |
|---|---|---|---|
| `page` / `card` | `#EEF0F1` / `#FFFFFF` | fondo / paneles | |
| `ink` | `#101820` | texto, bordes, botón activo | 15,7 sobre page; 17,9 sobre card |
| `ink-2` | `#3A4650` | texto secundario | 8,5 sobre page |
| `muted` | `#4A5560` | notas, ejes | 6,7 sobre page |
| `signal` | `#E8B000` | logo, selección y avisos | texto `ink` encima: 9,1 |
| Secuencial (cantidad) | `#F1F1F1 #D9D9D9 #BDBDBD #9A9A9A #777777 #4D4D4D` | mapa y barras de cantidad | se distingue por luminosidad |
| Divergente (brecha) | `#8A6100 #E8B000 #F4F4F0 #9AA5AE #101820` | faltan actividades ↔ sobran (amarillo = falta, pizarra = sobra) | se distingue por luminosidad; no se hace simulación de daltonismo (decisión de Lorena) |

### Color por tipo de actividad (paleta Okabe-Ito, máximo 6)
| Tipo | Relleno | Texto encima | Contraste |
|---|---|---|---|
| Música | `#0072B2` | blanco | 5,2 |
| Escena | `#D55E00` | `ink` | 4,6 |
| Familiar e infantil | `#009E73` | `ink` | 5,2 |
| Fiestas y Navidad | `#E8B000` | `ink` | 9,1 |
| Exposiciones y cine | `#CC79A7` | `ink` | 5,8 |
| Cursos y letras (agrupa "Cursos y talleres" y "Letras y debate") | `#56B4E9` | `ink` | 7,8 |
| Otras | `#8A949C` | `ink` | 5,8 |

- Siempre con borde de 2 px `ink` y con el nombre al lado: el color nunca va solo.
- En el mapa, las chinchetas llevan relleno de color, anillo `ink` de 2 px y un halo blanco fino por fuera, para que se vean sobre barrios en gris oscuro (sin halo el azul sobre `#4D4D4D` tiene contraste 1,6).
- Amarillo `signal` (logo, selección) y Fiestas y Navidad comparten el amarillo: la selección se distingue por el contorno grueso, no solo por el color.
- Dónde se usa el color: cuadrado de la fecha en cada evento, etiqueta de tipo, chinchetas del mapa y series de los gráficos por tipo. Los avisos (poca población, pocos datos) usan contorno grueso y `signal`, no un color de tipo.

### Tipografía: Bricolage Grotesque + Public Sans
- **Bricolage Grotesque** (800) para logo, títulos, fechas y cifras grandes; **Public Sans** (400/600) para texto, etiquetas y tablas. Máximo 2 familias. Escala 12/14/16/20/28/40. Los títulos van en minúscula con mayúscula inicial (no en mayúsculas sostenidas).
- Cifras con `font-variant-numeric: tabular-nums` en tablas y rankings.
- Cargadas de Google Fonts (`display=swap`); si fallan, `system-ui`.

### Forma y espacio
- Bordes de 2-3 px `ink`, esquinas rectas (radio 0-2 px), sin sombras. El grosor jerarquiza: 3 px en paneles, 2 px en chips y botones.
- Espaciado en múltiplos de 8 px, texto base de 15 px, objetivos táctiles de 40 px o más.
- Botón activo: fondo `ink` y texto blanco. Foco de teclado: contorno de 3 px `signal` con borde `ink`.

### Descartadas (Madroño, Placa y Verbena tienen maqueta en `docs/mockups/`)
- **Azulejo** (azul institucional) y **Madroño** (verde y ocre): correctas, pero menos propias. Madroño fue la primera elegida y se sustituyó por Placa con color.
- **Verbena** (modo oscuro): vistosa, pero no encaja con la lectura diurna de una agenda; el modo oscuro queda como extra si sobra tiempo.

## 3. Layouts: elige uno por vista

**Vecinos** (la pregunta es de lugar):
- **V1. Mapa protagonista** *(recomendado)*: el mapa ocupa la pantalla con la lista de eventos en un panel lateral; al elegir un barrio, el panel cambia. En móvil, mapa arriba y hoja de lista deslizable.
- **V2. Lista y detalle**: lista densa de eventos a la izquierda y, a la derecha, el detalle del seleccionado con mini-mapa. Más rápido de escanear, menos vistoso.

**Ayuntamiento** (la pregunta es "dónde falta y de qué"):
- **C1. Rejilla de seguimiento** *(recomendado)*: cifras clave arriba; debajo, una rejilla barrio × tipo de actividad donde las celdas cálidas son déficit, con un panel "dónde actuar"; mapa pequeño de apoyo. Responde de un vistazo "qué tipo falta dónde".
- **C2. Mapa protagonista**: mapa de la brecha a pantalla grande con ranking de barrios al lado. Más inmediato, menos detalle por tipo.

Recomendación de conjunto: **V1 + C1**. Así las dos vistas se distinguen (una es geografía, la otra es análisis) sin repetir la misma pantalla.

## 4. Cómo se implementa
- `assets/tokens.css`: variables CSS (`--page`, `--card`, `--ink`, `--signal`, colores de tipo, escalas) con valores para claro y, si sobra tiempo, oscuro. Una sola definición por token.
- `src/viz/theme.py`: plantilla Plotly que lee los mismos valores; funciones que devuelven figuras (una función, una pregunta).
- `src/components/`: tarjeta de evento, chip de origen (Real/Orientativo/Simulado/Mixto), barra de filtros, estados vacío/carga/error.
- Fuentes de Google Fonts cargadas desde `assets/`.

## 5. Revisión antes de dar una pantalla por terminada
Capturas a 1440 y 390 px, con los datos reales y en los cuatro estados. Comprobar: los números coinciden con `data/processed`, el ojo cae primero en lo importante, ningún texto explicativo fuera de tooltips y estados vacíos, todo lo simulado está etiquetado, y el contraste y el foco cumplen. Listar los cinco peores defectos y corregirlos.

## 6. Decisiones tomadas y pendientes
- **Dirección visual: Placa con color**, con **Bricolage Grotesque + Public Sans** (decidido 2026-12-08, para toda la app).
- Layouts: V1 *Mapa protagonista* y C1 *Rejilla de seguimiento* por defecto (recomendados); se cambian si Lorena prefiere V2/C2.
- Nombre del producto: **RadarXmadrid** (decidido 2026-12-08; se descartan Cerca, Plaza y A pie de barrio).
- Simulación de daltonismo: no se hace (decisión de Lorena). Se mantienen la paleta Okabe-Ito, el borde y el nombre junto a cada color.
