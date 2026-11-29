# NexoStock — Tecnologías y convenciones

| Dato | Descripción |
| --- | --- |
| Proyecto | NexoStock: sistema de gestión de inventario y ventas. |
| Versión de este documento | 1.1 — describe el sistema que está en el repositorio. |
| Alcance | Tecnologías, responsabilidades de los componentes y convenciones del MVP. |
| Documento relacionado | [Misión y alcance](mission.md). |

## 1. Propósito y estado de las decisiones

Documentar la base tecnológica de NexoStock y las reglas comunes de desarrollo. Lo que sigue es lo que el repositorio hace hoy: servicios, datos, despliegue y comprobaciones.

## 2. Tecnologías previstas

### Frontend

| Tecnología | Uso previsto en NexoStock |
| --- | --- |
| Vue.js | Construir las vistas y los componentes de la interfaz web. |
| TypeScript | Definir tipos para los datos y las operaciones de la aplicación. |
| Vue Router | Organizar la navegación entre las vistas. |
| Pinia | Gestionar el estado compartido de la interfaz. |
| Axios | Realizar solicitudes a las API del backend. |

### Backend

| Tecnología o mecanismo | Uso previsto en NexoStock |
| --- | --- |
| NestJS | Desarrollar el API Gateway y los servicios del backend. |
| Node.js | Entorno de ejecución del backend desarrollado con NestJS. |
| TypeScript | Lenguaje principal del backend. |
| API REST | Exponer las operaciones que consume el frontend. |
| JWT | Utilizar tokens en el mecanismo de autenticación previsto. |

El backend corre en Node.js. NestJS organiza el gateway y los cinco servicios de negocio. El sexto proceso es Python y no comparte el código de Nest.

### Persistencia, infraestructura y colaboración

| Tecnología | Uso previsto en NexoStock |
| --- | --- |
| PostgreSQL 16 | Una base por dominio: auth, products, inventory y sales. |
| Prisma | Migraciones y acceso a datos de esos cuatro servicios. |
| Docker | Empaquetar cada servicio. El pipeline publica en `ghcr.io` con el SHA del commit. |
| Docker Compose | Entorno local y publicación en Dokploy. |
| Helm y Argo CD | El mismo sistema en Kubernetes. Argo CD aplica `deploy/helm/nexostock` desde `main`. |
| Prometheus y Grafana | Métricas del gateway y el SLO de disponibilidad del 99 % a 30 días. |
| Python | Pronóstico de demanda y asesor en `ml/`. El modelo queda en `ml/models/`. |
| Git y GitHub | Historial, ramas y el pipeline de pruebas, escaneo, SBOM y firma. |

## 3. Arquitectura y responsabilidades

El frontend habla solo con el **API Gateway**. El backend está partido por responsabilidades de negocio:

| Componente | Responsabilidad prevista |
| --- | --- |
| `api-gateway` | Recibir solicitudes del frontend, dirigirlas al servicio correspondiente y aplicar controles comunes de acceso y validación. |
| `auth-service` | Autenticar usuarios, gestionar credenciales y roles y emitir o validar tokens. |
| `products-service` | Administrar productos, categorías, descripciones, precios y estado de los productos. |
| `inventory-service` | Administrar existencias, movimientos, niveles mínimos y disponibilidad. |
| `sales-service` | Registrar ventas y sus detalles, calcular totales y coordinar la actualización del inventario. |
| `reports-service` | Consultar reportes de ventas, inventario e indicadores, y pedir el pronóstico al asesor. |
| `insights` | Pronosticar la demanda y redactar la respuesta del asesor con el corte del negocio. |

El access token es un JWT **HS256** firmado con el `JWT_SECRET` compartido. Emisor (`iss`) `nexostock-auth` (`JWT_ISSUER`) y audiencia (`aud`) `nexostock-api` (`JWT_AUDIENCE`). Caduca según `JWT_EXPIRES_IN` (por defecto 15 minutos). Claims: `sub`, `email`, `businessId`, `roles`, `permissions`. Cada servicio filtra sus datos por el `businessId` del token y autoriza con los códigos de `permissions`. El detalle y la matriz de códigos están en `backend/apps/auth-service/README.md`.

Los servicios se hablan por HTTP a través del gateway. No hay un intermediario de mensajes.

## 4. Organización de los datos

Hay una instancia de PostgreSQL y una base por dominio. Cada servicio modifica solo los datos que administra:

- Productos administrará los datos descriptivos y comerciales del catálogo.
- Inventario será la fuente de referencia para las cantidades disponibles y sus movimientos.
- Ventas administrará las ventas y coordinará sus efectos sobre el inventario.
- Reportes consultará la información necesaria sin modificar las operaciones de negocio.

Cada servicio con estado usa su propia base y Prisma aplica sus migraciones al arrancar. Reportes e insights no tienen base: leen a los demás por HTTP.

El aislamiento entre negocios es el `businessId` del token. Un negocio no lee el catálogo, el stock ni las ventas de otro. El detalle está en [003 · Aislamiento por Negocio](../features/003-negocio-aislamiento/spec.md).

