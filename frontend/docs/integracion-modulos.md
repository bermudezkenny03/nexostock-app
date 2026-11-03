# Integración del frontend por etapas

Esta contribución importa la configuración, estilos Sakai con su licencia, componentes compartidos, cliente HTTP, sesión, inicio de sesión, registro y cuenta desde la base existente de NexoStock indicada en `ORIGEN.md`.

El registro de módulos incluye inicialmente autenticación. Las rutas `dashboard`, `platform-home` y `business-plan` llevan temporalmente a `account`, para que la navegación posterior al inicio de sesión y al registro tenga un destino válido.

Al importar un módulo, añádelo a `src/app/modules.ts` y retira la redirección temporal correspondiente de `src/app/router/index.ts`. Integra también sus pruebas. Catálogo, usuarios, negocios, inventario, ventas, reportes y paneles se conservan en la copia completa del frontend para las siguientes contribuciones.

La solicitud de cambios se dirige a `dev`. La integración la realiza `bermudezkenny03`.

Comprobaciones de esta etapa, desde `frontend/`: `npm ci`, `npm test`, `npm run build` y `npm run lint`. La prueba E2E de la copia completa se integra cuando estén disponibles los módulos que utiliza.
