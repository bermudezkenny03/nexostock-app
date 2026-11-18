"""Resumen del último día del CSV, para consultar el servicio sin la app."""

from __future__ import annotations

import json
from functools import lru_cache

import pandas as pd

from insights.aplicacion.consulta import consultar
from insights.puertos import Pronosticador
from insights.rutas import DATOS


@lru_cache(maxsize=1)
def _fuentes() -> tuple[pd.DataFrame, dict]:
    tabla = pd.read_csv(DATOS / "demanda_entrenamiento.csv")
    catalogo = json.loads((DATOS / "catalogo.json").read_text(encoding="utf-8"))
    nombres = {item["producto_id"]: item for item in catalogo["productos"]}
    return tabla, nombres


def resumen_demo(
    pronosticador: Pronosticador,
    tipo_negocio: str | None = None,
    tipo_tienda: str | None = None,
) -> dict:
    tabla, nombres = _fuentes()
    if tipo_negocio:
        tabla = tabla[tabla["tipo_negocio"] == tipo_negocio]
    if tipo_tienda:
        tabla = tabla[tabla["tipo_tienda"] == tipo_tienda]
    if tabla.empty:
        return {
            "mas_vendidos": [],
            "menos_vendidos": [],
            "categorias": [],
            "mayor_stock": [],
            "proximos_a_agotar": [],
            "se_venden_juntos": [],
        }
    fecha = tabla["fecha"].max()
    dia = tabla[tabla["fecha"] == fecha]
    negocio = dia.iloc[0]
    recientes = tabla[tabla["fecha"] >= sorted(tabla["fecha"].unique())[-30]]
    unidades = recientes.groupby("producto_id")["demanda_dia"].sum().to_dict()
    productos = []
    for fila in dia.itertuples(index=False):
        ficha = nombres.get(fila.producto_id, {})
        productos.append(
            {
                "producto_id": fila.producto_id,
                "nombre": ficha.get("nombre", fila.producto_id),
                "categoria_producto": fila.categoria_producto,
                "stock_actual": int(fila.stock_actual),
                "stock_dia_anterior": int(fila.stock_dia_anterior),
                "demanda_dia_anterior": int(fila.demanda_dia_anterior),
                "se_surtio": bool(fila.se_surtio),
                "unidades_vendidas": int(unidades.get(fila.producto_id, 0)),
            }
        )
    cuerpo = {
        "fecha": fecha,
        "dia_semana": negocio.dia_semana,
        "tipo_negocio": negocio.tipo_negocio,
        "tipo_tienda": negocio.tipo_tienda,
        "jornada": negocio.jornada,
        "dias_cerrados": [],
        "productos": productos,
        "ventas": [],
    }
    resumen, _ = consultar(cuerpo, pronosticador)
    return resumen
