"""Contratos HTTP. No contienen reglas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Fila(BaseModel):
    fecha: str
    dia_semana: str
    tipo_negocio: str
    tipo_tienda: str
    jornada: str
    producto_id: str | None = None
    categoria_producto: str
    stock_actual: int
    stock_dia_anterior: int
    demanda_dia_anterior: int
    se_surtio: bool


class PredecirBody(BaseModel):
    fila: Fila
    dias_cerrados: list[str] | None = None


class ProductoBody(BaseModel):
    producto_id: str
    nombre: str | None = None
    categoria_producto: str | None = None
    stock_actual: int = 0
    stock_dia_anterior: int = 0
    demanda_dia_anterior: int = 0
    se_surtio: bool = False
    unidades_hoy: int = 0
    unidades_ayer: int = 0
    unidades_semana: int = 0
    unidades_vendidas: int = 0


class VentaBody(BaseModel):
    fecha: str
    productos: list[str] = Field(default_factory=list)


class TurnoBody(BaseModel):
    rol: str
    texto: str = ""


class AsesorBody(BaseModel):
    pregunta: str = ""
    imagen: str | None = None
    business_id: str | None = None
    fecha: str | None = None
    tipo_negocio: str | None = None
    tipo_tienda: str | None = None
    jornada: str | None = None
    dias_cerrados: list[str] | None = None
    permisos: list[str] = Field(default_factory=list)
    historial: list[TurnoBody] = Field(default_factory=list)
    productos: list[ProductoBody] = Field(default_factory=list)
    ventas: list[VentaBody] = Field(default_factory=list)
