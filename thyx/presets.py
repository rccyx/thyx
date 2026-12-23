import errno
import os
import re
import shutil
import stat
from configparser import ConfigParser, Error
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

from . import metadata

__all__ = [
    "Preset",
    "catalog",
    "preserve_custom",
    "preserve_selection",
    "select",
]


@dataclass(frozen=True, slots=True)
class Preset:
    name: str
    colors: tuple[str, ...]
    source: Path
    user: bool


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

_BACKGROUND_EXTENSIONS = (
    ".mp4",
    ".webp",
    ".png",
    ".jpeg",
    ".jpg",
)

_BACKGROUND_KEY = re.compile(r"^[ \t]*Background[ \t]*=", re.IGNORECASE)
_COLOR = re.compile(r"#(?:[0-9a-fA-F]{2})?[0-9a-fA-F]{6}")


def _config_home() -> Path:
    config = Path(
        os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    ).expanduser()

    if not config.is_absolute():
        config = Path.home() / ".config"

    return config


def _user_presets() -> Path:
    return _config_home() / "osyx/themes/palettes/login"


def _user_backgrounds() -> Path:
    return _config_home() / "osyx/themes/backgrounds"


def catalog(root: Path) -> list[Preset]:
    available: dict[str, Preset] = {}

    for path in sorted((root / "presets").glob("*.conf")):
        preset = _load(path, user=False)
        if preset is not None:
            available[preset.name] = preset

    for path in sorted(_user_presets().glob("*.conf")):
        preset = _load(path, user=True)
        if preset is not None:
            available[preset.name] = preset

    return [available[name] for name in sorted(available)]


def _load(path: Path, *, user: bool) -> Preset | None:
    if path.is_symlink() or not path.is_file() or not path.stem.isprintable():
        return None

    try:
        descriptor = os.open(
            path,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
        )

        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            os.close(descriptor)
            return None

        config = ConfigParser(interpolation=None)

        with os.fdopen(descriptor, encoding="utf-8") as stream:
            config.read_file(stream)

    except (Error, UnicodeError, OSError):
        return None

    if not config.has_section("General"):
        return None

    colors: list[str] = []

    for key in _SWATCHES:
        color: str = config.get("General", key, fallback="").strip('"')

        if _COLOR.fullmatch(color):
            colors.append("#" + color[-6:].upper())

    return Preset(
        name=path.stem,
        colors=tuple(dict.fromkeys(colors, True)),
        source=path,
        user=user,
    )


def select(root: Path, name: str) -> str:
    selected = _match(catalog(root), name)
    _stage_selection(root, selected)
    return selected.name


def preserve_selection(previous: Path, destination: Path) -> None:
    try:
        name = metadata.current(previous)
    except (OSError, ValueError, Error):
        return

    try:
        selected = _match(catalog(destination), name)
    except ValueError:
        return

    _stage_selection(destination, selected)


def _stage_selection(root: Path, selected: Preset) -> None:
    contents = _read_regular(selected.source).decode("utf-8")
    background = _background(selected.name)

    if background is not None:
        relative = f"selection/backgrounds/{background.name}"

        _write_regular(
            root / relative,
            _read_regular(background),
        )

        contents = _with_background(contents, relative)

    if selected.user or background is not None:
        target = root / "selection/presets" / f"{selected.name}.conf"

        _write_regular(target, contents.encode("utf-8"))
        metadata.select_user(root, selected.name)
    else:
        metadata.select(root, selected.name)


def _background(name: str) -> Path | None:
    directory = _user_backgrounds()

    for extension in _BACKGROUND_EXTENSIONS:
        path = directory / f"{name}{extension}"

        if path.is_symlink() or not path.is_file():
            continue

        try:
            _read_regular(path)
        except OSError:
            continue

        return path

    return None


def _with_background(contents: str, background: str) -> str:
    lines = contents.splitlines(keepends=True)
    in_general = False
    general_found = False
    insertion = len(lines)

    for index, line in enumerate(lines):
        stripped = line.lstrip()

        if stripped.startswith("["):
            closing = stripped.find("]")

            if closing != -1:
                if in_general:
                    insertion = index
                    break

                in_general = stripped[1:closing].casefold() == "general"
                general_found = general_found or in_general
                continue

        if in_general and _BACKGROUND_KEY.match(line):
            lines[index] = f'Background="{background}"\n'
            return "".join(lines)

    if not general_found:
        raise ValueError("THYX preset has no General section")

    if insertion and not lines[insertion - 1].endswith(("\n", "\r")):
        lines[insertion - 1] += "\n"

    lines.insert(insertion, f'Background="{background}"\n')

    return "".join(lines)


def preserve_custom(previous: Path, destination: Path) -> None:
    if not previous.exists():
        return

    directory = os.open(
        previous,
        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
    )

    try:
        for name in os.listdir(directory):
            target = destination / name

            if target.suffix == ".conf" and not target.exists():
                _copy_regular(directory, target)
    finally:
        os.close(directory)


def _match(presets: list[Preset], name: str) -> Preset:
    folded = name.casefold()

    matches = [preset for preset in presets if preset.name.casefold() == folded]

    exact = next(
        (preset for preset in matches if preset.name == name),
        None,
    )

    if exact is not None:
        return exact

    if len(matches) == 1:
        return matches[0]

    if matches:
        raise ValueError(
            f"Ambiguous preset {name!r}: "
            f"{', '.join(preset.name for preset in matches)}"
        )

    raise ValueError(f"Preset {name!r} is missing or invalid")


def _read_regular(path: Path) -> bytes:
    descriptor = os.open(
        path,
        os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
    )

    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        raise ValueError(f"Expected a regular file at {path}")

    with os.fdopen(descriptor, "rb") as stream:
        return stream.read()


def _write_regular(path: Path, contents: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
    os.chmod(path.parent, 0o755)

    with NamedTemporaryFile(
        mode="wb",
        dir=path.parent,
        delete=False,
    ) as staged:
        temporary = Path(staged.name)

        try:
            staged.write(contents)
            staged.flush()
            os.fchmod(staged.fileno(), 0o644)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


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
