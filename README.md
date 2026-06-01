# Ye Oldy Ticket System

Demo Flask fake ticket desk. In the repo you may see the folder spelled **ye-old-ticket-system**; the UI and Docker artefact name use **ye-oldy-ticket-system**.

This is a small **demo Flask app** that lists **fictitious** security-style support tickets with links to fake MITRE ATT&CK-aligned write-ups.

## Tickets & routes

| ID  | Behaviour |
|-----|-----------|
| `101`–`103` | `status: open` only; MITRE-linked narrative, engineer history, hosts, steps |
| `104`       | **`open`** plus **`priority: urgent`** (badge on home + detail page); **`affected_services`** section (four services listed, including OpenAI AI) |

Routes:

- `/` — list all tickets sorted by ID  
- `/ticket/<id>` — ticket detail (`404` for unknown IDs)

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate   # Unix/macOS
pip install -r requirements.txt
flask --app app run
```

(or `python app.py` for the dev server on port 5000)

## Docker

```bash
docker build -t ye-oldy-ticket-system:latest .
docker run --rm -p 5000:5000 ye-oldy-ticket-system:latest
```

Gunicorn serves `app:app` on container port **5000**.

### Push to Docker Hub / other registry

`./build.sh` tags **`ye-oldy-ticket-system`** and pushes when **`DOCKER_USERNAME=...`** (Docker Hub) or **`IMAGE=registry/repo:tag`** is set:

```bash
docker login
DOCKER_USERNAME=yourid ./build.sh
```

Adjust **`k8s/kustomization.yaml`** (`images.newName`) to match what you pushed, then:

```bash
kubectl apply -k k8s/
```

## Kubernetes (`default` namespace)

- **`kubectl apply -f k8s/deployment.yaml`** — `Deployment` + `Service` (**LoadBalancer**). Service listens on **`8080`** and targets pods on **5000** (omit `-k`; image stays `ye-oldy-ticket-system:latest` unless you patch it manually).
- **`kubectl apply -k k8s/`** — same manifests **plus** image rewrite from **`kustomization.yaml`** for a registry-hosted image name/tag.

Replicas: **2**; probes hit `/` on the container.

**Reach the app**

- Outside the cluster: often **`http://127.0.0.1:8080/`** on Docker Desktop (conflicts possible if LB port already in use elsewhere).  
- **From another pod**: `http://ye-oldy-ticket-system.default.svc.cluster.local:8080/` (same namespace shorthand: **`http://ye-oldy-ticket-system:8080/`**).

## Notes

- All ticket content is **made up** for demos; not operational data.  
- **`.venv/`** is intentionally not tracked (`.gitignore`).
