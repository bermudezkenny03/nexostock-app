# GitOps con Argo CD

El estado deseado de NexoStock es el chart `deploy/helm/nexostock`. Argo CD lo vigila en git y lo aplica en el namespace `nexostock`. Si alguien cambia el clúster a mano, `selfHeal` vuelve a dejar lo que dice el repositorio. `prune` borra lo que ya no está en el chart.

Argo CD sigue la rama `main` y solo el archivo `values.yaml`. Los secretos no están en git: se crean con las variables de `.env.production.example`, como se describe en [DESPLIEGUE-KUBERNETES.md](DESPLIEGUE-KUBERNETES.md).

## Preparar el clúster

1. Instala Argo CD en el namespace `argocd` con el manifiesto vigente del proyecto: [stable install](https://github.com/argoproj/argo-cd/blob/stable/manifests/install.yaml).
2. Si el repositorio es privado, registra en Argo CD una credencial de solo lectura para `https://github.com/bermudezkenny03/nexostock-app.git`.
3. Crea el Secret `nexostock-secrets` en el namespace `nexostock`.
4. Aplica el proyecto y la aplicación:

```sh
kubectl apply -k gitops/argocd
```

5. La aplicación `nexostock` sincroniza sola. El proyecto solo permite ese repositorio y el namespace `nexostock`.

Para otro entorno, cambia `targetRevision` en `gitops/argocd/application.yaml` y deja que Argo CD sincronice. No se despliega editando el clúster. El chart y esta aplicación tienen que estar en `main` para que el clúster los vea.
