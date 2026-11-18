"""Qué módulos puede mirar quien pregunta. Las cifras de un módulo cerrado no salen."""

from __future__ import annotations

from insights.dominio.texto import plano

_MENSAJE = {
    "inventario": "No tienes acceso al módulo de inventario, así que no puedo decirte el stock ni qué se puede agotar.",
    "catalogo": "No tienes acceso al catálogo, así que no puedo decirte precios ni los productos.",
    "ventas": "No tienes acceso al módulo de ventas, así que no puedo decirte qué se vendió.",
    "usuarios": "No tienes acceso al módulo de usuarios.",
    "roles": "No tienes acceso al módulo de roles.",
    "reportes": "No tienes acceso a los reportes.",
}

_AJENO = {
    "usuarios": "Los usuarios se administran en su módulo. Yo miro el inventario, las ventas y el pronóstico de esta tienda.",
    "roles": "Los roles y los permisos se administran en su módulo. Yo miro el inventario, las ventas y el pronóstico de esta tienda.",
}


def acceso_de(permisos: list[str] | None) -> dict[str, bool]:
    tiene = set(permisos or [])
    return {
        "catalogo": bool(tiene & {"products.view", "sales.view"}),
        "inventario": bool(tiene & {"inventory.view", "products.view", "sales.view"}),
        "ventas": bool(tiene & {"sales.view", "reports.view"}),
        "reportes": "reports.view" in tiene,
        "usuarios": "users.manage" in tiene,
        "roles": "roles.manage" in tiene,
    }


def _pide(pregunta: str, pistas: tuple[str, ...]) -> bool:
    frase = f" {plano(pregunta)} "
    return any(f" {pista} " in frase for pista in pistas)


def limite_de_acceso(pregunta: str, acceso: dict) -> str | None:
    """Frase fija si la pregunta toca un módulo que este rol no abre. None si puede seguir."""
    if _pide(pregunta, ("usuario", "usuarios", "empleado", "empleados")):
        return None if acceso.get("usuarios") else _MENSAJE["usuarios"]
    if _pide(pregunta, ("rol", "roles", "permiso", "permisos")):
        return None if acceso.get("roles") else _MENSAJE["roles"]
    if _pide(pregunta, ("precio", "precios", "cuesta", "cuestan", "catalogo")) or "cuanto vale" in plano(pregunta) or "cuanto cuesta" in plano(pregunta):
        return None if acceso.get("catalogo") else _MENSAJE["catalogo"]
    if _pide(pregunta, ("stock", "inventario", "existencia", "existencias", "agotar", "agota", "queda", "quedan", "reponer", "reposicion", "surtir", "surte", "compro", "compra", "compras", "comprar", "pedir", "pido")):
        return None if acceso.get("inventario") else _MENSAJE["inventario"]
    if _pide(pregunta, ("venta", "ventas", "vendio", "vendido", "vendidos", "vende", "venden", "juntos", "factura", "facturas")):
        return None if acceso.get("ventas") else _MENSAJE["ventas"]
    return None


def tema_de_administracion(pregunta: str, acceso: dict) -> str | None:
    """Usuarios y roles no se contestan con cifras, aunque el rol pueda abrir ese módulo."""
    if acceso.get("usuarios") and _pide(pregunta, ("usuario", "usuarios", "empleado", "empleados")):
        return _AJENO["usuarios"]
    if acceso.get("roles") and _pide(pregunta, ("rol", "roles", "permiso", "permisos")):
        return _AJENO["roles"]
    return None


def recortar(resumen: dict, acceso: dict) -> dict:
    if not acceso.get("inventario"):
        resumen["proximos_a_agotar"] = []
        resumen["existencias_bajas"] = []
        resumen["mayor_stock"] = []
        resumen["consultados"] = []
    if not acceso.get("ventas"):
        resumen["mas_vendidos"] = []
        resumen["menos_vendidos"] = []
        resumen["categorias"] = []
        resumen["se_venden_juntos"] = []
    if not acceso.get("catalogo"):
        resumen["catalogo"] = []
    if not acceso.get("reportes"):
        resumen.pop("evaluacion", None)
    return resumen
