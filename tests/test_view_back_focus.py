"""Back in the view browser reopens the parent list on the row the user came from."""

from __future__ import annotations

import pytest
import xbmcgui
from harness import FakeListItem

from skinshortcuts.dialog import views
from skinshortcuts.models.views import View, ViewConfig, ViewContent
from skinshortcuts.userdata import UserData

CONFIG = ViewConfig(
    views=[View("50", "List"), View("51", "Wall")],
    content_rules=[
        ViewContent("movies", "Movies", "", ["50", "51"], "50"),
        ViewContent("tvshows", "TV shows", "", ["50", "51"], "50"),
    ],
)


@pytest.fixture
def selects(monkeypatch: pytest.MonkeyPatch) -> tuple[list[tuple[str, int]], list[int]]:
    """Record each select's picker kind and preselect, answering it from a queue."""
    seen: list[tuple[str, int]] = []
    answers: list[int] = []

    class Dialog:
        def select(self, *_a, preselect: int = -1, **_k) -> int:
            kind = xbmcgui.Window(10000).getProperty("skinshortcuts-picker")
            seen.append((kind, preselect))
            return answers.pop(0)

    monkeypatch.setattr(xbmcgui, "Dialog", Dialog)
    monkeypatch.setattr(xbmcgui, "ListItem", FakeListItem)
    monkeypatch.setattr(views, "LANGUAGE", lambda _id: "%s")
    return seen, answers


def test_top_menu_reopens_on_the_submenu_row(
    selects: tuple[list[tuple[str, int]], list[int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    seen, answers = selects
    monkeypatch.setattr(views, "_browse_plugins_menu", lambda *_a: False)
    answers += [1, -1]
    views._browse_view_menu(CONFIG, UserData())
    assert seen == [("viewmenu", -1), ("viewmenu", 1)]


def test_top_menu_stays_in_range_after_a_reset_drops_a_row(
    selects: tuple[list[tuple[str, int]], list[int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    seen, answers = selects
    monkeypatch.setattr(views, "_confirm_reset", lambda _m: True)
    userdata = UserData()
    userdata.views["plugin.a"] = {"movies": "51"}
    answers += [4, -1]
    views._browse_view_menu(CONFIG, userdata)
    assert seen == [("viewmenu", -1), ("viewmenu", 3)]


def test_library_list_reopens_on_the_content_row(
    selects: tuple[list[tuple[str, int]], list[int]],
) -> None:
    seen, answers = selects
    answers += [1, -1, -1]
    views._browse_source_menu(CONFIG, UserData(), "library", "Library")
    assert seen == [("content", -1), ("view", 0), ("content", 1)]


def test_addons_list_reopens_on_the_add_override_row(
    selects: tuple[list[tuple[str, int]], list[int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    seen, answers = selects
    monkeypatch.setattr(views, "_add_plugin_override", lambda *_a: False)
    answers += [2, -1]
    views._browse_plugins_menu(CONFIG, UserData())
    assert seen == [("content", -1), ("content", 2)]


def test_override_backs_out_one_level_at_a_time(
    selects: tuple[list[tuple[str, int]], list[int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    seen, answers = selects
    monkeypatch.setattr(views, "_get_video_plugins", lambda: [("plugin.a", "A"), ("plugin.b", "B")])
    answers += [1, 1, -1, -1, -1]
    assert views._add_plugin_override(CONFIG, UserData()) is False
    assert seen == [("addon", -1), ("content", -1), ("view", 0), ("content", 1), ("addon", 1)]


def test_override_returns_once_a_view_is_picked(
    selects: tuple[list[tuple[str, int]], list[int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    seen, answers = selects
    monkeypatch.setattr(views, "_get_video_plugins", lambda: [("plugin.a", "A")])
    userdata = UserData()
    answers += [0, 1, 1]
    assert views._add_plugin_override(CONFIG, userdata) is True
    assert userdata.views["plugin.a"] == {"tvshows": "51"}
    assert [kind for kind, _ in seen] == ["addon", "content", "view"]
