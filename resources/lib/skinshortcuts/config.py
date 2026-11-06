"""Skin configuration loader."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field, replace
from itertools import chain
from pathlib import Path

from .builders.includes import IncludesBuilder
from .constants import (
    BACKGROUNDS_FILE,
    MENUS_FILE,
    PROPERTIES_FILE,
    TEMPLATES_FILE,
    VIEWS_FILE,
    WIDGETS_FILE,
)
from .loaders.background import load_backgrounds
from .loaders.base import iter_nested
from .loaders.menu import load_menus
from .loaders.property import load_properties
from .loaders.template import load_templates
from .loaders.views import load_views
from .loaders.widget import load_widgets
from .migrations import apply_overrides
from .models.background import Background, BackgroundConfig, BackgroundGroup
from .models.menu import IconOverrides, Menu, MenuItem, SubDialog, submenu_key
from .models.override import Override
from .models.property import PropertySchema
from .models.template import TemplateSchema
from .models.views import ViewConfig
from .models.widget import Widget, WidgetConfig, WidgetGroup
from .userdata import (
    UserData,
    _create_item_from_diff,
    load_userdata,
    merge_menu,
)


@dataclass
class SkinConfig:
    """Complete skin shortcuts configuration."""

    menus: list[Menu] = field(default_factory=list)
    default_menus: list[Menu] = field(default_factory=list)
    _widget_config: WidgetConfig = field(default_factory=WidgetConfig)
    _background_config: BackgroundConfig = field(default_factory=BackgroundConfig)
    _view_config: ViewConfig = field(default_factory=ViewConfig)
    userdata: UserData = field(default_factory=UserData)
    templates: TemplateSchema = field(default_factory=TemplateSchema)
    property_schema: PropertySchema = field(default_factory=PropertySchema)
    subdialogs: list[SubDialog] = field(default_factory=list)
    icon_overrides: IconOverrides = field(default_factory=IconOverrides)
    action_overrides: list[Override] = field(default_factory=list)
    submenu_path_all: bool = False
    userdata_path: str | None = None
    migrated: int = 0

    @property
    def widgets(self) -> list[Widget]:
        """Get list of widgets."""
        return self._widget_config.widgets

    @property
    def widget_groupings(self) -> list:
        """Get widget groupings for picker dialog."""
        return self._widget_config.groupings

    @property
    def backgrounds(self) -> list[Background]:
        """Get list of backgrounds."""
        return self._background_config.backgrounds

    @property
    def background_groupings(self) -> list:
        """Get background groupings for picker dialog."""
        return self._background_config.groupings

    @property
    def view_config(self) -> ViewConfig:
        """Get view configuration."""
        return self._view_config

    @classmethod
    def load(
        cls,
        shortcuts_path: str | Path,
        load_user: bool = True,
        userdata_path: str | None = None,
    ) -> SkinConfig:
        """Load configuration from shortcuts directory, merged with userdata unless skipped."""
        path = Path(shortcuts_path)

        menu_config = load_menus(path / MENUS_FILE)
        widgets = load_widgets(path / WIDGETS_FILE)
        backgrounds = load_backgrounds(
            path / BACKGROUNDS_FILE, icon_overrides=menu_config.icon_overrides
        )
        templates = load_templates(path / TEMPLATES_FILE)
        property_schema = load_properties(path / PROPERTIES_FILE)
        views = load_views(path / VIEWS_FILE)

        userdata = load_userdata(userdata_path) if load_user else UserData()
        migrated = (
            apply_overrides(userdata, property_schema, widgets, backgrounds) if load_user else 0
        )

        icon_overrides = menu_config.icon_overrides
        template_map = {m.name: m for m in menu_config.menus if m.is_submenu}
        referenced = _find_referenced_templates(menu_config.menus, userdata, template_map)

        menus = []
        for menu in menu_config.menus:
            diff = userdata.menus.get(menu.name)
            if not menu.is_submenu:
                merged = merge_menu(menu, diff, icon_overrides)
                menus.append(merged)
                menus.extend(_expand_submenus(merged, template_map, userdata, icon_overrides))
            elif menu.name not in referenced:
                # source="N" lookups read flat keys; merge user customizations there too
                menus.append(merge_menu(menu, diff, icon_overrides) if diff else menu)

        skin_menu_names = {m.name for m in menu_config.menus}
        menus.extend(_create_user_menus(userdata, skin_menu_names, icon_overrides))

        return cls(
            menus=menus,
            default_menus=copy.deepcopy(menu_config.menus),
            _widget_config=widgets,
            _background_config=backgrounds,
            _view_config=views,
            userdata=userdata,
            templates=templates,
            property_schema=property_schema,
            subdialogs=menu_config.subdialogs,
            icon_overrides=menu_config.icon_overrides,
            action_overrides=menu_config.action_overrides,
            submenu_path_all=menu_config.submenu_path_all,
            userdata_path=userdata_path,
            migrated=migrated,
        )

    def get_widget(self, widget_name: str) -> Widget | None:
        """Get widget by name, top level first, then nested in groupings."""
        nested = iter_nested(self.widget_groupings, Widget, WidgetGroup)
        return next((w for w in chain(self.widgets, nested) if w.name == widget_name), None)

    def get_background(self, bg_name: str) -> Background | None:
        """Get background by name, top level first, then nested in groupings."""
        nested = iter_nested(self.background_groupings, Background, BackgroundGroup)
        return next((b for b in chain(self.backgrounds, nested) if b.name == bg_name), None)

    def get_menu(self, menu_name: str) -> Menu | None:
        """Get menu by name."""
        for menu in self.menus:
            if menu.name == menu_name:
                return menu
        return None

    def get_default_menu(self, menu_name: str) -> Menu | None:
        """Get original skin default menu by name (before userdata merge)."""
        for menu in self.default_menus:
            if menu.name == menu_name:
                return menu
        return None

    def build_includes(self, output_path: str | Path) -> None:
        """Build and write includes.xml (including templates if present)."""
        self.build_includes_from_menus(output_path, self.menus)

    def build_includes_from_menus(
        self, output_path: str | Path, menus: list[Menu]
    ) -> None:
        """Build and write includes.xml; sub-properties filled in place, overrides on copies."""
        for menu in menus:
            self.resolve_item_properties(menu)
        menus = [_apply_action_overrides(menu, self.action_overrides) for menu in menus]

        builder = IncludesBuilder(
            menus=menus,
            templates=self.templates,
            property_schema=self.property_schema,
            view_config=self._view_config,
            userdata=self.userdata,
            subdialogs=self.subdialogs,
            submenu_path_all=self.submenu_path_all,
        )
        builder.write(output_path)

    def derived_item_properties(self, item: MenuItem) -> dict[str, str]:
        """Widget/background sub-properties the item's names imply; labels stay $LOCALIZE."""
        derived: dict[str, str] = {}

        for key, name in item.properties.items():
            if not name:
                continue
            base, _, slot = key.partition(".")
            if slot and not slot.isdigit():
                continue
            tail = f".{slot}" if slot else ""
            if base == "background":
                bg = self.get_background(name)
                if bg:
                    derived[f"backgroundLabel{tail}"] = bg.label
                    derived[f"backgroundPath{tail}"] = bg.path
                    derived[f"backgroundType{tail}"] = bg.type_name
            elif base == "widget":
                widget = self.get_widget(name)
                if widget:
                    derived[f"widgetLabel{tail}"] = widget.label
                    derived[f"widgetPath{tail}"] = widget.path.replace("{menuitem}", item.name)
                    derived[f"widgetType{tail}"] = widget.type
                    derived[f"widgetTarget{tail}"] = widget.target
                    derived[f"widgetSource{tail}"] = widget.source
                    derived[f"widgetLimit{tail}"] = str(widget.limit or "")
                    derived[f"widgetSortBy{tail}"] = widget.sort_by
                    derived[f"widgetSortOrder{tail}"] = widget.sort_order

        return {self.property_schema.declared_name(k): v for k, v in derived.items() if v}

    def inherited_item_properties(self, item: MenuItem, defaults: dict[str, str]) -> dict[str, str]:
        """Sub-properties of default widgets and backgrounds in slots the item leaves unset."""
        own = {k.lower() for k in item.properties}
        picks = {k: v for k, v in defaults.items() if k.lower() not in own}
        return self.derived_item_properties(replace(item, properties=picks))

    def resolve_item_properties(self, menu: Menu) -> None:
        """Fill widget/background sub-properties; user keys win, defaults beat inherited ones."""
        defaults = menu.defaults.properties
        written = {k.lower() for k in defaults}
        for item in menu.items:
            present = {k.lower() for k in item.properties}
            for key, value in self.derived_item_properties(item).items():
                if key.lower() not in present:
                    item.properties[key] = value
            for key, value in self.inherited_item_properties(item, defaults).items():
                if key.lower() not in present and key.lower() not in written:
                    item.properties[key] = value


