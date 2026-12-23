import os
import pwd
import shutil
import subprocess
import sys
import sysconfig
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

from .. import console, metadata, presets
from . import dependencies, sddm

__all__ = ["ROOT", "SOURCE", "install", "uninstall"]

SOURCE = Path(__file__).resolve().parents[2]
ROOT = Path("/usr/local/share/osyx/thyx")
_COMMAND = Path("/usr/local/bin/thyx")
_THEME = Path("/usr/share/sddm/themes/thyx")
_FONTS = Path("/usr/share/fonts/osyx/thyx")
_FAMILY = "Plus Jakarta Sans"

_LAUNCHER = """#!/usr/bin/python3 -IB
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "lib")]
from thyx.__main__ import main

main(installed=True)
"""


def install() -> None:
    if sys.prefix == sys.base_prefix:
        raise ValueError("Run just i to install with the locked uv environment")

    metadata.validate(SOURCE)
    _check_root()
    dependencies.install()

    bundle = all(path.is_relative_to(_FONTS.resolve()) for path in _fonts())
    ROOT.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=ROOT.parent) as work, ExitStack() as rollback:
        stage = Path(work) / "theme"
        previous = Path(work) / "previous"

        console.phase("Stage theme")
        _stage(stage)
        _install_picker(stage)
        metadata.validate(stage)

        if ROOT.exists():
            ROOT.rename(previous)
            rollback.callback(previous.rename, ROOT)

        stage.rename(ROOT)
        rollback.callback(ROOT.rename, stage)

        console.phase("Publish theme and select it in SDDM")
        _link(_THEME, rollback)
        _link(_COMMAND, rollback)

        if bundle:
            _install_fonts(rollback)
            subprocess.run(["fc-cache", "-f", _FONTS], check=True)

            if not _fonts():
                raise ValueError(f"SDDM can't find {_FAMILY}")

        sddm.select()
        rollback.pop_all()

        if not bundle:
            _remove_fonts()

    if shutil.which("systemctl"):
        if subprocess.run(["systemctl", "enable", "sddm.service"]).returncode:
            console.warning("Couldn't enable sddm.service")

    console.success(f"Installed THYX at {ROOT}")


def uninstall() -> None:
    _check_root()
    console.phase("Restore SDDM settings and remove THYX")

    if ROOT.exists():
        sddm.restore_selection(ROOT)

    _remove_fonts()
    _unlink(_THEME)
    _unlink(_COMMAND)

    if ROOT.exists():
        shutil.rmtree(ROOT)

    console.success(f"Removed THYX from {ROOT}")


def _check_root() -> None:
    if ROOT.is_symlink():
        raise FileExistsError(f"Refusing to follow {ROOT}")

    if ROOT.exists() and not (ROOT / "metadata.desktop").is_file():
        raise FileExistsError(f"Unrecognized directory at {ROOT}")


def _target(link: Path) -> Path:
    if link == _THEME:
        return ROOT
    return ROOT / "bin/thyx"


def _link(link: Path, rollback: ExitStack) -> None:
    target = _target(link)

    if link.is_symlink() and link.readlink() == target:
        return

    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(target)
    rollback.callback(_unlink, link)


def _unlink(link: Path) -> None:
    if link.is_symlink() and link.readlink() == _target(link):
        link.unlink()


def _install_fonts(rollback: ExitStack) -> None:
    if _FONTS.is_symlink():
        raise FileExistsError(f"Refusing to follow {_FONTS}")

    fresh = not _FONTS.exists()
    _FONTS.parent.mkdir(parents=True, exist_ok=True)

    shutil.copytree(
        SOURCE / "fonts",
        _FONTS,
        copy_function=shutil.copyfile,
        dirs_exist_ok=True,
    )

    if fresh:
        rollback.callback(shutil.rmtree, _FONTS, True)


def _remove_fonts() -> None:
    if _FONTS.is_symlink() or not _FONTS.is_dir():
        return

    shutil.rmtree(_FONTS)
    subprocess.run(["fc-cache", "-f"], check=True)


def _fonts() -> set[Path]:
    query = _as_sddm(["fc-list", _FAMILY, "-f", "%{file}\\n"])
    query.check_returncode()

    return {
        Path(file).resolve()
        for file in set(query.stdout.splitlines())
        if _as_sddm(["test", "-r", file]).returncode == 0
    }


def _as_sddm(command: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        account = pwd.getpwnam("sddm")
    except KeyError as error:
        raise ValueError("The SDDM service account is missing") from error

    return subprocess.run(
        command,
        user=account.pw_uid,
        group=account.pw_gid,
        extra_groups=os.getgrouplist("sddm", account.pw_gid),
        env={"HOME": account.pw_dir, "PATH": os.defpath},
        cwd="/",
        stdout=subprocess.PIPE,
        text=True,
    )


def _stage(stage: Path) -> None:
    stage.mkdir()

    folders = ["src", "presets", "icons", "backgrounds"]

    for folder in folders:
        for source in (SOURCE / folder).rglob("*"):
            if source.is_file() and source.suffix != ".md":
                target = stage / source.relative_to(SOURCE)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)

    for name in ("metadata.desktop", "LICENSE"):
        shutil.copyfile(SOURCE / name, stage / name)

    sddm.save_selection(ROOT, stage / sddm.BACKUP)


def _install_picker(stage: Path) -> None:
    presets.preserve_custom(ROOT / "presets", stage / "presets")
    metadata.prepare(stage, ROOT)
    presets.preserve_selection(ROOT, stage)
    _install_command(stage)
    _grant_preset_access(stage)


def _install_command(stage: Path) -> None:
    shutil.copytree(
        SOURCE / "thyx",
        stage / "thyx",
        ignore=_ignore_cache,
    )

    shutil.copytree(
        sysconfig.get_path("purelib"),
        stage / "lib",
        ignore=_ignore_cache,
    )

    launcher = stage / "bin/thyx"
    launcher.parent.mkdir()
    launcher.write_text(_LAUNCHER)
    launcher.chmod(0o755)


def _ignore_cache(_directory: str, names: list[str]) -> list[str]:
    return [
        name
        for name in names
        if name == "__pycache__" or name.startswith("_virtualenv")
    ]


def _grant_preset_access(stage: Path) -> None:
    owner = int(os.environ.get("SUDO_UID", "0"))
    group = int(os.environ.get("SUDO_GID", "0"))

    selection = stage / "selection"
    os.chown(selection, owner, group)

    metadata_file = selection / "metadata.desktop"
    os.chown(metadata_file, owner, group)
    metadata_file.chmod(0o644)

    for name in ("presets", "backgrounds"):
        directory = selection / name
        directory.mkdir(parents=True, exist_ok=True)
        os.chown(directory, owner, group)
        directory.chmod(0o755)

        for path in directory.iterdir():
            if path.is_file() and not path.is_symlink():
                os.chown(path, owner, group)
                path.chmod(0o644)

    directory = stage / "presets"

    for path in directory.iterdir():
        os.chown(path, owner, group)

    os.chown(directory, owner, group)
