#!/usr/bin/env python3
"""
phaseshift-fetch — system information tool for PhaseShift Linux
Part of the PhaseShift Linux project.
https://github.com/phaseshift-linux/phaseshift

No external dependencies. Falls back to 'unknown' gracefully.
"""

import os
import platform
import subprocess
import shutil
from pathlib import Path


LOGO = [
    " ____  __              _____ __    _ ______ ",
    "/ __ \\/ /_  ____ ____/ ___// /_  (_) __/ /_",
    "/ /_/ / __ \\/ __ `/ _ \\__ \\/ __ \\/ / /_/ __/",
    "/ ____/ / / / /_/ /  __/__/ / / / / / __/ /_ ",
    "/_/   /_/ /_/\\__,_/\\___/____/_/ /_/_/_/  \\__/ ",
    "",
    "        PhaseShift Linux",
    "        Reality is just a suggestion.",
]

# Violet accent for supported terminals
VIOLET = "\033[38;5;135m"
CYAN   = "\033[38;5;87m"
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"


def color_supported() -> bool:
    term = os.environ.get("TERM", "")
    no_color = os.environ.get("NO_COLOR", "")
    return (
        os.isatty(1)
        and "dumb" not in term
        and not no_color
    )


def run(cmd: list[str]) -> str:
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3,
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except Exception:
        return ""


def read_file(path: str) -> str:
    try:
        return Path(path).read_text().strip()
    except Exception:
        return ""


def get_os() -> str:
    # Try os-release first
    for line in read_file("/etc/os-release").splitlines():
        if line.startswith("PRETTY_NAME="):
            return line.split("=", 1)[1].strip('"')
    return platform.system() or "unknown"


def get_kernel() -> str:
    return platform.release() or "unknown"


def get_uptime() -> str:
    raw = read_file("/proc/uptime")
    if not raw:
        return "unknown"
    try:
        total_seconds = int(float(raw.split()[0]))
        days    = total_seconds // 86400
        hours   = (total_seconds % 86400) // 3600
        minutes = (total_seconds % 3600) // 60
        parts = []
        if days:    parts.append(f"{days}d")
        if hours:   parts.append(f"{hours}h")
        if minutes: parts.append(f"{minutes}m")
        return " ".join(parts) if parts else "< 1m"
    except Exception:
        return "unknown"


def get_shell() -> str:
    shell_path = os.environ.get("SHELL", "")
    if shell_path:
        name = Path(shell_path).name
        # Try to get version
        version = run([shell_path, "--version"])
        if version:
            first_line = version.splitlines()[0]
            # Extract version token (e.g. "5.9")
            for token in first_line.split():
                if token[0].isdigit():
                    return f"{name} {token.rstrip(',')}"
        return name
    return "unknown"


def get_session() -> str:
    session_type = os.environ.get("XDG_SESSION_TYPE", "")
    wayland      = os.environ.get("WAYLAND_DISPLAY", "")
    display      = os.environ.get("DISPLAY", "")
    if session_type:
        return session_type.capitalize()
    if wayland:
        return "Wayland"
    if display:
        return "X11"
    return "unknown"


def get_de() -> str:
    de = os.environ.get("XDG_CURRENT_DESKTOP", "")
    return de or os.environ.get("DESKTOP_SESSION", "unknown")


def get_wm() -> str:
    # Common WM process names in priority order
    candidates = [
        "kwin_wayland", "kwin_x11",
        "sway", "hyprland", "mutter",
        "openbox", "i3", "xfwm4",
    ]
    for name in candidates:
        if run(["pgrep", "-x", name]):
            return name
    # Fallback: WAYLAND_DISPLAY implies a compositor is running
    if os.environ.get("WAYLAND_DISPLAY"):
        return "wayland compositor"
    return "unknown"


def get_cpu() -> str:
    for line in read_file("/proc/cpuinfo").splitlines():
        if line.startswith("model name"):
            name = line.split(":", 1)[1].strip()
            # Trim common boilerplate
            for drop in ["(R)", "(TM)", "CPU", "Processor"]:
                name = name.replace(drop, "")
            return " ".join(name.split())
    return "unknown"


