"""User-set visible round-trips through userdata."""

from __future__ import annotations

import json

from skinshortcuts.models.menu import Action, MenuItem
from skinshortcuts.userdata import (
    MenuDiff,
    MenuItemDiff,
    UserData,
    _apply_diff,
    _create_item_from_diff,
    load_userdata,
)


def test_override_visible_serializes_and_loads():
    override = MenuItemDiff(name="cancel", item_visible="System.HasAlarm(x)", is_new=True)
    userdata = UserData(menus={"powermenu": MenuDiff(items=[override])})

    data = userdata.to_dict()
    item_data = data["menus"]["powermenu"]["items"][0]
    assert item_data["visible"] == "System.HasAlarm(x)"

    restored = UserData.from_dict(data)
    restored_override = restored.menus["powermenu"].items[0]
    assert restored_override.item_visible == "System.HasAlarm(x)"


def test_saved_visible_key_keeps_the_file_readable(tmp_path):
    """A userdata file with a visible entry loads whole, not as skin defaults."""
    path = tmp_path / "userdata.json"
    path.write_text(json.dumps({"menus": {"powermenu": {"items": [
        {"name": "cancel", "label": "Mine", "visible": "System.HasAlarm(x)"},
        {"name": "quit", "label": "Bye"},
    ]}}}), encoding="utf-8")

    items = load_userdata(str(path)).menus["powermenu"].items
    assert [(i.label, i.item_visible) for i in items] == [
        ("Mine", "System.HasAlarm(x)"), ("Bye", None),
    ]
    assert not path.with_name("userdata.json.bak").exists()


def test_override_visible_applies_to_existing_item():
    default = MenuItem(
        name="cancel",
        label="Cancel",
        actions=[Action(action="CancelAlarm(x)")],
        item_visible="",
    )
    override = MenuItemDiff(name="cancel", item_visible="System.HasAlarm(x)")

    merged = _apply_diff(default, override)
    assert merged.item_visible == "System.HasAlarm(x)"


def test_override_visible_falls_back_to_default():
    default = MenuItem(name="x", label="X", item_visible="Library.HasContent(movies)")
    override = MenuItemDiff(name="x", label="Renamed")

    merged = _apply_diff(default, override)
    assert merged.item_visible == "Library.HasContent(movies)"


def test_new_item_from_override_preserves_visible():
    override = MenuItemDiff(
        name="cancel",
        label="Cancel Alarm",
        actions=[Action(action="CancelAlarm(x)")],
        item_visible="System.HasAlarm(x)",
        is_new=True,
    )

    item = _create_item_from_diff(override)
    assert item.item_visible == "System.HasAlarm(x)"


def test_legacy_userdata_without_visible_still_loads():
    legacy_data = {
        "menus": {
            "main": {
                "items": [
                    {"name": "movies", "label": "Movies"},
                ]
            }
        }
    }

    restored = UserData.from_dict(legacy_data)
    item = restored.menus["main"].items[0]
    assert item.item_visible is None
