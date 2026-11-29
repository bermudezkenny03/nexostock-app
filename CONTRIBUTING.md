# Trabajo del equipo

## Ramas

- `main`: versiones revisadas listas para entregar.
- `dev`: integración del trabajo pendiente de publicación.
- `feature/descripcion` o `fix/descripcion`: una tarea concreta por rama.

## Flujo de trabajo

1. Actualiza `dev` y crea una rama para tu tarea.
2. Registra cambios coherentes con mensajes que expliquen qué cambió.
3. Ejecuta las comprobaciones que correspondan a los archivos modificados.
4. Abre una solicitud de cambios hacia `dev` y pide revisión a otro integrante.
5. Cuando la versión esté revisada, integra `dev` en `main`.

```sh
git switch dev
git pull --ff-only origin dev
git switch -c feature/descripcion
# Realiza y comprueba tus cambios antes de continuar.
git add ruta/de/los/archivos
git commit -m "feat: describir el cambio realizado"
git push -u origin feature/descripcion
```

## Issues

Cada issue describe un resultado comprobable, no una lista de tareas sueltas. El título dice el cambio y el cuerpo indica el contexto, el criterio de listo y cómo se prueba. Las ramas `feature/` y `fix/` salen de un issue. Al abrir la solicitud de cambios, enlaza ese issue.

## Integrantes

El proyecto se organiza entre cinco personas. Antes de empezar cada tarea, acuerden un responsable y una persona que revise el resultado. El reparto puede cubrir autenticación y usuarios, catálogo, inventario y ventas, reportes e interfaz, e integración y documentación, según los pendientes reales.

Cada integrante configura su nombre y un correo asociado a su cuenta de GitHub antes de crear commits. Un trabajo compartido puede indicar a sus coautores cuando corresponda.
