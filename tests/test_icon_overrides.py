"""Tests for icon override parsing and application in the menu loader."""

from __future__ import annotations

from pathlib import Path

import pytest

from skinshortcuts.loaders import menu as menu_loader
from skinshortcuts.loaders.menu import load_groupings, load_menus


def _write_menus(tmp_path: Path, body: str) -> Path:
    """Write a menus.xml around given XML and return its path."""
    menus_xml = tmp_path / "menus.xml"
    menus_xml.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<menus>\n{body}\n</menus>\n')
    return menus_xml


def test_explicit_icon_override_parsed(tmp_path: Path):
    icons_dir = tmp_path / "icons"
    icons_dir.mkdir()
    path = _write_menus(
        tmp_path,
        f"""
        <icons>{icons_dir}/</icons>
        <overrides>
            <icons>
                <source>{icons_dir}/</source>
                <icon replace="DefaultFolder.png">files.png</icon>
            </icons>
        </overrides>
        <menu name="mainmenu"/>
        """,
    )

    config = load_menus(path)

    assert config.icon_overrides.get("DefaultFolder.png") == f"{icons_dir}/files.png"


def test_source_with_no_icons_is_reported(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """A <source> with no <icon> entries resolves nothing and is reported."""
    reported: list[str] = []
    monkeypatch.setattr(menu_loader, "notify", lambda _h, message, _d: reported.append(message))
    path = _write_menus(
        tmp_path,
        """
        <overrides>
            <icons>
                <source>special://skin/extras/icons/</source>
            </icons>
        </overrides>
        <menu name="mainmenu"/>
        """,
    )

    config = load_menus(path)

    assert not config.icon_overrides
    assert reported == ["'special://skin/extras/icons/' has no icons"]


def test_relative_override_without_source_is_dropped(tmp_path: Path):
    """No <source> means no base path, the root <icons> included; relative values are skipped."""
    path = _write_menus(
        tmp_path,
        """
        <icons>special://skin/extras/icons/</icons>
        <overrides>
            <icons>
                <icon replace="DefaultFolder.png">files.png</icon>
            </icons>
        </overrides>
        <menu name="mainmenu"/>
        """,
    )

    config = load_menus(path)

    assert "DefaultFolder.png" not in config.icon_overrides


def test_absolute_replacement_path_kept_as_is(tmp_path: Path):
    path = _write_menus(
        tmp_path,
        """
        <overrides>
            <icons>
                <icon replace="DefaultFolder.png">special://skin/extras/icons/files.png</icon>
            </icons>
        </overrides>
        <menu name="mainmenu"/>
        """,
    )

    config = load_menus(path)

    assert config.icon_overrides["DefaultFolder.png"] == "special://skin/extras/icons/files.png"


def test_shortcut_icon_falls_back_to_override(tmp_path: Path):
    """A shortcut with no icon gets the default icon's override; an explicit one stays literal."""
    icons_dir = tmp_path / "icons"
    path = _write_menus(
        tmp_path,
        f"""
        <icons>{icons_dir}/</icons>
        <overrides>
            <icons>
                <source>{icons_dir}/</source>
                <icon replace="DefaultShortcut.png">shortcut.png</icon>
            </icons>
        </overrides>
        <groupings>
            <group name="common" label="Common">
                <shortcut name="no-icon-shortcut" label="X">
                    <action>noop</action>
                </shortcut>
                <shortcut name="explicit-shortcut" label="Y" icon="DefaultShortcut.png">
                    <action>noop</action>
                </shortcut>
            </group>
        </groupings>
        <menu name="mainmenu"/>
        """,
    )

    group = load_groupings(path)[0]
    assert hasattr(group, "items")
    items = group.items  # type: ignore[union-attr]

    assert items[0].icon == f"{icons_dir}/shortcut.png"
    assert items[1].icon == "DefaultShortcut.png"
