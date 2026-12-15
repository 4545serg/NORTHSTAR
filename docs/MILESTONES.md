# NORTHSTAR delivery milestones

## 0 — bootable live foundation
- Debian Live amd64 base, lightweight XFCE desktop and original phosphor/industrial visual identity.
- Offline-by-default runtime configuration.
- Automated ISO build and checksum artifact.
- Gate: successful CI build, disconnected-network VM boot and desktop validation.

## 1 — installer and first-boot experience
- Integrate a maintained graphical installer only after its disk and partition behavior is tested.
- Branded boot/login sequence, user setup, timezone and keyboard configuration.
- Gate: install to a disposable VM disk, reboot, log in and verify recovery path.

## 2 — USB resource manager
- Versioned manifest format, SHA-256 verification, safe extraction and atomic activation.
- Import/export UI with clear storage and compatibility information.
- Gate: corrupted, incomplete and malicious-path test bundles are rejected without damaging existing data.

## 3 — local knowledge and AI
- SQLite-backed library indexing and document search.
- Optional llama.cpp runtime and GGUF model import; no model bundled by default.
- Gate: successful offline queries with explicit source references and no network access.

## 4 — maps, vault and daily tools
- Locally provisioned map datasets, offline search/routing, encrypted vault options and backup/restore.
- Gate: functional end-to-end tests with networking disconnected.

Every milestone must update docs/STATUS.md with evidence. Features remain marked incomplete until their gate passes.
