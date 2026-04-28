#!/usr/bin/env sh
# Build, tag, and push ye-oldy-ticket-system
#
# Docker Hub (most common):
#   docker login
#   DOCKER_USERNAME=yourdockerid ./build.sh
#
# Other registry: set IMAGE to the full name + tag, e.g.
#   IMAGE=ghcr.io/myorg/ye-oldy-ticket-system:1.0.0 ./build.sh
#
#   TAG=latest  (default; used with DOCKER_USERNAME, not with IMAGE)
#
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

LOCAL_IMAGE="ye-oldy-ticket-system"
TAG="${TAG:-latest}"

if [ -n "${IMAGE:-}" ]; then
  # Full ref including tag, e.g. myuser/ye-oldy-ticket-system:latest or ghcr.io/o/r:v1
  REMOTE="${IMAGE}"
elif [ -n "${DOCKER_USERNAME:-}" ]; then
  REMOTE="${DOCKER_USERNAME}/${LOCAL_IMAGE}:${TAG}"
else
  REMOTE=""
fi

if [ -n "$REMOTE" ]; then
  echo "Build + push: ${LOCAL_IMAGE}:${TAG} and ${REMOTE}"
  docker build -t "${LOCAL_IMAGE}:${TAG}" -t "${REMOTE}" .
  echo "Pushing ${REMOTE} (run: docker login) ..."
  docker push "${REMOTE}"
  echo "Pushed."
  if [ -n "${DOCKER_USERNAME:-}" ] && [ -z "${IMAGE:-}" ]; then
    echo "  Match k8s: edit k8s/kustomization.yaml  newName: ${DOCKER_USERNAME}/${LOCAL_IMAGE}"
  else
    echo "  Match k8s: edit k8s/kustomization.yaml  newName/Tag to the image you pushed."
  fi
  echo "  Then:  kubectl apply -k k8s/"
else
  echo "Local image only: ${LOCAL_IMAGE}:${TAG}"
  echo "  Push: DOCKER_USERNAME=yourid ./build.sh  or  IMAGE=registry/repo:tag ./build.sh"
  docker build -t "${LOCAL_IMAGE}:${TAG}" .
fi

echo "Done."
