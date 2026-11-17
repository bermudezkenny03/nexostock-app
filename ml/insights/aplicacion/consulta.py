"""Arma el resumen de la tienda con el pronóstico que le inyectan."""

from __future__ import annotations

from insights.dominio.resumen import armar_resumen, filas_para_pronostico
from insights.puertos import Pronosticador


def consultar(cuerpo: dict, pronosticador: Pronosticador) -> tuple[dict, list[dict]]:
    filas = filas_para_pronostico(cuerpo)
    calendario = {"dias_cerrados": cuerpo.get("dias_cerrados") or []}
    pronosticos = pronosticador.predecir_lote(filas, calendario) if filas else []
    return armar_resumen(cuerpo, pronosticos), pronosticos
