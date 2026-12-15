# Development status

Last updated: 2026-12-15

## Implemented in repository
- Debian 13 amd64 live-build ISO configuration.
- XFCE desktop and NORTHSTAR visual theme.
- NORTHSTAR Field Console with Local AI, Knowledge, Offline Maps and Resource Bay tabs.
- CPU-only llama.cpp server build script pinned to source revision `08c00f2becc85024ef5cb4d705e402bf9a65b0a0`.
- Local GGUF model selection, loopback-only inference, persistent SQLite conversation history, server readiness checks and FTS5 keyword retrieval from the local document library.
- SQLite full-text document indexing for TXT, Markdown, CSV, PDF, RST and LOG.
- Kiwix reader integration for local ZIM encyclopedias.
- Raster MBTiles viewer with 3×3 tile mosaic, pan controls and zoom controls.
- USB multi-file and recursive folder import, plus .nsr.zip export with SHA-256 manifest; import verifies hashes and rejects unsafe paths, symlinks, duplicates and overwrites.
- Calamares and Debian's maintained settings package; NORTHSTAR branding is supplied as an override.
- Offline runtime controls: network manager and supplicant services masked, radio-block service enabled, nftables denies all traffic except loopback.

## Build verification
- Earlier CI runs exposed a live-build init-system conflict; the configuration now explicitly selects the systemd live-config backend.
- CI now checks Python/shell syntax, nftables configuration and launches the GTK application under Xvfb.
- A successful ISO artifact has not yet been confirmed.

## Not yet verified / remaining work
- Complete ISO build and artifact upload.
- Boot the live ISO and validate XFCE session and NORTHSTAR app.
- Test Calamares in a disposable VM, install to a blank virtual disk, and reboot.
- Verify the installed system retains firewall and radio lock.
- Run a real GGUF inference test on representative hardware.
- Test actual ZIM and MBTiles datasets.
- Add offline GPS/routing and vector MBTiles rendering.
- Boot the ISO and test Calamares installation and reboot in a disposable VM; the image hook now checks the installer settings, NORTHSTAR branding and launcher are present.
- Add signed offline OS update/rollback workflow and encrypted vault.
- Verify resource import/export and recovery/backup end-to-end.

## Known constraints
- No AI model, ZIM content, map data or routing graph is bundled.
- The AI runtime is CPU-only in this first image; compatible GGUF models are imported from USB.
- The firewall is software enforcement; users should not expect physical radio disconnection guarantees.
- Test the installer only in a disposable VM until verified.
