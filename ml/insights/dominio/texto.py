"""Texto plano para comparar nombres y fórmulas, sin tildes."""

from __future__ import annotations

import unicodedata

_GENERICAS = {
    "para", "con", "del", "las", "los", "una", "unos", "ml", "kg", "hojas", "vegetal",
    "molido", "blanco", "blanca", "negra", "negro", "carta", "tamano", "gramos", "gramo",
    "litro", "litros", "unidad", "unidades", "sobre", "bolsa", "paquete", "caja",
}


def plano(texto: str) -> str:
    limpio = normalizar(texto)
    for signo in "?!.,;:":
        limpio = limpio.replace(signo, " ")
    return " ".join(limpio.split())


def normalizar(texto: str) -> str:
    base = unicodedata.normalize("NFD", texto or "")
    sin_tilde = "".join(letra for letra in base if unicodedata.category(letra) != "Mn")
    return sin_tilde.lower()


def palabras(nombre: str) -> list[str]:
    vistas: set[str] = set()
    salida: list[str] = []
    for pieza in "".join(letra if letra.isalnum() else " " for letra in normalizar(nombre)).split():
        if len(pieza) < 4 or pieza in _GENERICAS or pieza in vistas:
            continue
        vistas.add(pieza)
        salida.append(pieza)
    return salida


def contiene(texto: str, palabra: str) -> bool:
    inicio = 0
    while inicio < len(texto):
        en = texto.find(palabra, inicio)
        if en < 0:
            return False
        antes = en == 0 or not texto[en - 1].isalnum()
        despues = en + len(palabra) >= len(texto) or not texto[en + len(palabra)].isalnum()
        if antes and despues:
            return True
        inicio = en + 1
    return False
