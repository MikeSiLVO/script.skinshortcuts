"""View selection dialogs."""

from __future__ import annotations

from typing import TYPE_CHECKING

try:
    import xbmc
    import xbmcgui

    IN_KODI = True
except ImportError:
    IN_KODI = False

from ..localize import LANGUAGE, resolve_label
from ..log import get_logger
from .pickers import picker_select

if TYPE_CHECKING:
    from ..models.views import ViewConfig, ViewContent
    from ..userdata import UserData

log = get_logger("ViewDialog")


def show_view_browser(
    config: ViewConfig,
    userdata: UserData,
) -> bool:
    """Show hierarchical view browser for managing all view settings."""
    if not IN_KODI or not config.content_rules:
        return False

    _set_dialog_property(True)
    try:
        changed = _browse_view_menu(config, userdata)
        return changed
    finally:
        _set_dialog_property(False)


def show_view_picker(
    config: ViewConfig,
    userdata: UserData,
    content: str,
    plugin: str = "",
) -> bool:
    """Show view picker for a specific content type."""
    if not IN_KODI:
        return False

    content_rule = config.get_content(content)
    if not content_rule:
        log.warning(f"Unknown content type: {content}")
        return False

    _set_dialog_property(True)
    try:
        source = plugin if plugin else "library"
        return _pick_view_for_content(config, userdata, content_rule, source)
    finally:
        _set_dialog_property(False)


def _set_dialog_property(active: bool) -> None:
    """Set/clear the SkinShortcuts.ViewDialog window property."""
    if not IN_KODI:
        return
    home = xbmcgui.Window(10000)
    if active:
        home.setProperty("SkinShortcuts.ViewDialog", "true")
    else:
        home.clearProperty("SkinShortcuts.ViewDialog")


def _browse_view_menu(config: ViewConfig, userdata: UserData) -> bool:
    """Browse the view menu: library and plugin submenus, plus view resets."""
    changed = False
    last = -1

    while True:
        plugin_overrides = sorted(_get_all_plugin_overrides(userdata))
        items = _view_menu_rows(plugin_overrides)
        selected = picker_select(
            "viewmenu", LANGUAGE(32185), items, useDetails=True, preselect=min(last, len(items) - 1)
        )

        if selected == -1:
            break
        last = selected

        if selected == 0:
            library = xbmc.getLocalizedString(14022)
            changed |= _browse_source_menu(config, userdata, "library", library)
        elif selected == 1:
            changed |= _browse_plugins_menu(config, userdata)
        elif selected < 2 + len(plugin_overrides):
            plugin_id = plugin_overrides[selected - 2]
            if _confirm_reset(LANGUAGE(32198) % plugin_id):
                _clear_plugin_views(userdata, plugin_id)
                changed = True
        elif selected == 2 + len(plugin_overrides):
            if _confirm_reset(LANGUAGE(32187)):
                userdata.views.pop("library", None)
                changed = True
        elif _confirm_reset(LANGUAGE(32188)):
            _clear_all_plugin_views(userdata)
            changed = True

    return changed


def _view_menu_rows(plugin_overrides: list[str]) -> list[xbmcgui.ListItem]:
    """Build the view menu rows: library, plugins, then the reset rows."""
    items = [
        xbmcgui.ListItem(f"{xbmc.getLocalizedString(14022)} >", offscreen=True),
        xbmcgui.ListItem(f"{xbmc.getLocalizedString(24001)} >", offscreen=True),
    ]
    items[0].setArt({"icon": "DefaultFolder.png"})
    items[1].setArt({"icon": "DefaultAddonProgram.png"})
    items[0].setProperty("name", "library")
    items[1].setProperty("name", "plugins")

    for plugin_id in plugin_overrides:
        item = xbmcgui.ListItem(LANGUAGE(32189) % plugin_id, offscreen=True)
        item.setArt({"icon": "DefaultAddonVideo.png"})
        item.setProperty("name", plugin_id)
        item.setProperty("reset", "true")
        items.append(item)

    reset_library = xbmcgui.ListItem(LANGUAGE(32164), offscreen=True)
    reset_library.setArt({"icon": "DefaultIconWarning.png"})
    reset_library.setProperty("name", "library")
    reset_library.setProperty("reset", "true")
    items.append(reset_library)

    reset_plugins = xbmcgui.ListItem(LANGUAGE(32165), offscreen=True)
    reset_plugins.setArt({"icon": "DefaultIconWarning.png"})
    reset_plugins.setProperty("name", "plugins")
    reset_plugins.setProperty("reset", "true")
    items.append(reset_plugins)
    return items


