# Operación de NexoStock

## Arranque y parada

Local:

```sh
docker compose -f docker-compose.yml -f docker-compose.observability.yml up -d
docker compose -f docker-compose.yml -f docker-compose.observability.yml stop
```

Producción sigue [DESPLIEGUE.md](DESPLIEGUE.md). El clúster sigue [DESPLIEGUE-KUBERNETES.md](DESPLIEGUE-KUBERNETES.md) y [GITOPS.md](GITOPS.md).

## Respaldo

Los datos viven en el volumen de PostgreSQL. En local se llama `nexostock-postgres-data`. En producción es el volumen del proyecto en Dokploy.

Copia en caliente, con el contenedor en marcha:

```sh
docker compose exec -T postgres pg_dumpall -U nexostock > nexostock-respaldo.sql
```

Guarda ese archivo fuera de la máquina. No lo subas al repositorio.

En el clúster, el equivalente es `kubectl -n nexostock exec statefulset/postgres -- pg_dumpall -U nexostock`.

## Recuperación

Restaura sobre una base vacía o sobre un volumen nuevo. No mezcles un respaldo de producción con los datos de desarrollo.

```sh
docker compose exec -T postgres psql -U nexostock -d postgres < nexostock-respaldo.sql
```

Si el volumen local quedó corrupto: para el Compose, borra solo ese volumen y vuelve a levantar. El primer arranque crea las bases y, con `RUN_SEED=true`, carga la demostración. Eso no recupera ventas reales; para eso está el respaldo.

## Fallas comunes

| Síntoma | Qué revisar |
| --- | --- |
| `GET /api/health` responde `degraded` | `nexostock_upstream_up` en `/api/metrics` nombra el servicio que no respondió. Luego `docker compose logs --tail 100 <servicio>`. |
| Prometheus no tiene series | El gateway tiene que ser la imagen que expone `/api/metrics`. Un contenedor viejo responde 404 en esa ruta. Reconstruye `api-gateway`. |
| Grafana pide otra contraseña | La clave es `GRAFANA_ADMIN_PASSWORD`. Grafana no guarda un volumen: al recrear el contenedor usa la variable actual. |
| El puerto 5432 está ocupado | Hay otro PostgreSQL en el host. Para el Compose o libera el puerto antes de levantar `postgres`. |
| El registro de un negocio falla en producción | `REGISTRATION_ENABLED` y el bootstrap del superadministrador. El seed de desarrollo no corre en producción. |
| El asesor no responde | `LLM_API_KEY` en `ml/.env`. Sin clave, el pronóstico local sigue disponible; la redacción y la lectura de fotos no. |
| Argo CD no aplica el chart | La aplicación lee `main`. Si el chart solo está en otra rama, el clúster no lo ve. El Secret `nexostock-secrets` tiene que existir antes de que los pods arranquen. |
