"""Qué lista del resumen corresponde a la pregunta. No redacta."""

from __future__ import annotations

from insights.dominio.texto import contiene, plano

_JUNTOS = (
    "junto", "combo", "pares", "misma venta", "misma factura", "misma compra",
    "acompan", "llevan", "combin", "promocion", "va con", "le pongo",
    "con que lo", "con que se", "emparej",
)
_VENDIDOS = (
    "mas vend", "se vende mas", "se vendio mas", "vendio mas", "vendieron",
    "top", "salio mas", "sale mas", "salen mas", "lo que mas",
    "mejor venta", "mas popular", "venta", "ventas",
    "estrella", "se mueve", "mas salida", "prefieren", "mas pedido",
)
_AGOTAR = (
    "agot", "acab", "compr", "reabast", "surt", "pedido", "pedir", "pido",
    "pronost", "dura", "queda", "stock", "inventario", "existenc",
    "repon", "repos", "falta", "bajo", "minimo", "urgente", "critic",
    "alerta", "proveedor", "encarg", "alcanza", "vender",
    "escas", "desabaste", "en rojo",
)
_PALABRA = {"venta", "ventas"}


def _coincide(texto: str, pista: str) -> bool:
    if pista in _PALABRA:
        return contiene(texto, pista)
    return pista in texto


def tema_de(pregunta: str) -> str:
    texto = plano(pregunta)
    if any(_coincide(texto, pista) for pista in _JUNTOS):
        return "juntos"
    if any(_coincide(texto, pista) for pista in _VENDIDOS):
        return "vendidos"
    if any(_coincide(texto, pista) for pista in _AGOTAR):
        return "agotar"
    return "general"


def cifras_de(pregunta: str, resumen: dict) -> dict:
    tema = tema_de(pregunta)
    hechos: dict = {}
    for clave in ("fecha", "tienda", "abierto", "tipo_negocio", "tipo_tienda", "nota", "evaluacion"):
        valor = resumen.get(clave)
        if valor not in (None, "", []):
            hechos[clave] = valor
    if resumen.get("consultados"):
        hechos["consultados"] = _para_persona(resumen["consultados"])
    listas = {
        "agotar": ("proximos_a_agotar", "existencias_bajas"),
        "vendidos": ("mas_vendidos",),
        "juntos": ("se_venden_juntos",),
    }
    if "consultados" not in hechos:
        for clave in listas.get(tema, ()):
            if resumen.get(clave):
                hechos[clave] = _para_persona(resumen[clave])
    if tema == "general" and "consultados" not in hechos and "evaluacion" not in hechos:
        hechos["alcance"] = (
            "Puedes consultar qué se agota, qué comprar, lo más vendido y qué se vende junto. "
            "No enumeres stock."
        )
    return hechos


def _para_persona(items: list[dict]) -> list[dict]:
    salida = []
    for item in items:
        if not isinstance(item, dict):
            salida.append(item)
            continue
        copia = dict(item)
        if copia.get("alcanza"):
            copia.pop("dias_hasta_agotar", None)
        salida.append(copia)
    return salida
