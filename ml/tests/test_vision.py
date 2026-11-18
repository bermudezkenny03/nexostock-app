"""La foto se acepta y se compara con el catálogo sin llamar al modelo."""

from __future__ import annotations

import base64
import unittest

from insights.infraestructura.vision import aplicar_foto, imagen_valida, interpretar

_PNG = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


class VisionTest(unittest.TestCase):
    def test_acepta_png_y_rechaza_otro_tipo(self) -> None:
        self.assertEqual(imagen_valida(_PNG), _PNG)
        self.assertIsNone(imagen_valida("data:image/gif;base64,R0lGODlhAQABAAAAACw="))
        self.assertIsNone(imagen_valida("hola"))

    def test_rechaza_una_foto_demasiado_grande(self) -> None:
        datos = base64.b64encode(b"x" * 1_400_001).decode("ascii")
        self.assertIsNone(imagen_valida(f"data:image/jpeg;base64,{datos}"))

    def test_elige_el_nombre_exacto_del_catalogo(self) -> None:
        lectura = interpretar('{"producto": "agua", "visto": "una botella"}', ["Agua", "Arroz"])
        self.assertEqual(lectura["producto"], "Agua")
        self.assertEqual(lectura["visto"], "una botella")
        ajena = interpretar('{"producto": "Leche", "visto": "una caja"}', ["Agua"])
        self.assertEqual(ajena["producto"], "")

    def test_sin_foto_la_pregunta_sigue_igual(self) -> None:
        pregunta, aviso = aplicar_foto("qué se vende más", None, ["Agua"])
        self.assertEqual(pregunta, "qué se vende más")
        self.assertIsNone(aviso)


if __name__ == "__main__":
    unittest.main()