def _find_referenced_templates(
    menus: list[Menu], userdata: UserData, template_map: dict[str, Menu]
) -> set[str]:
    """Find the submenu templates an item links, in a top-level skin menu or in userdata."""
    referenced: set[str] = set()
    for menu in menus:
        if menu.is_submenu:
            continue
        for item in menu.items:
            if item.submenu and item.submenu in template_map:
                referenced.add(item.submenu)
    for menu_diff in userdata.menus.values():
        for item_diff in menu_diff.items:
            if item_diff.submenu and item_diff.submenu in template_map:
                referenced.add(item_diff.submenu)
    return referenced


def _expand_submenus(
    menu: Menu, template_map: dict[str, Menu], userdata: UserData, icon_overrides: IconOverrides
) -> list[Menu]:
    """Expand each item's submenu into a per-item copy, from its template or the user's items."""
    instances = []
    for item in menu.items:
        template_name = item.submenu or ""
        template = template_map.get(template_name) if template_name else None
        key = submenu_key(menu.name, item.name)
        instance_diff = userdata.menus.get(key)
        if template is None:
            if instance_diff is None:
                continue
            instance = Menu(name=key, is_submenu=True, items=[
                _create_item_from_diff(item_diff, icon_overrides)
                for item_diff in instance_diff.items
            ])
        else:
            instance = merge_menu(template, instance_diff, icon_overrides)
            instance.name = key
            instance.template_origin = template_name
        instances.append(instance)
    return instances


