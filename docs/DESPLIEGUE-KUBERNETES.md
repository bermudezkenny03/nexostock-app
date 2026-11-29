# Despliegue en Kubernetes

El chart `deploy/helm/nexostock` describe el mismo sistema que el Compose de producción: PostgreSQL, los seis servicios Node, el asesor, el gateway y el frontend. También levanta Prometheus y Grafana en el namespace. Las imágenes son las que publica el pipeline en `ghcr.io/bermudezkenny03/nexostock-*`. `image.tag` es el SHA de ese commit, no `latest`: al publicar en `main`, el pipeline lo escribe en `values.yaml`. Prometheus guarda las series en un volumen de 2Gi durante los 30 días del SLO.

`values.yaml` es la configuración de NexoStock. El origen público es `https://nexostock.pro` y el correo de administración es `admin@nexostock.pro`, igual que `.env.production.example`. Los secretos quedan vacíos: el chart no los versiona.

## Secreto

El chart no crea el Secret mientras `secret.create` es `false`. Créalo en el namespace con las mismas variables que producción, antes de sincronizar:

```sh
kubectl -n nexostock create secret generic nexostock-secrets \
  --from-literal=postgresPassword="$POSTGRES_PASSWORD" \
  --from-literal=jwtSecret="$JWT_SECRET" \
  --from-literal=internalApiKey="$INTERNAL_API_KEY" \
  --from-literal=superAdminEmail="$SUPER_ADMIN_EMAIL" \
  --from-literal=superAdminPassword="$SUPER_ADMIN_PASSWORD" \
  --from-literal=grafanaAdminPassword="$GRAFANA_ADMIN_PASSWORD" \
  --from-literal=llmApiKey="${LLM_API_KEY:-}"
```

Esas variables son las de `.env.production.example`. No uses las claves de desarrollo.

## Instalación directa

```sh
helm upgrade --install nexostock deploy/helm/nexostock \
  --namespace nexostock \
  --create-namespace \
  -f deploy/helm/nexostock/values.yaml
```

Si el registro es privado, crea un secret de extracción y pon su nombre en `imagePullSecrets`.

El frontend escucha dentro del clúster. Para verlo:

```sh
kubectl -n nexostock port-forward svc/frontend 8080:8080
kubectl -n nexostock port-forward svc/grafana 3000:3000
```

Con `ingress.enabled=true` el chart publica `nexostock.pro` hacia el servicio `frontend`.

Prometheus lee `GET /api/metrics` del servicio `nexostock-gateway`. El frontend responde 404 en esa ruta porque nginx no la reenvía.

La contraseña de Grafana está en la clave `grafanaAdminPassword` del Secret `nexostock-secrets`.
