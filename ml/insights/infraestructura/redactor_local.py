"""Redacción fija con las cifras del resumen, cuando el modelo de lenguaje no responde."""

from __future__ import annotations

from insights.dominio.alcanza import frase_alcanza
from insights.dominio.conversacion import es_afirmacion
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
    original = str(resumen.get("pregunta_original") or "")
    contextual = str(resumen.get("pregunta") or original)
    pregunta = contextual if es_afirmacion(original) else (original or contextual)
    consultados = resumen.get("consultados") or []
    if _es_precio(pregunta) or _es_precio(str(resumen.get("pregunta") or "")):
        if consultados:
            nombres = ", ".join(item["producto"] for item in consultados)
            return _sigue(f"No tengo el precio de {nombres}. El resumen solo trae stock y pronóstico.")
        return _sigue("Este resumen no trae precios. Puedo decirte el stock, el pronóstico y qué comprar.")
    tema = tema_de(pregunta)
    periodo = str(resumen.get("periodo") or "total")
    agotar = resumen.get("proximos_a_agotar") or []
    vendidos = resumen.get("mas_vendidos") or []
    juntos = resumen.get("se_venden_juntos") or []
    if tema == "juntos":
        return _texto_juntos(juntos, consultados)
    if tema == "ambos":
        return _texto_ambos(vendidos, resumen.get("menos_vendidos") or [], periodo)
    if tema == "menos":
        return _texto_menos(resumen.get("menos_vendidos") or [], periodo)
    if tema == "categorias":
        return _texto_categorias(resumen.get("categorias") or [], periodo)
    if tema == "stock_alto":
        return _texto_stock(resumen.get("mayor_stock") or [])
    if tema == "catalogo":
        return _texto_catalogo(resumen.get("catalogo") or [])
    if tema == "vendidos":
        return _texto_vendidos(vendidos, periodo)
    if consultados:
        aspectos = _aspectos(pregunta)
        frases = " ".join(_linea_producto(item, periodo, aspectos) for item in consultados)
        return frases + _cierre_producto(consultados[0], aspectos)
    if resumen.get("nota"):
        return _cerrado(resumen)
    if tema == "agotar" and agotar:
        return _texto_agotar(agotar)
    if tema == "agotar":
        return _sigue("No hay alertas de stock para resumir hoy.")
    return _sigue(
        "Puedo decirte qué se puede agotar, qué comprar, lo más vendido, lo que menos se vende y qué se vende junto."
    )


def _aspectos(pregunta: str) -> set[str]:
    texto = plano(pregunta)
    pide: set[str] = set()
    if any(pista in texto for pista in ("stock", "existencia", "inventario", "queda", "quedan", "cuanto hay", "cuantos hay")):
        pide.add("stock")
    if "vend" in texto or "venta" in texto:
        pide.add("ventas")
    if any(pista in texto for pista in ("alcanza", "dura", "cuantos dias", "cuanto dura")):
        pide.add("alcanza")
    if any(pista in texto for pista in ("tenemos", "lo tenemos", "en la tienda", "esta en")):
        pide.add("existe")
    if any(pista in texto for pista in ("categoria", "categorias", "rubro", "rubros")):
        pide.add("categoria")
    if any(pista in texto for pista in ("pedir", "pedirlo", "hay que pedir", "reponer")):
        pide.add("pedir")
    if "pedir" in pide:
        return {"pedir"}
    if pide == {"categoria"}:
        return {"categoria"}
    if not pide:
        pide.update({"stock", "ventas", "alcanza"})
    if "stock" in pide and "ventas" in pide:
        pide.add("alcanza")
    elif "stock" in pide:
        pide.add("alcanza")
    if pide <= {"existe"}:
        return {"existe"}
    pide.discard("existe")
    return pide


def _texto_ventas(vendidas: int, cuando: str) -> str:
    if vendidas == 0:
        return "todavía no se ha vendido" if cuando == "en total" else f"{cuando} no se ha vendido ninguna"
    if vendidas == 1:
        return f"{cuando} se ha vendido 1"
    return f"{cuando} se han vendido {vendidas}"


def _linea_producto(item: dict, periodo: str = "total", aspectos: set[str] | None = None) -> str:
    nombre = item["producto"]
    stock = int(item.get("stock_actual") or 0)
    if aspectos == {"existe"} or (aspectos and aspectos <= {"existe"}):
        if stock == 0:
            return f"No. {nombre} está en el catálogo, pero ahora no hay unidades."
        unidades = "1 unidad" if stock == 1 else f"{stock} unidades"
        return f"Sí. {nombre} está en la tienda, con {unidades}."
    if aspectos == {"categoria"}:
        return f"{nombre} es de {item.get('categoria') or 'General'}."
    if aspectos == {"pedir"}:
        return _linea_pedir(item)
    if "unidades_periodo" in item:
        vendidas = int(item.get("unidades_periodo") or 0)
        cuando = {"hoy": "hoy", "ayer": "ayer", "semana": "esta semana"}.get(periodo, "en total")
    else:
        vendidas = int(item.get("unidades_vendidas") or 0)
        cuando = "en total"
    pedidos = aspectos or {"stock", "ventas", "alcanza"}
    existencia = "1 unidad en stock" if stock == 1 else f"{stock} unidades en stock"
    ventas = _texto_ventas(vendidas, cuando)
    if "stock" in pedidos and "ventas" in pedidos:
        frase = f"{nombre} tiene {existencia} y {ventas}."
    elif "stock" in pedidos:
        frase = f"{nombre} tiene {existencia}."
    elif "ventas" in pedidos:
        frase = f"{nombre}: {ventas}."
        total = int(item.get("unidades_vendidas") or 0)
        if cuando != "en total" and total != vendidas:
            frase += f" {_texto_ventas(total, 'en total').capitalize()}."
    else:
        frase = f"{nombre} tiene {existencia}."
    if "alcanza" in pedidos:
        cuanto = item.get("alcanza") or frase_alcanza(item.get("dias_hasta_agotar"))
        if cuanto:
            frase += f" {cuanto[:1].upper()}{cuanto[1:]}."
    return frase


