# Despliegue en Kubernetes

El chart `deploy/helm/nexostock` describe el mismo sistema que el Compose de producción: PostgreSQL, los seis servicios Node, el asesor, el gateway y el frontend. También levanta Prometheus y Grafana en el namespace. Las imágenes son las que publica el pipeline en `ghcr.io/bermudezkenny03/nexostock-*`.

`values.yaml` deja los secretos vacíos. `values-lab.yaml` trae claves de laboratorio, distintas de las de `nexostock.pro`, y hay que cambiarlas antes de exponer el clúster.

## Instalación

```sh
helm upgrade --install nexostock deploy/helm/nexostock \
  --namespace nexostock \
  --create-namespace \
  -f deploy/helm/nexostock/values.yaml \
  -f deploy/helm/nexostock/values-lab.yaml
```

Si el registro es privado, crea un secret de extracción y pon su nombre en `imagePullSecrets`.

El frontend escucha dentro del clúster. Para verlo:

```sh
kubectl -n nexostock port-forward svc/frontend 8080:8080
kubectl -n nexostock port-forward svc/grafana 3006:3000
```

Con `ingress.enabled=true` el chart publica el host de `ingress.host` hacia el servicio `frontend`.

Prometheus lee `GET /api/metrics` del servicio `nexostock-gateway`. Esa ruta la agrega la rama `feature/observabilidad`. Sin ella el scrape no tiene series y el SLO no se puede calcular. El frontend del chart sigue respondiendo 404 en `/api/metrics` porque nginx no reenvía esa ruta.

La contraseña de Grafana del laboratorio está en `secret.grafanaAdminPassword`.
