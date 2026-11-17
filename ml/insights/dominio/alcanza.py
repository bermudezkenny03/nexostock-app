"""Traduce los días del pronóstico a una frase que se entiende en la tienda."""

from __future__ import annotations


def frase_alcanza(dias: float | int | None) -> str | None:
    if dias is None:
        return None
    dias = float(dias)
    if dias <= 0:
        return "ya no le alcanza para hoy"
    if dias < 1:
        if dias < 0.4:
            return "se acaba hoy en la mañana"
        if dias <= 0.6:
            return "le alcanza hasta el mediodía"
        return "se acaba hoy en la tarde"
    if dias < 1.4:
        return "le alcanza solo para hoy"
    if dias < 1.8:
        return "le alcanza hasta mañana al mediodía"
    if dias < 2:
        return "le alcanza casi para 2 días"
    enteros = int(dias)
    resto = round(dias - enteros, 1)
    if resto == 0:
        return f"le alcanza para {enteros} días"
    if resto <= 0.2:
        return f"le alcanza para un poco más de {enteros} días"
    if resto < 0.8:
        return f"le alcanza para {enteros} días y medio"
    return f"le alcanza para casi {enteros + 1} días"
