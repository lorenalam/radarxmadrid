# DESIGN.md: diseño de la app

Estado: **dirección B Madroño decidida (2026-12-08)**; layouts por defecto V1 y C1; nombre pendiente (sección 6). Todo lo demás es fijo salvo que se cambie aquí.
Se ha elaborado con las skills `visual-style` (proyecto), `dashboard-design`, `visualization` y `frontend-design`.

## 1. Decisiones fijas

### Qué es y cómo debe sentirse
App de eventos de barrio de Madrid con datos del territorio, para dos públicos. Debe parecer un **producto real de una administración que cuida los detalles**: clara, tranquila, cercana. Un solo elemento memorable por pantalla (el mapa); el resto, sobrio.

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
- Escala **secuencial** para cantidades; **divergente** solo para la brecha (déficit frente a exceso, con 0 como punto medio).

### Tono de los textos
Español, frase en minúscula inicial salvo la primera palabra, verbos sencillos, voz activa. Los botones dicen lo que hacen ("Guardar filtros", no "Enviar"). Sin mayúsculas sostenidas en etiquetas ni flechas decorativas en los enlaces.

### Lo que evitamos a propósito
Tarjetas idénticas con la misma sombra y degradados de adorno; etiquetas en mayúsculas sobre cada título; numeración 01/02/03 donde no hay secuencia; resaltar una sola palabra del titular; fondo crema con terracota; el azul genérico de dashboard. Un solo gran gesto (el mapa), el resto discreto.

## 2. Dirección visual: elige A o B

Ambas: fondo claro neutro, superficies blancas con borde de 1 px y sombra mínima, esquinas de 12 px, espaciado en múltiplos de 8, texto base de 15 px, y cumplen AA y la prueba de daltonismo (distancia de color mínima 32 entre marca y acento, donde 25 ya se distingue bien).

### A. Azulejo (fría, cartográfica, institucional)
Inspirada en las placas cerámicas de las calles de Madrid y en los planos de barrio.

| Token | Valor | Uso |
|---|---|---|
| `page` / `card` | `#F4F6F8` / `#FFFFFF` | fondo / paneles |
| `ink` / `ink-2` / `muted` | `#12203A` / `#44506A` / `#5A667F` | texto (14,99 / 8,07 / 5,32 sobre su fondo) |
| `brand` | `#1C4E9C` | marca, selección, enlaces (8,0 sobre blanco) |
| `attention` | `#B8501A` | solo lo que necesita atención (5,0) |
| Secuencial | `#EAF1F9 #BBD0EA #7FA6D6 #4478BE #1C4E9C #12306A` | cantidades, mapa |
| Divergente (brecha) | `#B8501A #E59A6B #F6F6F4 #8FB0DC #1C4E9C` | faltan actividades ↔ sobran |
- Tipografía: **Bricolage Grotesque** (títulos, con carácter) + **Public Sans** (texto). Escala 12/14/16/20/28/40.
- Carácter: serena y precisa; el mapa es azul sobre gris, y lo único cálido es lo que requiere acción.

### B. Madroño (verde, cercana, de barrio)
Inspirada en el madroño del escudo de Madrid: hoja verde y fruto maduro ocre.

| Token | Valor | Uso |
|---|---|---|
| `page` / `card` | `#F3F6F3` / `#FFFFFF` | fondo / paneles |
| `ink` / `ink-2` / `muted` | `#16231F` / `#44524D` / `#586661` | texto (14,90 / 8,20 / 5,53) |
| `brand` | `#17665A` | marca, selección (6,8 sobre blanco) |
| `attention` | `#A8590F` | solo lo que necesita atención (5,1) |
| Secuencial | `#E6F3F0 #B4DBD2 #7CBFB1 #3F9C8C #17665A #0C3F37` | cantidades, mapa |
| Divergente (brecha) | `#A8590F #DDA566 #F4F4F0 #7CBFB1 #17665A` | faltan actividades ↔ sobran |
- Tipografía: **Fraunces** (títulos, serif con calidez) + **Source Sans 3** (texto). Escala 12/14/16/20/28/40; el serif lleva interlineado algo mayor.
- Carácter: acogedora y vecinal; el verde da identidad propia, lejos del azul típico de dashboard.

Descartado por daltonismo: verde azulado con rosa frambuesa (distancia 7 en deuteranopía; no se distinguían).

| | A. Azulejo | B. Madroño |
|---|---|---|
| Sensación | institucional, precisa | cercana, de barrio |
| Riesgo | puede parecer fría | el serif exige cuidar el tamaño en móvil |
| Mejor para | la vista del Ayuntamiento | la vista del vecino |

## 3. Layouts: elige uno por vista

**Vecinos** (la pregunta es de lugar):
- **V1. Mapa protagonista** *(recomendado)*: el mapa ocupa la pantalla con la lista de eventos en un panel lateral; al elegir un barrio, el panel cambia. En móvil, mapa arriba y hoja de lista deslizable.
- **V2. Lista y detalle**: lista densa de eventos a la izquierda y, a la derecha, el detalle del seleccionado con mini-mapa. Más rápido de escanear, menos vistoso.

**Ayuntamiento** (la pregunta es "dónde falta y de qué"):
- **C1. Rejilla de seguimiento** *(recomendado)*: cifras clave arriba; debajo, una rejilla barrio × tipo de actividad donde las celdas cálidas son déficit, con un panel "dónde actuar"; mapa pequeño de apoyo. Responde de un vistazo "qué tipo falta dónde".
- **C2. Mapa protagonista**: mapa de la brecha a pantalla grande con ranking de barrios al lado. Más inmediato, menos detalle por tipo.

Recomendación de conjunto: **V1 + C1**. Así las dos vistas se distinguen (una es geografía, la otra es análisis) sin repetir la misma pantalla.

## 4. Cómo se implementa
- `assets/tokens.css`: variables CSS (`--page`, `--card`, `--ink`, `--brand`, `--attention`, escalas) con valores para claro y, si sobra tiempo, oscuro. Una sola definición por token.
- `src/viz/theme.py`: plantilla Plotly que lee los mismos valores; funciones que devuelven figuras (una función, una pregunta).
- `src/components/`: tarjeta de evento, chip de origen (Real/Orientativo/Simulado/Mixto), barra de filtros, estados vacío/carga/error.
- Fuentes de Google Fonts cargadas desde `assets/`.

## 5. Revisión antes de dar una pantalla por terminada
Capturas a 1440 y 390 px, con los datos reales y en los cuatro estados. Comprobar: los números coinciden con `data/processed`, el ojo cae primero en lo importante, ningún texto explicativo fuera de tooltips y estados vacíos, todo lo simulado está etiquetado, y el contraste y el foco cumplen. Listar los cinco peores defectos y corregirlos.

## 6. Decisiones tomadas y pendientes
- **Dirección visual: B Madroño** (decidido 2026-12-08, para toda la app).
- Layouts: V1 *Mapa protagonista* y C1 *Rejilla de seguimiento* por defecto (recomendados); se cambian si Lorena prefiere V2/C2.
- Nombre del producto: pendiente ("Cerca", "Plaza" o "A pie de barrio"); mientras tanto, nombre de trabajo "RadarXmadrid".
