# View Locking

Configure automatic view selection based on content type.

---

## Table of Contents

* [Overview](#overview)
* [File Structure](#file-structure)
* [View Definitions](#view-definitions)
* [Content Rules](#content-rules)
* [Granular Content Detection](#granular-content-detection)
* [Generated Expressions](#generated-expressions)
* [RunScript Commands](#runscript-commands)
* [Window Properties](#window-properties)
* [List Item Properties](#list-item-properties)
* [Skin Integration](#skin-integration)

---

## Overview

View locking allows users to select which view (list, poster wall, etc.) to use for each content type. The script generates Kodi visibility expressions that skins use to show the correct view automatically.

Features:
- Separate library and plugin defaults
- User-customizable view selections
- Per-addon view overrides (any addon ID, not just plugins)
- Granular content detection using compound conditions

---

## File Structure

Create `views.xml` in your skin's shortcuts folder:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<views prefix="ShortcutView_">
  <!-- View definitions -->
  <view id="50" label="535" icon="special://skin/extras/icons/view_list.jpg" />
  <view id="51" label="31247" icon="special://skin/extras/icons/view_wall.jpg" />

  <!-- Content rules -->
  <rules>
    <content name="movies" label="$LOCALIZE[342]" library="51" plugin="50" icon="DefaultMovies.png">
      <visible>Container.Content(movies)</visible>
      <views>50, 51, 52</views>
    </content>
  </rules>
</views>
```

### Root Attributes

| Attribute | Required | Default | Description |
|-----------|----------|---------|-------------|
| `prefix` | No | `ShortcutView_` | Prefix for generated expression names |

---

## View Definitions

Define available views at the top of the file:

```xml
<view id="50" label="535" icon="special://skin/extras/icons/view_list.jpg" />
<view id="51" label="$LOCALIZE[31247]" icon="special://skin/extras/icons/view_wall.jpg" />
```

### Attributes

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | Yes | View identifier (typically matches view control ID) |
| `label` | Yes | Display label (supports `$LOCALIZE[id]` or numeric ID) |
| `icon` | No | Icon path for picker dialog |

---

## Content Rules

Define content types and their available views:

```xml
<rules>
  <content name="movies" label="$LOCALIZE[342]" library="51" plugin="50" icon="DefaultMovies.png">
    <visible>Container.Content(movies)</visible>
    <views>50, 51, 52, 53</views>
  </content>
</rules>
```

### Content Attributes

| Attribute | Required | Description |
|-----------|----------|-------------|
| `name` | Yes | Content identifier (used in userdata) |
| `label` | Yes | Display label for picker |
| `library` | Yes | Default view ID for library content |
| `plugin` | No | Default view ID for plugin content (falls back to library) |
| `icon` | No | Icon for picker dialog |

### Child Elements

| Element | Required | Description |
|---------|----------|-------------|
| `<visible>` | Yes | Kodi visibility condition for detecting this content |
| `<views>` | Yes | Comma-separated list of available view IDs |

---

## Granular Content Detection

The `<visible>` element accepts any valid Kodi visibility condition, enabling granular content detection beyond simple `Container.Content()` checks.

### Compound Conditions

Combine conditions to differentiate similar content:

```xml
<!-- Movies (excluding sets) -->
<content name="movies" label="Movies" library="51">
  <visible>Container.Content(movies) + !String.StartsWith(Container.FolderPath,videodb://movies/sets)</visible>
  <views>50, 51, 52</views>
</content>

<!-- Movie sets specifically -->
<content name="movies-sets" label="Movie Sets" library="52">
  <visible>Container.Content(movies) + String.StartsWith(Container.FolderPath,videodb://movies/sets)</visible>
  <views>50, 52</views>
</content>
```

### Window-Specific Rules

Differentiate content by window:

```xml
<!-- Video genres only (not music) -->
<content name="genres" label="Genres" library="50">
  <visible>!Window.IsVisible(MyMusicNav.xml) + Container.Content(genres)</visible>
  <views>50, 53</views>
</content>

<!-- Videos root (no content set) -->
<content name="none-videos" label="Videos (Root)" library="50">
  <visible>Container.Content() + Window.IsVisible(MyVideoNav.xml)</visible>
  <views>50</views>
</content>
```

### Video Versions

Handle video versions differently based on context:

```xml
<!-- Video versions in movie view -->
<content name="videoversions" label="Video Versions" library="51">
  <visible>Container.Content(videoversions) + !String.StartsWith(Container.FolderPath,videodb://movies/videoversions)</visible>
  <views>50, 51</views>
</content>

<!-- Video versions in dedicated DB folder -->
<content name="videodb-versions" label="Video Versions (DB)" library="50">
  <visible>Container.Content(videoversions) + String.StartsWith(Container.FolderPath,videodb://movies/videoversions)</visible>
  <views>50</views>
</content>
```

---

## Generated Expressions

The script generates expressions in the includes file.

### Per-View Expressions

| Expression | Description |
|------------|-------------|
| `{prefix}{ViewId}` | True when this view should be visible |
| `{prefix}{ViewId}_Include` | True if this view is the currently effective view (selected or default) for any content source, or a plugin override target. Views only listed in a rule's `<views>` but not currently selected evaluate to False. |

### Plugin Override Expressions

Generated only when plugin-specific overrides exist:

| Expression | Description |
|------------|-------------|
| `{prefix}{Content}_HasPluginOverride` | True if current plugin has a custom view |
| `{prefix}{Content}_IsGenericPlugin` | True if plugin without custom override |

`{Content}` is the content rule's name with the first character uppercased and any character that is not a letter, digit or underscore replaced by `_`. For example content name="movies" produces `ShortcutView_Movies_HasPluginOverride`, and name="videodb-versions" produces `ShortcutView_Videodb_versions_HasPluginOverride`.

---

## RunScript Commands

### View Browser

Open hierarchical view settings dialog:

```xml
<onclick>RunScript(script.skinshortcuts,type=viewselect)</onclick>
```

Content types with fewer than two views are left out of its content lists. The direct picker still opens them.

### Direct Picker

Open picker for specific content:

```xml
<onclick>RunScript(script.skinshortcuts,type=viewselect,content=movies)</onclick>
```

### Addon Override

Set view for specific addon:

```xml
<onclick>RunScript(script.skinshortcuts,type=viewselect,content=movies,plugin=plugin.video.example)</onclick>
```

### Reset Commands

```xml
<!-- Reset all view selections -->
<label>$ADDON[script.skinshortcuts 32209]</label>
<onclick>RunScript(script.skinshortcuts,type=resetviews)</onclick>
```

---

## Window Properties

| Property | Window | Description |
|----------|--------|-------------|
| `SkinShortcuts.ViewDialog` | Home | Set to `true` while view dialog is open |
| `skinshortcuts-picker` | Home | `viewmenu` on the top level, `content` on a content type list, `view` on a view list, `addon` on the add-on list; see [Which picker is open](management-dialog.md#which-picker-is-open) |

---

## List Item Properties

Each row in the view dialog carries these properties:

| Property | Picker | Description |
|----------|--------|-------------|
| `ListItem.Property(name)` | viewmenu | `library`, `plugins`, or the add-on ID a reset row clears |
| `ListItem.Property(reset)` | viewmenu | `true` on rows that reset views |
| `ListItem.Property(name)` | content | Content `name`; empty on the row that adds an add-on override |
| `ListItem.Property(name)` | view | View `id` |
| `ListItem.Property(content)` | view | Content `name` the view is picked for |
| `ListItem.Property(default)` | view | `true` on the default view |
| `ListItem.Property(name)` | addon | Add-on ID |

On a view list, `ListItem.IsSelected` is true on the view in use, which also has focus when the list opens.

---

## Skin Integration

### Conditional View Loading

Use `_Include` expressions to conditionally load views:

```xml
<include condition="$EXP[ShortcutView_50_Include]">View_50</include>
<include condition="$EXP[ShortcutView_51_Include]">View_51</include>
```

### View Visibility

Use main expressions for view visibility:

```xml
<control type="list" id="50">
  <visible>$EXP[ShortcutView_50]</visible>
  <!-- list content -->
</control>

<control type="panel" id="51">
  <visible>$EXP[ShortcutView_51]</visible>
  <!-- panel content -->
</control>
```

### Fallback for Unhandled Content

For content not covered by rules, show a default view:

```xml
<control type="list" id="50">
  <visible>$EXP[ShortcutView_50] | [!$EXP[ShortcutView_50] + !$EXP[ShortcutView_51] + ...]</visible>
</control>
```

---

## User Data

View selections are stored in userdata JSON:

```json
{
  "views": {
    "library": {
      "movies": "51",
      "tvshows": "52"
    },
    "plugins": {
      "movies": "50"
    },
    "plugin.video.example": {
      "movies": "53"
    }
  }
}
```

| Source | Description |
|--------|-------------|
| `library` | User's library view selections |
| `plugins` | Generic plugin/addon view selections |
| `{addon.id}` | Addon-specific overrides (e.g., `plugin.video.example`, `script.myaddon`) |

---

[↑ Top](#view-locking) · [Skinning Docs](index.md)
