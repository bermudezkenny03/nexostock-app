"""Clasificador de texto. El entrenamiento lo guarda; el servicio solo lo consulta."""

from __future__ import annotations

import json
from functools import lru_cache

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from insights.rutas import MODELOS

UMBRAL = 0.55

NEGOCIO = [
    "qué productos se están agotando",
    "qué debo reabastecer esta semana",
    "cuáles son los más vendidos",
    "qué combo puedo armar",
    "cómo va el inventario",
    "qué se vende más los viernes",
    "me voy a quedar sin arroz",
    "cuánto stock me queda",
    "qué productos se venden juntos",
    "debo comprar más lápices",
    "qué se vende poco",
    "cuántos días me dura el aceite",
    "qué surto mañana",
    "hay algo que se va a acabar",
    "recomiéndame qué comprar",
    "cómo están las ventas de la papelería",
    "qué bebidas salen más",
    "se me acaba el cuaderno",
    "qué productos junto en promoción",
    "cuál es la demanda de mañana",
    "voy a quedarme sin existencias",
    "qué resurtir en la tienda",
    "los viernes vendo más",
    "qué hago con el stock bajo",
    "arma un combo con lo que más sale",
    "qué producto se vende con el café",
    "me conviene pedir más arroz",
    "cuánto voy a vender hoy",
    "qué se agota primero",
    "revisa mi inventario",
    "qué le digo al proveedor que me traiga",
    "hay productos quietos",
    "qué se vende en la tarde",
    "la lluvia me bajó las ventas",
    "qué categorías se mueven más",
    "necesito saber qué comprar",
    "el azúcar se está acabando",
    "qué pares de productos salen en la misma venta",
    "dame una recomendación de surtido",
    "cómo prevengo el desabastecimiento",
    "cuánto me queda de arroz",
    "cómo está el stock del café",
    "qué debo comprar hoy",
    "cuántos días me dura el agua",
    "qué productos están bajos",
    "explícame cómo va mi tienda",
    "qué me conviene pedir al proveedor",
    "hay algo que no se está vendiendo",
    "qué hago con el inventario de hoy",
    "me puedes decir la demanda de mañana",
    "cuál producto se acaba primero",
    "qué se vendió más esta semana",
    "cuál es el producto que más y menos se vende",
    "cuál se vende más y cuál menos",
    "qué producto se vende menos",
    "cuál es el que menos se vende",
    "y el que menos",
    "qué se vendió más hoy",
    "qué se vendió menos esta semana",
    "qué se vendió ayer",
    "arma una recomendación con mis datos",
    "revisa si el azúcar está bajo",
    "qué combo sale con el café",
    "necesito un resumen de mi stock",
    "qué surtido me falta",
    "cómo prevengo quedarme sin lápices",
    "qué me dices del cuaderno",
    "vale la pena comprar más frijol",
    "cómo va la papelería hoy",
    "qué productos quietos tengo",
    "la lluvia afectó mis ventas",
    "qué jornada vende más",
    "dame el pronóstico de hoy",
    "cuánto stock tengo de aceite",
    "se me está acabando el arroz",
    "qué me recomiendas comprar esta tarde",
    "hay productos que debería surtir ya",
    "cómo van las ventas de esta semana",
    "qué se mueve poco en mi tienda",
    "me ayudas con el inventario de abarrotes",
    "cuánto voy a vender de café",
    "qué pedido le hago al proveedor mañana",
    "está bajo el cuaderno",
    "qué hago si se me acaba el agua",
    "y el café",
    "cuántos días le quedan",
    "explícame más de ese",
    "entonces qué compro",
    "y las ventas",
    "ese mismo producto",
    "cuánto queda de ese",
    "sigue con el arroz",
    "y qué se vende junto",
    "me das más detalle",
    "cómo sigue el inventario",
    "y el azúcar cómo va",
    "qué más debo mirar",
    "entonces cuántos días",
    "háblame de las ventas de hoy",
    "qué me recomienda nia",
    "puedes seguir con ese producto",
    "muéstrame el pronóstico del arroz",
    "cuántos días le quedan al agua",
    "qué debo pedir al proveedor",
    "hay stock de lápices",
    "cuál es el producto más crítico",
    "se va a acabar algo hoy",
    "qué productos no se mueven",
    "hazme el pedido de mañana",
    "cuánto pronosticas de arroz",
    "puedes revisar el café",
    "cómo está el agua",
    "qué se puede agotar",
    "qué compro esta semana",
    "qué se vende junto",
    "cuánto me queda de café",
    "el arroz está bajo",
    "nia revisa mi inventario",
    "qué surto el lunes",
    "hay algo crítico en la tienda",
    "cuánto stock hay de azúcar",
    "me ayudas con el pedido",
    "cómo salió la evaluación del pronóstico",
    "dame el error del modelo",
    "sirve más que repetir la venta de ayer",
    "qué métricas tiene el pronóstico",
    "cómo le fue al bosque aleatorio",
    "el error en la tienda online",
    "cuál fue el mae en la validación",
    "dime el mae del modelo",
    "dime el rmse del modelo",
    "cuál seria el mae del examen",
    "cuál seria el rmse del examen",
    "cuál es el mae del modelo",
    "cuál es el rmse del modelo",
    "qué mae dio el pronóstico",
    "qué rmse dio el pronóstico",
    "resultado del mae",
    "resultado del rmse",
    "cuánto cuesta el aceite",
    "qué más debería pedir",
    "qué se acaba primero",
    "qué se acaba hoy",
    "se me está acabando algo",
    "qué está por acabarse",
    "hasta cuándo me alcanza el arroz",
    "me alcanza el café para hoy",
    "alcanza el arroz para mañana",
    "qué me falta en la tienda",
    "qué tengo que reponer",
    "qué debo pedir",
    "qué le pido al proveedor",
    "hay algo bajo de stock",
    "cuál está en el mínimo",
    "qué es lo más urgente",
    "qué está crítico",
    "me haces el pedido",
    "qué debo encargar",
    "lo que más sale",
    "cuál es el más vendido",
    "qué producto sale más",
    "qué se vendió más",
    "cuáles son las mejores ventas",
    "cómo van las ventas",
    "qué lleva la gente junto",
    "qué acompaña al café",
    "qué compro junto con el arroz",
    "qué productos se llevan juntos",
    "cómo va mi inventario",
    "qué hay que surtir",
    "me quedo sin arroz hoy",
    "el agua se acaba hoy",
    "cuánto me dura el arroz",
    "hay alertas de stock",
    "qué está por debajo del mínimo",
    "qué miro hoy en la tienda",
    "nia qué compro",
    "qué producto está más bajo",
    "se acaba el café hoy",
    "qué debo comprar mañana",
    "hay que reponer algo",
    "qué se vende más en la tienda",
    "con qué sale el arroz",
    "qué pongo junto al café",
    "cuál es el producto estrella",
    "qué producto es la estrella",
    "cuál es el más pedido de la tienda",
    "el más pedido",
    "ármame un combo",
    "armame un combo",
    "armame un combo para hoy",
    "me armas un combo",
    "puedes armar un combo",
    "quiero un combo",
    "hazme un combo con lo que sale",
    "qué está escaso",
    "hay desabastecimiento",
    "qué está en rojo",
    "qué se mueve más",
    "cuál tiene más salida",
    "qué prefieren los clientes",
    "qué va con el café",
    "qué le pongo al arroz",
    "qué sale en la misma compra",
    "con qué lo venden",
]

