"""Building includes from RunScript: the hash stored per output and the skin reload."""

from __future__ import annotations

from pathlib import Path

import pytest
import xbmc

from skinshortcuts import entry, hashing, userdata
from skinshortcuts.constants import INCLUDES_FILE

MENUS_XML = """<menus>
  <menu name="mainmenu">
    <item name="movies"><label>Movies</label><action>Noop</action></item>
  </menu>
</menus>"""


@pytest.fixture
def skin(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, list[Path], list[str]]:
    """Shortcuts folder, two output folders and the builtins Kodi was asked to run."""
    shortcuts = tmp_path / "shortcuts"
    shortcuts.mkdir()
    (shortcuts / "menus.xml").write_text(MENUS_XML, encoding="utf-8")
    outputs = [tmp_path / "16x9", tmp_path / "21x9"]
    for output in outputs:
        output.mkdir()
    builtins: list[str] = []
    monkeypatch.setattr(userdata, "get_userdata_path", lambda: str(tmp_path / "userdata.json"))
    monkeypatch.setattr(hashing, "get_hash_file_path", lambda: str(tmp_path / "hashes"))
    monkeypatch.setattr(entry, "get_output_paths", lambda: [str(output) for output in outputs])
    monkeypatch.setattr(xbmc, "executebuiltin", builtins.append)
    return shortcuts, outputs, builtins


def stored_includes(outputs: list[Path]) -> list[str | None]:
    """Stored includes hash for each output, in order."""
    stored = hashing.read_stored_hashes()
    return [stored.get(f"includes:{output}") for output in outputs]


def test_first_build_stores_each_output_and_reloads(skin) -> None:
    """A first build stores the hash of every includes file it wrote, then reloads the skin."""
    shortcuts, outputs, builtins = skin
    assert entry.build_includes(str(shortcuts))
    written = [hashing.hash_file(output / INCLUDES_FILE) for output in outputs]
    assert None not in written
    assert stored_includes(outputs) == written
    assert builtins == ["ReloadSkin()"]


def test_unchanged_output_skips_the_reload(skin) -> None:
    """A forced build that writes the same includes keeps the hashes and does not reload."""
    shortcuts, outputs, builtins = skin
    entry.build_includes(str(shortcuts))
    first = stored_includes(outputs)
    builtins.clear()
    assert entry.build_includes(str(shortcuts), force=True)
    assert stored_includes(outputs) == first
    assert builtins == []


def test_first_output_changed_alone_reloads(skin) -> None:
    """A forced build that rewrites only the first output still reloads the skin."""
    shortcuts, outputs, builtins = skin
    entry.build_includes(str(shortcuts))
    first = stored_includes(outputs)
    builtins.clear()
    (outputs[0] / INCLUDES_FILE).write_text("<includes />", encoding="utf-8")
    assert entry.build_includes(str(shortcuts), force=True)
    assert stored_includes(outputs) == first
    assert builtins == ["ReloadSkin()"]
