import platform
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

from .. import console

__all__ = ["greeter", "install"]

_Command = tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _PackageManager:
    packages: tuple[str, ...]
    query: _Command
    install: _Command
    refresh: _Command = ()


_COMMON = ("sddm", "fontconfig")
_QT6 = (
    "qt6-qtdeclarative",
    "qt6-qtmultimedia",
    "qt6-qt5compat",
    "qt6-qtsvg",
)
_DEB = (
    *_COMMON,
    "libqt6svg6",
    "qml6-module-qtquick",
    "qml6-module-qtquick-window",
    "qml6-module-qtquick-controls",
    "qml6-module-qtquick-layouts",
    "qml6-module-qtmultimedia",
    "qml6-module-qt5compat-graphicaleffects",
)
_MANAGERS = {
    "apt-get": _PackageManager(
        packages=_DEB,
        query=("dpkg-query", "-W", "-f=${db:Status-Status}"),
        install=("apt-get", "install", "-y", "--no-install-recommends"),
        refresh=("apt-get", "update"),
    ),
    "apk": _PackageManager(
        packages=(*_COMMON, *_QT6),
        query=("apk", "info", "-e"),
        install=("apk", "add", "--no-cache"),
    ),
    "dnf": _PackageManager(
        packages=(*_COMMON, *_QT6),
        query=("rpm", "-q"),
        install=("dnf", "-y", "install"),
    ),
    "pacman": _PackageManager(
        packages=(
            *_COMMON,
            "qt6-declarative",
            "qt6-multimedia",
            "qt6-multimedia-ffmpeg",
            "qt6-5compat",
            "qt6-svg",
        ),
        query=("pacman", "-Q"),
        install=("pacman", "-Syu", "--noconfirm", "--needed"),
    ),
    "zypper": _PackageManager(
        packages=(
            "sddm-qt6",
            "fontconfig",
            "qtdeclarative-imports-provides-qt6",
            "qt6-multimedia",
            "qt6-qt5compat-imports",
            "libQt6Svg6",
        ),
        query=("rpm", "-q", "--whatprovides"),
        install=("zypper", "--non-interactive", "install", "--no-recommends"),
        refresh=("zypper", "--non-interactive", "refresh"),
    ),
    "emerge": _PackageManager(
        packages=(
            "x11-misc/sddm",
            "media-libs/fontconfig",
            "dev-qt/qtdeclarative",
            "dev-qt/qtmultimedia",
            "dev-qt/qt5compat",
            "dev-qt/qtsvg",
        ),
        query=("portageq", "has_version", "/"),
        install=("emerge", "--oneshot", "--noreplace"),
    ),
}
_DISTROS = {
    "alpine": "apk",
    "arch": "pacman",
    "debian": "apt-get",
    "fedora": "dnf",
    "gentoo": "emerge",
    "linuxmint": "apt-get",
    "opensuse-tumbleweed": "zypper",
    "pop": "apt-get",
    "ubuntu": "apt-get",
    "zorin": "apt-get",
}
_UBUNTU = {
    "jammy": "22.04",
    "noble": "24.04",
    "resolute": "26.04",
}
_APT_RELEASES = {
    "ubuntu": frozenset(_UBUNTU.values()),
    "linuxmint": frozenset(("21", "22")),
    "pop": frozenset(("22.04",)),
    "zorin": frozenset(("17", "18")),
}
_GENTOO_USE = (
    "x11-misc/sddm X elogind",
    "x11-libs/libxkbcommon X",
    "media-libs/libglvnd X",
    "sys-auth/pambase elogind",
    "sys-libs/zlib minizip",
    "dev-qt/qtmultimedia qml ffmpeg X",
    "dev-qt/qt5compat qml",
)


def greeter() -> str:
    binary = shutil.which("sddm-greeter-qt6") or shutil.which("sddm-greeter")
    if binary is None:
        raise FileNotFoundError("Install the SDDM greeter and add it to PATH")
    return binary


