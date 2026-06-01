#!/usr/bin/env sh
# Build, push to Google Artifact Registry, and deploy to Cloud Run (public HTTPS).
#
# Prerequisites: gcloud auth login, docker running locally
# Run: ./deploy-gcp.sh
#
# See README.md — this is the GCP deploy path (local K8s uses ./deploy-local-k8s.sh).
#
set -e

# --- configuration (edit here only) ---
GCP_PROJECT="elastic-sa"
GCP_REGION="europe-west2"
AR_REPOSITORY="dan-crofft-sa"
CLOUD_RUN_SERVICE="ye-oldy-ticket-system"
IMAGE_NAME="ye-oldy-ticket-system"
CONTAINER_PORT="5000"
DOCKER_PLATFORM="linux/amd64"
MEMORY="256Mi"
CPU="1"
MIN_INSTANCES="0"
MAX_INSTANCES="3"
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

AR_HOST="${GCP_REGION}-docker.pkg.dev"
FULL_IMAGE="${AR_HOST}/${GCP_PROJECT}/${AR_REPOSITORY}/${IMAGE_NAME}:${IMAGE_TAG}"

echo "=== GCP deploy: ${CLOUD_RUN_SERVICE} ==="
echo "  Project:  ${GCP_PROJECT}"
echo "  Region:   ${GCP_REGION}"
echo "  Image:    ${FULL_IMAGE}"
echo "  Tag:      ${IMAGE_TAG} (VERSION bumped)"
echo ""

echo ">>> Enabling APIs (Artifact Registry, Cloud Run)..."
gcloud services enable artifactregistry.googleapis.com run.googleapis.com \
  --project="$GCP_PROJECT" --quiet

echo ">>> Ensuring Artifact Registry repository ${AR_REPOSITORY}..."
if ! gcloud artifacts repositories describe "$AR_REPOSITORY" \
  --location="$GCP_REGION" --project="$GCP_PROJECT" >/dev/null 2>&1; then
  gcloud artifacts repositories create "$AR_REPOSITORY" \
    --repository-format=docker \
    --location="$GCP_REGION" \
    --project="$GCP_PROJECT" \
    --description="Dan Croft SA demo and app container images"
fi

echo ">>> Configuring Docker for ${AR_HOST}..."
gcloud auth configure-docker "${AR_HOST}" --quiet

echo ">>> Building ${FULL_IMAGE} (${DOCKER_PLATFORM})..."
docker build --platform "${DOCKER_PLATFORM}" -t "${FULL_IMAGE}" .

echo ">>> Pushing to Artifact Registry..."
docker push "${FULL_IMAGE}"

echo ">>> Deploying to Cloud Run (public, container port ${CONTAINER_PORT})..."
gcloud run deploy "$CLOUD_RUN_SERVICE" \
  --image="${FULL_IMAGE}" \
  --platform=managed \
  --region="$GCP_REGION" \
  --project="$GCP_PROJECT" \
  --allow-unauthenticated \
  --port="$CONTAINER_PORT" \
  --memory="$MEMORY" \
  --cpu="$CPU" \
  --min-instances="$MIN_INSTANCES" \
  --max-instances="$MAX_INSTANCES" \
  --quiet

PUBLIC_URL="$(gcloud run services describe "$CLOUD_RUN_SERVICE" \
  --region="$GCP_REGION" --project="$GCP_PROJECT" \
  --format='value(status.url)')"

echo ""
echo "=== Container running ==="
echo "  Name:       ${CLOUD_RUN_SERVICE}"
echo "  Port:       ${CONTAINER_PORT}"
echo "  Public URL: ${PUBLIC_URL}"
echo ""
echo "  Image:      ${FULL_IMAGE}"
