# Pronóstico y asesor de NexoStock

El inventario sigue en NestJS. Esta carpeta pronostica la demanda y redacta una recomendación para el dueño.

La app no habla con Python. `reports-service` lee el negocio del token, arma el corte del día y llama a este servicio por el puerto `InsightsPort`. Adentro, las capas no se mezclan:

- `insights/api` recibe HTTP y arma las dependencias.
- `insights/aplicacion` ordena el caso de uso: pronóstico, resumen, clasificador y redacción.
- `insights/dominio` tiene las reglas (calendario, seguimiento, resumen) y no carga modelos.
- `insights/infraestructura` carga el bosque aleatorio, el clasificador y el modelo de lenguaje.
- `train.py` y `generate_dataset.py` entrenan aparte. El servicio solo lee lo que ya quedó en `models/`.

El CSV de entrenamiento se genera con semilla fija porque la base demo tiene pocas ventas. Incluye los productos reales (agua, arroz, lápiz y el resto del catálogo demo) y otros rubros para que el modelo distinga tienda física y online. En el chat, el pronóstico usa el stock y las ventas del negocio que inició sesión.

## 1. Datos

```powershell
cd ml
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python generate_dataset.py
```

Crea `data/demanda_entrenamiento.csv`. Una fila es un producto en un día abierto.

## 2. Modelo

Hay dos aprendizajes, y cada uno responde una pregunta distinta.

La demanda es un número: cuántas unidades se venderían hoy. Por eso el pronóstico es **regresión**. Se comparan bosque aleatorio y gradient boosting; el examen se queda con el que menos se equivoca. No es clasificación, porque no se predice una categoría (se vende o no): se predice la cantidad.

La pregunta del chat sí es **clasificación**. Una regresión logística lee el texto y decide si es del negocio o no. Si no lo es, el asesor no responde con stock.

```powershell
python train.py
```

Corta por fecha en tres partes: 60 % aprende, el 20 % del medio elige el algoritmo y el último 20 % es el examen. Ese examen no participa en la elección. Compara contra “vender lo mismo que ayer” y escribe MAE y RMSE en `models/metricas.json`. Si un solo modelo queda mal en tienda física u online, la predicción usa un modelo para cada tipo.

El examen actual usa el bosque aleatorio y empieza el 2026-04-08 (14.344 filas). El error queda por debajo de vender lo de ayer, en global, en tienda física y en online. Por eso el servicio usa un solo modelo.

![MAE del examen](evidencias/mae-examen.svg)

![RMSE del examen](evidencias/rmse-examen.svg)

`PronosticoSklearn` devuelve la demanda y los días hasta agotar el stock. Si ese día el negocio no abre, no hay pronóstico.

## 3. Asesor

La clave no va en el código. Copie `.env.example` a `.env` y exporte las variables, o defínalas en el sistema:

- `LLM_API_KEY`
- `LLM_BASE_URL` (compatible con OpenAI; puede ser Groq u OpenRouter)
- `LLM_MODEL`

Antes de llamar al modelo de lenguaje, un clasificador de texto descarta las preguntas que no son del negocio. Ese clasificador se mide con frases que no vio en el entrenamiento y el resultado queda en `models/examen_intencion.json`. Al modelo de lenguaje solo se le envía la lista que pide la pregunta: lo que se agota, lo más vendido o lo que sale en la misma venta. Si preguntan por el examen, van el MAE y el RMSE. El pronóstico mira stock, venta del día anterior, si se surtió, categoría, día y tipo de tienda.

```powershell
uvicorn service:app --host 127.0.0.1 --port 3010
```

- `GET /api/health`
- `POST /api/insights/predecir`
- `POST /api/insights/asesor`

En la app se abre desde el icono de chat de la barra superior. Solo lo ve el propietario de una tienda en plan Básico o Pro: ese rol es `OWNER` y el permiso `reports.view` no está en el plan Gratis. No lo ven el administrador de inventario, el empleado de ventas, un rol creado a mano ni el superadministrador de la plataforma. El saludo es “Hola” y el nombre de quien inició sesión. Ese chat llama a `reports-service`, que lee productos, stock y ventas del negocio del token y recién ahí llama a este servicio (`INSIGHTS_SERVICE_URL`, puerto 3010). No consulta otras tiendas.

El clasificador de preguntas acertó 12 de 12 frases que no vio al entrenarse. El resultado está en `models/examen_intencion.json`.
