"""Rutas de artefactos. El servicio y el entrenamiento leen el mismo lugar."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MODELOS = RAIZ / "models"
DATOS = RAIZ / "data"
