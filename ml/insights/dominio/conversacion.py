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


def es_seguimiento(pregunta: str) -> bool:
    texto = plano(pregunta)
    piezas = texto.split()
    if not piezas or len(piezas) > 12:
        return False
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