def _browse_source_menu(
    config: ViewConfig,
    userdata: UserData,
    source: str,
    title: str,
) -> bool:
    """Browse library or plugin content types and the view set for each."""
    changed = False
    rules = _get_pickable_content(config)
    last = -1

    while True:
        items = []
        for content in rules:
            current_view = userdata.get_view(source, content.name)

            default_id = content.get_default(is_plugin=source != "library")

            view_id = current_view or default_id
            view_label = ""
            if view_id:
                view = config.get_view(view_id)
                if view:
                    view_label = resolve_label(view.label)

            item = xbmcgui.ListItem(resolve_label(content.label), offscreen=True)
            item.setLabel2(view_label)
            item.setArt({"icon": content.icon or "DefaultFolder.png"})
            item.setProperty("name", content.name)
            items.append(item)

        selected = picker_select("content", title, items, useDetails=True, preselect=last)

        if selected == -1:
            break
        last = selected

        content = rules[selected]
        if _pick_view_for_content(config, userdata, content, source):
            changed = True

    return changed


def _browse_plugins_menu(config: ViewConfig, userdata: UserData) -> bool:
    """Browse plugin content types and the view set for each, plus a row to add an override."""
    changed = False
    rules = _get_pickable_content(config)
    last = -1

    while True:
        items = []

        for content in rules:
            current_view = userdata.get_view("plugins", content.name)
            default_id = content.get_default(is_plugin=True)

            view_id = current_view or default_id
            view_label = ""
            if view_id:
                view = config.get_view(view_id)
                if view:
                    view_label = resolve_label(view.label)

            item = xbmcgui.ListItem(resolve_label(content.label), offscreen=True)
            item.setLabel2(view_label)
            item.setArt({"icon": content.icon or "DefaultFolder.png"})
            item.setProperty("name", content.name)
            items.append(item)

        add_override = xbmcgui.ListItem(f"{LANGUAGE(32166)} >", offscreen=True)
        add_override.setArt({"icon": "DefaultAddonProgram.png"})
        items.append(add_override)

        selected = picker_select(
            "content", xbmc.getLocalizedString(24001), items, useDetails=True, preselect=last
        )

        if selected == -1:
            break
        last = selected

        if selected < len(rules):
            content = rules[selected]
            if _pick_view_for_content(config, userdata, content, "plugins"):
                changed = True
        else:
            if _add_plugin_override(config, userdata):
                changed = True

    return changed


def _add_plugin_override(config: ViewConfig, userdata: UserData) -> bool:
    """Add a plugin override by browsing installed plugins."""
    plugins = _get_video_plugins()
    if not plugins:
        xbmcgui.Dialog().notification(LANGUAGE(32167), LANGUAGE(32168))
        return False

    last = -1
    while True:
        items = []
        for plugin_id, plugin_name in plugins:
            item = xbmcgui.ListItem(plugin_name, offscreen=True)
            item.setArt({"icon": f"special://home/addons/{plugin_id}/icon.png"})
            item.setProperty("name", plugin_id)
            items.append(item)

        selected = picker_select("addon", LANGUAGE(32169), items, useDetails=True, preselect=last)
        if selected == -1:
            return False
        last = selected

        if _pick_override_content(config, userdata, plugins[selected][0]):
            return True


