"""Saludo, despedida y seguimiento. No guarda el chat y no calcula cifras."""

from __future__ import annotations

from insights.dominio.texto import contiene, normalizar, palabras, plano

MENSAJE_FIJO = (
    "Eso no es de tu tienda. Puedo ayudarte con el inventario, las ventas, "
    "qué comprar o qué se vende junto."
)

_SALUDOS = {
    "hola", "holi", "holis", "hey", "buenas", "buen dia", "buenos dias",
    "buenas tardes", "buenas noches", "que tal", "hi", "hello", "alo", "epa", "quiubo",
}
_DESPEDIDAS = {
    "adios", "chao", "chau", "hasta luego", "nos vemos", "bye", "eso es todo",
    "nada mas", "listo", "listo gracias", "muchas gracias", "gracias",
    "no", "nop", "nope", "no gracias", "gracias no", "no mas", "ya no", "mejor no",
}


def _es_formula(texto: str, formulas: set[str]) -> bool:
    if texto in formulas:
        return True
    partes = texto.split()
    if not partes or len(partes) > 3:
        return False
    return all(parte in formulas or parte == "nia" for parte in partes)


def cortesia(pregunta_original: str) -> tuple[str, str] | None:
    original = plano(pregunta_original)
    resto = " ".join(parte for parte in original.split() if parte != "nia").strip()
    if not resto and "nia" in original.split():
        return "saludo", "Soy Nia. ¿Qué necesitas consultar?"
    if _es_formula(resto or original, _SALUDOS):
        return "saludo", "Soy Nia. ¿Qué necesitas consultar?"
    if _es_formula(resto or original, _DESPEDIDAS) or (resto or original) in _DESPEDIDAS:
        return "despedida", "Si no tienes otra pregunta, me despido."
    return None


def pide_evaluacion(pregunta: str) -> bool:
    texto = plano(pregunta)
    pistas = (
        "mae", "rmse", "metrica", "metricas", "como quedo el modelo",
        "que tan preciso", "error del modelo", "vender lo mismo", "vender lo de ayer",
        "demanda de ayer", "bosque aleatorio", "random forest",
    )
    return any(pista in texto for pista in pistas)


def es_afirmacion(pregunta: str) -> bool:
    texto = plano(pregunta)
    if not texto or len(texto.split()) > 8:
        return False
    if texto in {
        "si", "sip", "sep", "dale", "ok", "okay", "claro", "bueno", "va", "listo",
        "adelante", "porfa", "por favor", "si por favor", "si claro", "dale pues",
        "eso", "esa parte", "ese", "revisa", "revisa eso", "revisalo", "mira eso",
        "veamos", "miremos", "eso si", "si revisa", "de una",
    }:
        return True
    if "esa parte" in texto or "eso revisa" in texto or "revisa eso" in texto or texto.startswith("si "):
        return True
    return False


def es_seguimiento(pregunta: str) -> bool:
    texto = plano(pregunta)
    piezas = texto.split()
    if not piezas or len(piezas) > 12:
        return False
    if es_afirmacion(texto):
        return True
    if "este producto" in texto or "ese producto" in texto or "el mismo" in texto or "esa parte" in texto:
        return True
    if texto in {"y", "ese", "esa", "eso", "entonces", "tambien", "si", "dale", "ok", "bueno", "sigue"}:
        return True
    if piezas[0] in {"y", "entonces", "ese", "esa", "eso", "tambien", "sigue", "explicame", "cuanto", "cuantos"}:
        return True
    pistas = (
        "ese", "esa", "eso", "mismo", "misma", "tambien", "entonces", "sigue",
        "explicame", "detalle", "mas", "dias", "queda", "quedan", "de ese", "de esa", "de eso",
    )
    if piezas[0] in {"que", "cual", "cuales", "como", "cuando"}:
        return any(pista in texto for pista in pistas)
    return any(pista in texto for pista in pistas)


def _producto_mencionado(texto: str, productos: list[dict]) -> str:
    plano_texto = normalizar(texto)
    for item in productos:
        nombre = item.get("nombre") or ""
        if any(contiene(plano_texto, palabra) for palabra in palabras(nombre)):
            return nombre
    return ""


def pregunta_con_contexto(pregunta: str, historial: list[dict], productos: list[dict]) -> str:
    if historial and es_afirmacion(pregunta):
        return _continuar(historial, productos)
    if not historial or not es_seguimiento(pregunta) or _producto_mencionado(pregunta, productos):
        return pregunta
    for turno in reversed(historial):
        nombre = _producto_mencionado(str(turno.get("texto") or ""), productos)
        if nombre:
            return f"{pregunta} {nombre}"
    for turno in reversed(historial):
        if turno.get("rol") == "usuario" and str(turno.get("texto") or "").strip():
            return f"{pregunta}. Seguimos con: {turno['texto']}"
    return pregunta


def _continuar(historial: list[dict], productos: list[dict]) -> str:
    ultimo = ""
    for turno in reversed(historial):
        if turno.get("rol") == "asesor" and str(turno.get("texto") or "").strip():
            ultimo = str(turno["texto"])
            break
    oferta = _oferta(ultimo)
    producto = _producto_en_texto(ultimo, productos)
    if oferta == "bajas":
        return "qué productos están escasos"
    if oferta == "categorias":
        return "qué categoría se vende más"
    if oferta == "vendidos":
        return "qué es lo más vendido"
    if oferta == "menos":
        return "qué es lo que menos se vende"
    if oferta == "pedir" and producto:
        return f"hay que pedir {producto}"
    if oferta == "ventas" and producto:
        return f"cuánto se ha vendido {producto}"
    if oferta == "stock" and producto:
        return f"cuánto stock tiene {producto}"
    if oferta == "hoy" and producto:
        return f"cuánto se vendería hoy {producto}"
    if oferta == "categoria" and producto:
        return f"qué categoría es {producto}"
    if producto:
        return f"qué más debo saber de {producto}"
    return "qué productos están escasos"


def _oferta(texto: str) -> str:
    plano_texto = plano(texto)
    if "existencias bajas" in plano_texto or "otras existencias" in plano_texto:
        return "bajas"
    if "pedirlo" in plano_texto or "hay que pedir" in plano_texto:
        return "pedir"
    if "categoria" in plano_texto and any(pista in plano_texto for pista in ("mueve", "vende", "venta", " mas")):
        return "categorias"
    if "se vende mas" in plano_texto or "lo mas vendido" in plano_texto or "cual se vende mas" in plano_texto:
        return "vendidos"
    if "se vende menos" in plano_texto or "lo que menos" in plano_texto or "menos se vende" in plano_texto:
        return "menos"
    if "se venderia hoy" in plano_texto:
        return "hoy"
    if "cuantas hay en stock" in plano_texto:
        return "stock"
    if "cuanto se ha vendido" in plano_texto:
        return "ventas"
    if "categoria" in plano_texto:
        return "categoria"
    return ""


def _producto_en_texto(texto: str, productos: list[dict]) -> str:
    plano_texto = normalizar(texto)
    mejor = ""
    puesto = len(plano_texto) + 1
    for item in productos:
        nombre = item.get("nombre") or ""
        for palabra in palabras(nombre):
            en = plano_texto.find(palabra)
            if en >= 0 and en < puesto:
                puesto = en
                mejor = nombre
    return mejor
