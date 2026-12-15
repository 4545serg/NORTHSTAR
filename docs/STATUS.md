# Development status

Last updated: 2026-12-15

## Verified facts
- Repository contains a Debian 13 amd64 live-build foundation.
- GitHub Actions build was attempted and failed during APT bootstrap because the generated security repository used the obsolete suite path trixie/updates (HTTP 404).
- No ISO has been produced or boot-tested yet.

## Current implementation scope
- [x] Debian live-build configuration and CI
- [x] Initial retro terminal theme
- [x] NORTHSTAR GTK field-console app source
- [x] SQLite FTS local document library
- [x] USB file import and SHA-256 verified .nsr.zip bundle importer
- [x] Local GGUF model selection and loopback llama-server integration (requires separately supplied llama-server binary and model)
- [x] Basic raster MBTiles tile lookup/viewer (requires imported MBTiles)
- [x] Calamares package and NORTHSTAR branding configuration added
- [ ] Successful ISO build after security suite correction
- [ ] Calamares end-to-end install test
- [ ] VM boot test with network disconnected
- [ ] llama.cpp packaged/bundled and tested on target hardware
- [ ] Maps multi-tile pan/zoom and vector MBTiles support
- [ ] USB resource manager hardware test

## Limitations
- The application is an initial functional shell; features requiring absent data or binaries are explicitly unavailable.
- No AI model, map database or encyclopedia is bundled.
- Calamares integration is configured but not yet validated; disk operations can erase data. Never test on a machine with important files.
- NetworkManager and common supplicants are masked by the live hook; this is not a physical radio kill switch.
- ISO generation and real-hardware compatibility remain unverified.
