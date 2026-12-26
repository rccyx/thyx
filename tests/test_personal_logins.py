import shutil
from pathlib import Path

import pytest

from thyx import metadata, presets

METADATA = Path(__file__).resolve().parents[1] / "metadata.desktop"
LOGIN = '[General]\nFormPosition="left"\nBackground="backgrounds/old.jpg"\n'


class Home:
    def __init__(self, folder: Path) -> None:
        self.root = folder / "thyx"
        self.config = folder / "config"
        self.flavors = self.config / "osyx/theming/flavors"
        self.flavors.mkdir(parents=True)
        (self.root / "presets").mkdir(parents=True)
        (self.root / "selection").mkdir()
        shutil.copy(METADATA, self.root / "selection")
        (self.root / "metadata.desktop").symlink_to("selection/metadata.desktop")
        for name in ("cinder", "amber"):
            (self.root / f"presets/{name}.conf").write_text(
                f'[General]\nBackground="backgrounds/{name}.mp4"\n'
            )

    def flavor(self, name: str, *files: str) -> Path:
        folder = self.flavors / name
        folder.mkdir()
        for file in files:
            (folder / file).write_text(LOGIN if file == "login.conf" else file)
        return folder

    def pick(self, name: str) -> None:
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("XDG_CONFIG_HOME", str(self.config))
            presets.select(self.root, name)

    def login(self) -> str:
        for line in (self.root / "metadata.desktop").read_text().splitlines():
            if line.startswith("ConfigFile="):
                return (self.root / line.partition("=")[2]).read_text()
        raise AssertionError("no login is selected")

    def background(self) -> str:
        for line in self.login().splitlines():
            if line.startswith("Background="):
                return line.partition("=")[2].strip('"')
        raise AssertionError("the login has no background")


def test_login_keeps_its_own_design(tmp_path: Path) -> None:
    home = Home(tmp_path)
    home.flavor("lava", "login.conf")

    home.pick("lava")

    assert home.login() == LOGIN


@pytest.mark.parametrize(
    "file", ["background.jpg", "background.jpeg", "background.png"]
)
def test_login_uses_the_flavor_wallpaper(tmp_path: Path, file: str) -> None:
    home = Home(tmp_path)
    home.flavor("lava", "login.conf", file)

    home.pick("lava")

    assert (home.root / home.background()).read_text() == file


@pytest.mark.parametrize(
    "image", ["background.jpg", "background.png", "background.webp"]
)
def test_video_plays_even_with_an_image_next_to_it(
    tmp_path: Path, image: str
) -> None:
    home = Home(tmp_path)
    home.flavor("lava", "login.conf", "background.mp4", image)

    home.pick("lava")

    assert home.background() == "selection/backgrounds/lava.mp4"
    assert (home.root / home.background()).read_text() == "background.mp4"


def test_personal_login_beats_the_shipped_one(tmp_path: Path) -> None:
    home = Home(tmp_path)
    home.flavor("amber", "login.conf")

    home.pick("amber")

    assert home.login() == LOGIN


def test_flavor_without_a_login_keeps_the_current_one(tmp_path: Path) -> None:
    home = Home(tmp_path)
    home.flavor("egypt", "background.jpg")
    home.pick("amber")

    with pytest.raises(ValueError, match="egypt"):
        home.pick("egypt")

    assert metadata.current(home.root) == "amber"


def test_linked_login_is_not_read(tmp_path: Path) -> None:
    home = Home(tmp_path)
    secret = tmp_path / "secret.conf"
    secret.write_text(LOGIN)
    (home.flavor("lava") / "login.conf").symlink_to(secret)

    with pytest.raises(ValueError, match="lava"):
        home.pick("lava")


def test_shipped_login_works_with_no_osyx_config(tmp_path: Path) -> None:
    home = Home(tmp_path)
    home.flavors.rmdir()

    home.pick("amber")

    assert home.background() == "backgrounds/amber.mp4"
