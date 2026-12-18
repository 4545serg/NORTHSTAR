# Development status

Last updated: 2026-12-17

## Implemented in the repository
- Debian 13 (Trixie) amd64 live-build configuration.
- XFCE desktop, NORTHSTAR dark phosphor theme, wallpaper and branding.
- NORTHSTAR Field Console with Local AI, Knowledge, Offline Maps and Resource Bay tabs.
- CPU-only llama.cpp server built from a pinned source revision during image creation; GGUF models are imported locally.
- Persistent SQLite chat history and FTS5 keyword retrieval from imported local documents.
- TXT, Markdown, CSV, PDF, RST and LOG indexing.
- Kiwix ZIM reader integration.
- Raster MBTiles viewer with coordinate entry, zoom and 3×3 pan controls.
- Multi-file/folder import and SHA-256-verified .nsr.zip bundles; safe staging, traversal/symlink/duplicate/overwrite rejection and available-disk-space checks.
- Calamares settings installed at its active /etc/calamares/settings.conf path, with NORTHSTAR branding and network configuration removed from the installer sequence.
- Offline runtime enforcement: wireless modules blacklisted, radios rfkill-blocked, common network services masked, and nftables permits loopback only.
- Build script checks for both BIOS ISOLINUX and UEFI GRUB boot entries before accepting an ISO.

## CI validation
- Python compilation and GTK application smoke test under Xvfb.
- Shell syntax validation.
- Offline firewall and wireless configuration checks.
- Executable permission check for the live-build hook.
- Calamares active settings and desktop launcher path checks.
- ISO boot-record inspection after live-build completes.

## Not yet verified
- A complete successful ISO build and downloadable artifact.
- BIOS and UEFI boot on QEMU and physical PCs.
- XFCE live-session login and app autostart.
- Calamares install-to-disk, reboot and installed-system offline enforcement.
- Actual llama.cpp inference with a compatible imported GGUF model.
- Real ZIM and MBTiles datasets across different map formats.
- Offline GPS positioning, route planning, vector map rendering and semantic/vector RAG.
- Signed offline OS update/rollback workflow and encrypted vault.

## Important limits
- No AI model, ZIM encyclopedia or map dataset is bundled; users import these large files from USB.
- AI inference is CPU-only in this build and speed depends on RAM, CPU and model quantization.
- Map support is raster MBTiles only; there is no GPS or route planner yet.
- Runtime networking is disabled in software; firmware setup or a physical radio switch remains the only way to guarantee radio power is off.
- The ISO is a development image until boot and installer tests pass. Test installation only on a disposable VM disk.
