"""Composición del servicio. Aquí se unen los casos de uso con los adaptadores."""

from __future__ import annotations

from datetime import date

from fastapi import FastAPI

from insights.api.esquemas import AsesorBody, PredecirBody
from insights.aplicacion.asesoria import responder
from insights.aplicacion.consulta import consultar
from insights.aplicacion.demo import resumen_demo
from insights.dominio.acceso import acceso_de
from insights.dominio.calendario import dia_semana
from insights.dominio.conversacion import pide_evaluacion, pregunta_con_contexto
from insights.dominio.perfiles import perfil_de
from insights.infraestructura.clasificador import ClasificadorIntencion
from insights.infraestructura.evaluacion import evaluacion_del_modelo
from insights.infraestructura.pronostico import PronosticoSklearn
from insights.infraestructura.redactor_llm import RedactorLlm
from insights.infraestructura.redactor_local import RedactorLocal
from insights.infraestructura.vision import aplicar_foto
app = FastAPI(title="NexoStock insights", version="1.0.0")

_pronostico = PronosticoSklearn()
_clasificador = ClasificadorIntencion()
_ia = RedactorLlm()
_local = RedactorLocal()


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "insights"}


@app.get("/api/insights/perfil/{business_id}")
def perfil(business_id: str) -> dict:
    return perfil_de(business_id)


@app.get("/api/insights/resumen")
def resumen(tipo_negocio: str | None = None, tipo_tienda: str | None = None) -> dict:
    return resumen_demo(_pronostico, tipo_negocio, tipo_tienda)


@app.post("/api/insights/predecir")
def pronosticar(cuerpo: PredecirBody) -> dict:
    calendario = {"dias_cerrados": cuerpo.dias_cerrados} if cuerpo.dias_cerrados is not None else None
    return _pronostico.predecir(cuerpo.fila.model_dump(), calendario)


@app.post("/api/insights/asesor")
def asesor(cuerpo: AsesorBody) -> dict:
    perfil_negocio = perfil_de(cuerpo.business_id)
    cuando = date.fromisoformat(cuerpo.fecha) if cuerpo.fecha else date.today()
    productos = [item.model_dump() for item in cuerpo.productos]
    nombres = [item["nombre"] for item in productos if item.get("nombre")]
    pregunta_leida, aviso_foto = aplicar_foto(cuerpo.pregunta.strip(), cuerpo.imagen, nombres)
    if aviso_foto:
        return {
            "llamado_llm": False,
            "fuera_de_tema": False,
            "tipo": "consulta",
            "mensaje": aviso_foto,
            "resumen": {"mas_vendidos": [], "proximos_a_agotar": [], "se_venden_juntos": []},
            "pronosticos": [],
        }
    cuerpo.pregunta = pregunta_leida
    historial = [
        {"rol": "asesor" if turno.rol == "asesor" else "usuario", "texto": turno.texto.strip()[:500]}
        for turno in cuerpo.historial[-6:]
        if turno.texto.strip()
    ]
    pregunta = pregunta_con_contexto(cuerpo.pregunta, historial, productos)
    armado = {
        "fecha": cuando.isoformat(),
        "dia_semana": dia_semana(cuando),
        "tipo_negocio": cuerpo.tipo_negocio or perfil_negocio["tipo_negocio"],
        "tipo_tienda": cuerpo.tipo_tienda or perfil_negocio["tipo_tienda"],
        "jornada": cuerpo.jornada or "tarde",
        "lugar": perfil_negocio["lugar"],
        "dias_cerrados": cuerpo.dias_cerrados if cuerpo.dias_cerrados is not None else perfil_negocio["dias_cerrados"],
        "tienda": perfil_negocio["nombre"],
        "pregunta": pregunta,
        "pregunta_original": cuerpo.pregunta,
        "historial": historial,
        "productos": productos,
        "ventas": [item.model_dump() for item in cuerpo.ventas],
    }
    resumen_negocio, pronosticos = consultar(armado, _pronostico)
    resumen_negocio["acceso"] = acceso_de(cuerpo.permisos)
    if pide_evaluacion(cuerpo.pregunta) or pide_evaluacion(pregunta):
        resumen_negocio["evaluacion"] = evaluacion_del_modelo()
    respuesta = responder(pregunta, resumen_negocio, _clasificador, _ia, _local)
    respuesta["pronosticos"] = pronosticos
    return respuesta
