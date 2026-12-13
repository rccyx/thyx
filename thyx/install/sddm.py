import re
import shutil
from configparser import ConfigParser
from pathlib import Path
from tempfile import NamedTemporaryFile

__all__ = ["BACKUP", "restore_selection", "save_selection", "select"]

_SDDM = Path("/etc/sddm.conf")
BACKUP = "sddm.conf.backup"


def select() -> None:
    config = _SDDM.read_text() if _SDDM.exists() else ""
    _write_config(_select(config))


def save_selection(root: Path, saved: Path) -> None:
    if not _SDDM.exists():
        return
    previous = root / BACKUP if _current(_SDDM.read_text()) == "thyx" else _SDDM
    if previous.is_file():
        shutil.copyfile(previous, saved)
        saved.chmod(0o600)


def _write_config(contents: str) -> None:
    target = _SDDM.resolve()
    with NamedTemporaryFile(dir=target.parent, mode="w", delete=False) as file:
        path = Path(file.name)
        try:
            file.write(contents)
            file.flush()
            if target.exists():
                shutil.copymode(target, path)
            else:
                path.chmod(0o644)
            path.replace(target)
        finally:
            path.unlink(missing_ok=True)


def _current(config: str) -> str:
    settings = ConfigParser(interpolation=None, strict=False)
    settings.read_string(config)
    return settings.get("Theme", "Current", fallback="")


def _select(config: str, theme: str = "thyx") -> str:
    selection = f"Current={theme}\n" if theme else ""
    lines = config.splitlines(keepends=True)
    section = False
    for index, line in enumerate(lines):
        if line.strip() == "[Theme]":
            section = True
        elif section and line.lstrip().startswith("["):
            lines.insert(index, selection)
            return "".join(lines)
        elif section and re.match(r"\s*Current\s*=", line):
            lines[index] = selection
            return "".join(lines)
    if config and not config.endswith("\n"):
        config += "\n"
    if not section:
        config += "[Theme]\n"
    return config + selection


def restore_selection(root: Path) -> None:
    if not _SDDM.exists():
        return
    backup = root / BACKUP
    original = backup.read_text() if backup.is_file() else ""
    config = _SDDM.read_text()
    if _current(config) != "thyx":
        return
    if config != _select(original):
        _write_config(_select(config, _current(original)))
    elif backup.is_file():
        _write_config(original)
    else:
        _SDDM.unlink()
