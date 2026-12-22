# Property Configuration

The `properties.xml` file defines custom properties, button mappings, and fallback values.

---

## Table of Contents

* [Overview](#overview)
* [File Structure](#file-structure)
* [Property Element](#property-element)
* [Options](#options)
* [Button Mappings](#button-mappings)
* [Fallbacks](#fallbacks)
* [Includes](#includes)
* [Suffix Transforms](#suffix-transforms)
* [Retired Names](#retired-names)

---

## Overview

Properties extend menu items beyond built-in fields (label, icon, action). Common uses:

* Widget style selection (Panel, Wide, Poster)
* Art type selection (Poster, Fanart, Landscape)
* Custom toggle settings
* Any skin-specific metadata

---

## File Structure

```xml
<?xml version="1.0" encoding="UTF-8"?>
<properties>
  <!-- Reusable option sets -->
  <includes>
    <include name="artOptions">
      <option value="Poster" label="$LOCALIZE[31001]" />
      <option value="Landscape" label="$LOCALIZE[31002]" />
    </include>
  </includes>

  <!-- Property definitions -->
  <property name="widgetStyle" type="options" requires="widget">
    <options>
      <option value="Panel" label="Panel" />
      <option value="Wide" label="Wide" />
    </options>
  </property>

  <!-- Button mappings -->
  <buttons suffix="true">
    <button id="350" property="widgetStyle" heading="Widget Style" />
    <group suffix="false">
      <button id="360" property="someProperty" />
    </group>
  </buttons>

  <!-- Fallback values -->
  <fallbacks>
    <fallback property="widgetStyle">
      <when condition="widgetType=movies">Panel</when>
      <default>Wide</default>
    </fallback>
  </fallbacks>
</properties>
```

---

## Property Element

```xml
<property name="widgetStyle" type="options" requires="widget" templateOnly="false">
  <options>
    <option value="Panel" label="Panel">
      <icon condition="widgetType=movies">movie-panel.png</icon>
      <icon>panel-icon.png</icon>
    </option>
  </options>
</property>
```

### Attributes

| Attribute | Required | Default | Description |
|-----------|----------|---------|-------------|
| `name` | Yes | - | Property name (stored in item.properties) |
| `type` | No | `options` | Property type: `options`, `toggle`, `text`, `number`, `widget`, `background` |
| `value` | No | - | For `toggle` type: custom value to toggle instead of `True` |
| `requires` | No | - | Property name that must have a value (see [Requires Check](#requires-check)) |
| `templateOnly` | No | `false` | If `true`, the property is not written as a `<property>` element on the menu item in includes.xml. It is still editable in the dialog and still available to templates (which read item properties directly). Use this for values consumed only by templates that should not appear as listitem properties. Numeric slot variants (`widgetSortBy.2`, `.3`) inherit the flag, so setting it on the base suppresses the whole slot family. |

### Property Types

| Type | Behavior |
|------|----------|
| `options` | Select from defined options list |
| `toggle` | Toggle between a value and empty. Clicking sets the property to `value` (default `True`) if it's anything else, or clears it if already set to `value`. Multiple buttons can target the same property, e.g. an options picker and a toggle that flips one specific value on/off |
| `text` | Free text input via keyboard dialog |
| `number` | Numeric input via numeric input dialog |
| `widget` | Opens widget picker |
| `background` | Opens background picker |

### Requires Check

The `requires` attribute prevents a property from being set until a prerequisite property has a value. For `widget` and `background` requires checks, the script performs a smarter check:

| Requires | Checks for any value in |
|----------|-------------------------|
| `widget` | `widget` OR `widgetPath` |
| `widget.2` | `widget.2` OR `widgetPath.2` |
| `background` | `background` OR `backgroundPath` |

Widgets set via the shortcut picker (which set `widgetPath` but not `widget`) still satisfy requires checks.

---

## Options

```xml
<options>
  <option value="Panel" label="$LOCALIZE[31001]" condition="widgetType=movies">
    <icon condition="widgetArt=Poster">poster-panel.png</icon>
    <icon>panel.png</icon>
  </option>
  <option value="Wide" label="$LOCALIZE[31002]">
    <icon>wide.png</icon>
  </option>
  <include content="artOptions" />
</options>
```

### `<option>` Attributes

| Attribute | Required | Description |
|-----------|----------|-------------|
| `value` | Yes | Stored value |
| `label` | Yes | Display label (supports `$LOCALIZE[id]`) |
| `condition` | No | Property condition for visibility |
| `visible` | No | Kodi visibility condition; the option is listed only when it is true |

After a widget pick, a stored value whose options all fail their `condition` for the new widget is cleared, and the [fallback](#fallbacks) applies.

### `<icon>` Elements

Multiple icons with conditions for dynamic display:

```xml
<option value="Poster" label="Poster">
  <icon condition="widgetType=movies">poster-movie.png</icon>
  <icon condition="widgetType=tvshows">poster-tv.png</icon>
  <icon>poster-default.png</icon>
</option>
```

First matching condition wins. An icon with no condition always matches, so put it last.

---

## Button Mappings

Map control IDs to properties.

```xml
<buttons suffix="true">
  <button id="350" property="widgetStyle" heading="Widget Style"
          showNone="true" showIcons="true" type="options" requires="widget" />

  <group suffix="false">
    <button id="360" property="globalProp" />
  </group>
</buttons>
```

### `<buttons>` Attributes

| Attribute | Default | Description |
|-----------|---------|-------------|
| `suffix` | `false` | Apply property suffix to all children by default |

### `<button>` Attributes

| Attribute | Required | Default | Description |
|-----------|----------|---------|-------------|
| `id` | Yes | - | Control ID in dialog |
| `property` | Yes | - | Property name to edit |
| `heading` | No | [by type](#dialog-headings) | Heading of the dialog the button opens |
| `suffix` | No | parent | Override parent suffix setting |
| `showNone` | No | `true` | Show "None" option |
| `showIcons` | No | `true` | Show icons in select dialog |
| `type` | No | - | Override property type |
| `requires` | No | - | Property that must be set |
| `rename` | No | `false` | `true` to prompt for a label after picking (`type="widget"` only) |

### Dialog Headings

Without a `heading`, the dialog a button opens has this one:

| Type | Heading |
|------|---------|
| `widget` | Select widget |
| `background` | Select background |
| `options`, `text`, `number` | The property name |

A `toggle` opens no dialog, so `heading` has no effect on it.

### `<group>` Element

Group buttons with shared settings:

```xml
<group suffix="true">
  <button id="351" property="widgetStyle" />
  <button id="352" property="widgetArt" />
</group>
```

> **See also:** [Management Dialog](management-dialog.md#control-ids) for control ID reference

---

## Fallbacks

Default values when property is not set:

```xml
<fallbacks>
  <fallback property="widgetStyle">
    <when condition="widgetType=movies">Panel</when>
    <when condition="widgetType=tvshows">Wide</when>
    <default>Panel</default>
  </fallback>
</fallbacks>
```

### `<when>` vs `<default>`

```xml
<fallback property="widgetArt">
  <when condition="widgetType=movies">Poster</when>
  <when condition="widgetType=albums">Cover</when>
  <default>Landscape</default>
</fallback>
```

* `<when condition="...">` - Use this value if condition matches
* `<default>` - Use if no conditions match

Rules are evaluated in order. First match wins.

The value is available in templates and in the management dialog. The menu item also gets it, as `ListItem.Property(widgetArt)`, unless the property is `templateOnly` or its [`requires`](#requires-check) is not met. Each numbered slot an item uses resolves its own value.

A `<fallback>` may contain `<include content="name" />` to pull in shared `<when>`/`<default>` rules defined in `<includes>`. Includes inside a fallback are expanded in place before the rules are evaluated.

> **See also:** [Conditions](conditions.md) for condition syntax

---

## Includes

Reuse option sets across properties:

```xml
<includes>
  <include name="standardArt">
    <option value="Poster" label="Poster">
      <icon>poster.png</icon>
    </option>
    <option value="Landscape" label="Landscape">
      <icon>landscape.png</icon>
    </option>
    <option value="Fanart" label="Fanart">
      <icon>fanart.png</icon>
    </option>
  </include>
</includes>

<property name="widgetArt">
  <options>
    <include content="standardArt" />
    <option value="Custom" label="Custom" />
  </options>
</property>

<property name="widgetArt.2">
  <options>
    <include content="standardArt" suffix=".2" />
  </options>
</property>
```

### Include Attributes

| Attribute | Description |
|-----------|-------------|
| `content` | Name of include to expand |
| `suffix` | Apply suffix transform to conditions |

The suffix rewrites property names inside the included options' conditions, so an option carrying
no condition is copied unchanged. In the example above only a conditional option would differ
between the two properties.

---

## Suffix Transforms

Support multiple widget/property slots using suffixes.

### How It Works

With `suffix=".2"`:

```xml
<!-- Original -->
<option value="Panel" condition="widgetType=movies" />

<!-- Transformed -->
<option value="Panel" condition="widgetType.2=movies" />
```

Every property name in the condition gets the suffix, in `=`, `~`, `EMPTY`, `IN` and bare checks alike. Built-in names such as `name`, `index` and `suffix` stay as they are, and so does a name that already carries a slot, such as `widgetType.3`.

### In Button Mappings

```xml
<buttons>
  <!-- Widget 1 properties (no suffix) -->
  <button id="350" property="widgetStyle" suffix="false" />

  <!-- Widget 2 properties (with suffix) -->
  <button id="351" property="widgetStyle" suffix="true" />
</buttons>
```

When suffix is enabled, the dialog reads/writes `widgetStyle.2` instead of `widgetStyle`.

### In Subdialogs

Subdialogs set suffix via the `suffix` attribute:

```xml
<!-- In menus.xml -->
<subdialog buttonID="801" mode="widget2" suffix=".2" />
```

Button mappings with `suffix="true"` automatically use the dialog's suffix.

---

## Complete Example

```xml
<?xml version="1.0" encoding="UTF-8"?>
<properties>
  <includes>
    <include name="artTypes">
      <option value="Poster" label="$LOCALIZE[31050]">
        <icon>art-poster.png</icon>
      </option>
      <option value="Landscape" label="$LOCALIZE[31051]">
        <icon>art-landscape.png</icon>
      </option>
      <option value="Fanart" label="$LOCALIZE[31052]">
        <icon>art-fanart.png</icon>
      </option>
    </include>
  </includes>

  <property name="widgetStyle" type="options" requires="widget">
    <options>
      <option value="Panel" label="Panel" />
      <option value="Wide" label="Wide" />
      <option value="Showcase" label="Showcase" />
    </options>
  </property>

  <property name="widgetArt" type="options" requires="widget">
    <options>
      <include content="artTypes" />
    </options>
  </property>

  <property name="hideLabels" type="toggle" />

  <!-- Toggles between "custom_value" and empty instead of "True" and empty -->
  <property name="sortPreference" type="toggle" value="custom_value" />

  <buttons suffix="true">
    <button id="350" property="widgetStyle" heading="Widget Style" requires="widget" />
    <button id="351" property="widgetArt" heading="Widget Art" requires="widget" />
    <group suffix="false">
      <button id="360" property="hideLabels" type="toggle" />
    </group>
  </buttons>

  <fallbacks>
    <fallback property="widgetStyle">
      <when condition="widgetType=movies">Panel</when>
      <when condition="widgetType=episodes">Wide</when>
      <default>Panel</default>
    </fallback>
    <fallback property="widgetArt">
      <when condition="widgetType=movies">Poster</when>
      <when condition="widgetType=albums">Cover</when>
      <default>Landscape</default>
    </fallback>
  </fallbacks>
</properties>
```

---

## Retired Names

An `<overrides>` block moves menus the user already saved onto a renamed property, or clears them when a property is dropped. See [Retired Names](overrides.md).

---

[↑ Top](#property-configuration) · [Skinning Docs](index.md)
