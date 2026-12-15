#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$ROOT/config/includes.chroot/usr/local/bin"
WORK="${TMPDIR:-/tmp}/northstar-llama.cpp"
REV="08c00f2becc85024ef5cb4d705e402bf9a65b0a0"
for tool in git cmake c++ make; do
  command -v "$tool" >/dev/null 2>&1 || { echo "Missing build dependency: $tool" >&2; exit 1; }
done
rm -rf "$WORK"
git clone --filter=blob:none https://github.com/ggml-org/llama.cpp.git "$WORK"
git -C "$WORK" checkout --detach "$REV"
cmake -S "$WORK" -B "$WORK/build" \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF \
  -DGGML_NATIVE=OFF \
  -DGGML_OPENMP=OFF \
  -DGGML_CURL=OFF \
  -DLLAMA_BUILD_TESTS=OFF \
  -DLLAMA_BUILD_EXAMPLES=OFF \
  -DLLAMA_BUILD_SERVER=ON
cmake --build "$WORK/build" --config Release --target llama-server --parallel "${NORTHSTAR_BUILD_JOBS:-2}"
install -d -m 0755 "$DEST"
install -m 0755 "$WORK/build/bin/llama-server" "$DEST/llama-server"
if command -v ldd >/dev/null 2>&1; then
  if ldd "$DEST/llama-server" | grep -q "not found"; then
    echo "llama-server has unresolved shared-library dependencies" >&2
    ldd "$DEST/llama-server" >&2
    exit 1
  fi
fi
"$DEST/llama-server" --version
rm -rf "$WORK"
