# Auditoría de datos y pipeline (2026-12-08)

## Veredicto
Los datos son **reales, limpios y suficientes** para la vista del vecino. Para la vista del Ayuntamiento tienen **tres límites estructurales** que cambian cómo diseñar el indicador y el modelo (ver "Riesgos"). Ninguno se arregla inventando datos.

## Lo que está bien
- Padrón: 3.541.885 habitantes, 131 barrios, sin nulos; los 4 tramos de edad suman el total.
- Eventos -> barrio por coordenadas. Que los 1.304 puntos caigan dentro de algún barrio solo descarta coordenadas absurdas (los barrios cubren toda la ciudad). La validación real es el distrito: el original coincide con el asignado en 1.302 de 1.304 (comparando sin formato); las 2 restantes traen el literal `DISTRITO` en el dato original. No se puede validar el barrio, porque su nombre original viene abreviado.
- Equipamientos: 276, todos con barrio, sin duplicados.
- `eventos_estructura.pdf` leído: confirma `AUDIENCIA` = "tipo de usuario al que se dirige" y `LARGA-DURACION` = talleres/exposiciones.

## Riesgos (de más a menos grave)
1. **La oferta de eventos casi no depende de la población.** Correlación eventos-población = 0,05. Un modelo con solo demografía da R² < 0 en validación cruzada (peor que predecir la media); con equipamientos llega a R² ≈ 0,2 y es circular (los eventos se celebran en los centros culturales). Por tanto "déficit = esperado por el modelo - real" **no es defendible**.
2. **Oferta muy concentrada en pocas sedes.** 215 coordenadas distintas para 1.304 eventos; hasta 74 eventos en un mismo punto. Chopera (129) y Los Jerónimos (101) suman más que 90 barrios juntos. Los 10 mayores barrios acumulan el 41 % de los eventos puntuales. "Eventos por 1.000 habitantes" queda dominado por sedes grandes (Matadero, Prado).
3. **Foto de un día, sin histórico.** No hay serie temporal: no se puede entrenar ni mostrar evolución. Además, 396 eventos empiezan en los próximos 7 días y la oferta cae después (enero 136, febrero 32), así que los "100 días" son en la práctica ~5 semanas. Diciembre está inflado por la Navidad (18 %).
4. **Público poco informado.** 60 % de eventos sin `AUDIENCIA` (sobre todo Música, Fiestas, Teatro). Cualquier análisis "por público" se apoya en el 40 %.
5. **Solo programación municipal.** No incluye oferta privada ni asociativa: "menos oferta" significa "menos oferta municipal".

## Problemas menores del pipeline
- Descarto `DIAS-SEMANA`, pero el PDF dice que sirve para los eventos de larga duración (días que abre una exposición): hace falta para "qué hay hoy".
- Algunas filas son series (197 filas con título repetido): contamos sesiones, no actividades distintas.
- 33 barrios con 0 eventos y 28 sin equipamiento; 6 barrios con < 5.000 habitantes (Atalaya, Aeropuerto...) dan ratios inestables.
- `padron.csv` (34 MB) no está en el repo: el pipeline no se reproduce desde un clon sin descargarlo (los datos procesados sí están).
- Carpeta `.claude/` sin versionar.

## Qué hacer con los datos enriquecidos
No generar eventos ni "oferta" falsos: contaminarían justo la pregunta del Ayuntamiento y en la presentación se vería. Alternativas:
1. **Enriquecer con datos reales** (preferible): renta por hogares (ya prevista), más equipamientos (teatros, museos, polideportivos, mercados), más fuentes de agenda.
2. **Cambiar el indicador**: comparar contra un criterio normativo y transparente (ej. acceso a eventos para infancia o mayores en cada barrio, distancia al equipamiento más cercano, número de sedes activas) en vez de contra un modelo con R² bajo.
3. Si se quiere enriquecimiento (p. ej. histórico semanal o un "perfil de vecino"), usarla **solo como capa etiquetada "enriquecido"**, nunca mezclada con el indicador de déficit.
