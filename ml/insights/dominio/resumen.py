"""Arma el resumen corto. Recibe el pronóstico ya calculado; no carga el modelo."""

from __future__ import annotations

from itertools import combinations

from insights.dominio.alcanza import frase_alcanza
from insights.dominio.conversacion import es_seguimiento
from insights.dominio.tema import periodo_de
from insights.dominio.texto import contiene, normalizar, palabras

DIAS_ALERTA = 7
TOP = 10


def filas_para_pronostico(cuerpo: dict) -> list[dict]:
    filas = []
    for item in cuerpo.get("productos") or []:
        filas.append(
            {
                "fecha": cuerpo["fecha"],
                "dia_semana": cuerpo["dia_semana"],
                "tipo_negocio": cuerpo["tipo_negocio"],
                "tipo_tienda": cuerpo["tipo_tienda"],
                "jornada": cuerpo.get("jornada") or "tarde",
                "producto_id": item["producto_id"],
                "categoria_producto": item.get("categoria_producto") or "General",
                "stock_actual": int(item.get("stock_actual") or 0),
                "stock_dia_anterior": int(item.get("stock_dia_anterior") or 0),
                "demanda_dia_anterior": int(item.get("demanda_dia_anterior") or 0),
                "se_surtio": bool(item.get("se_surtio")),
            }
        )
    return filas


def _periodo(cuerpo: dict) -> str:
    original = str(cuerpo.get("pregunta_original") or cuerpo.get("pregunta") or "")
    if periodo_de(original) != "total" or not es_seguimiento(original):
        return periodo_de(original)
    for turno in reversed(cuerpo.get("historial") or []):
        if turno.get("rol") != "usuario":
            continue
        anterior = periodo_de(str(turno.get("texto") or ""))
        if anterior != "total":
            return anterior
    return "total"


def _cantidad(item: dict, periodo: str) -> int:
    campo = {"hoy": "unidades_hoy", "ayer": "unidades_ayer", "semana": "unidades_semana"}.get(periodo, "unidades_vendidas")
    if periodo != "total" and campo not in item:
        return 0
    return int(item.get(campo) or 0)


def _consultados(pregunta: str, productos: list[dict], por_id: dict, periodo: str) -> list[dict]:
    texto = normalizar(pregunta)
    if not texto:
        return []
    salida = []
    for item in productos:
        nombre = item.get("nombre") or ""
        if not any(contiene(texto, palabra) for palabra in palabras(nombre)):
            continue
        pronostico = por_id.get(item["producto_id"]) or {}
        abierto = pronostico.get("abierto", True)
        salida.append(
            {
                "producto": nombre,
                "categoria": item.get("categoria_producto") or "General",
                "stock_actual": int(item.get("stock_actual") or 0),
                "unidades_vendidas": int(item.get("unidades_vendidas") or 0),
                **({"unidades_periodo": _cantidad(item, periodo)} if periodo != "total" else {}),
                "demanda_pronosticada": pronostico.get("demanda_dia") if abierto else None,
                "dias_hasta_agotar": pronostico.get("dias_hasta_agotar") if abierto else None,
                "alcanza": frase_alcanza(pronostico.get("dias_hasta_agotar") if abierto else None),
            }
        )
    salida.sort(key=lambda fila: len(fila["producto"]), reverse=True)
    return salida[:5]


def _categorias(productos: list[dict], periodo: str) -> list[dict]:
    totales: dict[str, int] = {}
    for item in productos:
        nombre = item.get("categoria_producto") or "General"
        totales[nombre] = totales.get(nombre, 0) + _cantidad(item, periodo)
    ordenadas = sorted(totales.items(), key=lambda item: item[1], reverse=True)
    return [{"categoria": nombre, "unidades": unidades} for nombre, unidades in ordenadas[:5]]


def _catalogo(productos: list[dict]) -> list[dict]:
    ordenados = sorted(productos, key=lambda item: (item.get("nombre") or item.get("producto_id") or "").lower())
    return [
        {
            "producto": item.get("nombre") or item["producto_id"],
            "stock_actual": int(item.get("stock_actual") or 0),
        }
        for item in ordenados
    ]


