# Troubleshooting

[← Skinning docs](index.md)

Skin Shortcuts shows a notification when it hits a problem in your config and writes the specifics to the Kodi log. This page covers how to read those and what each notification means.

## Getting the detail

Every error notification ends in "(see log)". Its log line is in the normal Kodi log, with or without debug logging, and gives the file, what was written, what Skin Shortcuts did and how to fix it.

A notification and its log line appear once per problem in each run, so a mistake repeated across items shows one toast and one log line.

For problems that show no notification:

- **Skin Shortcuts' own Debug setting** promotes its messages into a normal log without turning on full Kodi debug logging. Handy while building a skin.
- **Kodi debug logging** captures everything, including other add-ons. Use it when the Skin Shortcuts messages alone don't explain the problem, for example when another add-on is involved.

Enable either, reproduce the problem, then read the log.

## Error notifications

| Notification | Cause | Fix |
|---|---|---|
| Menu / Widget / Background / Property / Template / View Error: '\<file>' could not be loaded | The file is not valid XML, has the wrong root element, or cannot be read; nothing is built until it is fixed | Fix what the log line names |
| \<Feature> Error: '\<name>' missing \<field>, or \<element> missing '\<field>' | A definition has no attribute or element it needs; it is skipped | Add what the log line names |
| Property Button Error: '\<id>' is not a control id | A `<button>` in `properties.xml` has an id that is not a number; it is skipped | Use the id of the dialog control |
| Property Button Error: '\<id>' rename needs a widget | A `<button rename="true">` has a type other than `widget`; rename is ignored | Remove `rename`, or use it on a widget button |
| Context Menu Error: '\<value>' is not true or false | `<contextmenu>` holds something other than `true` or `false`; it is treated as `true` | Write `true` or `false` |
| Context Menu Error: '\<value>' is not a control id / enableOn has no control id | A `<button id>` or an `enableOn` entry in `<contextmenu>` is not a number; it is skipped, and with no `enableOn` id left the context menu opens on every control | Use numeric control ids |
| Subdialog Error: '\<id>' is not a control id / '\<id>' does nothing | A `<subdialog>` has a `buttonID` that is not a number, or no `mode`, `menu` or `<onclose>`, and is skipped; or a `setFocus` that is not a number, which is ignored | Use a numeric `buttonID` or `setFocus`, or add `mode="..."` |
| Shortcut Error: '\<name>' has no action | A `<shortcut>` has no `<action>` and no browse `<path>`; it is skipped | Add an `<action>` |
| Background Error: '\<name>' has an empty source | A `<source>` in a background has no path; that source is skipped | Write the path as its text |
| Property Error: include '\<name>' not defined | An `<include content="...">` in `properties.xml` names no include in `<includes>`; nothing is included | Define the include, or correct the name |
| View Error: '\<name>' lists undefined view '\<id>' | A content rule's `<views>` lists an id no `<view>` defines; that id is skipped | Use a defined view id |
| Override Error: '\<action>' has no action | An `<action replace="...">` in the `menus.xml` overrides has no text; it is skipped | Write the new action as its text |
| Override Error: '\<icon>' has no icon / has a relative path | An `<icon>` in `<overrides><icons>` has no path, or a relative path while `<icons>` has no `<source>`; it is skipped | Write the icon path, add `<source>`, or use a full path |
| Override Error: '\<source>' has no icons | `<overrides><icons>` has a `<source>` and no `<icon>` entries; nothing is replaced | List each icon to replace as `<icon replace="DefaultX.png">file.png</icon>` |
| View Error: '\<name>' lists no defined view | No id in a content rule's `<views>` is a defined view; the rule is skipped | List the ids of defined views |
| View Error: '\<name>' library view / plugin view not defined | A content rule's `library` or `plugin` default is not a defined view; a bad `library` skips the rule, a bad `plugin` is ignored | Use a defined view id |
| Shortcut / Widget / Background Group Error: '\<name>' missing label | A group has a name but no `label`, required unless the group is `flat` | Add `label="..."`, or mark it `flat="true"` |
| Background Error: '\<name>' has path and source | A browse or multi background defines both; the fixed path is ignored | Keep one: a fixed `<path>` or a dynamic `<source>` |
| Background Error: '\<group>' uses \<content> | backgrounds.xml has a `<content>` element, in a group or at the root (named `backgrounds`); it is skipped | Use a playlist or browse background with `<source>` instead |
| Property Button Error: '\<name>' not defined | A `<button>` in `properties.xml` points at a property that has no `<property>` definition | Define the property, or correct the button's `property` attribute |
| Submenu Template Error: menu '\<name>' not found | A submenu template references a named menu that isn't defined | Correct the name, or define that menu in `menus.xml` |
| Template Error: raw template '\<name>' has \<variables> / \<variableGroup> / \<marker> | A `build="true"` template declares `<variables>`, a `<variableGroup>` reference, or a `<skinshortcuts>` include, insert or onclick marker, which raw templates do not build | Move variables and inserts to a menu template; write a Kodi `<include>` or the `<onclick>` elements directly |
| Include Error: '\<name>' not defined | A `<skinshortcuts include="...">` names an include that isn't in `<includes>` | Define the include, or correct the name (the log suggests a close match) |
| Template Error: '\<value>' iterate has no as attribute | A `<value iterate="...">` has no `as` attribute, so the value is built once without iterating | Name the loop, for example `<value iterate="widgetPath" as="slot">` |
| Template Error: menu '\<name>' has no container | A visibility marker, or a `build="true"` template with `menu=`, reads a menu without `container` | Add `container="<list id>"` to that `<menu>` in `menus.xml` |
| Submenu Template Error: '\<name>' uses \<feature> | A submenu template contains an element, a `$IF`/`$PARENT` reference or a `<skinshortcuts>` marker other than `insert`, which it does not build | Use what [Supported Content](templates.md#supported-content) lists, or move it to a menu template |
| Submenu Template Error: '\<name>' variableGroups are not built | An items template with `<variableGroup>` references is inserted by a submenu template, which builds no variables | Insert it from a menu template |
| Submenu Template Error: '\<name>' condition has no item to test | An items template with a `<condition>` is inserted by a named `<submenu>`, which has no parent item; the condition is ignored | Insert it from a level-based submenu template or a menu template |
| Items Template Error: '\<name>' not defined | A `<skinshortcuts insert="...">` references an items template that doesn't exist | Define the items template, or correct the insert name |
| Items Template Error: '\<name>' has \<marker> | An items template contains a `<skinshortcuts>` marker; items templates build none | Write the Kodi `<include>`, `<onclick>` or `<visible>` elements directly, and insert items templates from a menu template |
| Items Template Error: '\<name>' uses suffix= | A `<preset>`, `<propertyGroup>` or `<variableGroup>` inside `<template items="...">` has `suffix=`, which is ignored there since submenu items have no slots | Remove `suffix=` |
| Expression / Include / Variable Group Error: '\<name>' is circular | A `$EXP`, `<skinshortcuts include>` or `<variableGroup>` reaches itself through other references; the log lists the loop | Remove one reference in the loop |
| Expression Error: $MATH failed | A `$MATH[...]` expression has invalid syntax or divides by zero | Fix the expression shown in the log line, checking operators and parentheses |
| Expression Error: $IF clause has no THEN | A `$IF[...]` clause has no uppercase `THEN`, often a lowercase or misspelled keyword | Write `THEN`, `ELIF` and `ELSE` in uppercase |
| Menu / Widget / Background / View Error: '\<name>' defined twice | Two menus, widgets, backgrounds or views share a name or id; only one can be reached | Give each a unique name |
| Menu Error: item '\<name>' defined twice in menu '\<menu>' | Two items in one menu share a name | Give each item a unique name |
| Property / Property Button / Template / Items Template Error: [\<kind>] '\<name>' defined twice | Two definitions of one kind in `properties.xml` or `templates.xml` share a name or id, with property names compared case-insensitively; the first is used | Give each a unique name |
| View Error: content '\<name>' defined twice | Two content rules in `views.xml` share a name | Give each rule a unique name |
| Template / Items Template / Submenu Template Error: '\<name>' defined twice | A `<var>` shares its name with another `<var>`, or with `<property>` elements, in the same template, property group, items or submenu template; the first definition is used | Keep one `<var>`, or only `<property>` elements |
| Override Error: '\<name>' replaces itself / points at undefined '\<name>' / names a picker-owned key / is still defined | An entry in an `<overrides>` block would put user data somewhere the skin cannot use; it is ignored | See [What Is Refused](overrides.md#what-is-refused) |

## Renamed names

A log line saying an element "uses a deprecated attribute" or "uses a deprecated placeholder" points at a name that was renamed. The old name still works for now; a later version stops reading it.

| Old name | New name |
|---|---|
| `template_only` | `templateOnly` |
| `title` on a properties.xml `<button>` | `heading` |
| `{menuitem}` in a widgets.xml `<path>` | `{item}` |
