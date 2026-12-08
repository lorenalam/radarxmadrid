# Proyecto: Eventos de barrio de Madrid (app de visualización de datos)

Proyecto de la asignatura "Desarrollo de Aplicaciones para la Visualización de Datos" (curso 2026-27).
Temario: https://github.com/dmartincc/davd-26-27
La usuaria (Lorena) no es programadora experta: guíala paso a paso, ejecuta tú las acciones técnicas y explica brevemente qué haces y por qué. Se rehace desde cero; el intento anterior no gustó (poco diseño, mala estructura, datos sin fondo, poco útil).

## Idea (ya presentada, no se puede cambiar)
App de **eventos de barrio** de Madrid, enriquecida con datos del territorio para que sea útil de verdad.
Dos públicos: **vecinos** ("¿qué hay cerca de mí esta semana?") y **Ayuntamiento** ("¿qué barrios tienen menos oferta de la que les corresponde y para qué público?").
Es un mock: nadie la usará en producción, pero debe parecer un producto real.

## Requisitos de la asignatura (guían todas las decisiones)
- Python obligatorio. Stack: **Plotly + Dash**, versionado en **GitHub**, desplegado en **Render** (URL pública).
- Nota del proyecto: app desplegada y su diseño/interacción/innovación 40 %; calidad y estructura del código 20 %; actividad continua en GitHub 20 %; presentación de 5 min + 2 de preguntas 20 %.
- La propuesta incluyó pipeline de procesamiento de datos y un **modelo de predicción sencillo** (scikit-learn): debe existir y estar integrado en la app.
- Commits pequeños y frecuentes, con mensajes claros. README con título, descripción, objetivos y plan.

## Datos (portal datos.madrid.es, licencia CC BY 4.0)
Fuente principal: "Actividades culturales y de ocio municipal en los próximos 100 días" (dataset 206974), actualización diaria, CSV/JSON/XML. Campos aún por verificar con el fichero real y su PDF de estructura.
Enriquecimiento candidato (verificar que cruzan por barrio/distrito): límites de barrios y distritos (300496), padrón por barrio y edad (200076), centros culturales (200304), bibliotecas (201747), centros de mayores (200337), renta por hogares (Excel, opcional).
Los ficheros descargados van en `data/raw/` (ver `data/raw/LEEME_descargas.md`). Si el portal bloquea descargas automáticas, pide a Lorena que los baje a mano.
Solo datos abiertos y agregados: no almacenar datos personales.

## Estructura prevista
```
data/raw/        datos originales (no editar)
data/processed/  datos limpios listos para la app
src/             código: carga y limpieza, features, modelo, componentes de Dash
notebooks/       exploración
docs/            PRODUCT.md (brief), DATA.md (campos y cruces), DESIGN.md (diseño)
app.py           punto de entrada de Dash
requirements.txt, render.yaml, README.md
```

## Reglas de trabajo
1. Empieza con un plan (modo plan) y espera la aprobación de Lorena antes de grandes cambios.
2. Primero explorar y documentar los datos reales (`docs/DATA.md`); no inventes campos.
3. Entorno virtual (`venv`) y `requirements.txt` con versiones fijadas.
4. Despliega a Render pronto, con una app mínima, y sigue desplegando en cada avance.
5. Construye por rebanadas verticales: un dato -> un gráfico bien hecho -> desplegado.
6. Verifica visualmente (abre la app y revisa capturas) y ejecuta la app antes de dar algo por terminado.
7. Código limpio: funciones pequeñas, nombres claros, separar datos / lógica / interfaz. Callbacks de Dash ordenados por módulo.

## Diseño (guía inicial, concretar en docs/DESIGN.md)
Aspecto de producto real, no de ejercicio de clase: jerarquía clara, una paleta sobria y apta para daltónicos, mapa de barrios como pieza central, filtros visibles (fecha, categoría, distrito/barrio, público), estados de carga/vacío/error, responsive. Cada gráfico responde a una pregunta concreta; evita gráficos decorativos.

## Despliegue en Render
Web Service de Python con `gunicorn app:server`, `render.yaml` versionado, variables de entorno para lo sensible. El plan gratuito se duerme tras inactividad: avisarlo y considerar precargar datos procesados en el repo.
