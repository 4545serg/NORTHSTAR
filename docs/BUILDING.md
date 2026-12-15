# Building NORTHSTAR

The target is Debian 13 (Trixie) amd64. The build host needs root privileges, live-build and internet access to download upstream packages. The resulting OS is intended to run without internet.

    sudo apt update
    sudo apt install -y live-build
    sudo bash ./scripts/build-iso.sh

The ISO is placed in dist/ with SHA256SUMS. GitHub Actions runs the same build and uploads an artifact. First boot must be tested in a disposable VM with networking disconnected.

The image includes Calamares and a NORTHSTAR branding/settings profile. Installer configuration is not considered validated until the complete install-to-disk and reboot test succeeds. Use a disposable VM disk; installer partitioning can erase data.

Local AI requires a compatible llama-server executable and a GGUF model imported through USB. Offline maps require raster MBTiles. The base image does not contain multi-gigabyte models, map packs or encyclopedia dumps.