def _create_user_menus(
    userdata: UserData, skin_menu_names: set[str], icon_overrides: IconOverrides
) -> list[Menu]:
    """Create the menus only userdata has, such as custom widget menus."""
    menus = []
    for menu_name, menu_diff in userdata.menus.items():
        if menu_name in skin_menu_names:
            continue
        # per-item submenu entries already expanded with their parent
        if "/" in menu_name:
            parent_name, _, _ = menu_name.partition("/")
            if parent_name in skin_menu_names:
                continue
        menu_type = "widgets" if menu_name.startswith("custom-") else None
        menus.append(Menu(name=menu_name, is_submenu=True, menu_type=menu_type, items=[
            _create_item_from_diff(item_diff, icon_overrides) for item_diff in menu_diff.items
        ]))
    return menus


def _apply_action_overrides(menu: Menu, overrides: list[Override]) -> Menu:
    """Apply action overrides to a copy of the menu, one hop per action; the menu is unchanged."""
    if not overrides:
        return menu

    override_map = {o.replace.lower(): o.value for o in overrides}

    items = []
    for item in menu.items:
        actions = [
            replace(action, action=override_map.get(action.action.lower(), action.action))
            for action in item.actions
        ]
        items.append(replace(item, actions=actions) if actions != item.actions else item)
    return replace(menu, items=items)
