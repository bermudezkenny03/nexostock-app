# Seguridad, privacidad y límites

## Secretos y acceso

Las claves de producción (`POSTGRES_PASSWORD`, `JWT_SECRET`, `INTERNAL_API_KEY`, `SUPER_ADMIN_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`, `LLM_API_KEY`) no se versionan. `.env.production.example` solo deja los nombres. El chart hace lo mismo: `secret.create` es `false` y `values.yaml` no trae contraseñas.

El token de acceso es un JWT HS256. Cada servicio filtra por el `businessId` del token. La clave interna no sale al navegador.

`GET /api/metrics` lo lee Prometheus dentro de la red del proyecto. El frontend público responde 404 en esa ruta. Grafana no permite registro anónimo.

## Controles del pipeline

En cada cambio hacia `dev` o `main`, el workflow `CI/CD`:

- ejecuta las pruebas de la aplicación y las de chart, GitOps y observabilidad;
- escanea el repositorio con Trivy y falla si hay una vulnerabilidad crítica con corrección disponible;
- publica un SBOM SPDX del código como artefacto del workflow.

Al publicar imágenes en `main` o en una etiqueta `v*`, el job `Subir` vuelve a escanear cada imagen, guarda su SBOM y la firma con Cosign (clave de Sigstore, sin secreto guardado en el repositorio). La firma se verifica con `cosign verify`.

## Privacidad

Un negocio no lee productos, stock ni ventas de otro. El asesor arma el contexto con el corte del negocio que inició sesión y no usa ese corte para entrenar el modelo de otro.

La foto del chat se envía al modelo configurado en `LLM_BASE_URL` para leer el nombre del producto. No se guarda en el repositorio. Si no hay clave, el servicio rechaza la foto y el resto del chat sigue por texto.

## Licencias

El código del equipo es del proyecto académico. La interfaz reutiliza el tema Sakai; su aviso está en `frontend/src/assets/sakai/LICENSE.md`. Las imágenes de terceros (Node, PostgreSQL, Prometheus, Grafana, Python) conservan la licencia de su imagen.

## Límites del sistema

- No factura, no cobra y no se conecta a una pasarela de pago.
- El pronóstico es un bosque aleatorio entrenado con un conjunto generado. No sustituye el inventario real y no se reentrena solo en producción.
- El asesor rechaza preguntas ajenas al negocio mediante un clasificador medido en `ml/models/examen_intencion.json`. Puede equivocarse. No ejecuta acciones: no crea ventas ni movimientos.
- La lectura de fotos compara el nombre visto con el catálogo. No cuenta unidades en la imagen.
- El SLO mide la disponibilidad del gateway, no el acierto del modelo.
