# Development status

Last updated: 2026-12-15

## Verified facts
- Debian 13 amd64 live-build source and GitHub Actions pipeline are present.
- Earlier CI failures exposed two independent build-host issues: obsolete security-suite configuration and Ubuntu runner defaults overriding NORTHSTAR's Debian target.
- Security archive is now explicitly configured as Debian `trixie-security`; live-build is instructed to ignore runner-level defaults.
- No ISO has yet been successfully produced or boot-tested.

## Implemented in source (not yet end-to-end validated)
- Debian 13 live-build configuration and CI syntax checks.
- XFCE desktop, retro-industrial NORTHSTAR theme and wallpaper.
- NORTHSTAR Field Console: overview, local AI, knowledge, offline maps and Resource Bay.
- SQLite FTS local document indexing/search for TXT, Markdown, CSV and PDF.
- Kiwix desktop reader package for locally imported ZIM encyclopedias.
- USB file import and SHA-256 verified .nsr.zip bundles; streaming extraction, duplicate/path/symlink checks, 100 GiB cap and overwrite prevention.
- GGUF model selection and loopback llama.cpp server integration; requires an installed compatible `llama-server` binary and imported model.
- Raster MBTiles coordinate tile lookup; requires imported map data.
- Calamares package inclusion and NORTHSTAR branding override.

## Still required
- Successful ISO build and artifact.
- Verify Calamares branding, partition workflow, install and reboot in a disposable VM.
- Verify live desktop boot with networking disconnected and ensure network services remain masked after install.
- Bundle a compatible llama.cpp runtime or provide a reproducible offline runtime installer, then test real local inference.
- Test actual ZIM, MBTiles and document datasets; verify import and corruption handling.
- Expand map navigation, routing, GPS integration and resource backup/restore.

## Safety and capability limits
- NORTHSTAR is not yet a finished or released OS.
- No AI model, map database or encyclopedia content is bundled; these are large resources imported locally.
- Kiwix can read local ZIM archives; no ZIM content is included by default.
- Calamares can erase selected disks. Test only in a disposable VM until the install workflow is verified.
- Network-manager masking is software-level, not a physical radio kill switch.
