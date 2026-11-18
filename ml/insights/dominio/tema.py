"""Qué lista del resumen corresponde a la pregunta. No redacta."""

from __future__ import annotations

from insights.dominio.texto import contiene, plano

_JUNTOS = (
    "junto", "combo", "pares", "misma venta", "misma factura", "misma compra",
    "acompan", "llevan", "combin", "promocion", "va con", "le pongo",
    "con que lo", "con que se", "emparej",
)
_MAS = (
    "mas vend", "se vende mas", "mas se vend", "se vendio mas", "vendio mas", "vendieron",
    "top", "salio mas", "sale mas", "salen mas", "lo que mas",
    "mejor venta", "mas popular", "estrella", "se mueve mas", "mueven mas",
    "mas salida", "prefieren", "mas pedido",
)
_MENOS = (
    "menos vend", "se vende menos", "menos se vend", "vendio menos", "se vende poco",
    "vende poco", "poco se vend", "peor venta", "sin venta", "no se vende",
    "no se esta vend", "no vende", "quieto", "quietos", "no se mueve", "no sale",
    "sin salida", "menos popular", "menos salida",
    "mueve poco", "se mueve poco", "mueven poco", "poco se mueve",
    "el que menos", "lo que menos", "el menos",
    "mas y menos", "menos y mas",
)
_CATEGORIA = ("categoria", "categorias", "rubro", "rubros")
_STOCK_ALTO = ("mas stock", "mayor stock", "mas existencia", "mas inventario", "tiene mas stock")
_COMPRA = (
    "agot", "acab", "compr", "reabast", "surt", "pronost",
    "repon", "repos", "falta", "urgente", "proveedor", "encarg", "desabaste",
)
_AGOTAR = (
    "agot", "acab", "compr", "reabast", "surt", "pedido", "pedir", "pido",
    "pronost", "dura", "queda", "stock", "inventario", "existenc",
    "repon", "repos", "falta", "bajo", "minimo", "urgente", "critic",
    "alerta", "proveedor", "encarg", "alcanza", "vender",
    "escas", "desabaste", "en rojo",
)
_PALABRA = {"venta", "ventas"}
_CATALOGO = (
    "productos que tengo", "que productos tengo", "cuales productos tengo",
    "mis productos", "muestrame los productos", "muestra los productos",
    "ensename los productos", "lista de productos", "listado de productos",
    "cuales son los productos", "productos del catalogo", "mi catalogo",
    "ver el catalogo", "ver los productos", "que productos hay",
)


def _coincide(texto: str, pista: str) -> bool:
    if pista in _PALABRA:
        return contiene(texto, pista)
    return pista in texto


def _alguna(texto: str, pistas: tuple[str, ...]) -> bool:
    return any(_coincide(texto, pista) for pista in pistas)


def tema_de(pregunta: str) -> str:
    texto = plano(pregunta)
    if _alguna(texto, _JUNTOS):
        return "juntos"
    mas = _alguna(texto, _MAS)
    menos = _alguna(texto, _MENOS)
    if (mas and menos) or "mas y menos" in texto or "menos y mas" in texto:
        return "ambos"
    if menos and not _alguna(texto, _COMPRA):
        return "menos"
    if _alguna(texto, _CATEGORIA) and (mas or _alguna(texto, ("venta", "ventas")) or "mueve" in texto):
        return "categorias"
    if _alguna(texto, _STOCK_ALTO):
        return "stock_alto"
    if mas and not _alguna(texto, _COMPRA):
        return "vendidos"
    if _alguna(texto, _AGOTAR):
        return "agotar"
    if _alguna(texto, ("venta", "ventas")):
        return "vendidos"
    if _alguna(texto, _CATALOGO):
        return "catalogo"
    return "general"


def periodo_de(pregunta: str) -> str:
    texto = plano(pregunta)
    if contiene(texto, "ayer"):
        return "ayer"
    if contiene(texto, "hoy"):
        return "hoy"
    if "semana" in texto:
        return "semana"
    return "total"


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
        "menos": ("menos_vendidos",),
        "ambos": ("mas_vendidos", "menos_vendidos"),
        "categorias": ("categorias",),
        "stock_alto": ("mayor_stock",),
        "juntos": ("se_venden_juntos",),
        "catalogo": ("catalogo",),
    }
    if "consultados" not in hechos:
        for clave in listas.get(tema, ()):
            if clave in resumen:
                hechos[clave] = _para_persona(resumen.get(clave) or [])
    pide_periodo = tema in {"vendidos", "menos", "ambos", "categorias"} or any(
        isinstance(item, dict) and "unidades_periodo" in item for item in hechos.get("consultados") or []
    )
    if pide_periodo:
        hechos["periodo"] = resumen.get("periodo") or "total"
    if tema == "general" and "consultados" not in hechos and "evaluacion" not in hechos:
        hechos["alcance"] = (
            "Puedes consultar qué se agota, qué comprar, lo más vendido, lo que menos se vende y qué se vende junto. "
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
