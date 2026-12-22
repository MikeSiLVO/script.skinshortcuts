"""Submenu templates build what menu templates build from the same XML."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from skinshortcuts.builders.template import TemplateBuilder
from skinshortcuts.loaders.template import load_templates
from skinshortcuts.models.menu import Menu, MenuDefaults, MenuItem


def build(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    templates: str,
    defaults: dict[str, str] | None = None,
    **item_fields: object,
) -> tuple[ET.Element, list[str]]:
    """Build over a mainmenu with one movies item and its submenu; root and notifications."""
    path = tmp_path / "templates.xml"
    path.write_text(templates, encoding="utf-8")
    notified: list[str] = []
    for module in ("builders", "loaders"):
        monkeypatch.setattr(
            f"skinshortcuts.{module}.template.notify",
            lambda h, m, *_: notified.append(f"{h}: {m}"),
        )
    main = Menu(
        name="mainmenu",
        items=[MenuItem(name="movies", label="Movies", **item_fields)],
        defaults=MenuDefaults(properties=dict(defaults or {})),
    )
    sub = Menu(name="mainmenu/movies", items=[MenuItem(name="a", label="A")], is_submenu=True)
    return TemplateBuilder(load_templates(path), [main, sub]).build(), notified


def include_text(root: ET.Element, name: str) -> str:
    """Serialize one include, empty when it was not built."""
    elem = root.find(f"include[@name='{name}']")
    return "" if elem is None else ET.tostring(elem, encoding="unicode")


def test_nosuffix_expression_in_property_and_var_conditions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A nosuffix $EXP in a submenu property or var condition tests the main item."""
    root, _ = build(tmp_path, monkeypatch, """<templates>
  <expressions><expression name="isMovies" nosuffix="true">name=movies</expression></expressions>
  <submenu include="Sub" level="1">
    <property name="p" condition="$EXP[isMovies]">yes</property>
    <var name="v"><value condition="$EXP[isMovies]">also</value></var>
    <controls><control type="list"><label>[$PROPERTY[p]|$PROPERTY[v]]</label></control></controls>
  </submenu>
</templates>""")
    assert "[yes|also]" in include_text(root, "skinshortcuts-Sub")


EXPRESSIONS = """<expressions>
    <expression name="outer">$EXP[inner] + a</expression>
    <expression name="inner">b</expression>
    <expression name="named">name=$PROPERTY[name]</expression>
  </expressions>"""