# Frases que no entran al entrenamiento. Miden si el clasificador generaliza.
EXAMEN = [
    ("cómo quedó el modelo", "negocio"),
    ("cuál es el mae", "negocio"),
    ("cuál es el rmse", "negocio"),
    ("le gana a vender lo de ayer", "negocio"),
    ("qué tal quedó en tienda física", "negocio"),
    ("cuánto vale el café", "negocio"),
    ("qué más debo comprar", "negocio"),
    ("hazme un rap", "otro"),
    ("quién ganó el mundial", "otro"),
    ("inventa un chiste de piratas", "otro"),
    ("qué serie miro hoy", "otro"),
    ("traduce buenas noches al inglés", "otro"),
]

OTRO = [
    "quién ganó el partido",
    "hazme un poema",
    "cuál es la capital de Francia",
    "cuéntame un chiste",
    "qué clima hace en Bogotá",
    "escribe un correo de renuncia",
    "resuelve esta integral",
    "quién es el presidente",
    "recomiéndame una película",
    "traduce este texto al inglés",
    "qué hora es en Tokio",
    "cómo se prepara una paella",
    "escribe código de una red social",
    "cuál es el sentido de la vida",
    "resume este libro",
    "qué equipo juega hoy",
    "dame la letra de una canción",
    "cómo hackeo una cuenta",
    "explícame la relatividad",
    "qué opinas de las elecciones",
    "arma un itinerario de vacaciones",
    "cuánto es 2 más 2",
    "quién descubrió América",
    "redacta un ensayo de filosofía",
    "qué celular me compro para mí",
    "cómo bajo de peso",
    "escribe una historia de dragones",
    "cuál es la mejor universidad",
    "traduce hola al francés",
    "qué significa este sueño",
    "programa un videojuego",
    "quién canta esta canción",
    "dame un plan de estudio de cálculo",
    "qué ropa me pongo para una fiesta",
    "explica la fotosíntesis",
    "cuál es la moneda de Japón",
    "inventa un nombre para mi gato",
    "cómo llego al aeropuerto",
    "escribe un discurso político",
    "qué series ver este fin de semana",
    "qué serie miro esta noche",
]


