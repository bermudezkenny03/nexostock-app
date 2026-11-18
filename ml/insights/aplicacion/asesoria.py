"""Caso de uso del asesor. Ordena clasificador, pronóstico y redacción."""

from __future__ import annotations

from insights.dominio.acceso import limite_de_acceso, recortar, tema_de_administracion
from insights.dominio.tema import tema_de
from insights.dominio.conversacion import MENSAJE_FIJO, cortesia, es_afirmacion, es_seguimiento, pide_evaluacion
from insights.puertos import Clasificador, Redactor


def responder(pregunta: str, resumen: dict, clasificador: Clasificador, ia: Redactor, local: Redactor) -> dict:
    corte = cortesia(str(resumen.get("pregunta_original") or pregunta))
    if corte is not None:
        tipo, mensaje = corte
        return _armar(tipo, mensaje, resumen)
    acceso = resumen.get("acceso") or {}
    recortar(resumen, acceso)
    original = str(resumen.get("pregunta_original") or pregunta)
    cerrado = limite_de_acceso(original, acceso) or limite_de_acceso(pregunta, acceso)
    if cerrado:
        return _armar("sin_acceso", cerrado, resumen)
    ajeno = tema_de_administracion(original, acceso) or tema_de_administracion(pregunta, acceso)
    if ajeno:
        return _armar("sin_acceso", ajeno, resumen)
    decision = clasificador.clasificar(pregunta)
    sigue = bool(resumen.get("historial")) and es_seguimiento(str(resumen.get("pregunta_original") or pregunta))
    de_evaluacion = pide_evaluacion(str(resumen.get("pregunta_original") or pregunta)) or pide_evaluacion(pregunta)
    if not decision["es_negocio"] and not resumen.get("consultados") and not sigue and not de_evaluacion:
        return _armar("fuera", MENSAJE_FIJO, resumen)
    original = str(resumen.get("pregunta_original") or pregunta)
    fijo = tema_de(pregunta) in {"catalogo", "menos", "vendidos", "ambos", "categorias"} or tema_de(original) in {"catalogo", "menos", "vendidos", "ambos", "categorias"}
    if resumen.get("consultados") or es_afirmacion(original) or fijo:
        return _armar("consulta", local.redactar(pregunta, resumen) or "", resumen)
    redactado = ia.redactar(pregunta, resumen)
    if redactado:
        return _armar("consulta", redactado, resumen, True)
    return _armar("consulta", local.redactar(pregunta, resumen) or "", resumen)


def _armar(tipo: str, mensaje: str, resumen: dict, llamado: bool = False) -> dict:
    return {
        "llamado_llm": llamado,
        "fuera_de_tema": tipo == "fuera",
        "tipo": tipo,
        "mensaje": mensaje,
        "resumen": resumen,
    }
