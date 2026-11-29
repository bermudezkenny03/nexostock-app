# GitOps con Argo CD

El estado deseado del laboratorio es el chart `deploy/helm/nexostock`. Argo CD lo vigila en git y lo aplica en el namespace `nexostock`. Si alguien cambia el clúster a mano, `selfHeal` vuelve a dejar lo que dice el repositorio. `prune` borra lo que ya no está en el chart.

Esa rama de manifiestos entra con `feature/despliegue-kubernetes`. Hasta que esté en `main`, Argo CD no encuentra el chart.

## Preparar el clúster

1. Instala Argo CD en el namespace `argocd` con el manifiesto vigente del proyecto: [stable install](https://github.com/argoproj/argo-cd/blob/stable/manifests/install.yaml).
2. Si el repositorio es privado, registra en Argo CD una credencial de solo lectura para `https://github.com/bermudezkenny03/nexostock-app.git`.
3. Aplica el proyecto y la aplicación:

```sh
kubectl apply -k gitops/argocd
```

4. La aplicación `nexostock` sincroniza sola. El proyecto solo permite ese repositorio y el namespace `nexostock`.

`values-lab.yaml` es el archivo de valores del laboratorio. Para otro entorno, cambia `targetRevision` o los `valueFiles` en `gitops/argocd/application.yaml` y deja que Argo CD sincronice. No se despliega editando el clúster.