def get_gpu() -> str:
    # Try lspci
    lspci_out = run(["lspci"])
    if lspci_out:
        gpus = []
        for line in lspci_out.splitlines():
            low = line.lower()
            if any(k in low for k in ["vga", "3d controller", "display controller"]):
                # Strip PCI address prefix
                desc = line.split(":", 2)[-1].strip()
                # Drop long bracketed suffixes like [Device 1234]
                if "[" in desc:
                    desc = desc[:desc.index("[")].strip()
                gpus.append(desc)
        if gpus:
            return gpus[0] if len(gpus) == 1 else f"{gpus[0]} + {len(gpus)-1} more"
    return "unknown"


def get_ram() -> str:
    for line in read_file("/proc/meminfo").splitlines():
        if line.startswith("MemTotal:"):
            try:
                kb = int(line.split()[1])
                gib = kb / (1024 ** 2)
                return f"{gib:.1f} GiB"
            except Exception:
                pass
    return "unknown"


def get_ram_used() -> str:
    info = {}
    for line in read_file("/proc/meminfo").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            info[parts[0].rstrip(":")] = int(parts[1])
    try:
        total     = info["MemTotal"]
        available = info["MemAvailable"]
        used      = total - available
        used_gib  = used  / (1024 ** 2)
        total_gib = total / (1024 ** 2)
        return f"{used_gib:.1f} / {total_gib:.1f} GiB"
    except Exception:
        return "unknown"


def get_packages() -> str:
    counts = []
    if shutil.which("rpm"):
        n = run(["rpm", "-qa", "--quiet"])
        if n:
            counts.append(f"{len(n.splitlines())} (rpm)")
    if shutil.which("flatpak"):
        n = run(["flatpak", "list", "--app"])
        if n:
            counts.append(f"{len(n.splitlines())} (flatpak)")
    return ", ".join(counts) if counts else "unknown"


def get_pipewire() -> str:
    if run(["pgrep", "-x", "pipewire"]):
        # Try to get version
        pw_ver = run(["pipewire", "--version"])
        if pw_ver:
            for line in pw_ver.splitlines():
                if "Compiled" not in line and line.strip():
                    ver = line.strip().split()[-1]
                    return f"active ({ver})"
        return "active"
    return "inactive"


def get_gaming_mode() -> str:
    # Check gamemoded
    if run(["pgrep", "-x", "gamemoded"]):
        return "Warp Mode active"
    if shutil.which("gamemoded"):
        return "available (inactive)"
    return "not installed"


def collect_info() -> list[tuple[str, str]]:
    return [
        ("OS",          get_os()),
        ("Kernel",      get_kernel()),
        ("Uptime",      get_uptime()),
        ("Shell",       get_shell()),
        ("Session",     get_session()),
        ("DE",          get_de()),
        ("WM",          get_wm()),
        ("CPU",         get_cpu()),
        ("GPU",         get_gpu()),
        ("RAM",         get_ram_used()),
        ("Packages",    get_packages()),
        ("PipeWire",    get_pipewire()),
        ("Gaming Mode", get_gaming_mode()),
    ]


def render(use_color: bool) -> None:
    info = collect_info()

    if use_color:
        logo_lines = [f"{VIOLET}{line}{RESET}" for line in LOGO]
    else:
        logo_lines = list(LOGO)

    # Pad logo to info height
    logo_width = max(len(line) for line in LOGO)
    while len(logo_lines) < len(info) + 1:  # +1 for blank separator
        logo_lines.append("")

    # Build info lines
    info_lines = [""]  # blank line aligns with logo bottom padding
    for key, value in info:
        if use_color:
            info_lines.append(
                f"  {BOLD}{CYAN}{key:<13}{RESET}  {value}"
            )
        else:
            info_lines.append(f"  {key:<13}  {value}")

    # Slogan at end
    if use_color:
        info_lines.append("")
        info_lines.append(f"  {DIM}Reality is just a suggestion.{RESET}")
    else:
        info_lines.append("")
        info_lines.append("  Reality is just a suggestion.")

    # Print side by side
    total_lines = max(len(logo_lines), len(info_lines))
    for i in range(total_lines):
        logo_part = logo_lines[i] if i < len(logo_lines) else ""
        info_part = info_lines[i] if i < len(info_lines) else ""
        # Pad logo column to consistent width (strip color codes for width calc)
        visible_len = len(LOGO[i]) if i < len(LOGO) else 0
        padding = " " * (logo_width - visible_len)
        print(f"{logo_part}{padding}{info_part}")

    print()


def main() -> None:
    render(use_color=color_supported())


if __name__ == "__main__":
    main()
