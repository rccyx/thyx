import os
import sys
from argparse import ArgumentParser, Namespace
from configparser import Error as ConfigError
from pathlib import Path
from subprocess import CalledProcessError
from typing import Literal, Optional

from . import console, metadata, presets
from . import install as deployment
from .install import dependencies

__all__ = ["main"]

_Action = Literal["install", "uninstall"]


class _Arguments(Namespace):
    command: Literal["install", "pick", "preview", "uninstall"]
    yes: bool = False
    name: Optional[str] = None


def main(installed: bool = False) -> None:
    parser = ArgumentParser(
        prog="thyx" if installed else "python -m thyx",
        description="Manage Thyx",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    mutations = ("uninstall",) if installed else ("install", "uninstall")
    for name in mutations:
        command = commands.add_parser(name)
        command.add_argument(
            "-y", "--yes", action="store_true", help="skip confirmation"
        )
    commands.add_parser("preview", help="run the SDDM greeter in test mode")
    if installed:
        command = commands.add_parser("pick", help="choose an installed preset")
        command.add_argument(
            "name", nargs="?", help="preset filename without .conf"
        )
    args = _Arguments()
    parser.parse_args(namespace=args)

    try:
        _run(args, installed)
    except (OSError, ValueError, ConfigError, CalledProcessError) as error:
        console.error(f"thyx {args.command}: {error}")
        raise SystemExit(1) from error


def _run(args: _Arguments, installed: bool) -> None:
    match args.command:
        case "pick":
            _pick(args.name)
        case "preview":
            _preview(deployment.ROOT if installed else deployment.SOURCE)
        case "install":
            _authorize("install", args.yes)
            deployment.install()
        case "uninstall":
            _authorize("uninstall", args.yes)
            deployment.uninstall()


def _pick(name: Optional[str]) -> None:
    if name is None:
        if not os.isatty(0) or not os.isatty(1):
            raise ValueError("Open an interactive terminal or pass a preset name")
        from . import picker

        root = deployment.ROOT
        name = picker.pick(presets.catalog(root), metadata.current(root))
        if name is None:
            return
    selected = presets.select(deployment.ROOT, name)
    print(f"Selected {selected} for the next SDDM greeter launch")


def _preview(root: Path) -> None:
    metadata.validate(root)
    wayland = os.environ.get("XDG_SESSION_TYPE") == "wayland" or bool(
        os.environ.get("WAYLAND_DISPLAY")
    )
    os.environ.setdefault("QT_QPA_PLATFORM", "wayland" if wayland else "xcb")
    greeter = dependencies.greeter()
    os.execl(greeter, greeter, "--test-mode", "--theme", str(root))


def _authorize(action: _Action, yes: bool) -> None:
    if not yes:
        if not os.isatty(0):
            raise ValueError("Pass --yes when running without a terminal")
        if input(f"{action.capitalize()} Thyx? [y/N] ").strip().lower() != "y":
            raise SystemExit("Aborted")
    if os.geteuid() != 0:
        if deployment.SOURCE == deployment.ROOT:
            launcher = str(deployment.ROOT / "bin/thyx")
            os.execlp("sudo", "sudo", launcher, action, "--yes")
        os.chdir(deployment.SOURCE)
        os.execlp(
            "sudo", "sudo", sys.executable, "-B", "-m", "thyx", action, "--yes"
        )
    os.umask(0o022)


if __name__ == "__main__":
    main()
