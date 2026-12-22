# File Overview

Configuration files and their purposes.

---

## Table of Contents

* [Configuration Files](#configuration-files)
* [Generated Output](#generated-output)
* [User Data](#user-data)

---

## Configuration Files

All configuration files go in `shortcuts/` under your skin root.

```
skin.name/
└── shortcuts/
    ├── menus.xml
    ├── widgets.xml
    ├── backgrounds.xml
    ├── properties.xml
    ├── templates.xml
    └── views.xml
```

### menus.xml

**Required.** Defines menu structure and items.

| Section | Purpose |
|---------|---------|
| `<menu>` | Main menu definitions |
| `<submenu>` | Submenu definitions |
| `<groupings>` | Shortcut picker categories |
| `<icons>` | Icon picker sources |
| `<dialogs>` | Subdialog definitions |
| `<overrides>` | Action replacements, icon replacements, and retired item names |
| `<contextmenu>` | Context menu toggle and rows |

See [Menus](menus.md) for full reference.

### widgets.xml

**Optional.** Defines widgets for the widget picker.

| Section | Purpose |
|---------|---------|
| `<widget>` | Widget definitions |
| `<group>` | Widget picker categories |
| `<overrides>` | Retired widget names |

See [Widgets](widgets.md) for full reference.

### backgrounds.xml

**Optional.** Defines backgrounds for the background picker.

| Section | Purpose |
|---------|---------|
| `<background>` | Background definitions |
| `<group>` | Background picker categories |
| `<overrides>` | Retired background names |

See [Backgrounds](backgrounds.md) for full reference.

### properties.xml

**Optional.** Defines custom properties and button mappings.

| Section | Purpose |
|---------|---------|
| `<includes>` | Reusable option sets |
| `<property>` | Property definitions |
| `<buttons>` | Button-to-property mappings |
| `<fallbacks>` | Default value rules |
| `<overrides>` | Retired property names |

See [Properties](properties.md) for full reference.

### templates.xml

**Optional.** Defines output templates for includes.

| Section | Purpose |
|---------|---------|
| `<expressions>` | Named condition expressions |
| `<propertyGroups>` | Reusable property sets |
| `<presets>` | Lookup tables |
| `<includes>` | Control snippets |
| `<variables>` | Kodi variable definitions |
| `<template>` | Main templates |
| `<submenu>` | Submenu templates |

See [Templates](templates.md) for full reference.

### views.xml

**Optional.** Defines view locking configuration.

| Section | Purpose |
|---------|---------|
| `<view>` | View definitions |
| `<rules>` | Content type rules |

See [Views](views.md) for full reference.

---

## Generated Output

The script generates includes in each resolution folder defined in your skin's `addon.xml`.

```
skin.name/
├── 16x9/
│   └── script-skinshortcuts-includes.xml
├── 21x9/
│   └── script-skinshortcuts-includes.xml
└── addon.xml
```

### Include Naming

| Pattern | Example |
|---------|---------|
| Menu: `skinshortcuts-{menu}` | `skinshortcuts-mainmenu` |
| Combined submenu: `skinshortcuts-{menu}-submenu` | `skinshortcuts-mainmenu-submenu` |
| Submenu: `skinshortcuts-{submenu}` | `skinshortcuts-movies` |
| Custom widget: `skinshortcuts-{item}-customwidget{n}` | `skinshortcuts-movies-customwidget`, `skinshortcuts-movies-customwidget2` |
| Template: `skinshortcuts-template-{include}` | `skinshortcuts-template-Widgets` |
| Submenu template: `skinshortcuts-{include}` | `skinshortcuts-Submenu` |

### Using Includes

```xml
<control type="list" id="9000">
  <content>
    <include>skinshortcuts-mainmenu</include>
  </content>
</control>
```

> **See also:** [Templates](templates.md) for controlling include output structure

---

## User Data

User customizations are stored in Kodi's addon_data folder.

```
userdata/
└── addon_data/
    └── script.skinshortcuts/
        ├── skin.name.userdata.json
        ├── skin.name.userdata.json.bak   # copy of a userdata file the script could not read
        ├── skin.name.hashes        # internal rebuild cache (config + userdata hashes)
        ├── skin.name.unsupported-ack   # written if Ignore is picked on the unsupported-skin warning
        └── playlists/
            └── skin.name/
                └── source-*.xsp    # playlists generated for source shortcuts
```

The `.hashes` file is managed by the script and rewritten on every build; do not edit it. A `type=buildxml,force=true` rebuild bypasses the cache and rebuilds even when the hashes match. The generated includes file is hashed alongside the config, so editing it by hand is detected and the next build restores it.

### Format

JSON file containing menu overrides:

```json
{
  "menus": {
    "mainmenu": {
      "items": [
        {
          "name": "movies",
          "label": "My Movies",
          "position": 0
        }
      ],
      "removed": ["tvshows"]
    }
  },
  "views": {
    "library": { "movies": "51" },
    "plugins": { "movies": "50" }
  }
}
```

### Reset

Delete the userdata file and rebuild:

```xml
<onclick>RunScript(script.skinshortcuts,type=resetall)</onclick>
```

Or programmatically:

```python
# Delete: userdata/addon_data/script.skinshortcuts/skin.name.userdata.json
# Then: RunScript(script.skinshortcuts,type=buildxml,force=true)
```

---

[↑ Top](#file-overview) · [Skinning Docs](index.md)