def install() -> None:
    release = platform.freedesktop_os_release()
    distro = _resolve_id(release)
    name = _manager(distro)
    manager = _MANAGERS[name]
    packages = (
        _debian_packages(release, distro)
        if name == "apt-get"
        else manager.packages
    )
    missing = [package for package in packages if not _installed(manager, package)]

    if missing:
        console.phase(f"Install missing packages with {name}")

        if manager.refresh:
            subprocess.run(manager.refresh, check=True)

        command = (*manager.install, *missing)

        if name == "emerge":
            _emerge(command)
        else:
            subprocess.run(command, check=True)

        for package in missing:
            if not _installed(manager, package):
                raise ValueError(f"{name} did not install {package}")

    greeter()


def _resolve_id(release: dict[str, str]) -> str:
    distro = release.get("ID", "")

    if distro in _DISTROS or distro == "nixos":
        return distro

    for candidate in release.get("ID_LIKE", "").split():
        if candidate in _DISTROS or candidate == "nixos":
            return candidate

    return distro


def _manager(distro: str) -> str:
    if distro == "nixos":
        raise ValueError("Use the Thyx NixOS module")

    known = _DISTROS.get(distro)

    if known is not None:
        if shutil.which(known) is None:
            raise FileNotFoundError(f"{known} missing from PATH on {distro}")
        return known

    for name in _MANAGERS:
        if name != "apt-get" and shutil.which(name) is not None:
            return name

    raise ValueError(f"Unsupported Linux distribution {distro}")


def _debian_packages(release: dict[str, str], distro: str) -> tuple[str, ...]:
    if distro == "debian":
        return _debian_release_packages(release)

    if distro not in _APT_RELEASES:
        return _DEB

    return _apt_release_packages(release, distro)


def _debian_release_packages(release: dict[str, str]) -> tuple[str, ...]:
    codename = release.get("VERSION_CODENAME", "")
    debian_codename = release.get("DEBIAN_CODENAME", "")
    effective_codename = codename or debian_codename
    major = release.get("VERSION_ID", "").partition(".")[0]

    if effective_codename in ("trixie", "forky", "sid"):
        return (*_DEB, "qt6-svg-plugins")

    if effective_codename == "bookworm" or major == "12":
        return _DEB

    if debian_codename:
        return (
            _DEB if debian_codename == "bookworm" else (*_DEB, "qt6-svg-plugins")
        )

    return _DEB


def _apt_release_packages(release: dict[str, str], distro: str) -> tuple[str, ...]:
    version = release.get("VERSION_ID", "")
    codename = release.get("VERSION_CODENAME", "")
    major = version.partition(".")[0]

    release_id = _UBUNTU.get(codename, version) if distro == "ubuntu" else version

    if distro in ("linuxmint", "zorin"):
        release_id = major

    if release_id not in _APT_RELEASES[distro]:
        raise ValueError(
            f"Unsupported {distro} release {version or codename or '(unknown)'}"
        )

    if distro == "ubuntu" and release_id == "26.04":
        return (*_DEB, "qt6-svg-plugins")

    return _DEB


def _installed(manager: _PackageManager, package: str) -> bool:
    probe = subprocess.run(
        [*manager.query, package], capture_output=True, text=True
    )

    if probe.returncode == 1:
        return False

    try:
        probe.check_returncode()
    except subprocess.CalledProcessError as error:
        detail = probe.stderr.strip() or str(error)
        raise OSError(
            f"Cannot query {package} with {manager.query[0]}: {detail}"
        ) from error

    return manager.query[0] != "dpkg-query" or probe.stdout.strip() == "installed"


def _emerge(command: _Command) -> None:
    if not Path("/var/db/repos/gentoo").is_dir():
        raise FileNotFoundError("Gentoo Portage tree missing. Run emerge --sync")

    directory = Path("/etc/portage/package.use")
    directory.mkdir(parents=True, exist_ok=True)

    with NamedTemporaryFile(dir=directory, prefix="thyx-", mode="w") as flags:
        flags.write("\n".join(_GENTOO_USE) + "\n")
        flags.flush()
        subprocess.run(command, check=True)
