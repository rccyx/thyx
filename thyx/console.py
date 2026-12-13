from rich.console import Console
from rich.text import Text

__all__ = ["error", "phase", "success", "warning"]

_CONSOLE = Console(stderr=True, highlight=False)


def phase(message: str) -> None:
    _CONSOLE.print(Text(message, style="bold cyan"))


def success(message: str) -> None:
    _CONSOLE.print(Text(f"✓ {message}", style="green"))


def warning(message: str) -> None:
    _CONSOLE.print(Text(f"! {message}", style="yellow"))


def error(message: str) -> None:
    _CONSOLE.print(Text(message, style="bold red"))
