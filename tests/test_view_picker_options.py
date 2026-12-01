"""The view browser sets name, reset, content and default properties on its rows."""

from __future__ import annotations

import pytest
import xbmcgui
from harness import FakeListItem

from skinshortcuts.dialog import views
from skinshortcuts.models.views import View, ViewConfig, ViewContent
from skinshortcuts.userdata import UserData

CONFIG = ViewConfig(
    views=[View("50", "List"), View("51", "Wall")],
    content_rules=[ViewContent("movies", "Movies", "", ["50", "51"], "50")],
)


@pytest.fixture
def lists(monkeypatch: pytest.MonkeyPatch) -> tuple[list[list[FakeListItem]], list[int]]:
    """Record the rows of each select and answer it from a queue."""
    shown: list[list[FakeListItem]] = []
    answers: list[int] = []

    class Dialog:
        def select(self, _heading: str, items: list[FakeListItem], **_k) -> int:
            shown.append(items)
            return answers.pop(0)

    monkeypatch.setattr(xbmcgui, "Dialog", Dialog)
    monkeypatch.setattr(xbmcgui, "ListItem", FakeListItem)
    monkeypatch.setattr(views, "LANGUAGE", lambda _id: "%s")
    return shown, answers


def _props(items: list[FakeListItem], key: str) -> list[str]:
    """Each row's value for one property."""
    return [item.getProperty(key) for item in items]


def test_top_menu_names_each_row_and_flags_resets(
    lists: tuple[list[list[FakeListItem]], list[int]],
) -> None:
    shown, answers = lists
    userdata = UserData()
    userdata.views["plugin.a"] = {"movies": "51"}
    answers += [-1]
    views._browse_main_menu(CONFIG, userdata)
    assert _props(shown[0], "name") == ["library", "plugins", "plugin.a", "library", "plugins"]
    assert _props(shown[0], "reset") == ["", "", "true", "true", "true"]


def test_content_lists_name_each_content_type(
    lists: tuple[list[list[FakeListItem]], list[int]],
) -> None:
    shown, answers = lists
    answers += [-1, -1]
    views._browse_source_menu(CONFIG, UserData(), "library", "Library")
    views._browse_plugins_menu(CONFIG, UserData())
    assert _props(shown[0], "name") == ["movies"]
    assert _props(shown[1], "name") == ["movies", ""]


def test_view_list_names_each_view_and_its_content_type(
    lists: tuple[list[list[FakeListItem]], list[int]],
) -> None:
    shown, answers = lists
    answers += [-1]
    views._pick_view_for_content(CONFIG, UserData(), CONFIG.content_rules[0], "library")
    assert _props(shown[0], "name") == ["50", "51"]
    assert _props(shown[0], "content") == ["movies", "movies"]
    assert _props(shown[0], "default") == ["true", ""]


def test_addon_list_names_each_addon(
    lists: tuple[list[list[FakeListItem]], list[int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    shown, answers = lists
    monkeypatch.setattr(views, "_get_video_plugins", lambda: [("plugin.a", "A")])
    answers += [0, -1, -1]
    views._add_plugin_override(CONFIG, UserData())
    assert _props(shown[0], "name") == ["plugin.a"]
    assert _props(shown[1], "name") == ["movies"]