def _linea_pedir(item: dict) -> str:
    nombre = item["producto"]
    stock = int(item.get("stock_actual") or 0)
    unidades = "1 unidad" if stock == 1 else f"{stock} unidades"
    cuanto = item.get("alcanza") or frase_alcanza(item.get("dias_hasta_agotar"))
    dias = item.get("dias_hasta_agotar")
    if dias is None:
        return f"De {nombre} no tengo el pronóstico para decir si hay que pedirlo. Hay {unidades}."
    if float(dias) < 2:
        razon = f" {cuanto[:1].upper()}{cuanto[1:]}." if cuanto else ""
        return f"Sí, hay que pedir {nombre} hoy. Quedan {unidades}.{razon}"
    extra = f" y {cuanto}" if cuanto else ""
    return f"Todavía no hay que pedir {nombre}. Quedan {unidades}{extra}."


def _cierre_producto(item: dict, aspectos: set[str] | None = None) -> str:
    pedidos = aspectos or {"stock", "ventas", "alcanza"}
    if pedidos == {"categoria"}:
        return " ¿Quieres ver cuántas hay en stock?"
    if pedidos == {"pedir"}:
        return " ¿Quieres que revisemos las otras existencias bajas?"
    if pedidos == {"existe"}:
        return " ¿Quieres ver cuánto se ha vendido?"
    if pedidos == {"ventas"}:
        return " ¿Quieres ver cuántas hay en stock?"
    dias = item.get("dias_hasta_agotar")
    if dias is not None and float(dias) < 2:
        return " ¿Quieres que veamos si hay que pedirlo?"
    if item.get("demanda_pronosticada") is not None or item.get("alcanza"):
        return " ¿Quieres ver cuánto se vendería hoy?"
    return " ¿Quieres revisar otro producto?"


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


def _cuando(periodo: str) -> str:
    return {"hoy": "hoy", "ayer": "ayer", "semana": "esta semana"}.get(periodo, "en total")


def _frase_mas(vendidos: list[dict], periodo: str) -> str:
    cuando = _cuando(periodo)
    if not vendidos:
        if periodo == "total":
            return "Todavía no hay ventas registradas para decir qué salió más."
        return f"No hay ventas {cuando} para decir qué salió más."
    primero = vendidos[0]
    return f"Lo que más se vendió {cuando} es {primero['producto']}, con {primero['unidades']} unidades."


def _frase_menos(vendidos: list[dict], periodo: str) -> str:
    if not vendidos:
        return "No hay productos para comparar lo que menos se vende."
    primero = vendidos[0]
    cuando = _cuando(periodo)
    if int(primero["unidades"]) == 0:
        if periodo == "total":
            return f"Lo que menos se vende en total es {primero['producto']}: todavía no tiene ventas."
        return f"Lo que menos se vendió {cuando} es {primero['producto']}: no tiene ventas {cuando}."
    return f"Lo que menos se vendió {cuando} es {primero['producto']}, con {primero['unidades']} unidades."


def _texto_vendidos(vendidos: list[dict], periodo: str) -> str:
    return _sigue(_frase_mas(vendidos, periodo))


def _texto_menos(vendidos: list[dict], periodo: str) -> str:
    return _frase_menos(vendidos, periodo) + " ¿Quieres revisar qué categoría se mueve más?"


def _texto_ambos(mas: list[dict], menos: list[dict], periodo: str) -> str:
    if not mas and periodo != "total":
        return _sigue(f"No hay ventas {_cuando(periodo)}.")
    if mas and menos and mas[0]["producto"] == menos[0]["producto"]:
        return _sigue(f"{mas[0]['producto']} es el único producto, con {mas[0]['unidades']} unidades {_cuando(periodo)}.")
    return _sigue(f"{_frase_mas(mas, periodo)} {_frase_menos(menos, periodo)}")


def _texto_categorias(categorias: list[dict], periodo: str) -> str:
    if not categorias or int(categorias[0]["unidades"]) == 0:
        if periodo == "total":
            return _sigue("No hay categorías con ventas para comparar.")
        return _sigue(f"No hay ventas por categoría {_cuando(periodo)}.")
    primera = categorias[0]
    return (
        f"La categoría que más se vendió {_cuando(periodo)} es {primera['categoria']}, "
        f"con {primera['unidades']} unidades. ¿Quieres ver cuál se vende más?"
    )


def _texto_catalogo(items: list[dict]) -> str:
    if not items:
        return _sigue("Todavía no tienes productos en el catálogo.")
    partes = []
    for item in items:
        stock = int(item.get("stock_actual") or 0)
        if stock == 0:
            partes.append(f"{item['producto']}, sin unidades")
        elif stock == 1:
            partes.append(f"{item['producto']}, con 1 unidad")
        else:
            partes.append(f"{item['producto']}, con {stock} unidades")
    lista = partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]
    return f"Tienes {len(items)} productos: {lista}. ¿Quieres ver cuál se vende más?"


def _texto_stock(mayor: list[dict]) -> str:
    if not mayor:
        return _sigue("No hay existencias para comparar.")
    primero = mayor[0]
    return _sigue(f"El que más stock tiene es {primero['producto']}, con {primero['stock_actual']}.")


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
