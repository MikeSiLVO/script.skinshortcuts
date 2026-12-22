"""The check_visible helper gates on Kodi's condition; the userdata merge filters through it."""

from __future__ import annotations

import xml.etree.ElementTree as ET

import pytest
import xbmc

from skinshortcuts import conditions
from skinshortcuts.conditions import check_visible
from skinshortcuts.config import SkinConfig
from skinshortcuts.models.menu import Menu, MenuItem
from skinshortcuts.userdata import MenuDiff, merge_menu


def test_empty_passes_without_asking_kodi(monkeypatch):
    calls = []
    monkeypatch.setattr(xbmc, "getCondVisibility", lambda e: calls.append(e) or False)
    assert check_visible("")
    assert not calls


def test_condition_goes_to_kodi(monkeypatch):
    monkeypatch.setattr(xbmc, "getCondVisibility", lambda e: e == "System.HasAddon(x)")
    assert check_visible("System.HasAddon(x)")
    assert not check_visible("System.HasAddon(y)")


def test_outside_kodi_passes(monkeypatch):
    monkeypatch.setattr(conditions, "IN_KODI", False)
    monkeypatch.setattr(xbmc, "getCondVisibility", lambda e: False)
    assert check_visible("System.HasAddon(x)")


def _menu() -> Menu:
    """Mainmenu with one plain item and one gated by a visible= condition."""
    return Menu(name="mainmenu", items=[
        MenuItem(name="shown", label="Shown"),
        MenuItem(name="gated", label="Gated", visible="System.HasAddon(x)"),
    ])


BOTH = """<menus>
  <menu name="mainmenu">
    <item name="disc" visible="System.HasMediaDVD">
      <label>Disc</label><action>PlayDisc</action>
      <visible>Player.HasMedia</visible>
    </item>
  </menu>
</menus>"""


@pytest.mark.parametrize("holding", ["System.HasMediaDVD", "Player.HasMedia"])
def test_attribute_loads_the_item_and_child_is_written(monkeypatch, tmp_path, holding: str):
    """Only the visible= attribute decides if an item loads; only the <visible> child is output."""
    monkeypatch.setattr(xbmc, "getCondVisibility", lambda e: e == holding)
    (tmp_path / "menus.xml").write_text(BOTH, encoding="utf-8")
    config = SkinConfig.load(tmp_path, load_user=False)
    config.build_includes(tmp_path / "includes.xml")
    root = ET.parse(tmp_path / "includes.xml").getroot()

    loaded = holding == "System.HasMediaDVD"
    assert [i.name for i in config.get_menu("mainmenu").items] == ["disc"] * loaded
    assert [e.text for e in root.iter("visible")] == ["Player.HasMedia"] * loaded


def test_merge_filters_visible_attribute(monkeypatch):
    monkeypatch.setattr(xbmc, "getCondVisibility", lambda e: False)
    assert [i.name for i in merge_menu(_menu(), None).items] == ["shown"]
    assert [i.name for i in merge_menu(_menu(), MenuDiff()).items] == ["shown"]
    monkeypatch.setattr(xbmc, "getCondVisibility", lambda e: True)
    assert [i.name for i in merge_menu(_menu(), None).items] == ["shown", "gated"]
    assert [i.name for i in merge_menu(_menu(), MenuDiff()).items] == ["shown", "gated"]
