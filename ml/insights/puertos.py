"""Contratos. El caso de uso depende de estos, no de sklearn ni del modelo de lenguaje."""

from __future__ import annotations

from typing import Protocol


class Pronosticador(Protocol):
    def predecir(self, fila: dict, calendario: dict | None = None) -> dict: ...

    def predecir_lote(self, filas: list[dict], calendario: dict | None = None) -> list[dict]: ...


class Clasificador(Protocol):
    def clasificar(self, pregunta: str) -> dict: ...


class Redactor(Protocol):
    def redactar(self, pregunta: str, resumen: dict) -> str | None: ...
