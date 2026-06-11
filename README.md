# PhaseShift Linux

> Reality is just a suggestion.

**Don't want to build? Download the ISO directly at [phaseshiftdeveloper.org](https://phaseshiftdeveloper.org)**

---

PhaseShift Linux is a gaming-focused Linux distribution built on Fedora Atomic (Kinoite).
KDE Plasma 6, Wayland-first, immutable system, full gaming stack out of the box.

## What's included

- Fedora Kinoite 42 base — atomic updates, rollback support
- KDE Plasma 6, Wayland default
- GameMode, Gamescope, MangoHud, GOverlay
- Vulkan + Mesa drivers
- Flathub enabled — Steam, Proton-GE, Heroic, Discord and more via welcome screen
- `phaseshift-fetch` — system info tool
- `pshift` — package manager wrapper
- Custom wallpaper and terminal quotes
- First-run welcome screen with gaming tools installer

## Requirements

- A Linux machine with Podman installed
- ~10 GB free disk for image build
- ~20 GB additional for ISO export
- sudo / root access for ISO generation

## Build

```bash
git clone https://github.com/PhaseShift-Developer/phaseshift-linux
cd phaseshift-linux
chmod +x build.sh

# Build container image only
./build.sh

# Build image + bootable ISO
sudo ./build.sh --iso
```

ISO will be at `output/bootiso/install.iso`

## Test in a VM

```bash
# GNOME Boxes — open app, create new VM, point to the ISO
# or QEMU:
qemu-system-x86_64 \
  -enable-kvm -m 4096 -cpu host -smp 2 \
  -vga virtio \
  -drive file=output/bootiso/install.iso,format=raw,if=ide \
  -boot d
```

## Write to USB

```bash
# Check your USB device name first
lsblk

# Write ISO — replace /dev/sdX with your device
sudo dd if=output/bootiso/install.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

## After install

```bash
# Update system
pshift update

# Check system info
phaseshift-fetch

# Install packages
pshift install <package>
```

## NVIDIA support

```bash
# Install NVIDIA open kernel module (Turing / RTX 20xx and newer)
pshift install akmod-nvidia xorg-x11-drv-nvidia

# Enable Wayland + GBM backend
rpm-ostree kargs \
  --append=nvidia-drm.modeset=1 \
  --append=nvidia-drm.fbdev=1

systemctl reboot
```

## Rollback

```bash
pshift status
pshift rollback
```

## Roadmap

| Version | Target |
|---------|--------|
| 0.1 | Boot, KDE, gaming stack — this build |
| 0.2 | BORE kernel, PlasmaShift theme, CI builds |
| 0.3 | NVIDIA stream variant, image signing |
| 1.0 | Stable, signed, documented |

## Contributing

Issues and pull requests welcome.

## License

GPL-2.0 for PhaseShift-authored files.
Upstream packages retain their own licenses.

---

*Tux is watching. This is a feature.*
