"""Content types with fewer than two views stay out of the view browser's content lists."""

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
        ViewContent("years", "Years", "", ["50"], "50"),
        ViewContent("tags", "Tags", "", ["50", "99"], "50"),
        ViewContent("movies", "Movies", "", ["50", "51"], "50"),
    ],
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


def test_library_list_leaves_out_single_view_types(
    lists: tuple[list[list[FakeListItem]], list[int]],
) -> None:
    shown, answers = lists
    answers += [0, -1, -1]
    views._browse_source_menu(CONFIG, UserData(), "library", "Library")
    assert _props(shown[0], "name") == ["movies"]
    assert _props(shown[1], "content") == ["movies", "movies"]


def test_addons_list_leaves_out_single_view_types(
    lists: tuple[list[list[FakeListItem]], list[int]],
) -> None:
    shown, answers = lists
    answers += [0, -1, -1]
    views._browse_plugins_menu(CONFIG, UserData())
    assert _props(shown[0], "name") == ["movies", ""]
    assert _props(shown[1], "content") == ["movies", "movies"]


def test_override_list_leaves_out_single_view_types(
    lists: tuple[list[list[FakeListItem]], list[int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    shown, answers = lists
    monkeypatch.setattr(views, "_get_video_plugins", lambda: [("plugin.a", "A")])
    answers += [0, 0, -1, -1, -1]
    views._add_plugin_override(CONFIG, UserData())
    assert _props(shown[1], "name") == ["movies"]
    assert _props(shown[2], "content") == ["movies", "movies"]


def test_direct_picker_still_shows_a_single_view(
    lists: tuple[list[list[FakeListItem]], list[int]],
) -> None:
    shown, answers = lists
    answers += [-1]
    views._pick_view_for_content(CONFIG, UserData(), CONFIG.content_rules[0], "library")
    assert _props(shown[0], "name") == ["50"]
