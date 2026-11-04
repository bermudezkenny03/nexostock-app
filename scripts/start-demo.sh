#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ ! -f .env.demo ]; then
  existing_demo_volume=$(docker volume ls --filter 'name=^nexostock-demo_postgres-data$' --format '{{.Name}}')
  if [ -n "$existing_demo_volume" ]; then
    printf '%s\n' 'Ya existe la base de demostración. Copia el .env.demo original antes de continuar.' >&2
    exit 1
  fi
  umask 077
  # Generate random secrets with Docker's already-required official Node image.
  docker run --rm node:22-alpine node -e '
    const { randomBytes } = require("node:crypto");
    console.log("PUBLIC_ORIGIN=http://127.0.0.1:8081");
    for (const name of ["POSTGRES_PASSWORD", "JWT_SECRET", "INTERNAL_API_KEY"]) console.log(name + "=" + randomBytes(32).toString("hex"));
    console.log("SUPER_ADMIN_EMAIL=superadmin@nexostock.local\nSUPER_ADMIN_PASSWORD=SuperAdmin123!\nREGISTRATION_ENABLED=true\nJWT_EXPIRES_IN=15m");
  ' > .env.demo
fi
demo_compose() {
  docker compose --env-file .env.demo -p nexostock-demo -f docker-compose.prod.yml -f docker-compose.demo.yml "$@"
}
if [ "${1:-}" != "--no-build" ]; then
  for service_name in auth-service products-service inventory-service sales-service reports-service api-gateway frontend; do
    demo_compose build "$service_name"
  done
fi
demo_compose up -d --no-build --wait --wait-timeout 240
printf '%s\n' 'Demostración lista: http://127.0.0.1:8081 — elige un rol en el inicio de sesión.'
