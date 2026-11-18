"""Preguntas de ventas que el resumen ya puede contestar."""

from __future__ import annotations

import unittest

from insights.dominio.acceso import limite_de_acceso, recortar
from insights.dominio.conversacion import pregunta_con_contexto
from insights.dominio.resumen import armar_resumen
from insights.dominio.tema import cifras_de, periodo_de, tema_de
from insights.infraestructura.redactor_local import texto_general


def _cuerpo(pregunta: str, productos: list[dict]) -> dict:
    return {
        "fecha": "2026-11-18",
        "tipo_negocio": "abarrotes",
        "tipo_tienda": "fisica",
        "tienda": "Demo",
        "pregunta": pregunta,
        "productos": productos,
        "ventas": [],
    }


def _productos() -> list[dict]:
    return [
        {"producto_id": "1", "nombre": "Agua", "categoria_producto": "Bebidas", "stock_actual": 40, "unidades_vendidas": 10},
        {"producto_id": "2", "nombre": "Arroz", "categoria_producto": "Abarrotes", "stock_actual": 2, "unidades_vendidas": 1},
        {"producto_id": "3", "nombre": "Lapiz", "categoria_producto": "Papeleria", "stock_actual": 8, "unidades_vendidas": 0},
    ]


class TemaAsesorTest(unittest.TestCase):
    def test_mas_y_menos_van_juntos(self) -> None:
        self.assertEqual(tema_de("cuál es el producto que más y menos se vende"), "ambos")

    def test_poco_y_quieto_son_lo_que_menos_sale(self) -> None:
        self.assertEqual(tema_de("qué se vende poco"), "menos")
        self.assertEqual(tema_de("hay productos que no se mueven"), "menos")
        self.assertEqual(tema_de("qué se mueve poco en mi tienda"), "menos")

    def test_lo_mas_vendido_sigue_siendo_ventas(self) -> None:
        self.assertEqual(tema_de("cuáles son los más vendidos"), "vendidos")
        self.assertEqual(tema_de("cuál es el más pedido"), "vendidos")

    def test_comprar_no_se_confunde_con_el_ranking(self) -> None:
        self.assertEqual(tema_de("qué más debo comprar"), "agotar")
        self.assertEqual(tema_de("lo que más debo comprar"), "agotar")

    def test_categoria_y_stock_alto(self) -> None:
        self.assertEqual(tema_de("qué categorías se mueven más"), "categorias")
        self.assertEqual(tema_de("qué producto tiene más stock"), "stock_alto")
        self.assertEqual(tema_de("cuánto stock me queda"), "agotar")

    def test_listas_del_resumen(self) -> None:
        resumen = armar_resumen(_cuerpo("cuál es el producto que más y menos se vende", _productos()), [])
        self.assertEqual(resumen["mas_vendidos"][0]["producto"], "Agua")
        self.assertEqual(resumen["menos_vendidos"][0]["producto"], "Lapiz")
        self.assertEqual(resumen["menos_vendidos"][0]["unidades"], 0)
        self.assertEqual(resumen["mayor_stock"][0]["producto"], "Agua")
        self.assertEqual(resumen["categorias"][0]["categoria"], "Bebidas")
        hechos = cifras_de("cuál es el producto que más y menos se vende", resumen)
        self.assertIn("mas_vendidos", hechos)
        self.assertIn("menos_vendidos", hechos)

    def test_el_producto_nombrado_se_entiende_solo(self) -> None:
        productos = [
            {
                "producto_id": "1",
                "nombre": "Agua 600 ml",
                "categoria_producto": "Bebidas",
                "stock_actual": 40,
                "unidades_vendidas": 4,
            }
        ]
        resumen = armar_resumen(
            _cuerpo("cuánto stock tiene y cuánto se ha vendido agua 600 ml", productos),
            [{"producto_id": "1", "abierto": True, "demanda_dia": 3, "dias_hasta_agotar": 13.2}],
        )
        texto = texto_general(resumen)
        self.assertIn("Agua 600 ml tiene 40 unidades en stock", texto)
        self.assertIn("en total se han vendido 4", texto)
        self.assertIn("Le alcanza para un poco más de 13 días", texto)
        self.assertIn("cuánto se vendería hoy", texto)
        self.assertNotIn("reponer", texto)

    def test_si_esta_en_la_tienda_no_mezcla_ventas(self) -> None:
        productos = [
            {
                "producto_id": "1",
                "nombre": "Café molido 250 g",
                "categoria_producto": "Bebidas",
                "stock_actual": 12,
                "unidades_vendidas": 1,
            }
        ]
        resumen = armar_resumen(
            _cuerpo("tenemos este producto en la tienda cafe molido 250 g", productos),
            [{"producto_id": "1", "abierto": True, "demanda_dia": 3, "dias_hasta_agotar": 3.5}],
        )
        texto = texto_general(resumen)
        self.assertIn("Sí. Café molido 250 g está en la tienda, con 12 unidades.", texto)
        self.assertNotIn("vendido", texto.split("¿")[0])
        self.assertNotIn("alcanza", texto)

    def test_la_semana_no_repite_el_stock(self) -> None:
        productos = [
            {
                "producto_id": "1",
                "nombre": "Café molido 250 g",
                "categoria_producto": "Bebidas",
                "stock_actual": 12,
                "unidades_vendidas": 1,
                "unidades_semana": 0,
            }
        ]
        resumen = armar_resumen(_cuerpo("cuanto se ha vendido en la semana cafe molido", productos), [])
        texto = texto_general(resumen)
        self.assertIn("esta semana no se ha vendido ninguna", texto)
        self.assertIn("En total se ha vendido 1", texto)
        self.assertNotIn("unidades en stock", texto)
        self.assertNotIn("alcanza", texto)

    def test_un_solo_producto(self) -> None:
        uno = [{"producto_id": "1", "nombre": "Agua", "categoria_producto": "Bebidas", "stock_actual": 4, "unidades_vendidas": 3}]
        resumen = armar_resumen(_cuerpo("cuál es el producto que más y menos se vende", uno), [])
        texto = texto_general(resumen)
        self.assertIn("Agua es el único producto", texto)

    def test_redaccion_nombra_los_extremos(self) -> None:
        resumen = armar_resumen(_cuerpo("qué se vende poco", _productos()), [])
        self.assertIn("Lapiz", texto_general(resumen))
        resumen["pregunta"] = "cuál es el producto que más y menos se vende"
        resumen["pregunta_original"] = resumen["pregunta"]
        texto = texto_general(resumen)
        self.assertIn("Agua", texto)
        self.assertIn("Lapiz", texto)

    def test_el_que_menos_no_se_queda_en_lo_mas_vendido(self) -> None:
        self.assertEqual(tema_de("y el que menos"), "menos")
        self.assertEqual(tema_de("qué menos debo comprar"), "agotar")

    def test_el_periodo_cambia_el_ranking(self) -> None:
        self.assertEqual(periodo_de("qué se vendió más hoy"), "hoy")
        self.assertEqual(periodo_de("qué se vendió ayer"), "ayer")
        self.assertEqual(periodo_de("qué se vendió menos esta semana"), "semana")
        productos = [
            {"producto_id": "1", "nombre": "Agua", "categoria_producto": "Bebidas", "stock_actual": 40, "unidades_vendidas": 10, "unidades_hoy": 1, "unidades_ayer": 0, "unidades_semana": 4},
            {"producto_id": "2", "nombre": "Arroz", "categoria_producto": "Abarrotes", "stock_actual": 2, "unidades_vendidas": 1, "unidades_hoy": 5, "unidades_ayer": 2, "unidades_semana": 5},
            {"producto_id": "3", "nombre": "Lapiz", "categoria_producto": "Papeleria", "stock_actual": 8, "unidades_vendidas": 0, "unidades_hoy": 0, "unidades_ayer": 0, "unidades_semana": 0},
        ]
        resumen = armar_resumen(_cuerpo("qué se vendió más hoy", productos), [])
        self.assertEqual(resumen["mas_vendidos"][0]["producto"], "Arroz")
        self.assertIn("hoy", texto_general(resumen))
        resumen = armar_resumen(_cuerpo("qué se vendió más", productos), [])
        self.assertEqual(resumen["mas_vendidos"][0]["producto"], "Agua")
        self.assertIn("en total", texto_general(resumen))

    def test_el_seguimiento_conserva_el_periodo(self) -> None:
        productos = [
            {"producto_id": "1", "nombre": "Agua", "categoria_producto": "Bebidas", "stock_actual": 4, "unidades_vendidas": 10, "unidades_hoy": 1},
            {"producto_id": "2", "nombre": "Arroz", "categoria_producto": "Abarrotes", "stock_actual": 2, "unidades_vendidas": 1, "unidades_hoy": 6},
        ]
        cuerpo = _cuerpo("y el que menos", productos)
        cuerpo["historial"] = [{"rol": "usuario", "texto": "qué se vendió más hoy"}]
        resumen = armar_resumen(cuerpo, [])
        self.assertEqual(resumen["periodo"], "hoy")
        self.assertEqual(resumen["menos_vendidos"][0]["producto"], "Agua")
        hechos = cifras_de("y el que menos", resumen)
        self.assertIn("menos_vendidos", hechos)
        self.assertEqual(hechos["periodo"], "hoy")

    def test_sin_ventas_no_deja_el_ranking(self) -> None:
        self.assertIsNotNone(limite_de_acceso("qué se vende poco", {"ventas": False, "inventario": True}))
        resumen = {"mas_vendidos": [{"producto": "Agua"}], "menos_vendidos": [{"producto": "Lapiz"}], "categorias": [{}], "mayor_stock": [{}]}
        recortar(resumen, {"ventas": False, "inventario": True, "reportes": True})
        self.assertEqual(resumen["menos_vendidos"], [])
        self.assertEqual(resumen["mayor_stock"], [{}])

    def test_la_categoria_del_producto(self) -> None:
        productos = [
            {
                "producto_id": "1",
                "nombre": "Café molido 250 g",
                "categoria_producto": "Bebidas",
                "stock_actual": 12,
                "unidades_vendidas": 1,
            }
        ]
        resumen = armar_resumen(_cuerpo("qué categoría es este producto cafe molido", productos), [])
        texto = texto_general(resumen)
        self.assertIn("Café molido 250 g es de Bebidas", texto)
        self.assertNotIn("en stock", texto.split("¿")[0])

    def test_el_si_sigue_lo_que_nia_ofrecio(self) -> None:
        productos = [
            {
                "producto_id": "1",
                "nombre": "Arroz 1 kg",
                "categoria_producto": "Abarrotes",
                "stock_actual": 2,
                "unidades_vendidas": 2,
            }
        ]
        historial = [{
            "rol": "asesor",
            "texto": (
                "Arroz 1 kg tiene 2 unidades en stock y en total se han vendido 2. "
                "Le alcanza hasta el mediodía. ¿Quieres que veamos si hay que pedirlo?"
            ),
        }]
        seguida = pregunta_con_contexto("Eso revisa esa parte", historial, productos)
        self.assertIn("pedir", seguida.lower())
        cuerpo = _cuerpo(seguida, productos)
        cuerpo["pregunta_original"] = "Eso revisa esa parte"
        cuerpo["historial"] = historial
        resumen = armar_resumen(cuerpo, [{"producto_id": "1", "abierto": True, "demanda_dia": 4, "dias_hasta_agotar": 0.5}])
        texto = texto_general(resumen)
        self.assertIn("hay que pedir Arroz 1 kg", texto)
        self.assertNotIn("se han vendido", texto)

        bajas = [{
            "rol": "asesor",
            "texto": "El Arroz 1 kg le alcanza hasta el mediodía. ¿Quieres que revisemos las existencias bajas?",
        }]
        self.assertEqual(pregunta_con_contexto("Si", bajas, productos), "qué productos están escasos")

    def test_muestra_los_productos_que_tiene(self) -> None:
        self.assertEqual(tema_de("Muéstrame los productos que tengo"), "catalogo")
        resumen = armar_resumen(_cuerpo("Muéstrame los productos que tengo", _productos()), [])
        texto = texto_general(resumen)
        self.assertIn("Tienes 3 productos", texto)
        self.assertIn("Agua, con 40 unidades", texto)
        self.assertIn("Arroz, con 2 unidades", texto)
        self.assertIn("Lapiz, con 8 unidades", texto)
        self.assertNotIn("qué se agota", texto)

    def test_el_si_responde_la_categoria_que_mas_se_mueve(self) -> None:
        productos = [
            {"producto_id": "1", "nombre": "Detergente en polvo 1 kg", "categoria_producto": "Limpieza del hogar", "stock_actual": 0, "unidades_vendidas": 0},
            {"producto_id": "2", "nombre": "Agua", "categoria_producto": "Bebidas", "stock_actual": 40, "unidades_vendidas": 10},
        ]
        historial = [{
            "rol": "asesor",
            "texto": "El producto que menos se vende en total es Detergente en polvo 1 kg con 0 unidades. ¿Quieres revisar qué categoría se mueve más?",
        }]
        seguida = pregunta_con_contexto("Si", historial, productos)
        self.assertEqual(seguida, "qué categoría se vende más")
        cuerpo = _cuerpo(seguida, productos)
        cuerpo["pregunta_original"] = "Si"
        cuerpo["historial"] = historial
        texto = texto_general(armar_resumen(cuerpo, []))
        self.assertIn("La categoría que más se vendió en total es Bebidas", texto)
        self.assertNotIn("es de Limpieza", texto)


if __name__ == "__main__":
    unittest.main()
