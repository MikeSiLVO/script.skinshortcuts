"""Markers a template kind does not build are reported and left out of its output."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from skinshortcuts.builders.template import TemplateBuilder
from skinshortcuts.loaders.template import load_templates
from skinshortcuts.models.menu import Action, Menu, MenuItem

MARKERS = """<skinshortcuts include="Info" /><skinshortcuts insert="rows" />
      <skinshortcuts>onclick</skinshortcuts><skinshortcuts>visibility</skinshortcuts>"""


def build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, body: str
) -> tuple[ET.Element, list[str]]:
    """Build templates.xml over a mainmenu item with a submenu and rows; root and notifications."""
    path = tmp_path / "templates.xml"
    path.write_text(f"""<templates>
  <includes><include name="Info"><control type="image" /></include></includes>
  <template items="rows"><controls><control type="button" /></controls></template>
  {body}
</templates>""", encoding="utf-8")
    notified: list[str] = []
    for module in ("builders", "loaders"):
        monkeypatch.setattr(
            f"skinshortcuts.{module}.template.notify",
            lambda h, m, *_: notified.append(f"{h}: {m}"),
        )
    item = MenuItem(name="movies", label="Movies", actions=[Action(action="Noop")])
    menus = [
        Menu(name="mainmenu", items=[item], container="9000"),
        Menu(name="mainmenu/movies", items=[MenuItem(name="a", label="A")], is_submenu=True),
        Menu(name="movies.rows", items=[MenuItem(name="r", label="R")]),
        Menu(name="movies.inner", items=[MenuItem(name="i", label="I")]),
    ]
    return TemplateBuilder(load_templates(path), menus).build(), notified


def include_text(root: ET.Element, name: str) -> str:
    """Serialize one include, empty when it was not built."""
    elem = root.find(f"include[@name='{name}']")
    return "" if elem is None else ET.tostring(elem, encoding="unicode")


def test_items_template_reports_every_marker(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An items template builds no markers; each is reported and left out."""
    root, notified = build(tmp_path, monkeypatch, f"""
  <template items="inner"><controls><control type="button">{MARKERS}</control></controls></template>
  <template include="T" menu="mainmenu">
    <controls><control type="group"><skinshortcuts insert="inner" /></control></controls>
  </template>""")
    assert "<skinshortcuts" not in include_text(root, "skinshortcuts-template-T")
    assert notified == [
        "Items Template Error: 'inner' has <skinshortcuts include>",
        "Items Template Error: 'inner' has <skinshortcuts insert>",
        "Items Template Error: 'inner' has <skinshortcuts>onclick</skinshortcuts>",
        "Items Template Error: 'inner' has <skinshortcuts>visibility</skinshortcuts>",
    ]


def test_raw_template_reports_markers_it_does_not_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A raw template builds its visibility marker and reports and drops the rest."""
    root, notified = build(tmp_path, monkeypatch, f"""
  <template include="R" build="true" menu="mainmenu">
    <controls><control type="list">{MARKERS}</control></controls>
  </template>""")
    out = include_text(root, "skinshortcuts-template-R")
    assert "<skinshortcuts" not in out
    assert "<visible>" in out
    assert notified == [
        "Template Error: raw template 'R' has <skinshortcuts include>",
        "Template Error: raw template 'R' has <skinshortcuts insert>",
        "Template Error: raw template 'R' has <skinshortcuts>onclick</skinshortcuts>",
    ]


def test_submenu_template_reports_markers_it_does_not_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A submenu template builds its insert marker and reports and drops the rest."""
    root, notified = build(tmp_path, monkeypatch, f"""
  <submenu include="Sub" level="1">
    <controls><control type="list">{MARKERS}</control></controls>
  </submenu>""")
    out = include_text(root, "skinshortcuts-Sub")
    assert "<skinshortcuts" not in out
    assert '<control type="button" />' in out
    assert notified == [
        "Submenu Template Error: 'Sub' uses <skinshortcuts include>",
        "Submenu Template Error: 'Sub' uses <skinshortcuts>onclick</skinshortcuts>",
        "Submenu Template Error: 'Sub' uses <skinshortcuts>visibility</skinshortcuts>",
    ]
