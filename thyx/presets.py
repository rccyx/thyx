import errno
import os
import re
import shutil
import stat
from configparser import ConfigParser, Error
from dataclasses import dataclass
from pathlib import Path

from . import metadata

__all__ = ["Preset", "catalog", "preserve_custom", "select"]


@dataclass(frozen=True, slots=True)
class Preset:
    name: str
    colors: tuple[str, ...]


_SWATCHES = (
    "DropdownBackgroundColor",
    "LoginButtonBackgroundColor",
    "InputFieldBackgroundColor",
    "TimeTextColor",
    "DateTextColor",
    "HoverLoginButtonBackgroundColor",
    "InputFieldTextColor",
    "EnvironmentButtonTextColor",
)


def catalog(root: Path) -> list[Preset]:
    presets: list[Preset] = []
    for path in sorted((root / "presets").glob("*.conf")):
        if path.is_symlink() or not path.is_file() or not path.stem.isprintable():
            continue
        config = ConfigParser(interpolation=None)
        try:
            with path.open(encoding="utf-8") as stream:
                config.read_file(stream)
        except (Error, UnicodeError, FileNotFoundError, PermissionError):
            continue
        if "General" not in config:
            continue
        colors = tuple(
            "#" + color[-6:].upper()
            for key in _SWATCHES
            if (color := config["General"].get(key, "").strip('"'))
            and re.fullmatch(r"#(?:[0-9a-fA-F]{2})?[0-9a-fA-F]{6}", color)
        )
        presets.append(Preset(path.stem, tuple(dict.fromkeys(colors, 0))))
    return presets


def select(root: Path, name: str) -> str:
    name = _match(catalog(root), name)
    metadata.select(root, name)
    return name


def preserve_custom(previous: Path, destination: Path) -> None:
    if not previous.exists():
        return
    # open by directory descriptor so root never follows editor-owned symlinks.
    directory = os.open(previous, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name in os.listdir(directory):
            target = destination / name
            if target.suffix == ".conf" and not target.exists():
                _copy_regular(directory, target)
    finally:
        os.close(directory)


def _match(presets: list[Preset], name: str) -> str:
    folded = name.casefold()
    matches = [
        preset.name for preset in presets if preset.name.casefold() == folded
    ]
    if name in matches:
        return name
    if len(matches) == 1:
        return matches[0]
    if matches:
        raise ValueError(f"Ambiguous preset {name!r}: {', '.join(matches)}")
    raise ValueError(f"Preset {name!r} is missing or invalid")


def _copy_regular(directory: int, target: Path) -> None:
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        descriptor = os.open(target.name, flags, dir_fd=directory)
    except OSError as error:
        if error.errno not in (errno.ELOOP, errno.ENOENT):
            raise
        return
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        return
    with os.fdopen(descriptor, "rb") as source, target.open("xb") as output:
        shutil.copyfileobj(source, output)
