# PhaseShift Linux 0.1 "Entanglement" — Image Info

## Base

| Property | Value |
|----------|-------|
| Upstream | `ghcr.io/ublue-os/kinoite-main:42` |
| Fedora version | 42 |
| Build system | `rpm-ostree` / `bootc` container image |
| Update model | Atomic (immutable `/usr`, layered user packages) |

## Desktop

| Component | Package / Source |
|-----------|-----------------|
| Desktop Environment | KDE Plasma 6 |
| Display protocol | Wayland (default), X11 (fallback) |
| Compositor | KWin |
| Display manager | SDDM |

## Gaming Stack

| Tool | Source | Notes |
|------|--------|-------|
| Steam | RPM Fusion nonfree | 32-bit libs included |
| GameMode | Fedora main | daemon auto-starts on game launch |
| Gamescope | Fedora main | per-game, not default-on |
| MangoHud | RPM Fusion | overlay, off by default |
| GOverlay | RPM Fusion | MangoHud config GUI |
| obs-vkcapture | RPM Fusion | GPU capture for OBS |
| OBS Studio | Flathub (not pre-installed) | install via `flatpak install flathub com.obsproject.Studio` |
| Proton-GE | not included | install via ProtonUp-Qt from Flathub |

## GPU Support

| GPU | Status | Notes |
|-----|--------|-------|
| AMD | ✓ Full | Mesa RADV, included in base |
| Intel | ✓ Full | Mesa ANV, included in base |
| NVIDIA | ⚠ Manual | See README — requires post-install steps |

32-bit Vulkan and Mesa drivers included for Steam/Proton compatibility.

## Repos

| Repo | Status |
|------|--------|
| Fedora main | enabled (base) |
| RPM Fusion Free | enabled |
| RPM Fusion Nonfree | enabled |
| Flathub | enabled (system remote) |
| PhaseShift COPR | not yet — planned for 0.2 |

## Known Limitations

- No custom kernel. Stock Fedora 42 kernel.
- No BORE scheduler. Planned for 0.2.
- NVIDIA requires manual post-install steps (see README).
- No custom installer. Uses standard Anaconda from bootc-image-builder ISO.
- No `pshift` wrapper yet. Use `rpm-ostree` directly.
- No `phaseshift-fetch`. Use `fastfetch` as interim.
- Flathub remote added at image build time but Flatpak apps not pre-installed.
- OBS Studio not pre-installed. Install from Flathub after boot.
- Proton-GE not pre-installed. Install via ProtonUp-Qt from Flathub.
- No handheld profile.
- No VR meta-package.
- This image is not signed. Do not use in production.

## Next Steps (0.2)

- [ ] PhaseShift COPR with BORE kernel build
- [ ] `phaseshift-kernel` package via COPR
- [ ] `pshift` rpm-ostree wrapper
- [ ] `phaseshift-fetch` system info tool
- [ ] PlasmaShift KDE theme package
- [ ] Proton-GE pre-configured via ProtonUp-Qt
- [ ] NVIDIA nvidia-open module in image (stream variant)
- [ ] Image signing (cosign)
- [ ] GitHub Actions CI build
