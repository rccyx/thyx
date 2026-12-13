#!/usr/bin/env python3
"""Run only in disposable distro containers."""

import os
import platform
import pwd
import shutil
import subprocess
from pathlib import Path

_ROOT = Path("/usr/local/share/osyx/thyx")
_CLI = Path("/usr/local/bin/thyx")
_THEME = Path("/usr/share/sddm/themes/thyx")
_FONTS = Path("/etc/fonts/conf.d/50-thyx.conf")
_SDDM = Path("/etc/sddm.conf")


def main() -> None:
    distro = platform.freedesktop_os_release()["ID"]
    expected = os.environ.get("EXPECT_ID")
    if expected and distro != expected:
        raise RuntimeError(f"Expected {expected}, got {distro}")
    if (
        shutil.which("apt-get")
        and Path("/proc/1/comm").read_text().strip() != "systemd"
    ):
        policy = Path("/usr/sbin/policy-rc.d")
        policy.write_text("#!/bin/sh\nexit 101\n")
        policy.chmod(0o755)

    _install()
    if distro == "gentoo" and any(Path("/etc/portage/package.use").glob("thyx-*")):
        raise RuntimeError("Temporary Gentoo USE settings survived installation")
    _switch_as_user()
    _install()
    _verify_picker()
    if _FONTS.readlink() != _ROOT / "fonts.conf":
        raise RuntimeError("Invalid Fontconfig registration after reinstall")
    for font in Path("fonts").glob("*.ttf"):
        if (_ROOT / font).read_bytes() != font.read_bytes():
            raise RuntimeError(f"Missing bundled font {font}")
    if os.environ.get("LOAD_GREETER") == "true":
        _load_greeter()
    _uninstall()
    _reuse_fonts()


def _install() -> None:
    user = pwd.getpwnam("nobody")
    env = dict(os.environ, SUDO_UID=str(user.pw_uid), SUDO_GID=str(user.pw_gid))
    subprocess.run(
        [
            "uv",
            "run",
            "--isolated",
            "--locked",
            "--no-dev",
            "--python",
            "/usr/bin/python3",
            "python",
            "-m",
            "thyx",
            "install",
            "--yes",
        ],
        env=env,
        check=True,
    )
    if _THEME.readlink() != _ROOT:
        raise RuntimeError(f"Wrong theme link at {_THEME}")
    for name in ("metadata.desktop", "src/Main.qml"):
        if not (_THEME / name).is_file():
            raise RuntimeError(f"Missing {name}")
    if "Current=thyx" not in _SDDM.read_text().splitlines():
        raise RuntimeError("Thyx isn't selected")


def _switch_as_user() -> None:
    user = pwd.getpwnam("nobody")
    custom = _ROOT / "presets/custom.conf"
    shutil.copyfile(_ROOT / "presets/malachite.conf", custom)
    os.chown(custom, user.pw_uid, user.pw_gid)
    subprocess.run(
        [_CLI, "pick", "CUSTOM"],
        user=user.pw_uid,
        group=user.pw_gid,
        check=True,
    )


def _verify_picker() -> None:
    if _CLI.readlink() != _ROOT / "bin/thyx":
        raise RuntimeError("THYX command points outside the installation")
    metadata = _ROOT / "metadata.desktop"
    if metadata.readlink() != Path("selection/metadata.desktop"):
        raise RuntimeError("Metadata points outside THYX's selection directory")
    config = metadata.read_text(encoding="utf-8")
    if "ConfigFile=presets/custom.conf" not in config.splitlines():
        raise RuntimeError("Reinstall lost the selected preset")
    if not (_ROOT / "presets/custom.conf").is_file():
        raise RuntimeError("Reinstall lost the custom preset")
    unavailable = subprocess.run(
        [_CLI, "pick", "../unknown"], capture_output=True, text=True
    )
    if (
        unavailable.returncode != 1
        or metadata.read_text(encoding="utf-8") != config
    ):
        raise RuntimeError("An invalid preset changed the selection")


def _uninstall() -> None:
    subprocess.run([_CLI, "uninstall", "--yes"], check=True)
    for path in (_CLI, _THEME, _ROOT, _FONTS):
        if os.path.lexists(path):
            raise RuntimeError(f"Uninstall left {path}")
    if _SDDM.exists() and "Current=thyx" in _SDDM.read_text().splitlines():
        raise RuntimeError("Thyx is still selected")


def _reuse_fonts() -> None:
    config = "[Theme]\nCurrent=breeze\n"
    _SDDM.write_text(config)
    fonts = _ROOT.parent / "fonts"
    shutil.copytree("fonts", fonts)
    registration = _FONTS.with_name("50-osyx.conf")
    contents = f"<fontconfig><dir>{fonts}</dir></fontconfig>\n"
    with registration.open("x") as file:
        file.write(contents)

    _install()
    if (_ROOT / "fonts").exists() or os.path.lexists(_FONTS):
        raise RuntimeError("Existing OSYX fonts should be reused")
    _uninstall()
    if _SDDM.read_text() != config:
        raise RuntimeError("Previous SDDM selection wasn't restored")
    if registration.read_text() != contents:
        raise RuntimeError("OSYX registration changed")
    for font in Path("fonts").iterdir():
        if (fonts / font.name).read_bytes() != font.read_bytes():
            raise RuntimeError(f"OSYX font changed: {font}")


def _load_greeter() -> None:
    env = dict(
        os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software"
    )
    with subprocess.Popen(
        [_CLI, "preview"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    ) as greeter:
        try:
            log, _ = greeter.communicate(timeout=8)
            raise RuntimeError(f"Greeter exited early\n{log}")
        except subprocess.TimeoutExpired:
            greeter.kill()
            log, _ = greeter.communicate()
    print(log)
    if (
        "presets/custom.conf" not in log
        or "src/Main.qml" not in log
        or ".qml:" in log
        or "fallback theme" in log.lower()
    ):
        raise RuntimeError("Failed to load Thyx")


if __name__ == "__main__":
    main()
