# Development status

Last updated: 2026-12-15

## Implemented in repository
- Debian 13 amd64 live-build ISO configuration.
- XFCE desktop and NORTHSTAR visual theme.
- NORTHSTAR Field Console with Local AI, Knowledge, Offline Maps and Resource Bay tabs.
- CPU-only llama.cpp server build script pinned to source revision `08c00f2becc85024ef5cb4d705e402bf9a65b0a0`.
- Local GGUF model selection and loopback-only inference integration.
- SQLite full-text document indexing for TXT, Markdown, CSV, PDF, RST and LOG.
- Kiwix reader integration for local ZIM encyclopedias.
- Raster MBTiles single-tile coordinate viewer.
- USB resource import and SHA-256-verified .nsr.zip bundles, including streaming extraction, path/symlink checks, duplicate rejection, size cap and overwrite prevention.
- Calamares and Debian's maintained settings package; NORTHSTAR branding is supplied as an override.
- Offline runtime controls: network manager and supplicant services masked, radio-block service enabled, nftables denies all traffic except loopback.

## Build verification
- Earlier CI runs failed at identifiable configuration issues; fixes are committed.
- Latest build run is pending/running. No successful ISO artifact has yet been confirmed.
- Python and shell syntax validation passes in CI.

## Not yet verified / remaining work
- Complete ISO build and artifact upload.
- Boot the live ISO and validate XFCE session and NORTHSTAR app.
- Test Calamares in a disposable VM, install to a blank virtual disk, and reboot.
- Verify the installed system retains firewall and radio lock.
- Run a real GGUF inference test on representative hardware.
- Test actual ZIM and MBTiles datasets.
- Expand the map viewer beyond its current raster tile lookup and add offline GPS/routing.
- Add signed offline OS update/rollback workflow and encrypted vault.
- Verify resource imports and recovery/backup end-to-end.

## Known constraints
- No AI model, ZIM content, map data or routing graph is bundled.
- The AI runtime is CPU-only in this first image; compatible GGUF models are imported from USB.
- The firewall is software enforcement; users should not expect physical radio disconnection guarantees.
- Test the installer only in a disposable VM until verified.
