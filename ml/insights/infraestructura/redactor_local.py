"""Redacción fija con las cifras del resumen, cuando el modelo de lenguaje no responde."""

from __future__ import annotations

from insights.dominio.alcanza import frase_alcanza
from insights.dominio.tema import tema_de
from insights.dominio.texto import plano


class RedactorLocal:
    def redactar(self, pregunta: str, resumen: dict) -> str | None:
        return texto_general(resumen)


def _sigue(frase: str) -> str:
    return frase.rstrip() + " ¿Seguimos con eso?"


def _texto_evaluacion(evaluacion: dict) -> str:
    nombres = {"random_forest": "bosque aleatorio", "gradient_boosting": "gradient boosting"}
    algoritmo = nombres.get(evaluacion.get("algoritmo"), evaluacion.get("algoritmo"))
    modelo = evaluacion["modelo"]
    ayer = evaluacion["ayer"]
    clasificador = evaluacion.get("clasificador") or {}
    frase = (
        f"El reparto es {evaluacion['reparto']}. El examen del pronóstico empieza el {evaluacion['corte']}. "
        f"El {algoritmo} tiene MAE {modelo['mae']} y RMSE {modelo['rmse']}. "
        f"Vender lo mismo que ayer tiene MAE {ayer['mae']} y RMSE {ayer['rmse']}. "
        f"En tienda física el MAE es {evaluacion['fisica']['mae']} y en online {evaluacion['online']['mae']}."
    )
    if clasificador.get("total"):
        frase += (
            f" El clasificador de preguntas acertó {clasificador['aciertos']} de {clasificador['total']} "
            f"({clasificador['porcentaje']} %)."
        )
    return _sigue(frase)


def _cerrado(resumen: dict) -> str:
    aviso = str(resumen["nota"])
    bajas = resumen.get("existencias_bajas") or []
    if not bajas:
        return aviso
    lista = ", ".join(f"{item['producto']} con {item['stock_actual']}" for item in bajas)
    return f"{aviso} El stock de ahora es: {lista}."


def _es_precio(pregunta: str) -> bool:
    texto = plano(pregunta)
    if "vale la pena" in texto:
        return False
    return any(pista in texto for pista in ("precio", "cuesta", "cuanto vale", "cuanto cuesta", "a como"))


def texto_general(resumen: dict) -> str:
    evaluacion = resumen.get("evaluacion")
    if evaluacion:
        return _texto_evaluacion(evaluacion)
    pregunta = str(resumen.get("pregunta") or "")
    consultados = resumen.get("consultados") or []
    if _es_precio(pregunta):
        if consultados:
            nombres = ", ".join(item["producto"] for item in consultados)
            return _sigue(f"No tengo el precio de {nombres}. El resumen solo trae stock y pronóstico.")
        return _sigue("Este resumen no trae precios. Puedo decirte el stock, el pronóstico y qué comprar.")
    tema = tema_de(pregunta)
    agotar = resumen.get("proximos_a_agotar") or []
    vendidos = resumen.get("mas_vendidos") or []
    juntos = resumen.get("se_venden_juntos") or []
    if tema == "juntos":
        return _texto_juntos(juntos, consultados)
    if tema == "vendidos":
        return _texto_vendidos(vendidos)
    if consultados:
        return _sigue(" ".join(_linea_producto(item) for item in consultados))
    if resumen.get("nota"):
        return _cerrado(resumen)
    if tema == "agotar" and agotar:
        return _texto_agotar(agotar)
    if tema == "agotar":
        return _sigue("No hay alertas de stock para resumir hoy.")
    return _sigue("Puedo decirte qué se puede agotar, qué comprar, lo más vendido y qué se vende junto.")


def _linea_producto(item: dict) -> str:
    frase = f"{item['producto']}: {item['stock_actual']} en stock"
    demanda = item.get("demanda_pronosticada")
    if demanda is not None:
        unidades = int(round(float(demanda)))
        frase += ", hoy casi no se vendería" if unidades <= 0 else f", hoy se venderían unas {unidades}"
    cuanto = item.get("alcanza") or frase_alcanza(item.get("dias_hasta_agotar"))
    if cuanto:
        frase += f", {cuanto}"
    return frase + "."


def _texto_juntos(juntos: list[dict], consultados: list[dict]) -> str:
    nombres = [item["producto"] for item in consultados]
    elegidos = juntos
    if nombres:
        elegidos = [
            item for item in juntos
            if item["producto_a"] in nombres or item["producto_b"] in nombres
        ]
    if elegidos:
        lista = "; ".join(
            f"{item['producto_a']} con {item['producto_b']} ({item['veces']})" for item in elegidos[:3]
        )
        return _sigue(f"En la misma venta han salido: {lista}.")
    if nombres:
        return _sigue(f"Con {nombres[0]} todavía no hay otro producto en la misma factura.")
    return _sigue("En las ventas de tu tienda todavía no hay dos productos en la misma factura.")


def _texto_vendidos(vendidos: list[dict]) -> str:
    if not vendidos:
        return _sigue("Todavía no hay ventas registradas para decir qué salió más.")
    lista = ", ".join(f"{item['producto']} ({item['unidades']})" for item in vendidos[:3])
    return _sigue(f"Lo que más ha salido: {lista}.")


def _corto(item: dict) -> str:
    cuanto = item.get("alcanza") or frase_alcanza(item.get("dias_hasta_agotar"))
    base = f"{item['producto']}: {item['stock_actual']} en stock"
    return f"{base} y {cuanto}" if cuanto else base


def _texto_agotar(agotar: list[dict]) -> str:
    primero, *resto = agotar
    frase = f"Lo más urgente es {_corto(primero)}"
    if resto:
        frase += ". También " + "; ".join(_corto(item) for item in resto[:2])
    return _sigue(frase + ".")
