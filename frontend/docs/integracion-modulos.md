# Integración del frontend

Los nueve módulos de la base existente de NexoStock indicada en `ORIGEN.md` están incorporados. Se conservan los avisos de licencia de Sakai.

| Solicitud | Cuenta | Integración |
| --- | --- | --- |
| PR #1 | valeria398 | Configuración, estilos, componentes compartidos y autenticación. |
| PR #2 | Andresbd05 | Catálogo, usuarios, roles y planes. |
| PR #3 | yudyfuertes | Inventario, movimientos y ventas. |
| Esta solicitud | libio1997 | Indicadores, reportes y plataforma. |

El registro de módulos y las rutas ya usan las pantallas reales del panel del negocio y de plataforma. Se han retirado sus redirecciones temporales a la cuenta.

Esta solicitud se compara con la rama de Yudy para mostrar solo los tres commits de Libio. Al integrar cada solicitud en `dev`, se cambia la base de la siguiente solicitud a `dev`. Los merges se realizan en orden con `bermudezkenny03`, conservando los commits mediante merges normales. Finalmente se integra `dev` en `main`.

Comprobaciones desde `frontend/`: `npm test -- --maxWorkers=2`, `npm run build` y `npm run lint`. Las pruebas E2E requieren el backend real activo.
