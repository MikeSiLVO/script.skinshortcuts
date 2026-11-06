"""The reset and resetsubmenus actions confirm first, reset the right scope and rebuild once."""

from __future__ import annotations

import types

import pytest
import xbmcgui

from skinshortcuts import entry
from skinshortcuts import manager as manager_module


@pytest.fixture
def kodi(monkeypatch: pytest.MonkeyPatch) -> types.SimpleNamespace:
    """Record the prompt, manager calls and rebuilds an action makes; answer yes by default."""
    state = types.SimpleNamespace(seen=[], answer=True)
    fake = types.SimpleNamespace(
        reset_all_submenus=lambda: state.seen.append(("reset_all_submenus", "")),
        reset_menu=lambda menu: state.seen.append(("reset_menu", menu)),
        reset_menu_tree=lambda menu: state.seen.append(("reset_menu_tree", menu)),
        save=lambda: True,
    )

    def manager(path: str) -> types.SimpleNamespace:
        state.seen.append(("manager", path))
        return fake

    def yesno(_self, _heading: str, message: str, **_k) -> bool:
        state.seen.append(("prompt", message))
        return state.answer

    monkeypatch.setattr(manager_module, "MenuManager", manager)
    monkeypatch.setattr(
        entry, "build_includes", lambda path, **_k: state.seen.append(("build", path))
    )
    monkeypatch.setattr(entry, "get_shortcuts_path", lambda: "skin")
    monkeypatch.setattr(entry, "_skin_supported", lambda *_a, **_k: True)
    monkeypatch.setattr(entry, "LANGUAGE", lambda string_id: f"{string_id}:%s")
    monkeypatch.setattr(xbmcgui.Dialog, "yesno", yesno, raising=False)
    return state


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (
            {"type": "reset", "menu": "mainmenu"},
            [("prompt", "32195:mainmenu"), ("manager", "skin"), ("reset_menu", "mainmenu"),
             ("build", "skin")],
        ),
        (
            {"type": "reset", "menu": "mainmenu", "submenus": "TRUE", "path": "custom"},
            [("prompt", "32194:mainmenu"), ("manager", "custom"),
             ("reset_menu_tree", "mainmenu"), ("build", "custom")],
        ),
        (
            {"type": "reset", "menu": "mainmenu", "path": ""},
            [("prompt", "32195:mainmenu"), ("manager", "skin"), ("reset_menu", "mainmenu"),
             ("build", "skin")],
        ),
        ({"type": "reset"}, []),
        (
            {"type": "resetsubmenus"},
            [("prompt", "32196:%s"), ("manager", "skin"), ("reset_all_submenus", ""),
             ("build", "skin")],
        ),
    ],
    ids=["one-menu", "with-submenus", "empty-path", "no-menu", "all-submenus"],
)
def test_reset_action_runs_the_right_reset(
    kodi: types.SimpleNamespace, args: dict[str, str], expected: list[tuple[str, str]]
) -> None:
    """Each reset prompts first, then resets its own scope and rebuilds from the right path."""
    entry._dispatch(args)
    assert kodi.seen == expected


@pytest.mark.parametrize("args", [{"type": "reset", "menu": "mainmenu"}, {"type": "resetsubmenus"}])
def test_cancelled_reset_changes_nothing(kodi: types.SimpleNamespace, args: dict[str, str]) -> None:
    """Declining the prompt stops the reset before the manager loads."""
    kodi.answer = False
    entry._dispatch(args)
    assert [name for name, _ in kodi.seen] == ["prompt"]
