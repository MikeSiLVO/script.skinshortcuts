"""A real skin's override block resolves against the icons the skin ships."""
from __future__ import annotations

from pathlib import Path

import pytest

SKIN = Path(__file__).parent / "fixtures" / "skins" / "skin.arctic.zephyr.martian"
MENUS = SKIN / "shortcuts" / "menus.xml"
ICON_DIR = "special://skin/extras/icons/"
ICONS = set((SKIN / "icons.txt").read_text(encoding="utf-8").split())


@pytest.fixture
def martian():
    """The icon overrides martian's menus.xml declares."""
    from skinshortcuts.loaders.menu import load_menus
    return load_menus(MENUS).icon_overrides


def test_explicit_entries_resolve_against_the_source(martian):
    """Relative entries resolve against the source folder."""
    assert martian.get("DefaultShortcut.png") == "special://skin/extras/icons/shortcut.png"
    assert martian.get("DefaultMovies.png") == "special://skin/extras/icons/film.png"
    assert martian.get("UnknownUser.png") == "special://skin/extras/icons/actor.png"


def test_every_entry_points_at_an_icon_the_skin_ships(martian):
    """Each entry lands on a file in the skin's extras/icons folder."""
    assert len(martian.replacements) == 42
    for name, path in martian.replacements.items():
        assert path.startswith(ICON_DIR) and path[len(ICON_DIR):] in ICONS, name


def test_names_the_skin_does_not_have_get_nothing(martian):
    assert martian.get("DefaultNotAThing.png") == ""
    assert "DefaultNotAThing.png" not in martian
