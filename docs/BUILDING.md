# Building NORTHSTAR

## Requirements
- Debian 13 (Trixie) amd64 host or equivalent Debian environment.
- Root privileges for live-build.
- Internet access on the build host to retrieve packages.
- At least 20 GB free disk space recommended.

## Local build

    sudo apt update
    sudo apt install -y live-build
    sudo ./scripts/build-iso.sh

The script cleans stale live-build state, runs lb config, builds the binary image and copies the generated ISO into dist/.

## GitHub Actions
Push to main or manually dispatch the workflow. The workflow installs live-build, runs the same script and uploads the ISO plus SHA-256 checksums.

## Testing
Use a disposable VM first and disconnect its virtual network adapter. Do not install to a physical disk until a dedicated installer exists and has been validated. Record results in STATUS.md.

## Reproducibility
Debian repositories change within a release. A future milestone should pin package snapshots and record the package manifest, live-build version, source commit and checksums for every build.
