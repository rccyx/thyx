import os
import re
import stat
from configparser import ConfigParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Optional

__all__ = ["current", "prepare", "select", "select_user", "validate"]

_FILE = "metadata.desktop"
_WRITABLE = Path("selection") / _FILE
_CONFIG = re.compile(r"(?:presets|selection/presets)/([^/\\]+)\.conf")


def validate(root: Path) -> str:
    reference = _reference((root / _FILE).read_text(encoding="utf-8"))

    for path in (root / "src/Main.qml", root / reference):
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}")

    return Path(reference).stem


def current(root: Path) -> str:
    return Path(_reference((root / _FILE).read_text(encoding="utf-8"))).stem


def select(root: Path, name: str) -> None:
    _select(root, f"presets/{name}.conf")


def select_user(root: Path, name: str) -> None:
    _select(root, f"selection/presets/{name}.conf")


def _select(root: Path, reference: str) -> None:
    entry = root / _FILE

    if not entry.is_symlink() or entry.readlink() != _WRITABLE:
        raise ValueError("Reinstall THYX to set up user-writable metadata")

    path = root / _WRITABLE
    contents = _with_preset(path.read_text(encoding="utf-8"), reference)

    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        delete=False,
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
    previous_reference = _previous_reference(previous)

    if previous_reference is not None:
        name = Path(previous_reference).stem

        if (stage / "presets" / f"{name}.conf").is_file():
            contents = _with_preset(contents, f"presets/{name}.conf")

    writable = stage / _WRITABLE
    writable.parent.mkdir()
    writable.write_text(contents, encoding="utf-8")
    writable.chmod(0o644)

    original.unlink()
    original.symlink_to(_WRITABLE)


def _reference(contents: str) -> str:
    metadata = ConfigParser(interpolation=None)
    metadata.read_string(contents)

    section = "SddmGreeterTheme"

    if metadata.get(section, "Theme-Id", fallback="") != "thyx":
        raise ValueError("Expected THYX metadata")

    if metadata.get(section, "MainScript", fallback="") != "src/Main.qml":
        raise ValueError("THYX MainScript must be src/Main.qml")

    value = metadata.get(section, "ConfigFile", fallback="")

    if _CONFIG.fullmatch(value) is None:
        raise ValueError(
            "THYX ConfigFile must point to a .conf file in "
            "presets/ or selection/presets/"
        )

    return value


def _with_preset(contents: str, reference: str) -> str:
    _reference(contents)

    if not reference.isprintable() or _CONFIG.fullmatch(reference) is None:
        raise ValueError(f"Invalid preset reference: {reference!r}")

    return re.sub(
        r"(?im)^[ \t]*ConfigFile[ \t]*=.*$",
        f"ConfigFile={reference}",
        contents,
        count=1,
    )


def _previous_reference(root: Path) -> Optional[str]:
    path = root / _FILE

    if path.is_symlink() and path.readlink() == _WRITABLE:
        path = root / _WRITABLE

    if not path.exists():
        return None

    descriptor = os.open(
        path,
        os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
    )

    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        raise ValueError(f"Expected a regular metadata file at {path}")

    with os.fdopen(descriptor, encoding="utf-8") as stream:
        contents = stream.read()

    settings = ConfigParser(interpolation=None)
    settings.read_string(contents)

    section = "SddmGreeterTheme"
    value = settings.get(section, "ConfigFile", fallback="")

    if value == "selection/current.conf":
        selector = root / "selection/current.conf"

        if selector.is_symlink():
            candidate = str(selector.readlink()).removeprefix("../")

            if _CONFIG.fullmatch(candidate):
                return candidate

        return None

    return _reference(contents)
