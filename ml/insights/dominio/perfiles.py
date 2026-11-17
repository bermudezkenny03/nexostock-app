"""Perfil de los negocios que ya existen en NexoStock.

El inventario no guarda tipo de tienda ni días de cierre. Estos tres
negocios demo sí se conocen, y cualquier otro se trata como tienda de
barrio física que cierra el domingo.
"""

PERFILES = {
    "00000000-0000-4000-8000-000000000001": {
        "nombre": "NexoStock Demo",
        "tipo_negocio": "tienda de barrio",
        "tipo_tienda": "física",
        "dias_cerrados": ["domingo"],
        "lugar": "Bogotá",
    },
    "00000000-0000-4000-8000-000000000002": {
        "nombre": "Tienda Don Pepe",
        "tipo_negocio": "tienda de barrio",
        "tipo_tienda": "física",
        "dias_cerrados": ["domingo"],
        "lugar": "Medellín",
    },
    "00000000-0000-4000-8000-000000000003": {
        "nombre": "Papelería El Lápiz",
        "tipo_negocio": "papelería",
        "tipo_tienda": "física",
        "dias_cerrados": ["domingo"],
        "lugar": "Cali",
    },
}

DEFECTO = {
    "nombre": "Tu negocio",
    "tipo_negocio": "tienda de barrio",
    "tipo_tienda": "física",
    "dias_cerrados": ["domingo"],
    "lugar": "Bogotá",
}


def perfil_de(business_id: str | None) -> dict:
    if business_id and business_id in PERFILES:
        return dict(PERFILES[business_id])
    return dict(DEFECTO)
