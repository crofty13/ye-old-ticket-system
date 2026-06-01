#!/usr/bin/env sh
# Build a local Docker image and deploy to Kubernetes (Docker Desktop / local cluster).
#
# Prerequisites: docker, kubectl pointed at your local cluster
# Run: ./deploy-local-k8s.sh
#
set -e

# --- configuration (edit here only) ---
LOCAL_IMAGE="ye-oldy-ticket-system"
NAMESPACE="default"
SERVICE_NAME="ye-oldy-ticket-system"
DEPLOYMENT_NAME="ye-oldy-ticket-system"
CONTAINER_NAME="web"
SERVICE_PORT="8080"
CONTAINER_PORT="5000"
MANIFEST="deployments/deployment.yaml"
# --- end configuration ---

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"
VERSION_FILE="${DIR}/VERSION"

if [ ! -f "$VERSION_FILE" ]; then
  echo "1" > "$VERSION_FILE"
fi
VER="$(tr -d ' \n\r' < "$VERSION_FILE")"
case "$VER" in
  ''|*[!0-9]*)
    echo "ERROR: VERSION file must contain a positive integer (got: ${VER:-empty})"
    exit 1
    ;;
esac
NEXT=$((VER + 1))
echo "$NEXT" > "$VERSION_FILE"
IMAGE_TAG="v${NEXT}"
FULL_IMAGE="${LOCAL_IMAGE}:${IMAGE_TAG}"

echo "=== Local Kubernetes deploy: ${SERVICE_NAME} ==="
echo "  Image:    ${FULL_IMAGE}"
echo "  Tag:      ${IMAGE_TAG} (VERSION bumped)"
echo "  Manifest: ${MANIFEST}"
echo ""

echo ">>> Building ${FULL_IMAGE}..."
docker build -t "${FULL_IMAGE}" .

echo ">>> Applying ${MANIFEST}..."
kubectl apply -f "${MANIFEST}"

echo ">>> Setting deployment image..."
kubectl set image "deployment/${DEPLOYMENT_NAME}" \
  "${CONTAINER_NAME}=${FULL_IMAGE}" \
  -n "${NAMESPACE}"

echo ">>> Waiting for rollout..."
kubectl rollout status "deployment/${DEPLOYMENT_NAME}" -n "${NAMESPACE}" --timeout=120s

echo ""
echo "=== Container running (local Kubernetes) ==="
echo "  Name:          ${SERVICE_NAME}"
echo "  Service port:  ${SERVICE_PORT} (maps to container port ${CONTAINER_PORT})"
echo "  Try in browser: http://127.0.0.1:${SERVICE_PORT}/"
echo ""
echo "  Image:         ${FULL_IMAGE}"
echo "  In-cluster:    http://${SERVICE_NAME}.${NAMESPACE}.svc.cluster.local:${SERVICE_PORT}/"
