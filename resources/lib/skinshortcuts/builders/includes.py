"""Includes XML builder."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import TYPE_CHECKING

from ..conditions import (
    lookup,
    requires_met,
    slot_suffixes,
    suffix_property,
    used_suffixes,
    with_defaults,
)
from ..constants import extract_path_from_action
from ..models.menu import submenu_key

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ..models.menu import Action, DefaultAction, Menu, MenuItem, SubDialog
    from ..models.property import PropertySchema
    from ..models.template import TemplateSchema
    from ..models.views import ViewConfig
    from ..userdata import UserData


def onclick_actions(item: MenuItem, menu: Menu) -> list[Action | DefaultAction]:
    """An entry's onclick order: before defaults, conditional, unconditional, after defaults."""
    defaults = menu.defaults.actions
    return (
        [a for a in defaults if a.when == "before"]
        + [a for a in item.actions if a.condition]
        + [a for a in item.actions if not a.condition]
        + [a for a in defaults if a.when == "after"]
    )


def _add_conditional(parent: ET.Element, tag: str, text: str, condition: str) -> None:
    """Add a child with text, and its condition attribute when it has one."""
    child = ET.SubElement(parent, tag)
    child.text = text
    if condition:
        child.set("condition", condition)


class IncludesBuilder:
    """Builds script-skinshortcuts-includes.xml from models."""

    def __init__(
        self,
        menus: list[Menu],
        templates: TemplateSchema | None = None,
        property_schema: PropertySchema | None = None,
        view_config: ViewConfig | None = None,
        userdata: UserData | None = None,
        subdialogs: list[SubDialog] | None = None,
        submenu_path_all: bool = False,
    ):
        self.menus = menus
        self.templates = templates
        self.property_schema = property_schema
        self.view_config = view_config
        self.userdata = userdata
        self.subdialogs = subdialogs or []
        self.submenu_path_all = submenu_path_all
        self._menu_map: dict[str, Menu] = {m.name: m for m in menus}

    def build(self) -> ET.Element:
        """Build the includes XML tree."""
        root = ET.Element("includes")
        for menu in self._menus_to_build():
            self._append_menu_includes(root, menu)
        for include_name, menu in self._standalone_submenus():
            root.append(self._build_menu_include(menu, name_override=include_name))
        self._append_template_includes(root)
        self._append_view_expressions(root)
        return root

    def _menus_to_build(self) -> list[Menu]:
        """Root menus that get includes; a build="auto" menu only when an enabled item opens it."""
        template_menu_names: set[str] = set()
        if self.templates:
            template_menu_names = {t.name for t in self.templates.submenus if t.name}
        root_menus = [
            m for m in self.menus if not m.is_submenu and m.name not in template_menu_names
        ]
        build_menus = [m for m in root_menus if m.build != "auto"]
        auto_menus = [m for m in root_menus if m.build == "auto"]
        if auto_menus:
            all_actions = self._get_all_actions({m.name for m in auto_menus})
            build_menus.extend(
                m for m in auto_menus if m.action and m.action.lower() in all_actions
            )
        return build_menus

    def _append_menu_includes(self, root: ET.Element, menu: Menu) -> None:
        """Append a menu's include, followed by any submenu and custom widget includes it builds."""
        root.append(self._build_menu_include(menu))
        if "submenu" not in menu.template_only:
            submenu_include = self._build_submenu_include(menu)
            if submenu_include is not None:
                root.append(submenu_include)
        root.extend(self._build_custom_widget_includes(menu))

    def _standalone_submenus(self) -> Iterator[tuple[str, Menu]]:
        """Standalone template submenus with items, first one per template include name."""
        emitted: set[str] = set()
        for menu in self.menus:
            include_name = menu.template_origin
            if not (menu.is_submenu and menu.items and menu.standalone and include_name):
                continue
            if menu.name.startswith("custom-") or "/" in include_name:
                continue
            if include_name in emitted:
                continue
            emitted.add(include_name)
            yield include_name, menu

    def _append_template_includes(self, root: ET.Element) -> None:
        """Append the template builder's includes and variables when templates.xml has templates."""
        if not self.templates or not (self.templates.templates or self.templates.submenus):
            return
        from .template import TemplateBuilder

        template_builder = TemplateBuilder(
            schema=self.templates,
            menus=self.menus,
            property_schema=self.property_schema,
        )
        root.extend(list(template_builder.build()))

    def _append_view_expressions(self, root: ET.Element) -> None:
        """Append the view locking expressions when views.xml has content rules."""
        if not (self.view_config and self.view_config.content_rules and self.userdata):
            return
        from .views import ViewExpressionBuilder

        root.extend(ViewExpressionBuilder(self.view_config, self.userdata).build())

    def _build_menu_include(self, menu: Menu, name_override: str | None = None) -> ET.Element:
        """Build a menu's include, one entry per item the user left enabled."""
        include = ET.Element("include")
        include.set("name", f"skinshortcuts-{name_override or menu.name}")

        start = menu.startid if menu.controltype else 1
        for idx, item in enumerate(menu.items, start=start):
            if item.disabled:
                continue
            item_elem = self._build_item(item, idx, menu)
            include.append(item_elem)

        return include

    def _build_submenu_include(self, parent_menu: Menu) -> ET.Element | None:
        """Build combined submenu include for a root menu."""
        submenu_items: list[tuple[MenuItem, MenuItem, int, Menu]] = []

        for parent_item in parent_menu.items:
            if parent_item.disabled:
                continue
            submenu = self._menu_map.get(submenu_key(parent_menu.name, parent_item.name))
            if not submenu:
                continue
            for idx, sub_item in enumerate(submenu.items, start=1):
                if not sub_item.disabled:
                    submenu_items.append((parent_item, sub_item, idx, submenu))

        if not submenu_items:
            return None

        include = ET.Element("include")
        include.set("name", f"skinshortcuts-{parent_menu.name}-submenu")

        global_idx = 1
        for parent_item, sub_item, _, submenu in submenu_items:
            elem = self._build_submenu_item(
                sub_item, global_idx, parent_item, submenu, parent_menu.container
            )
            include.append(elem)
            global_idx += 1

        return include

    def _build_submenu_item(
        self,
        item: MenuItem,
        idx: int,
        parent_item: MenuItem,
        menu: Menu,
        container: str | None,
    ) -> ET.Element:
        """Build a submenu item element with parent linking and visibility."""
        elem = self._build_item(item, idx, menu)
        self._add_property(elem, "parent", parent_item.name)

        if container:
            visibility = (
                f"String.IsEqual(Container({container}).ListItem.Property(name),"
                f"{parent_item.name})"
            )
            existing = elem.find("visible")
            if existing is not None and existing.text:
                existing.text = f"[{existing.text}] + [{visibility}]"
            else:
                if existing is None:
                    existing = ET.SubElement(elem, "visible")
                existing.text = visibility

        return elem

    def _build_custom_widget_includes(self, parent_menu: Menu) -> list[ET.Element]:
        """Build custom widget includes for a root menu."""
        includes = []

        for parent_item in parent_menu.items:
            if parent_item.disabled:
                continue

            for suffix in slot_suffixes("customWidget", parent_item.properties):
                prop_name = f"customWidget{suffix}"
                cw_menu_ref = lookup(prop_name, parent_item.properties)
                if not cw_menu_ref:
                    continue

                cw_menu = self._menu_map.get(cw_menu_ref)
                if not cw_menu or not cw_menu.items:
                    continue

                suffix_name = suffix.replace(".", "") if suffix else ""
                include = ET.Element("include")
                include.set("name", f"skinshortcuts-{parent_item.name}-customwidget{suffix_name}")

                for idx, cw_item in enumerate(cw_menu.items, start=1):
                    if cw_item.disabled:
                        continue
                    elem = self._build_item(cw_item, idx, cw_menu)
                    include.append(elem)

                includes.append(include)

        return includes

    def _build_item(self, item: MenuItem, idx: int, menu: Menu) -> ET.Element:
        """Build one menu entry, as a control when the menu names a controltype."""
        if menu.controltype:
            elem = ET.Element("control")
            elem.set("type", menu.controltype)
        else:
            elem = ET.Element("item")
        elem.set("id", str(idx))

        ET.SubElement(elem, "label").text = item.label
        if item.label2:
            ET.SubElement(elem, "label2").text = item.label2
        if not menu.controltype and menu.icons:
            ET.SubElement(elem, "icon").text = item.icon
        if item.thumb:
            ET.SubElement(elem, "thumb").text = item.thumb

        all_includes = menu.defaults.includes + item.includes
        for inc in all_includes:
            if not inc.after_onclick:
                _add_conditional(elem, "include", inc.name, inc.condition)
        for act in onclick_actions(item, menu):
            _add_conditional(elem, "onclick", act.action, act.condition)
        for inc in all_includes:
            if inc.after_onclick:
                _add_conditional(elem, "include", inc.name, inc.condition)

        if item.item_visible:
            ET.SubElement(elem, "visible").text = item.item_visible

        if not menu.controltype:
            self._add_item_properties(elem, item, idx, menu)
        return elem

    def _add_item_properties(self, elem: ET.Element, item: MenuItem, idx: int, menu: Menu) -> None:
        """Add the built-ins, the item's properties over menu defaults, fallbacks, submenuPath."""
        builtins = {
            "id": f"$NUMBER[{idx}]",
            "name": item.name,
            "menu": menu.template_origin or menu.name,
            "action": item.action,
            "path": extract_path_from_action(item.action) if item.action else "",
            "submenuVisibility": item.name,
        }

        submenu = self._menu_map.get(submenu_key(menu.name, item.name))
        if submenu and submenu.has_enabled_items():
            builtins["hasSubmenu"] = "True"

        all_properties = with_defaults(menu.defaults.properties, item.properties)
        fields = {
            "label": item.label,
            "label2": item.label2,
            "icon": item.icon,
            "visible": item.item_visible,
        }
        self._apply_fallbacks(all_properties, {**builtins, **fields})
        all_properties.update(self._submenu_paths_for_item(item, menu))

        # a skin value of the same name replaces the built-in, in the built-in's slot
        folded = {key.lower(): key for key in all_properties}
        for key, value in builtins.items():
            skin_key = folded.get(key.lower(), key)
            self._add_property(elem, key, all_properties.pop(skin_key, value))

        for key, value in all_properties.items():
            if self._is_template_only(key):
                continue
            self._add_property(elem, key, value)

    def _apply_fallbacks(self, properties: dict[str, str], builtins: dict[str, str]) -> None:
        """Apply fallbacks to unset properties in each slot used, where their requires is met."""
        if not self.property_schema:
            return
        suffixes = used_suffixes(properties)
        for prop_name, fallback in self.property_schema.fallbacks.items():
            for suffix in suffixes:
                name = suffix_property(prop_name, suffix)
                known = {**builtins, **properties}
                required = self.property_schema.required_name(name)
                if lookup(name, known) is not None or not requires_met(required, known):
                    continue
                value = fallback.resolve(known, suffix)
                if value:
                    properties[self.property_schema.declared_name(name)] = value

    @staticmethod
    def _enabled_widgets(submenu: Menu) -> list[MenuItem]:
        """Submenu items that are widgets: enabled and carrying a widgetPath."""
        return [
            sub_item
            for sub_item in submenu.items
            if not sub_item.disabled and lookup("widgetPath", sub_item.properties)
        ]

    def _widget_submenu_for_item(self, item: MenuItem) -> Menu | None:
        """The item's widgets submenu, found by widget content since runtime ones have no type."""
        cw_ids = {
            value
            for key, value in item.properties.items()
            if key.lower().startswith("customwidget") and value
        }
        for ref in self._per_item_submenu_refs():
            resolved = ref.replace("{item}", item.name)
            if resolved in cw_ids:
                continue
            submenu = self._menu_map.get(resolved)
            if submenu is not None and self._enabled_widgets(submenu):
                return submenu
        return None

    def _per_item_submenu_refs(self) -> Iterator[str]:
        """Menu refs the subdialogs open per item, in order, custom widget refs left out."""
        for sub in self.subdialogs:
            refs = [sub.menu]
            refs.extend(oc.menu for oc in sub.onclose if oc.action == "menu")
            for ref in refs:
                if not ref or "{item}" not in ref:
                    continue
                if ref.startswith("{customWidget") or ".customwidget" in ref:
                    continue
                yield ref

    def _submenu_paths_for_item(self, item: MenuItem, parent_menu: Menu) -> dict[str, str]:
        """The item's submenuPath (its first widget), plus submenuPath.N when "all" is opted in."""
        submenu = self._widget_submenu_for_item(item)
        if submenu is None:
            return {}
        widgets = self._enabled_widgets(submenu)
        paths = {"submenuPath": lookup("widgetPath", widgets[0].properties) or ""}
        emit_tail = self.submenu_path_all or parent_menu.submenu_path == "all"
        if emit_tail:
            for index, widget in enumerate(widgets[1:], start=2):
                paths[f"submenuPath.{index}"] = lookup("widgetPath", widget.properties) or ""
        return paths

    def _get_all_actions(self, exclude: set[str]) -> set[str]:
        """Get all item actions (lowercased) from menus not in exclude set."""
        actions: set[str] = set()
        for menu in self.menus:
            if menu.name in exclude:
                continue
            for item in menu.items:
                if item.disabled:
                    continue
                for act in item.actions:
                    if act.action:
                        actions.add(act.action.lower())
        return actions

    def _is_template_only(self, prop_name: str) -> bool:
        """Whether a property is built but not emitted; slot variants inherit the base flag."""
        if not self.property_schema:
            return False
        prop = self.property_schema.get_property(prop_name)
        if prop is None:
            base, sep, tail = prop_name.rpartition(".")
            if sep and tail.isdigit():
                prop = self.property_schema.get_property(base)
        return prop is not None and prop.template_only

    @staticmethod
    def _add_property(parent: ET.Element, name: str, value: str) -> None:
        """Add a property element, skipping empty values."""
        if value:
            prop = ET.SubElement(parent, "property")
            prop.set("name", name)
            prop.text = value

    def write(self, path: str | Path, indent: bool = True) -> None:
        """Write includes XML to file through a binary handle, so ElementTree writes LF not CRLF."""
        root = self.build()
        if indent:
            _indent_xml(root)
        tree = ET.ElementTree(root)
        with open(path, "wb") as f:
            tree.write(f, encoding="UTF-8", xml_declaration=True)


def _indent_xml(elem: ET.Element, level: int = 0) -> None:
    """Add indentation to XML tree."""
    indent = "\n" + "\t" * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = indent + "\t"
        if not elem.tail or not elem.tail.strip():
            elem.tail = indent
        for child in elem:
            _indent_xml(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = indent
    elif level and (not elem.tail or not elem.tail.strip()):
        elem.tail = indent
