"""A widget pick clears option values the new widget rules out, leaving the fallback."""

from __future__ import annotations

from pathlib import Path

import pytest
import xbmc
from harness import harness_fixture, open_root, write_skin  # noqa: F401

from skinshortcuts.manager import MenuManager
from skinshortcuts.models.widget import Widget

MENUS = """<menus>
  <menu name="mainmenu">
    <item name="tv"><label>TV</label><action>Noop</action>
      <property name="widget">episodes</property>
      <property name="widgetArt">Thumb</property>
      <property name="widget.2">episodes</property>
      <property name="widgetArt.2">Thumb</property>
    </item>
  </menu>
</menus>"""

WIDGETS = """<widgets>
  <widget name="episodes" label="Episodes" type="episodes" source="library">
    <path>videodb://recentlyaddedepisodes/</path>
  </widget>
</widgets>"""

PROPERTIES = """<properties>
  <property name="widgetArt">
    <options>
      <option value="Poster" label="Poster" condition="!widgetType=albums" />
      <option value="Square Poster" label="Square Poster" />
      <option value="Thumb" label="Thumb" condition="widgetType=episodes" />
      <option value="FanArt" label="FanArt" condition="widgetType=episodes" />
      <option value="FanArt" label="FanArt" condition="widgetType=albums" />
      <option value="Disc" label="Disc" condition="widgetType=albums" visible="false" />
    </options>
  </property>
  <fallbacks>
    <fallback property="widgetArt">
      <when condition="widgetType=albums">Square Poster</when>
      <default>Poster</default>
    </fallback>
  </fallbacks>
  <buttons>
    <group suffix="true">
      <button id="309" property="widget" />
      <button id="1002" property="widgetArt" />
    </group>
  </buttons>
</properties>"""

ALBUMS = Widget(
    name="albums", label="Albums", path="musicdb://recentlyaddedalbums/", type="albums",
    source="library",
)


def _open(tmp_path: Path):
    """Open the root dialog on the skin, returning it with its one item."""
    skin = write_skin(tmp_path, MENUS, widgets=WIDGETS, properties=PROPERTIES)
    dialog = open_root(skin, tmp_path)
    return dialog, dialog.items[0]


def test_pick_clears_value_and_fallback_applies(harness, tmp_path: Path) -> None:
    dialog, item = _open(tmp_path)
    dialog._set_widget_properties(item, "widget", ALBUMS)
    assert "widgetArt" not in item.properties
    assert dialog._get_effective_properties(item)["widgetArt"] == "Square Poster"


def test_cleared_skin_default_stays_cleared(harness, tmp_path: Path) -> None:
    dialog, item = _open(tmp_path)
    dialog._set_widget_properties(item, "widget", ALBUMS)
    assert dialog.manager.save()
    reloaded = MenuManager(tmp_path / "shortcuts", userdata_path=str(tmp_path / "userdata.json"))
    assert "widgetArt" not in reloaded.get_menu_items("mainmenu")[0].properties


def test_pick_checks_only_its_slot(harness, tmp_path: Path) -> None:
    dialog, item = _open(tmp_path)
    dialog._set_widget_properties(item, "widget.2", ALBUMS)
    assert "widgetArt.2" not in item.properties
    assert item.properties["widgetArt"] == "Thumb"


@pytest.mark.parametrize(
    ("value", "kept"),
    [
        ("Poster", False),
        ("Square Poster", True),
        ("FanArt", True),
        ("Disc", True),
        ("Banner", True),
    ],
)
def test_value_kept_while_an_option_offers_it(
    harness, monkeypatch, tmp_path: Path, value: str, kept: bool
) -> None:
    monkeypatch.setattr(xbmc, "getCondVisibility", lambda _expr: False)
    dialog, item = _open(tmp_path)
    dialog._set_item_property(item, "widgetArt", value, apply_suffix=False)
    dialog._set_widget_properties(item, "widget", ALBUMS)
    assert (item.properties.get("widgetArt") == value) is kept