## 5. Consistencia de ventas e inventario

La coordinación entre ventas e inventario deberá satisfacer estos requisitos propuestos:

1. Verificar que los productos y las cantidades de una venta sean válidos.
2. Calcular los totales en el backend con los precios aplicables a la operación.
3. Impedir que solicitudes simultáneas o repetidas produzcan inventario negativo o descuentos duplicados.
4. Relacionar cada venta con su movimiento de inventario.
5. Definir cómo recuperar una operación si falla una parte del proceso, evitando presentarla como completada cuando sus efectos aún no son consistentes.

El mecanismo de coordinación, los estados de la venta y el tratamiento de reintentos deberán detallarse en la especificación de ventas antes de su implementación. Usar la misma instancia de PostgreSQL no garantiza, por sí solo, la atomicidad entre operaciones de servicios distintos.

## 6. Organización propuesta del repositorio

| Ruta relativa | Contenido |
| --- | --- |
| `spec/constitution/` | Propósito, tecnologías y orden de las funcionalidades. |
| `spec/features/` | Especificaciones por funcionalidad. |
| `frontend/` | Aplicación web con Vue.js. |
| `backend/apps/` | Gateway y servicios Nest. |
| `ml/` | Pronóstico, asesor y lectura de fotos. |
| `deploy/helm/nexostock/` | Chart del sistema. |
| `gitops/argocd/` | Aplicación que Argo CD sincroniza. |
| `docker-compose.yml` | Ejecución local. |
| `docs/ENTREGABLES.md` | Mapa de la entrega. |

## 7. Convenciones de desarrollo propuestas

### Código y documentación

- Utilizar TypeScript en frontend y backend.
- Emplear nombres de carpetas en inglés y `kebab-case`, como `inventory-service`.
- Mantener los documentos funcionales y las explicaciones de entrega en español.
- Separar presentación, comunicación con API y lógica del frontend.
- Separar recepción de solicitudes, reglas de negocio y persistencia en el backend.
- Documentar los cambios de alcance antes de incorporarlos al desarrollo.

### API y validaciones

- Validar en el backend los datos recibidos y los permisos para cada operación.
- Definir contratos de solicitud, respuesta y error por funcionalidad.
- Devolver mensajes comprensibles sin incluir contraseñas, tokens u otros datos sensibles.
- Mantener un criterio común para representar fechas, cantidades y valores monetarios; precisión, moneda y redondeo deberán acordarse durante el diseño de datos.
- Evitar que los cálculos o permisos dependan únicamente de las validaciones del navegador.

### Configuración y acceso

- Configurar conexiones y secretos mediante variables de entorno.
- Mantener contraseñas, tokens y archivos `.env` con valores reales fuera del repositorio.
- Registrar en `.env.example` únicamente nombres de variables y valores de ejemplo no sensibles.
- Definir el almacenamiento de contraseñas mediante hash, la vigencia de los tokens y el comportamiento del cierre de sesión antes de completar autenticación.
- Registrar las versiones utilizadas y conservar los archivos de bloqueo de dependencias correspondientes al gestor elegido.

### Control de cambios

- Realizar cambios con un propósito identificable y mensajes de commit descriptivos.
- Revisar el contenido antes de incorporarlo a la rama principal.
- Actualizar la documentación cuando cambien contratos, decisiones técnicas o instrucciones de ejecución.

## 8. Verificación prevista

Las comprobaciones deberán centrarse en los criterios de aceptación de cada funcionalidad. Para el MVP se priorizarán:

- Acceso y permisos por rol.
- Gestión de productos y categorías.
- Registro de movimientos y prevención de existencias negativas.
- Registro de ventas, cálculo de totales y actualización del inventario.
- Solicitudes repetidas y ventas simultáneas sobre las mismas existencias.
- Correspondencia entre reportes y operaciones registradas.

Esas comprobaciones están en las pruebas de cada aplicación y en `tests/` para el chart, GitOps y el SLO. El pipeline las ejecuta en cada cambio hacia `dev` o `main`.

## 9. Decisiones cerradas

| Decisión | Cómo quedó |
| --- | --- |
| Versiones | Node 22 en las imágenes, Node 24 en el pipeline, PostgreSQL 16, npm con lockfile por paquete. |
| Acceso a datos | Prisma, una base por dominio y migraciones al arrancar. |
| Autenticación | JWT HS256, permisos por código y filtro por `businessId`. |
| Integración | HTTP entre servicios. Ventas coordina el descuento de inventario. |
| Despliegue | Dokploy con `docker-compose.prod.yml` en `nexostock.pro`. El clúster usa el chart y Argo CD. |
| Ejecución local | `docker compose` más el frontend en Vite. Los comandos están en `docs/DOCKER.md`. |
| Imágenes del clúster | Tag igual al SHA publicado. El chart rechaza `latest`. |
| Métricas | Prometheus conserva 30 días en su volumen. El SLO es la disponibilidad del gateway. |
