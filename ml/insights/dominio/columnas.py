"""Columnas del CSV de entrenamiento. Ninguna repite la respuesta."""

COLUMNAS = [
    "fecha",
    "dia_semana",
    "tipo_negocio",
    "tipo_tienda",
    "jornada",
    "producto_id",
    "categoria_producto",
    "stock_actual",
    "stock_dia_anterior",
    "demanda_dia_anterior",
    "se_surtio",
    "demanda_dia",
]

OBJETIVO = "demanda_dia"

CATEGORICAS = [
    "dia_semana",
    "tipo_negocio",
    "tipo_tienda",
    "jornada",
    "categoria_producto",
]

NUMERICAS = [
    "stock_actual",
    "stock_dia_anterior",
    "demanda_dia_anterior",
    "se_surtio",
]

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