def medir_examen(filtro: Pipeline) -> dict:
    fallos = []
    aciertos = 0
    for texto, etiqueta in EXAMEN:
        predicho = str(filtro.predict([texto])[0])
        if predicho == etiqueta:
            aciertos += 1
        else:
            fallos.append({"texto": texto, "esperado": etiqueta, "predicho": predicho})
    total = len(EXAMEN)
    return {
        "total": total,
        "aciertos": aciertos,
        "porcentaje": round(100 * aciertos / total, 1) if total else 0,
        "fallos": fallos,
    }


def publicar_filtro() -> dict:
    filtro = entrenar_filtro()
    examen = medir_examen(filtro)
    MODELOS.mkdir(parents=True, exist_ok=True)
    joblib.dump(filtro, MODELOS / "modelo_intencion.joblib", compress=3)
    (MODELOS / "examen_intencion.json").write_text(
        json.dumps(examen, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    _filtro.cache_clear()
    return examen


def entrenar_filtro() -> Pipeline:
    textos = NEGOCIO + OTRO
    etiquetas = ["negocio"] * len(NEGOCIO) + ["otro"] * len(OTRO)
    filtro = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(max_iter=400, class_weight="balanced", random_state=42)),
        ]
    )
    filtro.fit(textos, etiquetas)
    return filtro


class ClasificadorIntencion:
    def clasificar(self, pregunta: str) -> dict:
        texto = (pregunta or "").strip()
        if not texto:
            return {"es_negocio": False, "probabilidad": 0.0}
        filtro = _filtro()
        clases = list(filtro.classes_)
        probabilidad = filtro.predict_proba([texto])[0]
        indice = clases.index("negocio")
        confianza = float(probabilidad[indice])
        return {"es_negocio": confianza >= UMBRAL, "probabilidad": round(confianza, 4)}


@lru_cache(maxsize=1)
def _filtro() -> Pipeline:
    return joblib.load(MODELOS / "modelo_intencion.joblib")
