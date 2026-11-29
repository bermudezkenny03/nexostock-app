# Entregables de NexoStock

Cada pieza pedida vive en este repositorio. No hay un segundo proyecto ni un juego de claves distinto.

| # | Entregable | Dónde está |
| --- | --- | --- |
| 1 | Contexto, usuarios, requisitos, restricciones y decisiones | `README.md`, `spec/constitution/mission.md`, `spec/constitution/tech-stack.md`, `docs/INFORME.md` |
| 2 | Repositorio, ramas, issues, README y contribución | `CONTRIBUTING.md`, `README.md`, `.github/PULL_REQUEST_TEMPLATE.md` |
| 3 | Aplicación contenerizada y pruebas | `docker-compose.yml`, `backend/Dockerfile.http`, `backend/Dockerfile.service`, `frontend/Dockerfile`, `ml/Dockerfile`, pruebas de cada app |
| 4 | Manifiestos Kubernetes, Helm o Kustomize | `deploy/helm/nexostock`, `gitops/argocd` |
| 5 | Pipeline con controles de calidad y seguridad | `.github/workflows/pipeline.yml` |
| 6 | SBOM, escaneo y firma | Job `Seguridad` y, al publicar, escaneo, SBOM y firma Cosign de cada imagen. El criterio está en `docs/SEGURIDAD.md` |
| 7 | GitOps y Argo CD | `gitops/argocd`, `docs/GITOPS.md` |
| 8 | Infraestructura como código | `docker-compose.yml`, `docker-compose.prod.yml`, `docker-compose.observability.yml`, `deploy/helm/nexostock` |
| 9 | Observabilidad con un SLI/SLO | `docs/OBSERVABILIDAD.md`, `deploy/helm/nexostock/files/rules.yml`, tablero `deploy/helm/nexostock/files/nexostock.json` |
| 10 | Registro o evidencia de MLOps | `ml/train.py`, `ml/models/metricas.json`, `ml/models/examen_intencion.json`, `ml/README.md` |
| 11 | IA en el proyecto, con contexto del negocio | `ml/insights`: el asesor arma el corte del negocio y recién ahí llama al modelo |
| 12 | Flujo multimodal | `ml/insights/infraestructura/vision.py` y el chat: una foto se compara con el catálogo |
| 13 | Privacidad, seguridad, licencias, riesgos y límites | `docs/SEGURIDAD.md` |
| 14 | Runbook, respaldo, recuperación y fallas | `docs/OPERACION.md` |
| 15 | Informe y demostración | `docs/INFORME.md` |
