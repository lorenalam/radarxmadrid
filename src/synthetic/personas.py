"""C4: perfiles de vecino ficticios para demostrar la vista del vecino. No son personas reales."""
import pandas as pd

from src.synthetic import rules

# (nombre ficticio, edad, descripción, barrio, grupos de interés, presupuesto máx. €, accesibilidad, franja)
_PERSONAS = [
    ("Lucía", 38, "Madre con dos hijos (4 y 9 años)", "Delicias", ["Familiar e infantil", "Cursos y talleres"], 10, False, "tarde"),
    ("Javier", 24, "Estudiante universitario", "Universidad", ["Música", "Exposiciones y cine"], 8, False, "noche"),
    ("Carmen", 71, "Jubilada, le gusta leer y el teatro", "Argüelles", ["Letras y debate", "Escena"], 12, False, "mañana"),
    ("Mateo", 45, "Trabaja en remoto, busca planes de fin de semana", "Chopera", ["Música", "Escena"], 25, False, "fin de semana"),
    ("Aisha", 33, "Madre soltera con una hija de 6 años", "Palomeras Sureste", ["Familiar e infantil", "Fiestas y Navidad"], 5, False, "tarde"),
    ("Antonio", 78, "Jubilado con movilidad reducida", "Opañel", ["Letras y debate", "Exposiciones y cine"], 6, True, "mañana"),
]


def generate_personas(indicadores: pd.DataFrame) -> pd.DataFrame:
    cod = indicadores.set_index("barrio")["cod_barrio"]
    filas = []
    for i, (nombre, edad, desc, barrio, grupos, presupuesto, accesible, franja) in enumerate(_PERSONAS, 1):
        assert barrio in cod.index, f"barrio desconocido: {barrio}"
        filas.append(
            {
                "persona_id": i, "nombre": nombre, "edad": edad, "perfil": desc, "barrio": barrio, "cod_barrio": cod[barrio],
                "intereses": ",".join(grupos), "presupuesto_max_eur": presupuesto, "necesita_accesibilidad": accesible,
                "franja_preferida": franja, "origen": rules.ORIGEN,
            }
        )
    return pd.DataFrame(filas)
