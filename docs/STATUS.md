# Development status

Last updated: 2026-12-15

## Verified facts
- Debian 13 amd64 live-build source is present.
- First CI attempt failed because live-build generated the obsolete Debian security suite path trixie/updates (HTTP 404).
- A corrected trixie-security suite configuration has been committed. The follow-up build is pending.
- No ISO has yet been produced or boot-tested.

## Implemented in source (not yet end-to-end validated)
- Debian live-build configuration and CI.
- Retro-industrial desktop theme and wallpaper.
- NORTHSTAR Field Console with overview, local AI, knowledge, maps and Resource Bay tabs.
- SQLite FTS local document indexing/search for TXT, Markdown, CSV and PDF.
- USB file import and SHA-256 verified .nsr.zip bundle import.
- GGUF model selection and local llama.cpp server integration on loopback; requires a compatible llama-server binary and model.
- Raster MBTiles coordinate tile lookup/viewer; requires imported MBTiles.
- Calamares package inclusion and Debian settings-package branding override.

## Still required
- Successful ISO build.
- Verify Calamares branding, disk partition workflow, install and reboot in a disposable VM.
- Verify live desktop boot with network adapter disconnected.
- Package or provide a reproducible offline installation method for llama.cpp.
- AI model import and real inference test on supported hardware.
- Test map packs, document bundles and resource integrity failure cases.
- Add richer map pan/zoom, vector MBTiles support, and more resource categories.

## Safety and capability limits
- This is not yet a finished or released OS.
- No AI model, map database or encyclopedia is bundled; these are large, hardware/data dependent resources.
- Calamares can erase selected disks. Do not test on a computer containing important data.
- Network manager masking is a software configuration, not a physical radio kill switch.
