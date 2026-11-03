# Integración del frontend por etapas

La base de Valeria (PR #1) incorpora la configuración, los estilos Sakai con su licencia, componentes compartidos y autenticación. Andrés (PR #2) añade catálogo, usuarios, roles y planes. Esta contribución de Yudy incorpora las pantallas y acciones de inventario, movimientos y ventas desde el código existente indicado en `ORIGEN.md`.

Se conserva la actualización de existencias y reportes mediante la invalidación de caché de las operaciones. Las pruebas de navegación comprueban los permisos de acceso a las nuevas pantallas y el destino del inicio de sesión para usuarios anónimos.

Quedan por incorporar el panel de indicadores, la pantalla de reportes y el panel de plataforma. Las rutas `dashboard` y `platform-home` llevan temporalmente a `account`. Cuando se importen sus módulos, deben registrarse en `src/app/modules.ts` y retirarse las redirecciones correspondientes de `src/app/router/index.ts`. El índice completo de reportes sustituirá su exportación reducida de esta etapa.

Esta solicitud se compara con la rama de Andrés para mostrar solo los tres commits de Yudy. Después de integrar el PR #2 en `dev`, se cambiará la base de esta solicitud a `dev`. Los merges se realizarán al final con `bermudezkenny03`.

Comprobaciones desde `frontend/`: `npm test -- --maxWorkers=2`, `npm run build` y `npm run lint`. Las pruebas E2E de la copia completa se incorporarán junto con los paneles restantes.
