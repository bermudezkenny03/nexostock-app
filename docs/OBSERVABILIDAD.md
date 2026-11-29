# Observabilidad de NexoStock

El gateway publica métricas en `GET /api/metrics`. Prometheus las recoge y Grafana muestra el tablero `NexoStock gateway`. El navegador público no ve esas métricas: el frontend responde 404 en `/api/metrics`.

Las reglas, el tablero y el SLO son los mismos en Compose y en el chart. Compose solo cambia el objetivo del scrape (`api-gateway:3000`). En el clúster el objetivo es el servicio `nexostock-gateway`.

## SLI y SLO

| | Definición |
| --- | --- |
| SLI | Proporción de sondas `GET /api/health` en las que todos los servicios aguas arriba respondieron. |
| Señal | `nexostock_health_probe_total{result="ok"}` sobre el total de sondas. Una respuesta HTTP 200 con `"status": "degraded"` cuenta como sonda fallida. |
| SLO | 99 % en una ventana de 30 días. |
| Alerta | `slo:gateway_availability:ratio < 0.99` durante 10 minutos, calculada con la tasa de 5 minutos. |

La serie `nexostock_upstream_up` dice cuál servicio falló en la última sonda. La latencia usa `nexostock_http_request_duration_seconds` agrupada por ruta, sin identificadores de producto ni de negocio.

## Arranque

Con el Compose del proyecto:

```sh
docker compose -f docker-compose.yml -f docker-compose.observability.yml up -d
```

Prometheus queda en `http://localhost:9090` y Grafana en `http://localhost:3006`. La contraseña es `GRAFANA_ADMIN_PASSWORD`. En local, si no se define, es `local-dev-grafana-admin`. En `nexostock.pro` se define en el mismo entorno que el resto de secretos.

La retención de Prometheus es de 30 días, la misma ventana del SLO.
