# Construcción y arranque local

Esta guía usa solo `docker-compose.yml`. La VPS se publica con `docker-compose.prod.yml`; los pasos están en [DESPLIEGUE.md](DESPLIEGUE.md).

El backend tiene seis servicios Node y PostgreSQL. Cada servicio mantiene sus propias dependencias y su cliente Prisma cuando corresponde. La primera construcción instala y compila esas dependencias; un arranque posterior puede reutilizar las imágenes.

## Primera construcción o cambios en el backend

Desde la raíz del repositorio, en PowerShell:

```powershell
.\scripts\Build-Docker.ps1
docker compose up -d --no-build
```

En Linux, macOS o Git Bash:

```sh
sh scripts/build-docker.sh
docker compose up -d --no-build
```

Los scripts construyen un servicio a la vez y se detienen si alguno falla. No dependen de que la versión instalada de Compose/Buildx limite correctamente la concurrencia de varias imágenes en una sola llamada.

Si prefieres usar los comandos directamente, ejecuta cada línea cuando termine la anterior:

```sh
docker compose build auth-service
docker compose build products-service
docker compose build inventory-service
docker compose build sales-service
docker compose build reports-service
docker compose build api-gateway
docker compose up -d --no-build
```

## Arranques cotidianos

Cuando ya existen las imágenes y no hay cambios de backend:

```sh
docker compose up -d --no-build
```

Para parar los servicios conservando sus contenedores y datos:

```sh
docker compose stop
```

El frontend se ejecuta por separado según `frontend/README.md`. Cambiar solo el frontend no requiere reconstruir los servicios del backend.

Prometheus y Grafana usan el mismo Compose. La contraseña de Grafana es `GRAFANA_ADMIN_PASSWORD` (en local, `local-dev-grafana-admin` si no se define):

```sh
docker compose -f docker-compose.yml -f docker-compose.observability.yml up -d
```

Prometheus queda en `http://localhost:9090` y Grafana en `http://localhost:3006`. El detalle del SLI está en [OBSERVABILIDAD.md](OBSERVABILIDAD.md).

## Cambios en un servicio

Por ejemplo, después de modificar autenticación:

```sh
docker compose build auth-service
docker compose up -d --no-build auth-service
```

Los scripts también aceptan una selección:

```powershell
.\scripts\Build-Docker.ps1 -Services auth-service,api-gateway
```

```sh
sh scripts/build-docker.sh auth-service api-gateway
```

Si se cambian las bibliotecas de `backend/libs`, conviene construir todos los servicios que las consumen. Las capas de instalación se reutilizan mientras los manifiestos y los paquetes locales no cambien. Si cambia un lockfile se reinstala ese árbol, pero los paquetes ya descargados pueden reutilizarse desde la caché npm de BuildKit.

## Qué optimizan los Dockerfiles

- Las instalaciones npm usan una caché persistente de descargas compartida entre las construcciones del proyecto.
- Los cuatro servicios con Prisma comparten también la caché de sus motores. El cliente se genera de forma explícita cuando ya está disponible su esquema.
- Las bibliotecas compartidas se instalan con `npm ci` y su lockfile antes de copiar sus fuentes.
- A los constructores de las aplicaciones se copian los paquetes locales compilados, en lugar de los `node_modules` usados para construir las bibliotecas.
- Los servicios Prisma usan los binarios ya compilados de sus dependencias. Python, Make y G++ solo se instalan si se solicita `--build-arg INSTALL_BUILD_TOOLS=true` para una plataforma que necesite compilar un módulo nativo.
- Después de compilar se retiran las dependencias de desarrollo de cada aplicación antes de copiarla a la imagen final.
- Prisma CLI permanece como dependencia de producción en los cuatro servicios que aplican migraciones al iniciar. Su cliente se genera después de preparar las dependencias de ejecución.

La caché de descargas acelera reconstrucciones y reutiliza paquetes entre servicios, pero una máquina nueva todavía debe descargar las bases y las dependencias por primera vez. La memoria asignada a Docker, el almacenamiento y el servidor de paquetes también influyen en el tiempo total.

Si una plataforma sin binarios nativos compatibles requiere compilación, por ejemplo para bcrypt, se puede activar el compilador durante esa construcción:

```sh
docker compose build --build-arg INSTALL_BUILD_TOOLS=true auth-service
```

## Localizar una etapa lenta

```sh
docker compose --progress plain build auth-service
```

El registro permite distinguir la descarga de la imagen base, `npm ci`, la generación de Prisma, la compilación y la exportación de la imagen. Una línea `CACHED` indica que se reutilizó esa capa. Esto es distinto de un servicio que tarda o falla al arrancar, cuyo registro se consulta con `docker compose logs --tail 100 auth-service`.

Para presentaciones o equipos que solo necesitan ejecutar el proyecto, se pueden distribuir imágenes ya construidas a través de un registro privado o un archivo de imágenes compatible con la arquitectura de esos equipos. Ese flujo permite arrancar sin instalar compiladores y dependencias de construcción en cada PC.

Referencias: [caché de construcción de Docker](https://docs.docker.com/build/cache/optimize/), [arranque con Compose](https://docs.docker.com/reference/cli/docker/compose/up/) y [dependencias de producción con npm](https://docs.npmjs.com/cli/v11/commands/npm-prune/).
