from typing import ClassVar, Optional

from textual import events
from textual.app import App, ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Grid, VerticalScroll
from textual.widgets import Static

from ..presets import Preset
from . import appearance
from .palette import Card, Preview

__all__ = ["pick"]

_THEME_REFRESH_SECONDS = 0.2

_CSS = """
Screen {
    background: ansi_default;
    color: $foreground;
    padding: 0 1;
}
#title {
    color: $accent;
    text-style: bold;
    height: 1;
}
VerticalScroll {
    height: 1fr;
    background: ansi_default;
    padding: 0;
    overflow-x: hidden;
    scrollbar-size: 0 0;
}
Grid {
    height: auto;
    grid-size: 1;
    grid-rows: 3;
    grid-gutter: 0 1;
}
Card, Preview {
    background: ansi_default;
    border: round $muted;
    border-title-color: $foreground;
    border-title-style: bold;
    padding: 0 1;
}
Card {
    height: 3;
}
Card.active {
    border-title-color: $accent;
}
Card:focus, Preview {
    border: round $accent;
    border-title-color: $accent;
}
Preview {
    height: 4;
}
#help {
    height: 1;
    color: $muted;
}
"""


def pick(presets: list[Preset], active: str) -> Optional[str]:
    if not presets:
        raise ValueError("No valid presets found")
    return _Picker(presets, active).run()


class _Picker(App[Optional[str]]):
    CSS = _CSS
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("left", "move('left')", show=False, priority=True),
        Binding("right", "move('right')", show=False, priority=True),
        Binding("up", "move('up')", show=False, priority=True),
        Binding("down", "move('down')", show=False, priority=True),
        Binding("enter", "apply", show=False, priority=True),
        Binding("escape", "cancel", show=False, priority=True),
    ]
    ENABLE_COMMAND_PALETTE = False

    def __init__(self, presets: list[Preset], active: str) -> None:
        self._chrome = appearance.colors()
        super().__init__(ansi_color=True)
        self._cards = [Card(preset, preset.name == active) for preset in presets]
        self._selected = next(
            (
                index
                for index, preset in enumerate(presets)
                if preset.name == active
            ),
            0,
        )
        self._columns = 1
        self._grid = Grid(*self._cards)
        self._preview = Preview(presets[self._selected])
        self._help = Static(id="help")

    def get_css_variables(self) -> dict[str, str]:
        return {**super().get_css_variables(), **self._chrome}

    def compose(self) -> ComposeResult:
        yield Static("Thyx presets", id="title")
        yield VerticalScroll(self._grid)
        yield self._preview
        yield self._help

    def on_mount(self) -> None:
        self._cards[self._selected].focus()
        self.set_interval(_THEME_REFRESH_SECONDS, self._refresh_theme)

    def on_resize(self, event: events.Resize) -> None:
        self._columns = max(1, min(4, (event.size.width - 2) // 25))
        self._grid.styles.grid_size_columns = self._columns

    def on_descendant_focus(self, event: events.DescendantFocus) -> None:
        card = event.widget
        if isinstance(card, Card):
            self._selected = self._cards.index(card)
            self._preview.show_palette(card.preset)
            count = f"{self._selected + 1}/{len(self._cards)}"
            self._help.update(
                f"{count}   ↑↓←→ / click focus   Enter apply   Esc close"
            )

    def on_click(self, event: events.Click) -> None:
        if isinstance(event.widget, Card):
            event.widget.focus()

    def action_move(self, direction: str) -> None:
        steps = {
            "left": -1,
            "right": 1,
            "up": -self._columns,
            "down": self._columns,
        }
        index = self._selected + steps[direction]
        if 0 <= index < len(self._cards):
            self._cards[index].focus()

    def action_apply(self) -> None:
        self.exit(self._cards[self._selected].preset.name)

    def action_cancel(self) -> None:
        self.exit()

    def _refresh_theme(self) -> None:
        chrome = appearance.colors()
        if chrome != self._chrome:
            self._chrome = chrome
            self.refresh_css(animate=False)
