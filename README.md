# EnProd Status API (Application fil rouge)

Micro-API FastAPI utilisée tout au long des 4 semaines de la résidence **EnProd** :
- **Semaine 1 :** Déploiement sur VM Linux derrière Nginx (`proxy_pass` vers `127.0.0.1:8080`)
- **Semaine 2 :** Conteneurisation (`Dockerfile` multi-stage), `docker-compose.yml` avec PostgreSQL et pipeline GitLab CI (tests + Trivy)
- **Semaine 3 :** Provisionnement de l'infra avec Terraform
- **Semaine 4 :** Déploiement Kubernetes (probes sur `/health`), GitOps (ArgoCD) et monitoring Prometheus/Grafana (`/metrics`)

## Lancement local (développement)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8080
