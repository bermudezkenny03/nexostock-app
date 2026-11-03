# Integración del frontend por etapas

La base de Valeria (PR #1) incorpora configuración, estilos Sakai con su licencia, componentes compartidos, cliente HTTP y autenticación. Esta contribución añade catálogo de productos y categorías, usuarios y roles, y la pantalla del plan del negocio, desde el código existente indicado en `ORIGEN.md`.

El catálogo incluye las consultas de existencias y reportes que necesita para leer stock e invalidar la caché después de modificar productos. Las pantallas de inventario, ventas, reportes y paneles se incorporarán en las siguientes contribuciones. Sus archivos índice completos sustituirán las exportaciones reducidas de esta etapa.

Las rutas `dashboard` y `platform-home` llevan temporalmente a `account`. Al importar sus módulos, añádelos a `src/app/modules.ts` y retira las redirecciones correspondientes de `src/app/router/index.ts`. La pantalla `business-plan` ya usa su ruta real.

Esta solicitud se compara con la rama de Valeria para mostrar solo el aporte de Andrés. Al integrar el PR #1 en `dev`, se cambiará la base de esta solicitud a `dev`. Los merges se realizarán al final con `bermudezkenny03`.

Comprobaciones desde `frontend/`: `npm test -- --maxWorkers=2`, `npm run build` y `npm run lint`. Las pruebas E2E de la copia completa se incorporarán cuando estén presentes los paneles y módulos que utilizan.
