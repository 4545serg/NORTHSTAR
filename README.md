# NORTHSTAR OS

**Offline-first field workstation for x86-64 PCs.**

NORTHSTAR is an original Debian 13-based live operating system with a retro-industrial field-console interface. It is designed to run without Wi-Fi or internet access. Local AI, maps and knowledge are brought in on removable storage.

## Included in the current development image
- XFCE desktop with NORTHSTAR dark phosphor/industrial theme.
- NORTHSTAR Field Console: Local AI, Knowledge Library, Offline Maps and Resource Bay.
- CPU-only `llama-server` built from a pinned llama.cpp source revision during the image build; import a compatible GGUF model from USB.
- SQLite full-text indexing for TXT, Markdown, CSV, PDF and local ZIM encyclopedia reader via Kiwix.
- Local raster MBTiles viewer; map packs must be imported from USB.
- SHA-256 verified `.nsr.zip` bundles with safe extraction checks.
- Calamares graphical installer with NORTHSTAR branding.
- Network services masked, wireless radios blocked at startup, and nftables configured to deny all non-loopback traffic.

## Build the ISO
On an amd64 Debian/Ubuntu build host with internet access:

    sudo apt update
    sudo apt install -y live-build xorriso squashfs-tools cmake build-essential git
    sudo bash ./scripts/build-iso.sh

The build downloads Debian packages and the pinned llama.cpp source. The resulting OS is intended to run offline. The ISO and SHA256SUMS are written to `dist/`. GitHub Actions also builds and publishes a downloadable workflow artifact.

## Important
This is a development image, not yet a validated release. It has not yet been booted and installed in a VM. The first install test should be done in a disposable virtual machine, not on a computer containing important data. Calamares can erase the selected disk.

No model, encyclopedia archive or map database is bundled: these resources are large and must be supplied locally. The CPU AI runtime is included, but response speed depends heavily on the computer and model size.

See `docs/STATUS.md`, `docs/ARCHITECTURE.md` and `docs/RESOURCE_FORMAT.md`.
