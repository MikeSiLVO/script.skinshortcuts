"""Property fallbacks fill the menu includes, in each slot used, unless requires is not met."""

from __future__ import annotations

from pathlib import Path

import pytest

from skinshortcuts.builders.includes import IncludesBuilder
from skinshortcuts.conditions import requires_met, used_suffixes
from skinshortcuts.loaders.property import load_properties
from skinshortcuts.models.menu import Action, Menu, MenuDefaults, MenuItem

STYLE = '<property name="widgetStyle" />'
STYLE_FALLBACK = """
<fallback property="widgetStyle">
  <when condition="widgetType=movies">Panel</when>
  <default>Wide</default>
</fallback>
"""


def _emitted(
    tmp_path: Path,
    declared: str,
    fallbacks: str,
    properties: dict[str, str],
    defaults: dict[str, str] | None = None,
) -> dict[str, str]:
    """Properties the menu include gives one item, for a properties.xml with these fallbacks."""
    path = tmp_path / "properties.xml"
    path.write_text(f"<properties>{declared}<fallbacks>{fallbacks}</fallbacks></properties>")
    item = MenuItem(
        name="movies",
        label="Movies",
        label2="New",
        icon="movies.png",
        actions=[Action(action="ActivateWindow(Videos,videodb://movies/,return)")],
        properties=properties,
    )
    menu = Menu(name="mainmenu", items=[item], defaults=MenuDefaults(properties=defaults or {}))
    root = IncludesBuilder([menu], property_schema=load_properties(path)).build()
    return {prop.get("name", ""): prop.text or "" for prop in root.iter("property")}


@pytest.mark.parametrize(
    ("properties", "expected"),
    [({"widgetType": "movies"}, "Panel"), ({"widgetType": "albums"}, "Wide"), ({}, "Wide")],
)
def test_first_matching_rule_reaches_the_menu_item(tmp_path: Path, properties, expected):
    assert _emitted(tmp_path, STYLE, STYLE_FALLBACK, properties)["widgetStyle"] == expected


def test_item_and_default_values_win(tmp_path: Path):
    from_item = _emitted(tmp_path, STYLE, STYLE_FALLBACK, {"widgetstyle": "List"})
    assert from_item["widgetstyle"] == "List"
    assert "widgetStyle" not in from_item
    from_defaults = _emitted(tmp_path, STYLE, STYLE_FALLBACK, {}, {"widgetStyle": "Grid"})
    assert from_defaults["widgetStyle"] == "Grid"


@pytest.mark.parametrize(
    ("properties", "filled"),
    [({}, False), ({"widget": "new"}, True), ({"widgetPath": "videodb://movies/"}, True)],
)
def test_unmet_requires_skips_the_fallback(tmp_path: Path, properties, filled):
    declared = '<property name="widgetStyle" requires="widget" />'
    assert ("widgetStyle" in _emitted(tmp_path, declared, STYLE_FALLBACK, properties)) is filled


def test_requires_can_be_met_by_an_earlier_fallback(tmp_path: Path):
    declared = STYLE + '<property name="widgetArt" requires="widgetStyle" />'
    fallbacks = STYLE_FALLBACK + """
    <fallback property="widgetArt"><when condition="widgetStyle=Wide">Fanart</when></fallback>
    """
    assert _emitted(tmp_path, declared, fallbacks, {})["widgetArt"] == "Fanart"


def test_each_slot_resolves_its_own_conditions_and_requires(tmp_path: Path):
    declared = '<property name="widgetStyle" requires="widget" />'
    emitted = _emitted(
        tmp_path,
        declared,
        STYLE_FALLBACK,
        {"widget": "a", "widgetType": "albums", "widget.2": "b", "widgetType.2": "movies",
         "widgetLabel.3": "No widget"},
    )
    assert emitted["widgetStyle"] == "Wide"
    assert emitted["widgetStyle.2"] == "Panel"
    assert "widgetStyle.3" not in emitted


def test_fallback_for_one_slot_stays_in_that_slot(tmp_path: Path):
    fallback = '<fallback property="widgetArt.2"><default>Poster</default></fallback>'
    emitted = _emitted(tmp_path, "", fallback, {"widget.2": "b"})
    assert [name for name in emitted if name.startswith("widgetArt")] == ["widgetArt.2"]


def test_template_only_fallback_is_not_emitted(tmp_path: Path):
    declared = '<property name="widgetStyle" templateOnly="true" />'
    assert "widgetStyle" not in _emitted(tmp_path, declared, STYLE_FALLBACK, {})


def test_fallback_uses_the_declared_spelling(tmp_path: Path):
    fallback = STYLE_FALLBACK.replace("widgetStyle", "widgetstyle")
    emitted = _emitted(tmp_path, STYLE, fallback, {})
    assert "widgetStyle" in emitted
    assert "widgetstyle" not in emitted


def test_fallback_reads_built_ins_and_leaves_them_alone(tmp_path: Path):
    fallbacks = """
    <fallback property="art"><when condition="name=movies + label=Movies">Poster</when></fallback>
    <fallback property="look"><when condition="icon=movies.png + label2=New">Wide</when></fallback>
    <fallback property="path"><default>nowhere</default></fallback>
    <fallback property="icon"><default>nothing.png</default></fallback>
    """
    emitted = _emitted(tmp_path, "", fallbacks, {})
    assert emitted["art"] == "Poster"
    assert emitted["look"] == "Wide"
    assert emitted["path"] == "videodb://movies/"
    assert "icon" not in emitted


def test_used_suffixes_sort_by_slot():
    assert used_suffixes({"widget.10": "", "widgetArt.2": "", "widget": "", "a.b": ""}) == [
        "", ".2", ".10",
    ]


@pytest.mark.parametrize(
    ("name", "properties", "met"),
    [
        ("", {}, True),
        ("widgetStyle", {"widgetstyle": "Panel"}, True),
        ("widgetStyle", {"widgetPath": "x"}, False),
        ("widget.2", {"widgetPath.2": "x"}, True),
        ("widget.2", {"widgetPath": "x"}, False),
        ("background", {"backgroundPath": "x"}, True),
    ],
)
def test_requires_met(name: str, properties: dict[str, str], met: bool):
    assert requires_met(name, properties) is met
