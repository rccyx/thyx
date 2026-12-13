import os
import re
import stat
from configparser import ConfigParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Optional

__all__ = ["current", "prepare", "select", "validate"]

_FILE = "metadata.desktop"
_WRITABLE = Path("selection") / _FILE
_CONFIG = re.compile(r"presets/([^/]+)\.conf")


def validate(root: Path) -> str:
    name = _parse((root / _FILE).read_text(encoding="utf-8"))
    for path in (root / "src/Main.qml", root / "presets" / f"{name}.conf"):
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}")
    return name


def current(root: Path) -> str:
    return _parse((root / _FILE).read_text(encoding="utf-8"))


def select(root: Path, name: str) -> None:
    entry = root / _FILE
    if not entry.is_symlink() or entry.readlink() != _WRITABLE:
        raise ValueError("Reinstall THYX to set up user-writable metadata")
    path = root / _WRITABLE
    contents = _with_preset(path.read_text(encoding="utf-8"), name)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as stream:
        staged = Path(stream.name)
        try:
            stream.write(contents)
            stream.flush()
            staged.chmod(0o644)
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def prepare(stage: Path, previous: Path) -> None:
    original = stage / _FILE
    contents = original.read_text(encoding="utf-8")
    previous_config = _previous_config(previous)
    if (
        previous_config
        and (stage / "presets" / f"{previous_config}.conf").is_file()
    ):
        contents = _with_preset(contents, previous_config)
    writable = stage / _WRITABLE
    writable.parent.mkdir()
    writable.write_text(contents, encoding="utf-8")
    original.unlink()
    original.symlink_to(_WRITABLE)


def _parse(contents: str) -> str:
    metadata = ConfigParser(interpolation=None)
    metadata.read_string(contents)
    section = "SddmGreeterTheme"
    if metadata.get(section, "Theme-Id", fallback="") != "thyx":
        raise ValueError("Expected THYX metadata")
    if metadata.get(section, "MainScript", fallback="") != "src/Main.qml":
        raise ValueError("THYX MainScript must be src/Main.qml")
    match = _CONFIG.fullmatch(metadata.get(section, "ConfigFile", fallback=""))
    if match is None:
        raise ValueError("THYX ConfigFile must point to a .conf file in presets/")
    return match[1]


def _with_preset(contents: str, name: str) -> str:
    _parse(contents)
    return re.sub(
        r"(?im)^[ \t]*ConfigFile[ \t]*=.*$",
        f"ConfigFile=presets/{name}.conf".replace("\\", "\\\\"),
        contents,
        count=1,
    )


def _previous_config(root: Path) -> Optional[str]:
    path = root / _FILE
    if path.is_symlink() and path.readlink() == _WRITABLE:
        path = root / _WRITABLE
    if not path.exists():
        return None
    # root must never follow links supplied by an editor of the selection.
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        raise ValueError(f"Expected a regular metadata file at {path}")
    with os.fdopen(descriptor, encoding="utf-8") as stream:
        contents = stream.read()
    if re.search(r"(?m)^ConfigFile=selection/current\.conf$", contents):
        selector = root / "selection/current.conf"
        if selector.is_symlink():
            choice = _CONFIG.fullmatch(
                str(selector.readlink()).removeprefix("../")
            )
            if choice is not None:
                return choice[1]
        return None
    return _parse(contents)
