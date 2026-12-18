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

# Ubuntu's live-build package ships ISOLINUX links aimed at legacy /lib paths.
# Debian Trixie stores the bootloader and modules under /usr/lib instead.
# Use a project-local copy so the chroot stage resolves the Trixie paths.
BOOTLOADER_SOURCE="/usr/share/live/build/bootloaders/isolinux"
BOOTLOADER_TARGET="$ROOT/config/bootloaders/isolinux"
if [[ ! -d "$BOOTLOADER_SOURCE" ]]; then
  echo "live-build ISOLINUX template directory is missing: $BOOTLOADER_SOURCE" >&2
  exit 1
fi
rm -rf "$BOOTLOADER_TARGET"
install -d -m 0755 "$(dirname "$BOOTLOADER_TARGET")"
cp -a "$BOOTLOADER_SOURCE" "$BOOTLOADER_TARGET"
ln -sfn /usr/lib/ISOLINUX/isolinux.bin "$BOOTLOADER_TARGET/isolinux.bin"
for module in vesamenu.c32 ldlinux.c32 libcom32.c32 libgpl.c32 libmenu.c32 libutil.c32 hdt.c32; do
  if [[ -e "$BOOTLOADER_SOURCE/$module" || -L "$BOOTLOADER_SOURCE/$module" ]]; then
    ln -sfn "/usr/lib/syslinux/modules/bios/$module" "$BOOTLOADER_TARGET/$module"
  fi
done

# Fail early if live-build did not retain the intended target suite.
if ! grep -Rqs 'trixie' "$ROOT/config"; then
  echo "live-build configuration does not contain the required Debian Trixie suite." >&2
  exit 1
fi

bash "$ROOT/scripts/build-llama.sh"
rm -f "$ROOT"/live-image-*.iso
lb build

shopt -s nullglob
images=("$ROOT"/*.iso)
if (( ${#images[@]} == 0 )); then
  echo "live-build completed but produced no ISO in $ROOT" >&2
  exit 1
fi

for image in "${images[@]}"; do
  report="$(xorriso -indev "$image" -report_el_torito as_mkisofs 2>&1)"
  if ! grep -q "isolinux/isolinux.bin" <<<"$report"; then
    echo "ISO is missing its legacy BIOS ISOLINUX boot entry: $image" >&2
    printf '%s\\n' "$report" >&2
    exit 1
  fi
  if ! grep -Eq "efi_path=.*efi.img|/boot/grub/efi.img" <<<"$report"; then
    echo "ISO is missing its UEFI GRUB boot image: $image" >&2
    printf '%s\\n' "$report" >&2
    exit 1
  fi
  mv -- "$image" "$ROOT/dist/"
done

(cd "$ROOT/dist" && sha256sum ./*.iso > SHA256SUMS)
echo "Build output:"
ls -lh "$ROOT/dist"
