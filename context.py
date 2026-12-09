"""Carga de datos y selección de contexto (Propietario: A).

Este módulo responde a la pregunta: «de todos los documentos y FAQ de Bridge SA,
¿cuáles necesita ver el modelo para contestar esta consulta?».

Enviar todo el JSON en cada llamada consume tokens y confunde al modelo,
así que lo filtro: como máximo MAX_DOCS documentos y MAX_FAQ preguntas frecuentes por turno.

Cómo decido (el detalle está en seleccionar_contexto):
  1. Descarto lo que no le corresponde al empleado (p. ej. el plan de Sales a alguien
     de Engineering).
  2. Puntúo cada documento/FAQ según cuántas palabras de la consulta contiene.
  3. Me quedo con los mejor puntuados, hasta el máximo permitido.
"""

import json
import re
import unicodedata

from config import DATA_DIR, MAX_DOCS, MAX_FAQ

# ---------------------------------------------------------------------------
# Constantes de la selección (solo las usa este módulo, por eso viven aquí y no en
# config.py, que es de B)
# ---------------------------------------------------------------------------

# Departamentos cuyos documentos sirven a todos los empleados.
# Los documentos de «engineering», «sales» u «operations» solo se enseñan a gente de ese departamento.
DEPARTAMENTOS_GENERALES = {"people", "it"}

# Palabras que aparecen en casi cualquier pregunta y no ayudan a encontrar nada
# (ya sin tildes). Si no las quitáramos, «tengo» o «para» harían coincidir documentos
# al azar. Las palabras de menos de 3 letras («de», «la», «el»...) se descartan aparte.
#
# Dos casos especiales:
#  - «dia» / «dias»: aparecen en la etiqueta «primer_dia» y en casi todos los textos
#    («3-5 días laborables»), así que «¿cuántos días de vacaciones?» traería documentos
#    que no tienen nada que ver. El día de onboarding ya llega en el parámetro `dia`.
#  - «bridge» / «bridgesa»: el nombre de la empresa sale en casi todos los documentos.
PALABRAS_VACIAS = {
    "que", "como", "cual", "cuales", "cuando", "donde", "quien", "con", "sin", "para",
    "por", "una", "uno", "unos", "unas", "los", "las", "del", "mis", "tus", "sus",
    "mas", "muy", "hay", "puedo", "puede", "tengo", "tiene", "debo", "hago", "hacer",
    "soy", "estoy", "esta", "este", "esto", "hoy", "desde", "sobre", "entre", "otro",
    "otra", "algo", "necesito", "quiero", "dime",
    "dia", "dias", "bridge", "bridgesa",
}

# Cantidad de puntos que vale cada palabra de la consulta.
# Una coincidencia en las etiquetas (tags) es la señal más fuerte; en el cuerpo, la más débil.
PUNTOS_TAG = 3
PUNTOS_TITULO = 2
PUNTOS_TEXTO = 1

# Con menos de estos puntos, el documento o la FAQ se considera NO relacionado y no se envía. 
# Así, una pregunta fuera de lo documentado devuelve listas vacías en lugar de documentos que no vienen a cuento (y el asistente podrá decir «no consta»).
PUNTOS_MINIMOS = 2


# ---------------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------------

def _cargar(nombre: str) -> list[dict]:
    """Lee un fichero JSON de la carpeta data/ y devuelve su contenido (una lista)."""
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    """Devuelve todos los documentos de onboarding (data/onboarding_docs.json)."""
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    """Devuelve todas las preguntas frecuentes (data/faq_onboarding.json)."""
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    """Devuelve la ficha del empleado con ese id (p. ej. «emp_01») o lanza ValueError."""
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


# ---------------------------------------------------------------------------
# Piezas auxiliares de la puntuación (empiezan por «_»: solo se usan dentro del módulo)
# ---------------------------------------------------------------------------

