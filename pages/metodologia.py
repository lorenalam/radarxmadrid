"""Metodología: de dónde salen los datos y qué es real, orientativo o enriquecido."""
import dash
from dash import html

from src.components.metodologia import modelo, seccion, tabla, tarjeta_origen
from src.data import store

dash.register_page(__name__, path="/metodologia", title="RadarXmadrid · Metodología")


def _es(n: float, decimales: int = 0) -> str:
    return f"{n:,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _layout() -> html.Main:
    d, m = store.resumen_datos(), store.metricas()
    a, n = m["afluencia"], m["necesidades"]
    tipos = store.tipologia()
    return html.Main(
        [
            html.Div([html.H2("De dónde salen los datos y qué es real"), html.P("Cada cifra de la app lleva una etiqueta que dice si es dato oficial, estimación o enriquecimiento.", className="nota")], className="banner"),
            seccion(
                "Cuatro tipos de dato, siempre con la misma marca",
                html.Div(
                    [
                        tarjeta_origen("real", "Dato oficial del Ayuntamiento, sin tocar. Es lo normal y no lleva marca.", "Eventos, población por barrio y edad, renta, equipamientos."),
                        tarjeta_origen("orientativo", "Estimación a partir de datos reales. Lleva «~» y borde discontinuo.", "Precio de los eventos que no lo indican."),
                        tarjeta_origen("enriquecido", "Generado con reglas fijas y semilla a partir de datos reales, no observado. Borde discontinuo y rayado.", "Ocupación, afluencia prevista, demanda por edad."),
                        tarjeta_origen("mixto", "Mezcla real y enriquecido: la oferta es real, el reparto que le corresponde es enriquecido.", "La brecha de oferta del Ayuntamiento."),
                    ],
                    className="met-rejilla",
                ),
            ),
            seccion(
                "Fuentes",
                tabla(
                    ["Datos", "Fuente", "Para qué se usa"],
                    [
                        [f"Agenda de actividades ({_es(d['eventos'])} eventos, {_es(d['puntuales'])} puntuales)", "datos.madrid.es, conjunto 206974", "Mapa y lista de la vista de vecinos"],
                        [f"Límites de {d['barrios']} barrios", "datos.madrid.es, conjunto 300496", "Asignar cada evento a su barrio por coordenadas"],
                        [f"Padrón por barrio y edad ({_es(d['habitantes'])} habitantes)", "datos.madrid.es, conjunto 200076", "Población por tramo de edad: 0-14, 15-29, 30-64 y 65+"],
                        [f"Centros culturales, bibliotecas y centros de mayores ({d['equipamientos']})", "datos.madrid.es, conjuntos 200304, 201747 y 200337", "Equipamientos por barrio"],
                        ["Renta, paro y estudios por barrio", "Indicadores de barrios, datos.madrid.es", "Contexto socioeconómico del modelo"],
                    ],
                ),
                nota="Licencia CC BY 4.0. Solo datos abiertos y agregados: no se guarda ningún dato personal.",
            ),
            seccion(
                "Cómo se prepara",
                html.Ol(
                    [
                        html.Li("Se limpian los textos de los eventos (entidades HTML) y se separan los puntuales de los de larga duración."),
                        html.Li("Cada evento se asigna a un barrio comprobando en qué polígono cae su coordenada. Los que no tienen coordenadas no se pueden situar."),
                        html.Li("Se calculan indicadores por barrio: población por edad, equipamientos y eventos por 1.000 habitantes."),
                        html.Li("Se estima el precio de los eventos sin dato, se genera la capa enriquecida y se entrenan los dos modelos. Todo se guarda antes de abrir la app: la web solo lee ficheros."),
                    ],
                    className="met-lista",
                ),
            ),
            seccion(
                "Tres modelos de scikit-learn",
                html.Div(
                    [
                        modelo(
                            "Afluencia prevista", "¿Cuánto se llenará un evento? Se muestra como «Suele llenarse» en la lista de vecinos.",
                            [("Error medio", f"{_es(a['mae_validacion_pct'], 1)} puntos"), ("Línea base", f"{_es(a['mae_base_pct'], 1)} puntos"), ("Eventos", _es(a["n_eventos"]))],
                            "Aprende de una ocupación enriquecida: reproduce las reglas con las que se generó, no la realidad. Validado por sede, nunca con una sede ya vista.",
                            acento="#0072B2",
                        ),
                        modelo(
                            "Actividades que le corresponden a cada barrio", "Si el total de la oferta se repartiera según la necesidad, ¿cuántas actividades de cada tipo le tocarían a cada barrio y edad?",
                            [("R² en barrios no vistos", _es(n["r2_barrios_no_vistos"], 2)), ("Solo por población", _es(n["r2_base_solo_poblacion"], 2)), ("Elasticidad", _es(n["elasticidad_poblacion"], 2))],
                            "No es una previsión: aplica un criterio de reparto equitativo sobre una demanda enriquecida. El deslizador del Ayuntamiento cambia la población y recalcula con este modelo.",
                            acento="#D55E00",
                        ),
                        modelo(
                            "Tipos de barrio", "¿Qué barrios se parecen? Agrupa los barrios por su perfil real y compara su oferta con la de sus parecidos.",
                            [("Tipos (K-Means)", _es(tipos.k)), ("Silhouette", _es(tipos.silhouette, 2)), ("Barrios", _es(len(tipos.barrios)))],
                            "Agrupa con datos reales (edad, renta, paro, estudios, extranjeros, densidad). Una silhouette de 0,3 es modesta: los barrios forman un continuo y los tipos simplifican. La oferta no entra en el agrupamiento.",
                            origen="real", acento="#009E73",
                        ),
                    ],
                    className="met-rejilla met-rejilla-2",
                ),
                nota="Los dos primeros se entrenan en el pipeline y se validan agrupando por sede o por barrio, para no medir con datos ya vistos. El tercero no predice: agrupa los 131 barrios al arrancar la app (tarda milisegundos).",
            ),
            seccion(
                "Lo que probamos y descartamos",
                html.Ul(
                    [
                        html.Li([html.Strong("Predecir el público de cada evento. "), "Salía un acierto altísimo, pero era engañoso: el 92 % de los eventos con público declarado son de infancia o familias. El hueco significa «sin público específico», no «dato perdido». Se deja el dato real."]),
                        html.Li([html.Strong("Predecir un déficit a partir de la población. "), "La oferta real casi no sigue a la población (correlación 0,05), así que un déficit «predicho» no sería defendible. Por eso se usa un criterio de reparto explícito."]),
                        html.Li([html.Strong("Gratis o de pago. "), "Un 0 en el campo gratuito significa «no marcado», no «de pago». Se corrige con el texto del precio y se estima solo lo que falta, validado con AUC 0,98."]),
                    ],
                    className="met-lista",
                ),
            ),
            seccion(
                "Límites a tener en cuenta",
                html.Ul(
                    [
                        html.Li("La agenda cubre unos 100 días. No hay histórico real, por eso la demanda y el histórico se generan."),
                        html.Li("Un barrio de menos de 5.000 habitantes puede tener tasas muy variables: se marca como «pocos habitantes»."),
                        html.Li("Las exposiciones y actividades de larga duración (más de 14 días) solo salen si activas «En cartel», en una sección aparte: no tienen una hora de inicio concreta."),
                        html.Li("Es una maqueta: nadie debe tomar decisiones reales con la parte enriquecida."),
                    ],
                    className="met-lista",
                ),
            ),
        ],
        className="pagina met",
    )


layout = _layout
