# Despliegue de nexostock.pro con Dokploy

El archivo `docker-compose.prod.yml` publica el frontend compilado y la API bajo el mismo dominio. PostgreSQL y los seis servicios del backend se comunican por la red interna del proyecto. Solo el servicio `frontend`, en su puerto interno `8080`, se conecta al dominio mediante Dokploy.

## Origen del código

1. Crear un proyecto NexoStock y un servicio **Docker Compose** en Dokploy.
2. Seleccionar una conexión de GitHub autorizada para `bermudezkenny03/nexostock-app`.
3. Usar la rama `main` y el Compose Path `./docker-compose.prod.yml`.
4. Para una conexión nueva, autorizar únicamente el repositorio necesario; el repositorio permanece privado.

## Variables del servidor

Copiar las variables de `.env.production.example` a la pestaña **Environment** del servicio Compose. Dokploy las guarda en su archivo `.env`; el Compose referencia explícitamente las variables que recibe cada contenedor.

Configurar valores únicos para `POSTGRES_PASSWORD`, `JWT_SECRET`, `INTERNAL_API_KEY` y `SUPER_ADMIN_PASSWORD`. Usar una contraseña PostgreSQL segura para URLs, por ejemplo hexadecimal, porque forma parte de las cadenas de conexión. El Compose exige estas variables y no utiliza los valores de desarrollo.

`PUBLIC_ORIGIN` debe ser `https://nexostock.pro`. El frontend se construye con `VITE_API_BASE_URL=/api`; los secretos del servidor no se incorporan al navegador.

`SUPER_ADMIN_EMAIL` y `SUPER_ADMIN_PASSWORD` crean la cuenta inicial de administración de la plataforma si no existe. El bootstrap se ejecuta al iniciar autenticación y conserva una cuenta ya creada. Las cuentas y los datos de demostración del entorno local no se cargan.

`REGISTRATION_ENABLED=true` permite registrar un negocio desde la aplicación. Puede configurarse en `false` para cerrar nuevos registros después de preparar los usuarios necesarios.

## Dominio y HTTPS

1. En Hostinger, editar el registro A de `@` para apuntar a la IP pública del servidor de despliegue. Mantener `www` como CNAME al dominio raíz si se utiliza.
2. En **Domains** del servicio Compose, añadir:
   - Service Name: `frontend`.
   - Host: `nexostock.pro`.
   - Path e Internal Path: `/`.
   - Strip Path: desactivado.
   - Container Port: `8080`.
   - HTTPS: activado, con Let's Encrypt.
3. Revisar **Preview Compose** para comprobar las redes y etiquetas que añade Dokploy. Los ocho servicios deben conservar su red común para poder comunicarse. Si el panel agrega `dokploy-network` únicamente al frontend, conservar también su red interna común con `api-gateway`.
4. Desplegar y comprobar el resultado en Deployments, Containers y Logs.

No es necesario publicar los puertos de PostgreSQL ni de los servicios del backend en el host. Esto evita colisiones con el puerto `3000` del panel y con los otros proyectos del servidor.

## Verificación de la publicación

- `https://nexostock.pro/` muestra la aplicación.
- Actualizar una ruta interna mantiene la aplicación gracias al fallback de Vue Router.
- `https://nexostock.pro/api/health` responde desde el gateway.
- El inicio de sesión de administración funciona con las credenciales configuradas en Environment.
- El registro de negocio, productos, inventario, ventas e informes funcionan según los permisos de la cuenta.
- El certificado es válido para `nexostock.pro` y el navegador no presenta contenido mixto.

Los datos de PostgreSQL permanecen en el volumen del proyecto al reiniciar o volver a desplegar. Mantener las credenciales del volumen existente al actualizar el servicio.

## Prueba local de la configuración

Para construir las imágenes con un archivo local de variables:

```sh
docker compose --env-file .env.production -f docker-compose.prod.yml build
```

El Compose de producción no publica puertos en el host. Para probarlo localmente se puede añadir un override que publique únicamente `frontend:8080` en una dirección de loopback y un puerto libre, ajustando `PUBLIC_ORIGIN` a esa dirección. La comprobación debe utilizar un proyecto y un volumen nuevos para no mezclar datos de desarrollo con producción.

Referencias: [Docker Compose en Dokploy](https://docs.dokploy.com/docs/core/docker-compose), [dominios de Compose](https://docs.dokploy.com/docs/core/docker-compose/domains) y [variables de Vite](https://vite.dev/guide/env-and-mode).
