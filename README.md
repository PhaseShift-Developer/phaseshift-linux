 ____  __              _____ __    _ ______ 
/ __ \/ /_  ____ ____/ ___// /_  (_) __/ /_
/ /_/ / __ \/ __ `/ _ \__ \/ __ \/ / /_/ __/
/ ____/ / / / /_/ /  __/__/ / / / / / __/ /_ 
/_/   /_/ /_/\__,_/\___/____/_/ /_/_/_/  \__/  

        PhaseShift Linux 0.1 "Entanglement"
        Reality is just a suggestion.

---

> **This is not production ready.** MVP build. Expect rough edges.

## What is this

PhaseShift Linux is a gaming-focused Fedora Atomic distribution.
Fedora Kinoite base, KDE Plasma 6, Wayland-first, gaming stack included.

This repository is the container image definition for version 0.1.

## 0.1 MVP scope

What is in this build:

- Fedora Kinoite 42 base (uBlue upstream)
- KDE Plasma 6, Wayland default
- Steam, GameMode, Gamescope, MangoHud, GOverlay
- obs-vkcapture for GPU capture
- Vulkan + Mesa 32-bit (Steam/Proton compatibility)
- RPM Fusion Free + Nonfree enabled
- Flathub system remote enabled
- fastfetch as interim system info tool
- git, curl, wget, nano, htop, btop

What is not in this build:

- Custom kernel (BORE scheduler — planned for 0.2)
- NVIDIA driver (manual steps required, see below)
- `pshift` wrapper
- `phaseshift-fetch`
- PlasmaShift KDE theme
- Custom installer
- OBS Studio (install from Flathub)
- Proton-GE (install via ProtonUp-Qt from Flathub)

## Requirements

- Podman 4.x+ on a Linux host
- ~10 GB free disk for image build
- ~20 GB additional for ISO export
- For ISO: `--privileged` container access (root or rootful podman)

## Build the image

```bash
git clone https://github.com/phaseshift-linux/phaseshift
cd phaseshift
chmod +x build.sh

# Build container image only
./build.sh

# Build image + generate bootable ISO
./build.sh --iso
```

The ISO will be written to `output/bootiso/install.iso`.

## Test in a VM (recommended before bare metal)

```bash
# After ./build.sh --iso
qemu-system-x86_64 \
  -enable-kvm \
  -m 4096 \
  -cpu host \
  -smp 2 \
  -vga virtio \
  -drive file=output/bootiso/install.iso,format=raw,if=ide \
  -boot d
```

Or use GNOME Boxes / virt-manager and point to the ISO.

## Write to USB (bare metal)

```bash
# Replace /dev/sdX with your USB device — double check with lsblk
sudo dd if=output/bootiso/install.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

## After boot — recommended first steps

```bash
# Update system
rpm-ostree upgrade

# Install OBS Studio
flatpak install flathub com.obsproject.Studio

# Install ProtonUp-Qt (for Proton-GE)
flatpak install flathub net.davidotek.pupgui2

# Install Bottles (optional, for non-Steam Windows apps)
flatpak install flathub com.usebottles.bottles
```

## NVIDIA support

NVIDIA is not configured automatically in 0.1. After installing:

```bash
# Enable NVIDIA open kernel module
rpm-ostree install akmod-nvidia xorg-x11-drv-nvidia

# For Wayland + GBM backend
rpm-ostree kargs \
  --append=nvidia-drm.modeset=1 \
  --append=nvidia-drm.fbdev=1

# Reboot into the new deployment
systemctl reboot
```

Turing (RTX 20xx) and newer: use `akmod-nvidia` (open module).
Maxwell / Pascal / Volta: `akmod-nvidia` also works but open module is not available — closed module used automatically.

RPM Fusion nonfree is already enabled in the image.

## Switching back

rpm-ostree keeps previous deployments. If something breaks:

```bash
# List deployments
rpm-ostree status

# Roll back to previous
rpm-ostree rollback
```

## Repository layout

```
phaseshift/
├── Containerfile     # Image definition
├── build.sh          # Build + ISO export helper
├── image-info.md     # Components, limitations, roadmap
├── README.md
└── system/
    └── motd          # /etc/motd content
```

## Roadmap

| Version | Target |
|---------|--------|
| 0.1 | Boot, KDE, gaming stack — this build |
| 0.2 | BORE kernel via COPR, `pshift`, `phaseshift-fetch`, PlasmaShift theme |
| 0.3 | NVIDIA stream variant, image signing, CI builds |
| 1.0 | Stable, signed, documented |

## Contributing

Issues and pull requests welcome.
This is early stage — anything helps.

## License

GPL-2.0 for PhaseShift-authored files.
Upstream packages retain their own licenses.
