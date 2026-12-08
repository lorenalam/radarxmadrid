# DATA.md: datos reales, campos y cruces

Fuente: portal datos.madrid.es (CC BY 4.0). Descargados el 2026-12-08 en `data/raw/`.
Lectura de CSV: separador `;`, codificación **latin-1** (eventos y equipamientos) o UTF-8 con BOM (padrón).

## Ficheros

| Fichero | Filas | Contenido |
|---|---|---|
| `eventos.csv` | 1.471 | Agenda cultural y de ocio municipal (100 días) |
| `eventos_estructura.pdf` | - | Descripción oficial de campos |
| `barrios.zip` | 131 | Shapefile de barrios (ETRS89 / UTM 30N, EPSG:25830) |
| `padron.csv` | 241.320 | Padrón por sección censal, edad (0-100+), sexo y nacionalidad. Noviembre 2026. 3,54 M de habitantes |
| `centros_culturales.csv` | 129 | Equipamientos, con barrio y lat/lon |
| `bibliotecas.csv` | 53 | Idem |
| `centros_mayores.csv` | 94 | Idem |

## eventos.csv (29 columnas)

- La primera cabecera trae un espacio (` ID-EVENTO`): hacer `strip()` a los nombres.
- Clave: `ID-EVENTO` (único). Texto: `TITULO`, `DESCRIPCION` (33 % vacío).
- Fechas: `FECHA`, `FECHA-FIN` (texto `2026-12-08 00:00:00.0`), `HORA` (20 % vacío), `DIAS-SEMANA` (73 % vacío), `DIAS-EXCLUIDOS`.
- Precio: `GRATUITO` (0/1, 74 % gratuitos), `PRECIO` (91 % vacío, texto libre).
- Lugar: `NOMBRE-INSTALACION`, `DISTRITO-INSTALACION`, `BARRIO-INSTALACION`, `LATITUD`, `LONGITUD`, `COORDENADA-X/Y`. **11 % (163) sin ubicación.**
- `TIPO`: ruta de categoría (`/contenido/actividades/Musica/CoroGospel`); 6 % vacío. 25 categorías de primer nivel.
- `AUDIENCIA`: **61 % vacío**. Valores: Niños, Familias, Mayores, Jóvenes, PoblaciónGeneral, Discapacitados (puede haber varios separados por coma).
- `LARGA-DURACION` (0/1): 397 eventos (27 %) son exposiciones/ciclos/cursos largos (mediana 37 días, máximo 14 años).

### Problemas de calidad detectados
1. **No es solo "próximos 100 días"**: 275 eventos empiezan antes de hoy (la mayoría de larga duración, vigentes). Hay que filtrar por solape con la ventana de fechas, no por fecha de inicio.
2. **Carga muy desigual en el tiempo**: 1.079 eventos en diciembre (campaña de Navidad: 219 de "Fiestas, Navidad y Reyes"). El dataset cambia cada día; cualquier conclusión debe decir de qué fecha es.
3. **`BARRIO-INSTALACION` está abreviado** ("CASCO H.VALLECAS", "LAS AGUILAS"): solo casa por nombre el 92 %. **Solución: cruce espacial** con las coordenadas (los 1.308 puntos caen dentro de algún barrio).
4. Eventos sin ubicación: fuera del mapa, pero se pueden contar como "sin sede" o ubicar por distrito si lo hay.
5. `AUDIENCIA` casi vacía: se puede **inferir** el público con `TIPO` (Cuentacuentos, Campamentos -> infancia) y palabras del título.
6. Cobertura: 98 de 131 barrios tienen al menos un evento (mediana 8, máximo 129).

## Cruces

- **Evento -> barrio**: join espacial (punto en polígono) con `barrios.zip`. Reproyectar de EPSG:4326 a 25830.
- **Padrón -> barrio**: `COD_DIST_BARRIO` del padrón = `CODDIS*100 + NUM_BAR` del shapefile (130 de 131 barrios). **Excepción: Sol** (padrón 106, shapefile 108). 4 filas del padrón sin barrio: descartar.
- `COD_EDAD_INT` viene como texto con espacios (`'        71'`) y `'100 o +'`: extraer el número.
- **Equipamientos -> barrio**: tienen `LATITUD/LONGITUD`; usar también join espacial.
- Cada barrio tiene población total (1.688 a 79.368), población 0-14 (228 a 16.768) y 65+ (273 a 19.220), calculables desde el padrón.

## Pendiente
- Leer `eventos_estructura.pdf` para confirmar el significado de `AUDIENCIA` y `TIPO`.
- Renta por hogares (opcional): no descargada.
