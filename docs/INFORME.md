# Informe de NexoStock

NexoStock es la plataforma de inventario y ventas del diplomado. Un negocio registra productos, entradas, salidas y ventas; el stock se descuenta una sola vez. El propietario consulta indicadores y, en los planes que lo permiten, habla con el asesor.

## Qué se demuestra

1. La aplicación en `https://nexostock.pro` o, en local, el frontend contra el gateway en el puerto 3000.
2. `GET /api/health` con los cinco servicios aguas arriba en `up`.
3. `GET /api/metrics` y el tablero **NexoStock gateway** en Grafana (`http://localhost:3006` en local). El SLO de disponibilidad es 99 % a 30 días.
4. El chart `deploy/helm/nexostock` renderizado con Helm y la aplicación de Argo CD en `gitops/argocd`.
5. El pipeline: pruebas, escaneo, SBOM y firma de las imágenes al publicar.
6. El pronóstico local (`ml/models/metricas.json`) y el chat, incluida una foto de un producto del catálogo.

## Decisiones que sostienen el sistema

- Un servicio por dominio y un gateway como única entrada. El frontend no llama a los servicios internos.
- PostgreSQL con una base por dominio. El aislamiento entre negocios es el `businessId` del token.
- El mismo contrato de variables en Compose, en Dokploy y en el chart. Los secretos no tienen un segundo juego dentro del repositorio.
- Observabilidad sobre el gateway: una sonda, un SLI y una alerta. Las rutas no llevan identificadores de producto ni de negocio.
- El modelo de demanda se entrena fuera del servicio y el proceso solo lee el artefacto ya medido.

El mapa de cada entregable está en [ENTREGABLES.md](ENTREGABLES.md). El respaldo y las fallas habituales están en [OPERACION.md](OPERACION.md).
