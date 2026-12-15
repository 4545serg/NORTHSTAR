#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run as root: sudo $0" >&2
  exit 1
fi

if ! command -v lb >/dev/null 2>&1; then
  echo "live-build is missing. Install it with: apt install live-build" >&2
  exit 1
fi

if [[ "$(dpkg --print-architecture)" != "amd64" ]]; then
  echo "This initial build target is amd64; host architecture is $(dpkg --print-architecture)." >&2
  exit 1
fi

mkdir -p "$ROOT/dist"
rm -f "$ROOT/dist/"*.iso "$ROOT/dist/"*.sha256
export DEBIAN_FRONTEND=noninteractive

lb clean --purge || true
lb config
bash "$ROOT/scripts/build-llama.sh"
lb build

shopt -s nullglob
images=("$ROOT"/*.iso)
if (( ${#images[@]} == 0 )); then
  echo "live-build completed but produced no ISO in $ROOT" >&2
  exit 1
fi

for image in "${images[@]}"; do
  mv -- "$image" "$ROOT/dist/"
done

(cd "$ROOT/dist" && sha256sum ./*.iso > SHA256SUMS)
echo "Build output:"
ls -lh "$ROOT/dist"
