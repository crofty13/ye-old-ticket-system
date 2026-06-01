# Ye Oldy Ticket System

Demo Flask fake ticket desk. The repo folder may be **ye-old-ticket-system**; the app and Docker image use **ye-oldy-ticket-system**.

Fictitious security-style tickets with MITRE ATT&CK-themed write-ups (tickets **101–104**, activity dated **1 June 2026**).

## Run the app (no Docker)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask --app app run
```

## Deploy the container

There are **two deploy scripts**. Each builds the image, bumps **`VERSION`**, and prints where to reach the app.

| Goal | Script | Where it runs |
|------|--------|----------------|
| **Local Kubernetes** (Docker Desktop, etc.) | `./deploy-local-k8s.sh` | `deployments/deployment.yaml` |
| **Google Cloud** (public HTTPS URL) | `./deploy-gcp.sh` | Cloud Run + Artifact Registry |

```
deploy-local-k8s.sh  →  docker build  →  kubectl apply deployments/deployment.yaml
deploy-gcp.sh        →  docker build  →  push to Artifact Registry  →  Cloud Run
```

Edit the **configuration block at the top** of each script to change names, ports, or GCP settings.

### Local Kubernetes

```bash
./deploy-local-k8s.sh
```

- Builds **`ye-oldy-ticket-system:vN`** on your machine  
- Applies **`deployments/deployment.yaml`** (Service + Deployment in **`default`**)  
- Opens via **`http://127.0.0.1:8080/`** on Docker Desktop (LoadBalancer)

### Google Cloud

```bash
gcloud auth login
./deploy-gcp.sh
```

- Builds **`linux/amd64`**, pushes to **`dan-crofft-sa`** in **`europe-west2`**, deploys **Cloud Run**  
- Prints **name**, **container port** (**5000**), and **public HTTPS URL**

## Repo layout

| Path | Purpose |
|------|---------|
| `app.py`, `templates/`, `static/` | Flask application |
| `Dockerfile` | Container image |
| `deployments/deployment.yaml` | Local K8s Service + Deployment only |
| `deploy-local-k8s.sh` | Local K8s deploy (build + apply) |
| `deploy-gcp.sh` | GCP deploy (build + push + Cloud Run) |
| `VERSION` | Integer bumped by either deploy script (`v3`, `v4`, …) |

## Notes

- All ticket content is fictional.  
- **`.venv/`** is not tracked (`.gitignore`).
