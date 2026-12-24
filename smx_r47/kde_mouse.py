"""KDE Plasma (Wayland / libinput) sistem fare ayarları yönetimi."""

from __future__ import annotations

import shutil
import subprocess


def is_available() -> bool:
    return shutil.which("kreadconfig6") is not None and shutil.which("kwriteconfig6") is not None


def get_pointer_speed() -> float:
    """kcminputrc [Mouse] XLbInptPointerAcceleration (-1.0..1.0)."""
    if not is_available():
        return 0.0
    try:
        res = subprocess.run(
            ["kreadconfig6", "--file", "kcminputrc", "--group", "Mouse", "--key", "XLbInptPointerAcceleration"],
            capture_output=True,
            text=True,
            check=False,
            timeout=2,
        )
    except subprocess.TimeoutExpired:
        return 0.0
    txt = res.stdout.strip()
    try:
        return max(-1.0, min(1.0, float(txt))) if txt else 0.0
    except ValueError:
        return 0.0


def set_pointer_speed(value: float) -> None:
    if not is_available():
        raise RuntimeError("kwriteconfig6 bulunamadı.")
    v = max(-1.0, min(1.0, float(value)))
    subprocess.run(
        [
            "kwriteconfig6", "--file", "kcminputrc", "--group", "Mouse",
            "--key", "XLbInptPointerAcceleration", f"{v:.2f}",
        ],
        check=True,
        timeout=2,
    )
    _reconfigure_kwin()


def get_scroll_factor() -> float:
    """kcminputrc [Mouse] ScrollFactor (0.2..5.0)."""
    if not is_available():
        return 1.0
    try:
        res = subprocess.run(
            ["kreadconfig6", "--file", "kcminputrc", "--group", "Mouse", "--key", "ScrollFactor"],
            capture_output=True,
            text=True,
            check=False,
            timeout=2,
        )
    except subprocess.TimeoutExpired:
        return 1.0
    txt = res.stdout.strip()
    try:
        return max(0.2, min(5.0, float(txt))) if txt else 1.0
    except ValueError:
        return 1.0


def set_scroll_factor(value: float) -> None:
    if not is_available():
        raise RuntimeError("kwriteconfig6 bulunamadı.")
    v = max(0.2, min(5.0, float(value)))
    subprocess.run(
        [
            "kwriteconfig6", "--file", "kcminputrc", "--group", "Mouse",
            "--key", "ScrollFactor", f"{v:.2f}",
        ],
        check=True,
        timeout=2,
    )
    _reconfigure_kwin()


def _reconfigure_kwin() -> None:
    if shutil.which("qdbus6"):
        try:
            subprocess.run(
                ["qdbus6", "org.kde.KWin", "/KWin", "reconfigure"],
                capture_output=True,
                check=False,
                timeout=2,
            )
        except subprocess.TimeoutExpired:
            pass


def open_kde_mouse_settings() -> None:
    if shutil.which("kcmshell6"):
        subprocess.Popen(["kcmshell6", "kcm_mouse"])
