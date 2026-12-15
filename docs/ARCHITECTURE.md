# NORTHSTAR architecture

## System layers
1. NORTHSTAR CORE — Debian base, Linux kernel, boot process, live session, desktop and installer.
2. NORTHSTAR SYSTEMS — local AI runtime, knowledge search, offline maps, vault, import/export tools and desktop applications.
3. NORTHSTAR RESOURCES — verified resource bundles stored on local disks and removable media.

## Initial platform
The first image targets Debian 13 (Trixie) amd64 and Debian Live. XFCE is the initial desktop because it is comparatively light and supports older PCs. A graphical installer is a later milestone; the first ISO must not claim installation support until the installer is integrated and tested.

## Offline boundary
The image should boot and operate without a network connection. NetworkManager, wpa_supplicant and systemd-networkd are masked in the live environment. No telemetry or cloud services are intentionally included. Localhost networking remains available for local-only IPC. This software configuration is not a physical radio kill switch; hardware radios may also need to be disabled in firmware or physically.

Build-time package retrieval is separate from runtime operation. CI and developer build machines need internet to fetch upstream Debian packages. Test the ISO with its virtual or physical network adapter disconnected.

## Resource bundle direction
A future resource bundle contains a manifest, payload files and SHA-256 checksums. Import must inspect the manifest, reject path traversal and unsupported schemas, verify every checksum, stage into a temporary directory and activate only after validation. Never execute code automatically from removable media.

## Local AI direction
The planned runtime is llama.cpp with locally imported GGUF models. Model availability and hardware suitability must be detected at runtime. No model is bundled in the base ISO. A missing model must produce a clear setup state, not a fake chat response.

## Maps and knowledge
Maps and knowledge datasets are optional local resources. Search and routing must be limited to installed datasets. The interface must disclose coverage gaps and never fall back to online services.
