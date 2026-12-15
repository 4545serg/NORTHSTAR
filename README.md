# NORTHSTAR OS

An offline-first field workstation for x86-64 PCs.

**Status: early development foundation.** This repository is not yet a finished operating system and no installable ISO has been validated. The first milestone is a reproducible Debian live image. Installation, offline resource management and applications follow as separately verified milestones.

## Design rules
- No cloud accounts, telemetry, analytics, remote APIs or automatic network access.
- Network connection managers are disabled by default; local loopback remains available.
- Models, reference libraries, maps and software are imported from local USB media.
- Missing resources must be shown as unavailable, never simulated.
- Keep the base usable on older 64-bit hardware; large AI models are optional.
- Never describe an untested feature as working.

## Build
On a Debian 13 amd64 host with root privileges and internet access for build dependencies:

    sudo apt update
    sudo apt install -y live-build
    git clone https://github.com/4545serg/NORTHSTAR.git
    cd NORTHSTAR
    sudo bash ./scripts/build-iso.sh

The resulting ISO is written to dist/. The build host needs internet to obtain Debian packages; the resulting NORTHSTAR environment is designed to run offline. The ISO build is not proof of successful hardware boot or installation. Test in a VM with networking disconnected.

GitHub Actions builds the ISO and uploads it as a workflow artifact when successful.

## Current milestone
Milestone 0 — reproducible live-image foundation:
- [x] Repository structure and build entry point
- [x] Debian live-build configuration
- [x] Initial offline defaults and retro theme assets
- [x] CI workflow for ISO generation
- [ ] First successful CI ISO build
- [ ] VM boot test and installer validation

See docs/STATUS.md for verified status and known limitations.
