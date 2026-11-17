"""Días en que un negocio no abre. Esos días no se predicen."""

from datetime import date

from insights.dominio.columnas import DIAS

CERRADOS_POR_TIPO = {
    "tienda de barrio": ["domingo"],
    "ropa": ["domingo"],
    "tecnología/celulares": ["domingo"],
    "restaurante": ["lunes"],
    "papelería": ["domingo"],
    "droguería": [],
}


def dia_semana(fecha: date) -> str:
    return DIAS[fecha.weekday()]


def normalizar_dias(dias: list[str] | None) -> set[str]:
    if not dias:
        return set()
    return {dia.strip().lower() for dia in dias}


def dias_cerrados(tipo_negocio: str, calendario: dict | None = None) -> set[str]:
    if calendario and "dias_cerrados" in calendario:
        return normalizar_dias(calendario.get("dias_cerrados"))
    return normalizar_dias(CERRADOS_POR_TIPO.get(tipo_negocio, ["domingo"]))


def esta_cerrado(fecha: date, tipo_negocio: str, calendario: dict | None = None) -> bool:
    return dia_semana(fecha) in dias_cerrados(tipo_negocio, calendario)
