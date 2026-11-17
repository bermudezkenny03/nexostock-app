"""Carga el modelo de demanda y calcula días hasta agotar."""

from __future__ import annotations

import json
from datetime import date, datetime
from functools import lru_cache

import joblib
import pandas as pd

from insights.dominio.calendario import esta_cerrado
from insights.dominio.columnas import CATEGORICAS, NUMERICAS
from insights.rutas import MODELOS

UMBRAL_SIN_DEMANDA = 0.2


class PronosticoSklearn:
    def predecir(self, fila: dict, calendario: dict | None = None) -> dict:
        return self.predecir_lote([fila], calendario)[0]

    def predecir_lote(self, filas: list[dict], calendario: dict | None = None) -> list[dict]:
        if not filas:
            return []
        resultados: list[dict | None] = [None] * len(filas)
        grupos: dict[str, list[int]] = {}
        for indice, fila in enumerate(filas):
            cuando = _fecha(fila["fecha"])
            if esta_cerrado(cuando, str(fila["tipo_negocio"]), calendario):
                resultados[indice] = {
                    "producto_id": fila.get("producto_id"),
                    "abierto": False,
                    "mensaje": "Este día el negocio no abre, no hay pronóstico.",
                    "demanda_dia": None,
                    "dias_hasta_agotar": None,
                }
                continue
            grupos.setdefault(str(fila["tipo_tienda"]), []).append(indice)

        for tipo_tienda, indices in grupos.items():
            modelo = _modelo_para(tipo_tienda)
            predicciones = modelo.predict(_frame([filas[i] for i in indices]))
            for indice, bruto in zip(indices, predicciones):
                demanda = round(max(float(bruto), 0.0), 2)
                stock = float(filas[indice].get("stock_actual") or 0)
                dias = _dias(stock, demanda)
                resultados[indice] = {
                    "producto_id": filas[indice].get("producto_id"),
                    "abierto": True,
                    "demanda_dia": demanda,
                    "dias_hasta_agotar": dias,
                    "mensaje": "Con este ritmo el stock no se agota." if dias is None else None,
                }
        return [item for item in resultados if item is not None]


@lru_cache(maxsize=1)
def _artefactos() -> tuple[dict, dict]:
    metricas = json.loads((MODELOS / "metricas.json").read_text(encoding="utf-8"))
    cargados = {}
    if metricas["estrategia"] == "por_tipo_tienda":
        cargados["física"] = joblib.load(MODELOS / "modelo_fisica.joblib")
        cargados["online"] = joblib.load(MODELOS / "modelo_online.joblib")
    else:
        cargados["unico"] = joblib.load(MODELOS / "modelo_unico.joblib")
    return metricas, cargados


def _fecha(valor) -> date:
    if isinstance(valor, date) and not isinstance(valor, datetime):
        return valor
    if isinstance(valor, datetime):
        return valor.date()
    return date.fromisoformat(str(valor)[:10])


def _frame(filas: list[dict]) -> pd.DataFrame:
    tabla = pd.DataFrame(filas)
    for columna in CATEGORICAS:
        tabla[columna] = tabla[columna].astype(str)
    tabla["se_surtio"] = tabla["se_surtio"].map(lambda valor: 1 if valor in (True, 1, "true", "True", "1") else 0).astype(int)
    for columna in ("stock_actual", "stock_dia_anterior", "demanda_dia_anterior"):
        tabla[columna] = pd.to_numeric(tabla[columna], errors="coerce").fillna(0)
    return tabla[CATEGORICAS + NUMERICAS]


def _modelo_para(tipo_tienda: str):
    metricas, cargados = _artefactos()
    if metricas["estrategia"] == "por_tipo_tienda":
        return cargados.get(tipo_tienda) or cargados["física"]
    return cargados["unico"]


def _dias(stock: float, demanda: float) -> float | None:
    if demanda < UMBRAL_SIN_DEMANDA:
        return None
    return round(max(stock, 0) / demanda, 1)
