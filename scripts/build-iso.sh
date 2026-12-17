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

# Apply the project's pinned Debian Trixie configuration explicitly.
# A plain "lb config" can inherit host defaults (Ubuntu's obsolete "precise"
# suite on GitHub runners), silently building against the wrong distribution.
sh "$ROOT/auto/config"

# Fail early if live-build did not retain the intended target suite.
if ! grep -RqsE '(^|[[:space:]])trixie([[:space:]]|$)' "$ROOT/config"; then
  echo "live-build configuration does not contain the required Debian Trixie suite." >&2
  exit 1
fi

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