def _bajas(productos: list[dict]) -> list[dict]:
    ordenados = sorted(productos, key=lambda item: int(item.get("stock_actual") or 0))
    return [
        {
            "producto": item.get("nombre") or item["producto_id"],
            "stock_actual": int(item.get("stock_actual") or 0),
        }
        for item in ordenados[:3]
    ]


def _pares(ventas: list[dict], nombres: dict[str, str]) -> list[dict]:
    conteo: dict[tuple[str, str], int] = {}
    for venta in ventas:
        ids = sorted({producto for producto in venta.get("productos", []) if producto})
        for izquierda, derecha in combinations(ids, 2):
            conteo[(izquierda, derecha)] = conteo.get((izquierda, derecha), 0) + 1
    ordenados = sorted(conteo.items(), key=lambda item: item[1], reverse=True)[:5]
    return [
        {"producto_a": nombres.get(a, a), "producto_b": nombres.get(b, b), "veces": veces}
        for (a, b), veces in ordenados
    ]


def armar_resumen(cuerpo: dict, pronosticos: list[dict]) -> dict:
    productos = cuerpo.get("productos") or []
    nombres = {item["producto_id"]: item.get("nombre") or item["producto_id"] for item in productos}
    por_id = {item["producto_id"]: item for item in pronosticos}
    periodo = _periodo(cuerpo)
    vendidos = sorted(productos, key=lambda item: _cantidad(item, periodo), reverse=True)
    top = [
        {"producto": item.get("nombre") or item["producto_id"], "unidades": _cantidad(item, periodo)}
        for item in vendidos[:TOP]
        if _cantidad(item, periodo) > 0
    ]
    menos = [
        {"producto": item.get("nombre") or item["producto_id"], "unidades": _cantidad(item, periodo)}
        for item in reversed(vendidos[-TOP:])
    ]
    por_stock = sorted(productos, key=lambda item: int(item.get("stock_actual") or 0), reverse=True)
    mayor_stock = [
        {"producto": item.get("nombre") or item["producto_id"], "stock_actual": int(item.get("stock_actual") or 0)}
        for item in por_stock[:3]
    ]
    agotarse = []
    for item in productos:
        pronostico = por_id.get(item["producto_id"]) or {}
        dias = pronostico.get("dias_hasta_agotar")
        if pronostico.get("abierto") and dias is not None and dias <= DIAS_ALERTA:
            agotarse.append(
                {
                    "producto": item.get("nombre") or item["producto_id"],
                    "stock_actual": int(item.get("stock_actual") or 0),
                    "demanda_pronosticada": pronostico.get("demanda_dia"),
                    "dias_hasta_agotar": dias,
                    "alcanza": frase_alcanza(dias),
                }
            )
    agotarse.sort(key=lambda item: item["dias_hasta_agotar"])
    resumen = {
        "fecha": cuerpo["fecha"],
        "tienda": cuerpo.get("tienda") or "Tu tienda",
        "pregunta": cuerpo.get("pregunta") or "",
        "pregunta_original": cuerpo.get("pregunta_original") or cuerpo.get("pregunta") or "",
        "historial": (cuerpo.get("historial") or [])[-6:],
        "tipo_negocio": cuerpo["tipo_negocio"],
        "tipo_tienda": cuerpo["tipo_tienda"],
        "lugar": cuerpo.get("lugar") or "tu tienda",
        "abierto": bool(pronosticos and pronosticos[0].get("abierto", True)) if pronosticos else True,
        "periodo": periodo,
        "mas_vendidos": top,
        "menos_vendidos": menos,
        "categorias": _categorias(productos, periodo),
        "mayor_stock": mayor_stock,
        "proximos_a_agotar": agotarse[:TOP],
        "se_venden_juntos": _pares(cuerpo.get("ventas") or [], nombres),
        "consultados": _consultados(cuerpo.get("pregunta") or "", productos, por_id, periodo),
        "existencias_bajas": _bajas(productos),
        "catalogo": _catalogo(productos),
    }
    if not resumen["abierto"]:
        resumen["nota"] = (
            "El pronóstico calcula cuánto se vendería hoy y en cuántos días se acaba cada producto. "
            "Hoy la tienda no abre, así que ese cálculo espera al próximo día abierto."
        )
    return resumen
