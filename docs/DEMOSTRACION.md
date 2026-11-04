# Demostración académica de NexoStock

La demostración funciona en el equipo local, en http://127.0.0.1:8081. Usa un proyecto Docker `nexostock-demo`, una base PostgreSQL propia y datos ficticios. No se conecta a la VPS ni utiliza sus credenciales. El único puerto publicado está ligado a `127.0.0.1`; PostgreSQL y las API permanecen en la red privada del proyecto.

## Iniciar

Requiere Docker Desktop iniciado con contenedores Linux y Docker Compose v2.

Windows (desde la raíz del repositorio):

```powershell
.\scripts\Start-Demo.ps1
```

Linux, macOS o Git Bash:

```sh
sh scripts/start-demo.sh
```

Los scripts generan `.env.demo` con secretos locales aleatorios y conservan ese archivo en siguientes arranques. Construyen un servicio a la vez para moderar la memoria. Para reutilizar las imágenes si no cambió el código: `Start-Demo.ps1 -NoBuild` o `sh scripts/start-demo.sh --no-build`.

Si cambias de carpeta y conservas el volumen de la demo, copia también el `.env.demo` original. Los scripts detectan un volumen existente y evitan generar credenciales distintas que impedirían abrir esa base.

En el inicio de sesión aparecen tres botones que completan los datos. Es necesario pulsar **Ingresar**.

| Rol | Correo | Contraseña | Qué demostrar |
| --- | --- | --- | --- |
| Dueño, plan PRO | admin@nexostock.local | Admin123! | Catálogo, inventario, ventas, reportes, usuarios y roles. |
| Inventario | inventario@nexostock.local | Demo123! | Existencias y movimientos según sus permisos. |
| Vendedor | ventas@nexostock.local | Demo123! | Consultar productos y registrar ventas según sus permisos. |
| Administrador de plataforma | superadmin@nexostock.local | SuperAdmin123! | Negocios y planes. No es el dueño de una tienda. |

Las primeras tres cuentas pertenecen a **NexoStock Demo**. También se conservan Tienda Don Pepe (FREE) y Papelería El Lápiz (BASIC) para comprobar separación entre negocios y límites de planes; sus cuentas están en `backend/apps/auth-service/src/seed.ts`.

## Recorrido de presentación

1. Entrar como dueño y explicar indicadores, productos y categorías.
2. Revisar inventario: el arroz está por debajo del mínimo. Registrar una entrada.
3. Crear una venta de agua; comprobar el total en COP y la disminución de existencias.
4. Abrir Reportes, seleccionar un periodo (incluye completo el día final) y descargar **Resumen CSV**, **Ventas CSV**, **Más vendidos CSV** y **Stock bajo CSV**. Son UTF-8 y usan separador `;`, compatible con Excel configurado en español de Colombia.
5. Cerrar sesión y entrar como inventario y vendedor; mostrar las diferencias de acceso. Los permisos se verifican también en el backend.
6. Entrar a otra tienda para comprobar que no se ven los productos del primer negocio.
7. Volver como dueño y cancelar una venta confirmada para mostrar la devolución del inventario.

Los precios ficticios son COP; las ventas de ejemplo se ubican en los 15 días anteriores a la inicialización. Los scripts de seed solo pueden ejecutarse fuera de producción. Los seeds pueden reponer sus registros ficticios al reiniciar servicios; para una presentación reproducible conviene utilizar una base nueva.

## Detener conservando los datos

```sh
docker compose --env-file .env.demo -p nexostock-demo -f docker-compose.prod.yml -f docker-compose.demo.yml down
```

Este comando no elimina el volumen. No uses el archivo de demostración para el despliegue público. En producción se mantiene `docker-compose.prod.yml`, sin seeds y sin botones de acceso demo.

## Alcance de los reportes y la moneda

- Formato `es-CO`, moneda COP y fechas en `America/Bogota`. El cambio de formato no convierte precios guardados; verifica que tus precios reales correspondan a pesos colombianos.
- Las ventas se agrupan por día de Bogotá y respetan el periodo. El último día seleccionado se incluye completo mediante un límite superior exclusivo del día siguiente.
- Productos e inventario del resumen y la descarga de stock bajo muestran la situación actual, no una reconstrucción histórica.
- Más vendidos descarga los primeros 10 productos del periodo, igual que el panel.
- CSV es una descarga para hojas de cálculo; no es un archivo XLSX ni una factura electrónica. Los campos de texto se escapan para impedir fórmulas al abrirlos.
