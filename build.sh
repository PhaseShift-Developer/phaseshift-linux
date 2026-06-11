#!/usr/bin/env bash
# PhaseShift Linux — build script
# Builds the container image and optionally exports a bootable ISO.
#
# Usage:
#   ./build.sh              — build image locally
#   ./build.sh --iso        — build image + generate ISO via bootc-image-builder
#   ./build.sh --push TAG   — build + push to a registry (e.g. ghcr.io/you/phaseshift)

set -euo pipefail

IMAGE_NAME="phaseshift"
IMAGE_TAG="0.1"
FEDORA_VERSION="42"

# ── Helpers ──────────────────────────────────────────────────────────────────

log()  { echo "[phaseshift-build] $*"; }
fail() { echo "[phaseshift-build] ERROR: $*" >&2; exit 1; }

require() {
    command -v "$1" &>/dev/null || fail "'$1' not found. Install it and retry."
}

# ── Preflight ────────────────────────────────────────────────────────────────

require podman

log "PhaseShift Linux 0.1 build starting"
log "Base: ghcr.io/ublue-os/kinoite-main:${FEDORA_VERSION}"
log "Image: ${IMAGE_NAME}:${IMAGE_TAG}"
echo

# ── Build ────────────────────────────────────────────────────────────────────

build_image() {
    log "Building container image..."
    podman build \
        --network=host \
        --build-arg FEDORA_VERSION="${FEDORA_VERSION}" \
        --tag "${IMAGE_NAME}:${IMAGE_TAG}" \
        --tag "${IMAGE_NAME}:latest" \
        . \
    || fail "Build failed. Check output above."

    log "Build complete: ${IMAGE_NAME}:${IMAGE_TAG}"
}

# ── ISO export ───────────────────────────────────────────────────────────────
# Uses bootc-image-builder to produce a bootable ISO from the container image.
# Requires: podman, ~20 GB free disk space, root or --privileged access.

build_iso() {
    require podman

    log "Generating bootable ISO via bootc-image-builder..."
    log "This will take 10-20 minutes depending on your connection."

    mkdir -p output

    podman run \
        --rm \
        --privileged \
        --pull=newer \
        --security-opt label=type:unconfined_t \
        -v "$(pwd)/output:/output" \
        -v "$(pwd)/config.toml:/config.toml" \
        -v /var/lib/containers/storage:/var/lib/containers/storage \
        quay.io/centos-bootc/bootc-image-builder:latest \
        --type anaconda-iso \
        --rootfs xfs \
        --config /config.toml \
        "localhost/${IMAGE_NAME}:${IMAGE_TAG}" \
    || fail "ISO build failed."

    log "ISO written to: output/bootiso/install.iso"
    log "Write to USB:   dd if=output/bootiso/install.iso of=/dev/sdX bs=4M status=progress"
}

# ── Push ─────────────────────────────────────────────────────────────────────

push_image() {
    local target="$1"
    log "Pushing to ${target}..."
    podman tag "${IMAGE_NAME}:${IMAGE_TAG}" "${target}"
    podman push "${target}" \
    || fail "Push failed. Are you logged in? (podman login ghcr.io)"
    log "Pushed: ${target}"
}

# ── Entry point ──────────────────────────────────────────────────────────────

case "${1:-}" in
    "")
        build_image
        ;;
    --iso)
        build_image
        build_iso
        ;;
    --push)
        [[ -n "${2:-}" ]] || fail "--push requires a registry target, e.g. ghcr.io/yourname/phaseshift:0.1"
        build_image
        push_image "$2"
        ;;
    --help|-h)
        echo "Usage:"
        echo "  ./build.sh              Build image locally"
        echo "  ./build.sh --iso        Build image + export bootable ISO"
        echo "  ./build.sh --push TAG   Build + push to registry"
        ;;
    *)
        fail "Unknown option: $1. Run ./build.sh --help"
        ;;
esac
