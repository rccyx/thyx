from rich.style import Style
from rich.text import Text
from textual.content import Content
from textual.widgets import Static

from ..presets import Preset

__all__ = ["Card", "Preview"]


class Card(Static, can_focus=True):
    def __init__(self, preset: Preset, active: bool) -> None:
        super().__init__()
        self.preset = preset
        self._label = f"{preset.name} · active" if active else preset.name
        self.border_title = Content(self._label)
        self.set_class(active, "active")

    def on_focus(self) -> None:
        self.border_title = Content(f"› {self._label}")

    def on_blur(self) -> None:
        self.border_title = Content(self._label)

    def render(self) -> Text:
        return _band(self.preset.colors, self.content_size.width)


class Preview(Static):
    def __init__(self, preset: Preset) -> None:
        super().__init__(id="preview")
        self.show_palette(preset)

    def show_palette(self, preset: Preset) -> None:
        self._preset = preset
        self.border_title = Content(preset.name)
        self.refresh()

    def render(self) -> Text:
        colors = self._preset.colors
        text = _band(colors, self.content_size.width)
        text.append("\n")
        text.append("  ".join(colors) or "No colors defined")
        return text


def _band(colors: tuple[str, ...], width: int) -> Text:
    text = Text(no_wrap=True)
    visible = colors[:width]
    if not visible:
        return text
    cells, extra = divmod(width, len(visible))
    for index, color in enumerate(visible):
        text.append(" " * (cells + int(index < extra)), Style(bgcolor=color))
    return text
