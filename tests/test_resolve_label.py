"""String IDs in labels: the add-on's own range, Kodi's strings and the $LOCALIZE fallback."""

from __future__ import annotations

import pytest
import xbmc
import xbmcaddon

from skinshortcuts.localize import resolve_label


@pytest.fixture(autouse=True)
def strings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fake Kodi's strings, $LOCALIZE info labels and add-on strings, each with its own IDs."""
    kodi = {744: "Files", 32001: "Kodi 32001"}
    info = {"$LOCALIZE[31000]": "Skin string"}
    addon = {32001: "Add-on 32001"}
    monkeypatch.setattr(xbmc, "getLocalizedString", lambda num: kodi.get(num, ""))
    monkeypatch.setattr(xbmc, "getInfoLabel", lambda key: info.get(key, ""))
    fake_addon = type(xbmcaddon.Addon())
    monkeypatch.setattr(fake_addon, "getLocalizedString", lambda _self, num: addon.get(num, ""))


def test_addon_range_reads_the_addon_strings() -> None:
    """An ID from 32000 to 32999 reads this add-on's strings, not Kodi's."""
    assert resolve_label("32001") == "Add-on 32001"


def test_kodi_id_falls_back_to_localize() -> None:
    """A Kodi ID reads Kodi's string, then its $LOCALIZE info label when that is empty."""
    assert resolve_label("744") == "Files"
    assert resolve_label("31000") == "Skin string"


def test_unknown_id_stays_as_written() -> None:
    """An ID neither lookup knows comes back unchanged, in either range."""
    assert resolve_label("99999") == "99999"
    assert resolve_label("32999") == "32999"


def test_localize_refs_resolve_in_place() -> None:
    """Each $LOCALIZE reference in a label resolves in place; an unknown one stays."""
    label = "$LOCALIZE[744] / $LOCALIZE[31000] / $LOCALIZE[99999]"
    assert resolve_label(label) == "Files / Skin string / $LOCALIZE[99999]"
