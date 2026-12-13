import os
import re
import sys
from collections.abc import Mapping
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

__all__ = ["colors"]

_ROLES = ("foreground", "accent", "muted")
_RGB = re.compile(r"#[0-9a-fA-F]{6}")


# if you don't use osyx, it's 100% fine.
def colors() -> dict[str, str]:
    defaults = dict.fromkeys(_ROLES, "ansi_default")
    if os.environ.get("NO_COLOR"):
        return defaults

    config = Path(os.environ.get("XDG_CONFIG_HOME", ""))
    if not config.is_absolute():
        config = Path.home() / ".config"
    path = config / "osyx/tui/theme.toml"
    try:
        document: Mapping[str, object] = tomllib.loads(
            path.read_text(encoding="utf-8")
        )
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        return defaults

    section = document.get("theme")
    if not isinstance(section, dict):
        return defaults
    palette: Mapping[object, object] = section
    for role in _ROLES:
        color = palette.get(role)
        if isinstance(color, str) and _RGB.fullmatch(color):
            defaults[role] = color
    return defaults
