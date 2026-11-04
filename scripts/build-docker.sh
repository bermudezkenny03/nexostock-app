#!/bin/sh
set -eu

repository_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

if [ "$#" -eq 0 ]; then
  set -- auth-service products-service inventory-service sales-service reports-service api-gateway
fi

for service in "$@"; do
  case "$service" in
    auth-service|products-service|inventory-service|sales-service|reports-service|api-gateway) ;;
    *) printf 'Servicio desconocido: %s\n' "$service" >&2; exit 2 ;;
  esac
  printf 'Construyendo %s...\n' "$service"
  docker compose --project-directory "$repository_root" -f "$repository_root/docker-compose.yml" --progress plain build "$service"
done

printf 'Imagenes locales listas. Para iniciar: docker compose up -d --no-build\n'
