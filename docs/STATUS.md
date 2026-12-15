# Development status

Last updated: 2026-12-15

## Milestone 0 — live-image foundation

| Area | State | Evidence |
|---|---|---|
| Repository scaffold | Implemented | Initial source commit |
| Debian live-build config | Implemented, unbuilt | Configuration files committed |
| Retro-industrial theme | Initial assets | SVG wallpaper and GTK stylesheet |
| Offline network defaults | Configured, untested | Live hook masks network managers |
| CI ISO workflow | Implemented, unrun | GitHub Actions workflow |
| ISO artifact | Not available | No successful workflow run yet |
| VM boot | Not tested | Pending ISO |
| Graphical installer | Not implemented | Future milestone |
| Local AI | Not implemented | Future milestone |
| Knowledge library | Not implemented | Future milestone |
| Offline maps | Not implemented | Future milestone |
| Vault / USB resource manager | Not implemented | Future milestone |

## Known limitations
- This is build configuration, not a finished OS.
- The CI build has not yet been observed succeeding.
- The image has not been boot-tested in a VM or on physical hardware.
- No installer is included; do not use this image to install to a real machine.
- Network manager masking is software-level, not a guaranteed physical radio disable.
- No AI model, map data, Wikipedia dump or other large content is bundled.
- Hardware support varies and may require additional firmware.

## First ISO verification checklist
- [ ] CI completes without package or live-build errors.
- [ ] ISO checksum is generated and verified.
- [ ] QEMU boots with networking disabled.
- [ ] Live desktop starts and theme loads.
- [ ] File manager and terminal launch.
- [ ] Network manager services are inactive/masked.
- [ ] No unexpected outbound connection attempts occur.
- [ ] Image boots on a representative older x86-64 PC.
