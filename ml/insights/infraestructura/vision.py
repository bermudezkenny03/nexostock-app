"""Lee una foto y la compara con los nombres del catálogo. No calcula stock."""

from __future__ import annotations

import base64
import binascii
import json
import time
import urllib.error
import urllib.request

from insights.dominio.texto import normalizar
from insights.infraestructura.redactor_llm import _clave

_TIPOS = {"image/jpeg", "image/png", "image/webp"}
_TOPE = 1_400_000
_SIN_LECTURA = "Recibí la foto, pero ahora no puedo leerla. Escribe el nombre del producto."


def imagen_valida(valor: str | None) -> str | None:
    texto = (valor or "").strip()
    if ";base64," not in texto or not texto.startswith("data:image/"):
        return None
    cabecera, _, datos = texto.partition(";base64,")
    tipo = cabecera.removeprefix("data:")
    if tipo not in _TIPOS or not datos:
        return None
    try:
        crudo = base64.b64decode(datos, validate=True)
    except (ValueError, binascii.Error):
        return None
    if not crudo or len(crudo) > _TOPE:
        return None
    return f"data:{tipo};base64,{datos}"


def interpretar(texto: str, nombres: list[str]) -> dict[str, str]:
    limpio = (texto or "").strip()
    if limpio.startswith("```"):
        limpio = limpio.strip("`").strip()
        if limpio.lower().startswith("json"):
            limpio = limpio[4:].strip()
    inicio = limpio.find("{")
    fin = limpio.rfind("}")
    if inicio < 0 or fin <= inicio:
        return {"producto": "", "visto": ""}
    try:
        datos = json.loads(limpio[inicio : fin + 1])
    except json.JSONDecodeError:
        return {"producto": "", "visto": ""}
    if not isinstance(datos, dict):
        return {"producto": "", "visto": ""}
    visto = str(datos.get("visto") or "").strip()[:180]
    return {"producto": _elegir(str(datos.get("producto") or ""), nombres), "visto": visto}


def aplicar_foto(pregunta: str, imagen: str | None, nombres: list[str]) -> tuple[str, str | None]:
    """Devuelve la pregunta ya unida al producto, o un mensaje si la foto no puede seguir."""
    if not (imagen or "").strip():
        return pregunta, None
    if imagen_valida(imagen) is None:
        return pregunta, "La foto tiene que ser JPG, PNG o WebP."
    if not nombres:
        return pregunta, "No tengo productos del catálogo para comparar con la foto."
    try:
        lectura = reconocer(imagen_valida(imagen) or "", nombres)
    except _NoPudeLeer as error:
        return pregunta, error.motivo
    if lectura is None:
        return pregunta, _SIN_LECTURA
    producto = lectura["producto"]
    if not producto:
        visto = lectura["visto"] or "algo que no está en el catálogo"
        return pregunta, f"En la foto veo {visto}. No coincide con un producto de tu catálogo."
    return f"{pregunta} {producto}".strip(), None


class _NoPudeLeer(Exception):
    def __init__(self, motivo: str) -> None:
        self.motivo = motivo


def reconocer(imagen: str, nombres: list[str]) -> dict[str, str] | None:
    clave, base, modelo = _clave()
    if not clave:
        raise _NoPudeLeer("No hay clave configurada para leer fotos.")
    lista = ", ".join(nombres[:80])
    cuerpo = {
        "model": modelo,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Miras la foto de una tienda. Responde solo JSON con las claves producto y visto. "
                    "producto es el nombre exacto de la lista si eso es lo que se ve. Si no está, déjalo vacío. "
                    "visto es una frase corta en español de lo que aparece. No inventes otro producto."
                ),
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Productos de esta tienda: {lista}"},
                    {"type": "image_url", "image_url": {"url": imagen}},
                ],
            },
        ],
    }
    datos = json.dumps(cuerpo).encode("utf-8")
    url = f"{base}/chat/completions"
    for intento in range(3):
        solicitud = urllib.request.Request(
            url,
            data=datos,
            headers={"Authorization": f"Bearer {clave}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
                payload = json.loads(respuesta.read().decode("utf-8"))
            texto = payload["choices"][0]["message"]["content"]
            break
        except urllib.error.HTTPError as error:
            motivo, espera = _motivo_http(error)
            if espera and intento < 2:
                time.sleep(espera)
                continue
            raise _NoPudeLeer(motivo) from error
        except TimeoutError as error:
            raise _NoPudeLeer("La foto tardó demasiado en leerse. Prueba con una más pequeña.") from error
        except (urllib.error.URLError, KeyError, json.JSONDecodeError, IndexError, TypeError) as error:
            raise _NoPudeLeer("No pude conectar con el modelo que lee fotos.") from error
    else:
        raise _NoPudeLeer("El modelo que lee fotos está ocupado. Intenta de nuevo en un momento.")
    if isinstance(texto, list):
        texto = " ".join(str(parte.get("text") or "") for parte in texto if isinstance(parte, dict))
    return interpretar(str(texto), nombres)


def _sin_credito(codigo: str, detalle: str) -> bool:
    texto = f"{codigo} {detalle}".lower()
    return any(marca in texto for marca in ("quota", "credit", "billing", "insufficient"))


def _motivo_http(error: urllib.error.HTTPError) -> tuple[str, float]:
    detalle = ""
    codigo = ""
    try:
        cuerpo = json.loads(error.read().decode("utf-8", "replace"))
        if isinstance(cuerpo, dict):
            fallo = cuerpo.get("error") or {}
            detalle = str(fallo.get("message") or "")[:160]
            codigo = f"{fallo.get('code') or ''} {fallo.get('type') or ''}"
    except (OSError, json.JSONDecodeError, AttributeError):
        detalle = ""
    if error.code in (401, 403):
        return "La clave del modelo no fue aceptada. Revisa LLM_API_KEY.", 0
    if error.code == 429 and _sin_credito(codigo, detalle):
        return "La cuenta de la API no tiene créditos para leer fotos. Agrega saldo y vuelve a intentar.", 0
    if error.code == 429:
        return "El modelo que lee fotos está ocupado. Intenta de nuevo en un momento.", 2
    if detalle:
        return f"El modelo no pudo leer la foto: {detalle}", 0
    return "El modelo no pudo leer la foto.", 0


def _elegir(propuesto: str, nombres: list[str]) -> str:
    buscado = normalizar(propuesto).strip()
    if not buscado:
        return ""
    for nombre in nombres:
        if normalizar(nombre).strip() == buscado:
            return nombre
    return ""