def _normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita las tildes: «Vacaciones» y «vacaciónes» se comparan igual.

    «NFD» separa cada letra de su tilde («é» -> «e» + «´») y después tiramos las tildes
    (categoría Unicode «Mn»).
    """
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _raiz(palabra: str) -> str:
    """Reduce una palabra a una «raíz» casera para que el singular y el plural coincidan.

    Quita una «s» final y se queda con las 5 primeras letras:
    «canales» -> «canal», «primera» y «primeros» -> «prime», «dias» -> «dia».
    """
    if palabra.endswith("s") and len(palabra) > 3:
        palabra = palabra[:-1]
    return palabra[:5]


def _palabras_clave(texto: str) -> set[str]:
    """Devuelve el conjunto de raíces «útiles» de un texto.

    Pasos: normaliza, trocea en palabras (letras y números), descarta las de menos
    de 3 letras y las palabras vacías, y reduce cada una a su raíz.
    Es un conjunto (set): da igual cuántas veces se repita una palabra.
    """
    palabras = re.findall(r"[a-z0-9]+", _normalizar(texto))
    return {_raiz(p) for p in palabras if len(p) >= 3 and p not in PALABRAS_VACIAS}


def _puntuar(palabras_consulta: set[str], tags: list[str], titulo: str, texto: str) -> int:
    """Cuenta puntos: cuántas palabras de la consulta aparecen en cada zona, ponderadas.

    «&» es la intersección de conjuntos: las palabras que están en los dos lados.
    Una palabra que aparece en las etiquetas, el título y el texto suma 3 + 2 + 1.
    """
    en_tags = _palabras_clave(" ".join(tags))
    en_titulo = _palabras_clave(titulo)
    en_texto = _palabras_clave(texto)
    return (
        PUNTOS_TAG * len(palabras_consulta & en_tags)
        + PUNTOS_TITULO * len(palabras_consulta & en_titulo)
        + PUNTOS_TEXTO * len(palabras_consulta & en_texto)
    )


# ---------------------------------------------------------------------------
# Función principal (firma fijada por el contrato del equipo: NO cambiarla)
# ---------------------------------------------------------------------------

def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta y el empleado.

    - docs: hasta MAX_DOCS documentos de onboarding_docs.json.
    - faq:  hasta MAX_FAQ preguntas de faq_onboarding.json.
    Ambas listas pueden venir vacías si nada de lo documentado tiene que ver con la consulta.

    TODO (A): usar también `dia` (1–5) para priorizar según el día de onboarding.
    De momento se recibe porque el contrato lo exige, pero no se utiliza.
    """
    palabras_consulta = _palabras_clave(consulta)
    departamento = empleado.get("departamento", "")

    # Departamentos cuyos documentos puede ver este empleado: los generales + el suyo.
    permitidos = DEPARTAMENTOS_GENERALES | {departamento}

    # --- 1) Documentos -----------------------------------------------------------
    todos_los_docs = cargar_docs()
    puntuados = []  # lista de pares (puntos, documento)
    for doc in todos_los_docs:
        # Filtro por departamento: el plan de Sales no se le enseña a alguien de Engineering.
        if doc["departamento"] not in permitidos:
            continue

        puntos = _puntuar(palabras_consulta, doc["tags"], doc["titulo"], doc["cuerpo"])
        if puntos < PUNTOS_MINIMOS:
            continue  # no tiene que ver con la consulta

        # Desempate: a igualdad de puntos, gana el documento del propio departamento.
        # Se suma DESPUÉS del filtro de mínimos para que nunca «cuele» un documento irrelevante.
        if doc["departamento"] == departamento:
            puntos += 1
        puntuados.append((puntos, doc))

    # Mayor puntuación primero. sort() es estable: a igualdad de puntos se respeta el orden
    # original del fichero, así el resultado es siempre el mismo para la misma consulta.
    puntuados.sort(key=lambda par: par[0], reverse=True)
    docs = [doc for _, doc in puntuados[:MAX_DOCS]]

    # --- 2) Preguntas frecuentes --------------------------------------------------
    # Cada FAQ apunta a un documento (doc_id). Solo valen las FAQ cuyo documento
    # el empleado tiene permitido; así no se cuela una FAQ de otro departamento.
    ids_permitidos = {d["id"] for d in todos_los_docs if d["departamento"] in permitidos}
    ids_elegidos = {d["id"] for d in docs}

    faq_puntuadas = []  # lista de pares (puntos, faq)
    for faq in cargar_faq():
        if faq["doc_id"] not in ids_permitidos:
            continue

        puntos = _puntuar(palabras_consulta, faq["tags"], faq["pregunta"], faq["respuesta_corta"])
        if puntos < PUNTOS_MINIMOS:
            continue

        # Desempate: es mejor una FAQ que respalda uno de los documentos ya elegidos.
        if faq["doc_id"] in ids_elegidos:
            puntos += 1
        faq_puntuadas.append((puntos, faq))

    faq_puntuadas.sort(key=lambda par: par[0], reverse=True)
    faq = [f for _, f in faq_puntuadas[:MAX_FAQ]]

    return docs, faq
