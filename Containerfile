ARG FEDORA_VERSION=42
FROM ghcr.io/ublue-os/kinoite-main:${FEDORA_VERSION}

LABEL org.opencontainers.image.title="PhaseShift Linux"
LABEL org.opencontainers.image.description="Gaming-focused Fedora Atomic. Wayland-first. Kinda dramatic."
LABEL org.opencontainers.image.version="0.1.0"
LABEL org.opencontainers.image.source="https://github.com/phaseshift-linux/phaseshift"

# ── Remove broken repos ──────────────────────────────────────────────────────
RUN rm -f /etc/yum.repos.d/negativo17-fedora-multimedia.repo \
          /etc/yum.repos.d/_copr_ublue-os-akmods.repo \
    && ostree container commit

# ── RPM Fusion ───────────────────────────────────────────────────────────────
RUN rpm-ostree install \
    "https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm" \
    "https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$(rpm -E %fedora).noarch.rpm" \
    && ostree container commit

# ── Gaming stack (native RPM — no 32-bit conflicts) ──────────────────────────
# Steam via Flatpak (post-install), native tools via RPM
RUN rpm-ostree install \
    gamemode \
    gamescope \
    mangohud \
    goverlay \
    && ostree container commit

# ── System utilities ─────────────────────────────────────────────────────────
RUN rpm-ostree install \
    git curl wget nano htop btop fastfetch \
    && ostree container commit

# ── Vulkan / Mesa (64-bit only, no 32-bit glibc conflict) ────────────────────
RUN rpm-ostree install \
    vulkan-loader \
    mesa-vulkan-drivers \
    && ostree container commit

# obs-vkcapture: not in RPM Fusion, deferred to 0.2 (COPR or manual)


# ── Flathub remote only (Steam installed post-boot) ─────────────────────────
RUN flatpak remote-add --if-not-exists --system flathub \
    https://dl.flathub.org/repo/flathub.flatpakrepo || true

# ── Default user ────────────────────────────────────────────────────────────
RUN useradd -m -G wheel phaseshift && \
    echo 'phaseshift:phaseshift' | chpasswd && \
    echo '%wheel ALL=(ALL) NOPASSWD: ALL' >> /etc/sudoers

# ── phaseshift-fetch ────────────────────────────────────────────────────────
COPY packages/phaseshift-fetch/phaseshift-fetch.py /usr/bin/phaseshift-fetch
RUN chmod +x /usr/bin/phaseshift-fetch && ostree container commit

# ── pshift wrapper ──────────────────────────────────────────────────────────
COPY packages/pshift/pshift /usr/bin/pshift
RUN chmod +x /usr/bin/pshift && ostree container commit

# ── phaseshift-quote ─────────────────────────────────────────────────────────
COPY system/phaseshift-quote /etc/profile.d/phaseshift-quote.sh
RUN chmod +x /etc/profile.d/phaseshift-quote.sh && ostree container commit

# ── Wallpaper ────────────────────────────────────────────────────────────────
COPY assets/wallpapers/phaseshift-default.png /usr/share/wallpapers/phaseshift-default.png
RUN ostree container commit

# ── Welcome script ──────────────────────────────────────────────────────────
COPY system/phaseshift-welcome /usr/bin/phaseshift-welcome
COPY system/phaseshift-welcome.desktop /etc/xdg/autostart/phaseshift-welcome.desktop
RUN chmod +x /usr/bin/phaseshift-welcome && ostree container commit

# ── KDE PhaseShift color theme ──────────────────────────────────────────────
COPY assets/kde-theme/PhaseShift.colors /usr/share/color-schemes/PhaseShift.colors
RUN ostree container commit

# ── KDE default wallpaper ───────────────────────────────────────────────────
RUN mkdir -p /usr/share/plasma/desktoptheme/phaseshift && \
    mkdir -p /etc/skel/.config && \
    cat > /etc/skel/.config/plasma-org.kde.plasma.desktop-appletsrc << 'KDECFG'
[Containments][1][Wallpaper][org.kde.image][General]
Image=file:///usr/share/wallpapers/phaseshift-default.png
KDECFG
RUN ostree container commit

# ── OS identity (LAST) ───────────────────────────────────────────────────────
RUN sed -i 's/^NAME=.*/NAME="PhaseShift Linux"/' /usr/lib/os-release && \
    sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="PhaseShift Linux 0.1 (Entanglement)"/' /usr/lib/os-release && \
    echo 'HOME_URL="https://github.com/phaseshift-linux/phaseshift"' >> /usr/lib/os-release

# ── MOTD ─────────────────────────────────────────────────────────────────────
COPY system/motd /etc/motd

RUN ostree container commit