def test_nested_expression_in_controls(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An expression inside an expression expands in submenu controls, as in menu templates."""
    root, _ = build(tmp_path, monkeypatch, f"""<templates>{EXPRESSIONS}
  <submenu include="Sub" level="1">
    <controls><control type="list"><visible>$EXP[outer]</visible></control></controls>
  </submenu>
  <template include="T" menu="mainmenu">
    <controls><control type="list"><visible>$EXP[outer]</visible></control></controls>
  </template>
</templates>""")
    assert "<visible>[[b] + a]</visible>" in include_text(root, "skinshortcuts-template-T")
    assert "<visible>[[b] + a]</visible>" in include_text(root, "skinshortcuts-Sub")


def test_property_inside_an_expression_in_controls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A $PROPERTY in an expression's value resolves in submenu controls, as in menu templates."""
    root, _ = build(tmp_path, monkeypatch, f"""<templates>{EXPRESSIONS}
  <submenu include="Sub" level="1">
    <controls><control type="list"><visible>$EXP[named]</visible></control></controls>
  </submenu>
  <template include="T" menu="mainmenu">
    <controls><control type="list"><visible>$EXP[named]</visible></control></controls>
  </template>
</templates>""")
    assert "<visible>[name=movies]</visible>" in include_text(root, "skinshortcuts-template-T")
    assert "<visible>[name=movies]</visible>" in include_text(root, "skinshortcuts-Sub")


def test_unknown_insert_is_reported(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An insert naming no items template is reported in a submenu template, as in menu ones."""
    _, notified = build(tmp_path, monkeypatch, """<templates>
  <submenu include="Sub" level="1">
    <controls><control type="list"><skinshortcuts insert="nope" /></control></controls>
  </submenu>
</templates>""")
    assert notified == ["Items Template Error: 'nope' not defined"]


@pytest.mark.parametrize("include", ["skinshortcuts-template-T", "skinshortcuts-Sub"])
def test_property_refs_in_property_and_var_values(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, include: str
) -> None:
    """A $PROPERTY inside a property or var value resolves in both template kinds."""
    body = """<property name="p">x-$PROPERTY[name]</property>
    <var name="v"><value>y-$PROPERTY[name]</value></var>
    <controls><control type="list"><label>$PROPERTY[p]|$PROPERTY[v]</label></control></controls>"""
    root, _ = build(tmp_path, monkeypatch, f"""<templates>
  <submenu include="Sub" level="1">{body}</submenu>
  <template include="T" menu="mainmenu">{body}</template>
</templates>""")
    assert "<label>x-movies|y-movies</label>" in include_text(root, include)


@pytest.mark.parametrize("include", ["skinshortcuts-template-T", "skinshortcuts-Sub"])
def test_item_context_holds_menu_defaults_label2_and_visible(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, include: str
) -> None:
    """The main item's context holds its menu defaults, label2 and visible in both kinds."""
    body = """<controls><control type="list">
      <label>[$PROPERTY[d]|$PROPERTY[label2]|$PROPERTY[visible]]</label>
    </control></controls>"""
    root, _ = build(
        tmp_path, monkeypatch, f"""<templates>
  <submenu include="Sub" level="1">{body}</submenu>
  <template include="T" menu="mainmenu">{body}</template>
</templates>""",
        defaults={"d": "dv"}, label2="L2", item_visible="Player.HasMedia",
    )
    assert "<label>[dv|L2|Player.HasMedia]</label>" in include_text(root, include)


def test_level_submenu_context_keeps_the_submenu_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """$PROPERTY[menu] in a level submenu template names the submenu, not the main menu."""
    root, _ = build(tmp_path, monkeypatch, """<templates>
  <submenu include="Sub" level="1">
    <controls><control type="list"><label>$PROPERTY[menu]</label></control></controls>
  </submenu>
</templates>""")
    assert "<label>mainmenu/movies</label>" in include_text(root, "skinshortcuts-Sub")


@pytest.mark.parametrize(
    ("properties", "expected"), [({}, "movies"), ({"SubmenuVisibility": "custom"}, "custom")]
)
@pytest.mark.parametrize("include", ["skinshortcuts-template-T", "skinshortcuts-Sub"])
def test_submenu_visibility_is_the_item_name_unless_the_item_sets_one(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    include: str,
    properties: dict[str, str],
    expected: str,
) -> None:
    """submenuVisibility follows the includes rule in both template kinds, any case."""
    body = """<controls><control type="list">
      <label>$PROPERTY[submenuVisibility]</label>
    </control></controls>"""
    root, _ = build(
        tmp_path, monkeypatch, f"""<templates>
  <submenu include="Sub" level="1">{body}</submenu>
  <template include="T" menu="mainmenu">{body}</template>
</templates>""",
        properties=properties,
    )
    assert f"<label>{expected}</label>" in include_text(root, include)


def test_items_template_reads_its_item_submenu_visibility(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An inserted items template reads submenuVisibility as its own item's name."""
    root, _ = build(tmp_path, monkeypatch, """<templates>
  <template items="rows">
    <controls>
      <control type="button"><label>$PROPERTY[submenuVisibility]</label></control>
    </controls>
  </template>
  <submenu include="Sub" level="1">
    <controls><control type="list"><skinshortcuts insert="rows" /></control></controls>
  </submenu>
</templates>""")
    assert "<label>a</label>" in include_text(root, "skinshortcuts-Sub")


def test_parent_and_if_in_values_stay_as_written_and_are_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """$PARENT and $IF in submenu property and var values stay as written, each reported."""
    root, notified = build(tmp_path, monkeypatch, """<templates>
  <submenu include="Sub" level="1">
    <property name="p">$PARENT[name]</property>
    <var name="v"><value>$IF[name=movies THEN a ELSE b]</value></var>
    <controls><control type="list"><label>$PROPERTY[p]|$PROPERTY[v]</label></control></controls>
  </submenu>
</templates>""")
    assert "<label>$PARENT[name]|$IF[name=movies THEN a ELSE b]</label>" in include_text(
        root, "skinshortcuts-Sub"
    )
    assert notified == [
        "Submenu Template Error: 'Sub' uses $IF",
        "Submenu Template Error: 'Sub' uses $PARENT",
    ]
