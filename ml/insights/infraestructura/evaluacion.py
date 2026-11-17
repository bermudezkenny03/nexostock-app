"""Cifras del examen del pronóstico."""

from __future__ import annotations

import json

from insights.rutas import MODELOS


def evaluacion_del_modelo() -> dict:
    informe = json.loads((MODELOS / "metricas.json").read_text(encoding="utf-8"))
    modelo = informe["modelo_unico"]["global"]
    ayer = informe["baseline_ayer"]["global"]
    por_tipo = informe["modelo_unico"]["por_tipo"]
    examen = {}
    ruta = MODELOS / "examen_intencion.json"
    if ruta.exists():
        examen = json.loads(ruta.read_text(encoding="utf-8"))
    return {
        "algoritmo": informe.get("algoritmo", "random_forest"),
        "corte": informe.get("corte_fecha"),
        "reparto": "60 % aprende, 20 % elige el modelo y 20 % examina",
        "modelo": {"mae": modelo["mae"], "rmse": modelo["rmse"]},
        "ayer": {"mae": ayer["mae"], "rmse": ayer["rmse"]},
        "fisica": {"mae": por_tipo["física"]["mae"], "rmse": por_tipo["física"]["rmse"]},
        "online": {"mae": por_tipo["online"]["mae"], "rmse": por_tipo["online"]["rmse"]},
        "clasificador": {
            "aciertos": examen.get("aciertos"),
            "total": examen.get("total"),
            "porcentaje": examen.get("porcentaje"),
        },
    }