def _pick_override_content(config: ViewConfig, userdata: UserData, plugin_id: str) -> bool:
    """Pick a content type and record its view for a plugin override; False if backed out."""
    rules = _get_pickable_content(config)
    last = -1

    while True:
        items = []
        for content in rules:
            item = xbmcgui.ListItem(resolve_label(content.label), offscreen=True)
            item.setArt({"icon": content.icon or "DefaultFolder.png"})
            item.setProperty("name", content.name)
            items.append(item)

        selected = picker_select("content", LANGUAGE(32186), items, useDetails=True, preselect=last)
        if selected == -1:
            return False
        last = selected

        if _pick_view_for_content(config, userdata, rules[selected], plugin_id):
            return True


def _pick_view_for_content(
    config: ViewConfig,
    userdata: UserData,
    content: ViewContent,
    source: str,
) -> bool:
    """Pick and record a view for a content type from those its rule lists."""
    views = config.get_views_for_content(content.name)
    if not views:
        return False

    current_view = userdata.get_view(source, content.name)

    if source == "library":
        default_view = content.get_default(is_plugin=False)
    elif source == "plugins":
        default_view = content.get_default(is_plugin=True)
    else:
        generic_view = userdata.get_view("plugins", content.name)
        default_view = generic_view or content.get_default(is_plugin=True)

    preselect = -1
    items = []

    for i, view in enumerate(views):
        label = resolve_label(view.label)
        is_current = view.id == current_view
        is_default_fallback = view.id == default_view and preselect == -1
        if is_current or is_default_fallback:
            preselect = i

        item = xbmcgui.ListItem(label, offscreen=True)
        if view.id == default_view:
            item.setLabel2(xbmc.getLocalizedString(571))
            item.setProperty("default", "true")
        icon = view.icon or "DefaultFolder.png"
        item.setArt({"icon": icon, "thumb": icon})
        item.setProperty("name", view.id)
        item.setProperty("content", content.name)
        items.append(item)

    title = LANGUAGE(32199) % resolve_label(content.label)
    selected = picker_select("view", title, items, useDetails=True, preselect=preselect)

    if selected == -1:
        return False

    view = views[selected]
    userdata.set_view(source, content.name, view.id)
    log.debug(f"Set view for {source}.{content.name} = {view.id}")
    return True


def _get_video_plugins() -> list[tuple[str, str]]:
    """Get list of installed video plugins."""
    if not IN_KODI:
        return []

    import json

    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "Addons.GetAddons",
        "params": {
            "type": "xbmc.python.pluginsource",
            "content": "video",
            "properties": ["name"],
        },
    }

    try:
        response = json.loads(xbmc.executeJSONRPC(json.dumps(request)))
    except (ValueError, TypeError):
        return []

    if "error" in response:
        log.warning(f"JSON-RPC error for {request['method']}: {response['error']}")
    found = (response.get("result") or {}).get("addons") or []
    plugins = [(plugin["addonid"], plugin.get("name") or plugin["addonid"]) for plugin in found]
    return sorted(plugins, key=lambda x: x[1].lower())


def _get_pickable_content(config: ViewConfig) -> list[ViewContent]:
    """Get the content types with at least two views to pick from."""
    return [c for c in config.content_rules if len(config.get_views_for_content(c.name)) > 1]


def _get_all_plugin_overrides(userdata: UserData) -> list[str]:
    """Get list of plugin IDs with view overrides."""
    plugins = []
    for source in userdata.views:
        if source not in ("library", "plugins"):
            plugins.append(source)
    return plugins


def _clear_plugin_views(userdata: UserData, plugin_id: str) -> None:
    """Clear all view selections for a specific plugin."""
    userdata.views.pop(plugin_id, None)


def _clear_all_plugin_views(userdata: UserData) -> None:
    """Clear generic plugin default and all plugin-specific overrides."""
    userdata.views.pop("plugins", None)
    plugins = [k for k in userdata.views if k not in ("library", "plugins")]
    for plugin_id in plugins:
        del userdata.views[plugin_id]


def _confirm_reset(message: str) -> bool:
    """Show confirmation dialog for reset action."""
    if not IN_KODI:
        return False
    return xbmcgui.Dialog().yesno(LANGUAGE(32170), message)
