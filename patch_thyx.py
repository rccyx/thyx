import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text()


def swap(old: str, new: str) -> None:
    global text
    if text.count(old) != 1:
        raise SystemExit(f"expected exactly one match for:\n{old}")
    text = text.replace(old, new)


swap(
    '_FONTCONFIG = Path("/etc/fonts/conf.d/50-thyx.conf")\n',
    '_FONTS = Path("/usr/share/fonts/osyx/thyx")\n',
)
swap(
    "bundle = all(path.is_relative_to(ROOT.resolve()) for path in _fonts())",
    "bundle = all(path.is_relative_to(_FONTS.resolve()) for path in _fonts())",
)
swap("_stage(stage, bundle)", "_stage(stage)")
swap(
    '''        if bundle:
            _link(_FONTCONFIG, rollback)
            subprocess.run(["fc-cache", "-f", ROOT / "fonts"], check=True)
''',
    '''        if bundle:
            _install_fonts(rollback)
            subprocess.run(["fc-cache", "-f", _FONTS], check=True)
''',
)
swap(
    '''        if not bundle:
            _unlink(_FONTCONFIG)
''',
    '''        if not bundle:
            _remove_fonts()
''',
)
swap(
    '''    _unlink(_FONTCONFIG)
    _unlink(_THEME)''',
    '''    _remove_fonts()
    _unlink(_THEME)''',
)
swap(
    '''    if link == _COMMAND:
        return ROOT / "bin/thyx"
    return ROOT / "fonts.conf"
''',
    '''    return ROOT / "bin/thyx"
''',
)
swap(
    r'''def _stage(stage: Path, bundle: bool) -> None:
    stage.mkdir()
    folders = ["src", "presets", "icons", "backgrounds"]
    if bundle:
        folders.append("fonts")
        (stage / "fonts.conf").write_text(
            f"<fontconfig><dir>{ROOT}/fonts</dir></fontconfig>\n"
        )
    for folder in folders:''',
    '''def _stage(stage: Path) -> None:
    stage.mkdir()
    folders = ["src", "presets", "icons", "backgrounds"]
    for folder in folders:''',
)
swap(
    "def _fonts() -> set[Path]:",
    '''def _install_fonts(rollback: ExitStack) -> None:
    if _FONTS.is_symlink():
        raise FileExistsError(f"Refusing to follow {_FONTS}")
    fresh = not _FONTS.exists()
    _FONTS.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        SOURCE / "fonts",
        _FONTS,
        copy_function=shutil.copyfile,
        dirs_exist_ok=True,
    )
    if fresh:
        rollback.callback(shutil.rmtree, _FONTS, True)


def _remove_fonts() -> None:
    if _FONTS.is_symlink() or not _FONTS.is_dir():
        return
    shutil.rmtree(_FONTS)
    subprocess.run(["fc-cache", "-f"], check=True)


def _fonts() -> set[Path]:''',
)

path.write_text(text)
