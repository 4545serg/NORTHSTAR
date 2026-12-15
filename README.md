# NORTHSTAR OS

**Offline-first field workstation for x86-64 PCs.**

NORTHSTAR is a custom Debian 13 live OS with a retro-industrial terminal interface and local-first tools. Models, maps, documents and other resources are added from USB. No cloud account or online service is required for the intended runtime.

## Included application components
- NORTHSTAR Field Console: overview, local AI, knowledge, maps and Resource Bay.
- Local document library using SQLite full-text search; supports TXT, Markdown, CSV and PDF.
- USB file import and verified .nsr.zip resource bundles.
- Local GGUF model selector and llama.cpp server integration on loopback (requires a compatible llama-server executable and model).
- Raster MBTiles coordinate tile viewer (requires imported MBTiles).
- Calamares graphical installer package with NORTHSTAR branding/configuration (not yet validated).

## Build
On Debian 13 amd64 with root privileges and internet access for package retrieval:

    sudo apt update
    sudo apt install -y live-build
    sudo bash ./scripts/build-iso.sh

The ISO and checksum are written to dist/. GitHub Actions also builds an artifact. Build-time internet access is required; the target runtime is intended to work offline.

## Important status
This is an active development build, not a finished, verified release. The first CI run exposed an obsolete Debian security suite URL; the repository now configures the Trixie security suite correctly. The next CI build must pass before an ISO can be offered. The installer, AI runtime and maps still require end-to-end validation and local resource data.

See docs/STATUS.md, docs/ARCHITECTURE.md and docs/RESOURCE_FORMAT.md.
