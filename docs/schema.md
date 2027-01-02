# Skin Shortcuts v3 Schema Reference

Quick reference for all XML configuration files. For detailed documentation, see the [skinning docs](skinning/).

The script's camelCase names, such as `controlType` and `propertyGroup`, are case-insensitive. Every other element and attribute name is written as shown.

***

## File Overview

### Input Files (Skin Configuration)

Located in the skin's `shortcuts/` folder:

| File | Purpose |
|------|---------|
| `menus.xml` | Menu structure, items, groupings, icon sources, action overrides |
| `widgets.xml` | Widget definitions, groupings for widget picker, retired widget names |
| `backgrounds.xml` | Background options, groupings for background picker, retired background names |
| `properties.xml` | Property definitions, options, fallbacks, button mappings, retired property names |
| `templates.xml` | Template definitions for generating skin includes |
| `views.xml` | View definitions and per-content view-selection rules |

### Output File (Generated)

| File | Location | Purpose |
|------|----------|---------|
| `script-skinshortcuts-includes.xml` | Skin's resolution folder (e.g., `16x9/`) | Generated includes file containing all menu items and properties |

### User Data

All under `userdata/addon_data/script.skinshortcuts/`, namespaced per skin:

| File | Purpose |
|------|---------|
| `{skin_id}.userdata.json` | User customizations, merged with skin defaults at build time |
| `{skin_id}.hashes` | Config file hashes, used to skip a rebuild when nothing changed |
| `{skin_id}.unsupported-ack` | Written when the user picks Ignore on the unsupported-skin warning for this skin |
| `playlists/{skin_id}/source-*.xsp` | Smart playlists generated for source shortcuts |

***

## menus.xml

Defines menu structure, shortcut picker groupings, icon sources, and action overrides.

```xml
<menus>
  <menu name="mainmenu" container="9000">
    <allow widgets="true" backgrounds="true" submenus="true" />
    <defaults widget="recent-movies" background="movie-fanart">
      <action when="before">Dialog.Close(all,true)</action>
      <property name="widgetStyle">Panel</property>
    </defaults>
    <item name="movies" submenu="movies" widget="recent-movies" background="movie-fanart" required="true">
      <label>$LOCALIZE[20342]</label>
      <label2>Video Library</label2>
      <action>ActivateWindow(Videos,videodb://movies/)</action>
      <action condition="!Library.HasContent(movies)">ActivateWindow(Videos,files)</action>
      <icon>DefaultMovies.png</icon>
      <thumb>special://skin/thumbs/movies.png</thumb>
      <visible>Library.HasContent(movies)</visible>
      <disabled>false</disabled>
      <property name="widgetStyle">Panel</property>
      <protect type="action" heading="$LOCALIZE[31001]" message="$LOCALIZE[31002]" />
    </item>
  </menu>

  <submenu name="movies" container="9001">
    <allow widgets="false" backgrounds="false" submenus="false" />
    <item name="recent">
      <label>Recent</label>
      <action>ActivateWindow(Videos,videodb://recentlyaddedmovies/)</action>
    </item>
  </submenu>

  <groupings>
    <group name="common" label="Common" icon="DefaultShortcut.png" condition="..." visible="...">
      <shortcut name="movies" label="Movies" icon="DefaultMovies.png" type="Video" condition="..." visible="...">
        <action>ActivateWindow(Videos,videodb://movies/)</action>
      </shortcut>
      <shortcut name="playlists" label="Playlists" icon="DefaultPlaylist.png" browse="videos">
        <path>special://profile/playlists/video/</path>
      </shortcut>
      <group name="nested" label="Nested Group">...</group>
      <content source="playlists" target="videos" folder="Video Playlists" label="..." icon="..." condition="..." visible="..." />
    </group>
  </groupings>

  <!-- Menu-specific groupings (replaces default for this menu) -->
  <groupings menu="powermenu">
    ...
  </groupings>

  <icons>
    <source label="Skin Icons" icon="DefaultFolder.png" condition="..." visible="...">special://skin/extras/icons/</source>
    <source label="Browse...">browse</source>
  </icons>

  <overrides>
    <action replace="ActivateWindow(favourites)">ActivateWindow(favouritesbrowser)</action>
  </overrides>

  <dialogs>
    <subdialog buttonID="800" mode="widget1" setFocus="309">
      <onclose action="menu" menu="{customWidget}" condition="widgetType=custom" />
    </subdialog>
    <subdialog buttonID="801" mode="widget2" setFocus="309" suffix=".2" />
  </dialogs>

  <contextmenu enableOn="211,212">
    <button id="305" label="$ADDON[script.skinshortcuts 32171]" />
    <button id="302" label="$LOCALIZE[117]" />
  </contextmenu>

  <submenuPath>all</submenuPath>
</menus>
```

### Element Reference

| Element | Parent | Required Attributes | Optional Attributes | Description |
|---------|--------|---------------------|---------------------|-------------|
| `<menus>` | - | - | - | Root element |
| `<menu>` | menus | `name` | `container`, `type`, `controlType`, `id`, `icons`, `build`, `templateOnly`, `action`, `submenuPath` | Main menu definition. `type="widgets"` marks a widget submenu; `controlType` wraps items in `<control type="...">`; `id` sets the start control ID (requires `controlType`); `icons="false"` omits `<icon>` from the output; `build="auto"` only emits the menu if its action is assigned; `templateOnly="submenu"` skips the combined submenu include; `submenuPath="all"` emits the numbered `submenuPath.N` tail for widget submenus under this menu |
| `<submenu>` | menus | `name` | `container`, `standalone`, `type`, `controlType`, `id`, `icons` | Submenu definition (built when referenced). `standalone="false"` skips the per-template `skinshortcuts-{name}` include. `type="widgets"` marks a widget submenu; `controlType` wraps items in `<control type="...">`; `id` sets the start control ID (requires `controlType`); `icons="false"` omits `<icon>` from the output. `build`, `action` and `templateOnly` are read but only act on `<menu>` |
| `<allow>` | menu/submenu | - | `widgets`, `backgrounds`, `submenus` | Feature toggles for dialog |
| `<defaults>` | menu/submenu | - | `widget`, `background` | Default settings for items |
| `<action>` | defaults | - | `when`, `condition` | Default action (before/after) |
| `<property>` | defaults | `name` | - | Default property value |
| `<item>` | menu/submenu | `name` | `submenu`, `widget`, `background`, `required`, `visible` | Menu item |
| `<label>` | item | - | - | Display text |
| `<label2>` | item | - | - | Secondary label |
| `<action>` | item | - | `condition` | Action to execute (multiple allowed) |
| `<icon>` | item | - | - | Icon path |
| `<thumb>` | item | - | - | Thumbnail path |
| `<visible>` | item | - | - | Visibility condition for output |
| `<disabled>` | item | - | - | If "true", item not selectable |
| `<property>` | item | `name` | - | Custom property |
| `<protect>` | item | - | `type`, `heading`, `message` | Protection rule |
| `<groupings>` | menus | - | - | Shortcut picker structure |
| `<group>` | groupings/group | `name`, `label` (unless `flat="true"`) | `condition`, `visible`, `icon`, `flat` | Shortcut group |
| `<shortcut>` | group | `name`, `label` | `icon`, `type`, `condition`, `visible`, `browse` | Shortcut option |
| `<action>` | shortcut | - | `primary` | Shortcut action (multiple allowed) |
| `<path>` | shortcut | - | - | Browse path (for browse mode) |
| `<content>` | group | `source` | `target`, `path`, `condition`, `visible`, `icon`, `label`, `folder` | Dynamic content |
| `<input>` | groupings/group | `label` | `type`, `for`, `condition`, `visible`, `icon` | Keyboard prompt option; `type` is `text` (default), `numeric`, `ipaddress`, or `password`; `for` is `action` (default), `label`, or `path` |
| `<icons>` | menus | - | - | Icon browser sources |
| `<source>` | icons | - | `label`, `condition`, `visible`, `icon` | Icon source path |
| `<overrides>` | menus | - | - | Action and icon overrides |
| `<action>` | overrides | `replace` | - | Replacement action |
| `<icons>` | overrides | - | - | Icon override block (groups `<source>` and `<icon>` overrides) |
| `<source>` | overrides/icons | - | - | Folder relative `<icon>` paths resolve against; may be a Kodi expression |
| `<icon>` | overrides/icons | `replace` | - | Replacement icon path (relative to active source) |
| `<dialogs>` | menus | - | - | Subdialog definitions |
| `<subdialog>` | dialogs | `buttonID` | `mode`, `menu`, `setFocus`, `suffix` | Subdialog mapping; requires at least one of `mode`, `menu`, or an `<onclose>`. `menu` (without `mode`) opens that menu directly |
| `<onclose>` | subdialog | `action` | `menu`, `condition` | Action when subdialog closes |
| `<contextmenu>` | menus | - | `enableOn` | Context menu settings. Text `false` disables it; `enableOn` is a comma separated list of control IDs the context action fires on (default: anywhere) |
| `<button>` | contextmenu | `id` | `label`, `condition`, `visible` | Context menu row; clicking it clicks that dialog button. `label` defaults to the script's own label for built-in button IDs. Without any `<button>`, the built-in rows are shown |
| `<submenuPath>` | menus | - | - | `all` emits the numbered `submenuPath.N` tail for every widget submenu (global default; per-menu form is the `submenuPath` attribute on `<menu>`) |

### Protect Types

| Type | Description |
|------|-------------|
| `delete` | Confirm before deleting |
| `action` | Confirm before changing action |
| `disable` | Confirm before disabling |
| `all` | Confirm before delete, action change, or disable |

***

## widgets.xml

Defines widgets and widget picker groupings.

```xml
<widgets>
  <!-- Flat widget at root level -->
  <widget name="favourites" label="Favourites" type="videos" target="videos" icon="DefaultFavourites.png" source="library" condition="..." visible="...">
    <path>favourites://</path>
    <limit>25</limit>
    <sortby>dateadded</sortby>
    <sortorder>descending</sortorder>
  </widget>

  <!-- Custom widget (no path required) -->
  <widget name="custom" label="Custom" type="custom" slot="widget" />

  <!-- Group with nested widgets -->
  <group name="movies" label="Movies" icon="DefaultMovies.png" source="library" condition="..." visible="Library.HasContent(movies)">
    <widget name="recent" label="Recent" type="movies" icon="DefaultRecentlyAddedMovies.png">
      <path>videodb://recentlyaddedmovies/</path>
      <limit>25</limit>
    </widget>

    <!-- Nested group -->
    <group name="genres" label="By Genre">
      <content source="library" target="moviegenres" />
    </group>

    <!-- Dynamic content -->
    <content source="playlists" target="videos" folder="Playlists" />
  </group>
</widgets>
```

### Element Reference

| Element | Parent | Required Attributes | Optional Attributes | Description |
|---------|--------|---------------------|---------------------|-------------|
| `<widgets>` | - | - | - | Root element |
| `<overrides>` | widgets | - | - | Names the skin retired, moved in user data on the next build |
| `<widget>` | overrides | `replace` | - | Old name; element text is the new name, empty clears the stored value |
| `<widget>` | widgets/group | `name`, `label` | `type`, `target`, `icon`, `condition`, `visible`, `source`, `slot`, `browse` | Widget definition |
| `<path>` | widget | - | - | Content path (required except type="custom") |
| `<limit>` | widget | - | - | Item limit |
| `<sortby>` | widget | - | - | Sort field |
| `<sortorder>` | widget | - | - | Sort direction (`ascending`/`descending`) |
| `<group>` | widgets/group | `name`, `label` (unless `flat="true"`) | `condition`, `visible`, `icon`, `source`, `flat` | Widget group |
| `<content>` | group | `source` | `target`, `path`, `condition`, `visible`, `icon`, `label`, `folder` | Dynamic content |

### Widget Types

`movies`, `tvshows`, `episodes`, `musicvideos`, `sets`, `albums`, `artists`, `songs`, `pictures`, `pvr`, `games`, `addons`, `custom`

### Widget Output Properties

| Property | Description |
|----------|-------------|
| `widget` | Widget name |
| `widgetLabel` | Display label |
| `widgetPath` | Content path |
| `widgetTarget` | Target window |
| `widgetType` | Content type |
| `widgetSource` | Source type |

***

## backgrounds.xml

Defines background options and groupings.

```xml
<backgrounds>
  <!-- Static background -->
  <background name="default" label="Default" type="static" condition="..." visible="...">
    <path>special://skin/backgrounds/default.jpg</path>
    <icon>DefaultPicture.png</icon>
  </background>

  <!-- Property-based (info label) -->
  <background name="movie-fanart" label="Movie Fanart" type="property" visible="Library.HasContent(movies)">
    <path>$INFO[Container(9000).ListItem.Art(fanart)]</path>
  </background>

  <!-- Browse for single image -->
  <background name="custom" label="Custom Image" type="browse">
    <source label="Skin Backgrounds" icon="DefaultFolder.png" condition="..." visible="...">
      special://skin/backgrounds/
    </source>
    <source label="Browse...">browse</source>
  </background>

  <!-- Browse for folder (slideshow) -->
  <background name="folder" label="Image Folder" type="multi">
    <source label="My Backgrounds">special://profile/backgrounds/</source>
    <source label="Browse...">browse</source>
  </background>

  <!-- Playlist-based -->
  <background name="playlist" label="Playlist Images" type="playlist">
    <source label="Video Playlists">special://profile/playlists/video/</source>
  </background>

  <!-- Live background -->
  <background name="live-movies" label="Random Movies" type="live" visible="Library.HasContent(movies)">
    <path>random movies</path>
  </background>

  <!-- Live playlist background -->
  <background name="live-playlist" label="Live Playlist" type="live-playlist">
    <source label="Video Playlists">special://profile/playlists/video/</source>
  </background>

  <!-- Group -->
  <group name="library" label="Library Fanart" icon="DefaultVideo.png" condition="..." visible="Library.HasContent(movies)">
    <background name="movie-fanart" label="Movie Fanart" type="property">
      <path>$INFO[Window(Home).Property(MovieFanart)]</path>
    </background>
    <group name="nested" label="Nested">...</group>
  </group>
</backgrounds>
```

### Element Reference

| Element | Parent | Required Attributes | Optional Attributes | Description |
|---------|--------|---------------------|---------------------|-------------|
| `<backgrounds>` | - | - | - | Root element |
| `<overrides>` | backgrounds | - | - | Names the skin retired, moved in user data on the next build |
| `<background>` | overrides | `replace` | - | Old name; element text is the new name, empty clears the stored value |
| `<background>` | backgrounds/group | `name`, `label` | `type`, `condition`, `visible` | Background definition |
| `<path>` | background | - | - | Image path, info label, live keyword, or browse start path (browse/multi). Mutually exclusive with `<source>` on browse/multi |
| `<icon>` | background | - | - | Icon for picker |
| `<source>` | background | - | `label`, `condition`, `visible`, `icon` | Browse/playlist source. Any `<source>` element shows the source picker. `condition` and `visible` apply only to browse/multi sources; playlist and live-playlist sources read only `label`, `icon`, and the path text |
| `<group>` | backgrounds/group | `name`, `label` (unless `flat="true"`) | `condition`, `visible`, `icon`, `flat` | Background group |

### Background Types

| Type | Description | Path Required |
|------|-------------|---------------|
| `static` | Single image file | Yes |
| `property` | Kodi info label resolving to image | Yes |
| `browse` | User browses for single image | No |
| `multi` | User browses for folder (slideshow) | No |
| `playlist` | Images from user-selected playlist | No |
| `live` | Dynamic content from library | Yes |
| `live-playlist` | Dynamic content from playlist | No |

### Live Path Values

The script stores a `live` background's `<path>` text verbatim in `backgroundPath` and never
interprets it, so the skin resolves the content itself. The values below are a skin convention
rather than a fixed vocabulary, and any text works. See
[backgrounds.md](skinning/backgrounds.md).

| Path | Description |
|------|-------------|
| `random movies` | Random movie fanart |
| `random tvshows` | Random TV show fanart |
| `random music` | Random album art |

### Background Output Properties

| Property | Description |
|----------|-------------|
| `background` | Background name |
| `backgroundPath` | Image path |
| `backgroundLabel` | Display label |
| `backgroundType` | Background type |
| `backgroundPlaylistType` | Playlist content type |

***

## properties.xml

Defines property schemas, button mappings, and fallback values.

```xml
<properties>
  <includes>
    <include name="artOptions">
      <option value="Poster" label="Poster">
        <icon>poster.png</icon>
        <icon condition="widgetType=movies">movie-poster.png</icon>
      </option>
      <option value="Landscape" label="Landscape">
        <icon>landscape.png</icon>
      </option>
    </include>
  </includes>

  <property name="widgetStyle" type="options" requires="widget" templateOnly="false">
    <options>
      <option value="Panel" label="Panel" condition="..." />
      <option value="Wide" label="Wide" />
      <include content="artOptions" suffix=".2" />
    </options>
  </property>

  <property name="hideLabels" type="toggle" />
  <property name="sortPreference" type="toggle" value="custom_value" />
  <property name="extraWidget" type="widget" />
  <property name="customBg" type="background" />

  <buttons suffix="true">
    <button id="350" property="widgetStyle" heading="Widget Style" suffix="true" showNone="true" showIcons="true" type="options" requires="widget" />
    <group suffix="false">
      <button id="360" property="hideLabels" type="toggle" />
    </group>
  </buttons>

  <fallbacks>
    <fallback property="widgetStyle">
      <when condition="widgetType=movies">Panel</when>
      <when condition="widgetType=tvshows">Wide</when>
      <include content="styleFallbacks" />
      <default>Wide</default>
    </fallback>
  </fallbacks>
</properties>
```

### Element Reference

| Element | Parent | Required Attributes | Optional Attributes | Description |
|---------|--------|---------------------|---------------------|-------------|
| `<properties>` | - | - | - | Root element |
| `<overrides>` | properties | - | - | Names the skin retired, moved in user data on the next build |
| `<property>` | overrides | `replace` | - | Old name; element text is the new name, empty clears the stored value |
| `<includes>` | properties | - | - | Reusable definitions |
| `<include>` | includes | `name` | - | Include definition |
| `<include/>` | options/fallback | `content` | `suffix` | Include reference |
| `<property>` | properties | `name` | `type`, `value`, `requires`, `templateOnly` | Property definition |
| `<options>` | property | - | - | Option container |
| `<option>` | options/include | `value`, `label` | `condition` | Option value |
| `<icon>` | option | - | `condition` | Option icon (multiple allowed) |
| `<buttons>` | properties | - | `suffix` | Button mappings |
| `<group>` | buttons | - | `suffix` | Button group |
| `<button>` | buttons/group | `id`, `property` | `heading`, `suffix`, `showNone`, `showIcons`, `type`, `requires`, `rename` | Button mapping. `rename="true"` prompts for a custom label after picking (`type="widget"` only) |
| `<fallbacks>` | properties | - | - | Fallback definitions |
| `<fallback>` | fallbacks | `property` | - | Fallback for property |
| `<when>` | fallback | `condition` | - | Conditional fallback |
| `<default>` | fallback | - | - | Default fallback |

### Property Types

| Type | Behavior |
|------|----------|
| `options` | Select from defined options list |
| `toggle` | Toggle between a value and empty. Defaults to `True`, use `value` attribute for a custom value |
| `widget` | Opens widget picker |
| `background` | Opens background picker |
| `text` | Prompts for free-text input via keyboard |
| `number` | Prompts for a numeric value |

***

## templates.xml

Defines templates for generating skin includes. For detailed documentation, see [Template Configuration](skinning/templates.md).

```xml
<templates>
  <!-- Named expressions -->
  <expressions>
    <expression name="HasWidget" noSuffix="false">widgetPath</expression>
    <expression name="WidgetContainer" noSuffix="true">9000</expression>
  </expressions>

  <!-- Lookup tables -->
  <presets>
    <preset name="WidgetDimensions">
      <values condition="widgetArt=Poster" width="200" height="300" />
      <values condition="widgetArt=Landscape" width="356" height="200" />
      <values width="200" height="200" />
    </preset>
  </presets>

  <!-- Reusable property groups -->
  <propertyGroups>
    <propertyGroup name="widgetProps">
      <property name="path" from="widgetPath" condition="..." />
      <property name="staticValue">245</property>
      <var name="layout">
        <value condition="widgetStyle=Panel">panel</value>
        <value>list</value>
      </var>
      <preset content="WidgetDimensions" />
      <propertyGroup content="nestedGroup" />
    </propertyGroup>
  </propertyGroups>

  <!-- Reusable control snippets -->
  <includes>
    <include name="FocusAnimation">
      <animation effect="zoom" start="90" end="100" time="200">Focus</animation>
    </include>
  </includes>

  <!-- Variable definitions -->
  <variables>
    <variable name="MenuLabel">
      <value condition="Container(9000).HasFocus($PROPERTY[index])">
        $INFO[Container(9000).ListItem($PROPERTY[index]).Label]
      </value>
    </variable>
    <variableGroup name="menuVars">
      <variable content="MenuLabel" />
      <variableGroup content="nestedVars" />
    </variableGroup>
  </variables>

  <!-- Template with single output -->
  <template include="MainMenu" idPrefix="80" build="menu" menu="mainmenu" templateOnly="auto">
    <condition>widgetType</condition>
    <property name="style" from="widgetStyle" condition="..." />
    <property name="staticValue">100</property>
    <var name="aspect">
      <value condition="widgetArt=Poster">stretch</value>
      <value>scale</value>
    </var>
    <preset content="WidgetDimensions" suffix=".2" condition="..." />
    <propertyGroup content="widgetProps" suffix=".2" condition="..." />
    <variableGroup content="menuVars" suffix=".2" condition="..." />

    <controls>
      <control type="button" id="$MATH[$PROPERTY[index] * 1000 + 100]">
        <label>$PROPERTY[label]</label>
        <onclick>$PROPERTY[action]</onclick>
        <skinshortcuts>visibility</skinshortcuts>
        <skinshortcuts include="FocusAnimation" />
        <skinshortcuts include="OptionalContent" condition="widgetPath" wrap="true" />
      </control>

      <!-- Submenu items iteration: marker references the <template items="widgets"> below -->
      <skinshortcuts insert="widgets" />
    </controls>

    <variables>
      <variable name="WidgetPath-$PROPERTY[name]" condition="widgetPath" output="...">
        <value condition="...">$INFO[...]</value>
      </variable>
    </variables>
  </template>

  <!-- Items template: iteration body inserted at <skinshortcuts insert="widgets" /> markers -->
  <template items="widgets" source="widgets" filter="widgetArt=Poster">
    <condition>widgetType=custom</condition>
    <var name="widgetInclude">
      <value condition="widgetArt=Poster">Widget_Poster</value>
      <value>Widget_Default</value>
    </var>
    <preset content="WidgetDimensions" />
    <propertyGroup content="widgetProps" />
    <controls>
      <control type="group" id="$MATH[$PARENT[index] * 1000 + 600 + $PROPERTY[index]]">
        <include content="$PROPERTY[widgetInclude]">
          <param name="path">$PROPERTY[widgetPath]</param>
          <param name="limit">$IF[widgetLimit THEN $PROPERTY[widgetLimit] ELSE 25]</param>
        </include>
      </control>
    </controls>
  </template>

  <!-- Template with multiple outputs -->
  <template>
    <output include="widget1" idPrefix="8011" />
    <output include="widget2" idPrefix="8021" suffix=".2" />
    <condition>widgetPath</condition>
    <controls>...</controls>
  </template>

  <!-- Raw mode template -->
  <template include="UtilityInclude" build="true">
    <controls>
      <control type="group" id="$PARAM[id]" />
    </controls>
  </template>

  <!-- Submenu template -->
  <submenu include="Submenu" level="1" name="">
    <property name="parent" from="name" />
    <controls>...</controls>
  </submenu>
</templates>
```

### Element Reference

| Element | Parent | Required Attributes | Optional Attributes | Description |
|---------|--------|---------------------|---------------------|-------------|
| `<templates>` | - | - | - | Root element |
| `<expressions>` | templates | - | - | Named expression definitions |
| `<expression>` | expressions | `name` | `noSuffix` | Reusable expression |
| `<presets>` | templates | - | - | Preset lookup tables |
| `<preset>` | presets | `name` | - | Preset with conditional values |
| `<values>` | preset | - | `condition`, *attributes* | Preset row with attribute values |
| `<presetGroups>` | templates | - | - | Conditional preset selection groups |
| `<presetGroup>` | presetGroups | `name` | - | Preset group; first matching child wins (document order) |
| `<preset/>` | presetGroup | `content` | `condition` | Preset reference child |
| `<values>` | presetGroup | - | `condition`, *attributes* | Inline values child |
| `<propertyGroups>` | templates | - | - | Reusable property groups |
| `<propertyGroup>` | propertyGroups | `name` | - | Property group definition; holds `<property>` and `<var>` only, presets are referenced from the template itself |
| `<includes>` | templates | - | - | Reusable control snippets |
| `<include>` | includes | `name` | - | Include definition |
| `<variables>` | templates/template | - | - | Variable definitions |
| `<variable>` | variables | `name` | `condition`, `output` | Variable definition |
| `<variable/>` | variableGroup | `content` | `condition` | Variable reference |
| `<value>` | variable | - | `condition` | Variable value |
| `<variableGroup>` | variables | `name` | - | Variable group definition |
| `<variableGroup/>` | variableGroup | `content` | - | Nested group reference |
| `<template>` | templates | - | `include`, `build`, `idPrefix`, `templateOnly`, `menu` | Template definition |
| `<template items="...">` | templates | `items` | `source`, `filter` | Items-template variant: iteration body inserted at `<skinshortcuts insert="..."/>` markers; `source` selects the `{item}.source` submenu (defaults to the `items` value), `filter` is a per-subitem condition |
| `<output>` | template | `include` | `idPrefix`, `suffix` | Multi-output target |
| `<condition>` | template | - | - | Template condition (ANDed) |
| `<property>` | template/propertyGroup/items/submenu | `name` | `from`, `condition` | Property definition |
| `<var>` | template/propertyGroup/items/submenu | `name` | - | Conditional variable |
| `<value>` | var | - | `condition` | Var value (first match wins) |
| `<preset/>` | template/items | `content` | `condition`, `suffix` | Apply preset reference |
| `<presetGroup/>` | template | `content` | `condition`, `suffix` | Apply a presetGroup reference |
| `<propertyGroup/>` | template/items/submenu | `content` | `condition`, `suffix` | Apply property group |
| `<variableGroup/>` | template/items | `content` | `condition`, `suffix` | Apply variable group |
| `<controls>` | template/submenu | - | - | Control container |
| `<skinshortcuts>` | controls | - | `include`, `condition`, `wrap`, `insert`, `allowEmpty` | Special tag |
| `<submenu>` | templates | - | `include`, `level`, `name` | Submenu template |

### Skinshortcuts Tag

| Usage | Description |
|-------|-------------|
| `<skinshortcuts>visibility</skinshortcuts>` | Generate visibility condition |
| `<skinshortcuts include="name" />` | Expand include (unwrapped) |
| `<skinshortcuts include="name" wrap="true" />` | Output as Kodi `<include>` |
| `<skinshortcuts include="name" condition="prop" />` | Conditional include |
| `<skinshortcuts insert="widgets" />` | Insert iteration over a submenu, expanding the matching `<template items="widgets">` body once per submenu item (filter/condition are set on that `<template items>` definition, not here) |
| `<skinshortcuts insert="widgets" allowEmpty="true" />` | Build the rest of the menu template even when the submenu is empty |

### Dynamic Expressions

| Placeholder | Description | Example |
|-------------|-------------|---------|
| `$PROPERTY[name]` | Item property value | `$PROPERTY[widgetPath]` |
| `$PARENT[name]` | Parent item property (items iteration) | `$PARENT[label]` |
| `$EXP[name]` | Expression value | `$EXP[HasWidget]` |
| `$MATH[expr]` | Arithmetic expression | `$MATH[index * 1000 + 100]` |
| `$IF[cond THEN val (ELIF cond THEN val)* ELSE val]` | Conditional value (ELIF chains supported) | `$IF[widgetLimit THEN $PROPERTY[widgetLimit] ELSE 25]` |
| `$INCLUDE[name]` | Converted to `<include>` | `$INCLUDE[skinshortcuts-template-Widgets]` |
| `$PARAM[name]` | Parameter (raw mode) | `$PARAM[id]` |

### Math Operators

| Operator | Description |
|----------|-------------|
| `+` | Addition |
| `-` | Subtraction |
| `*` | Multiplication |
| `/` | Division |
| `//` | Floor division |
| `%` | Modulo |
| `()` | Grouping |

### Build Modes

| Mode | Attribute | Description |
|------|-----------|-------------|
| Menu | `build="menu"` (default) | Iterate over menu items |
| Raw | `build="true"` | No iteration, output controls once |

### Built-in Properties

| Property | Description |
|----------|-------------|
| `index` | Item index (1-based) |
| `name` | Item name identifier |
| `menu` | Parent menu name |
| `idPrefix` | Template's idPrefix value |
| `id` | Computed ID: `{idPrefix}{index}` |
| `suffix` | Output suffix (e.g., `.2`) or empty |
| `label` | Item label |
| `label2` | Item secondary label |
| `icon` | Item icon path |
| `visible` | Item visibility condition |
| `action` | Full action string |
| `path` | Bare content path |
| `submenuVisibility` | Item name, for submenu visibility conditions |

***

## Condition Syntax

Property conditions used in `condition` attributes (evaluated against item properties).

### Operators

| Symbol | Keyword | Description | Example |
|--------|---------|-------------|---------|
| *(none)* | - | Has value (truthy) | `widgetPath` |
| `=` | `EQUALS` | Equals | `widgetType=movies` |
| `~` | `CONTAINS` | Contains | `widgetPath~skin.helper` |
| `!` | `NOT` | Negation | `!widgetType=weather` |
| - | `EMPTY` | Is empty | `widgetPath EMPTY` |
| - | `IN` | Value in list | `widgetType IN movies,episodes` |
| `\|` | `OR` | Logical OR | `widgetType=movies \| tvshows` |
| `+` | `AND` | Logical AND | `widget=library + widgetType=movies` |
| `[...]` | - | Grouping | `![widgetType=weather \| system]` |

### Compact OR Syntax

```
widgetType=movies | episodes | tvshows
```

Expands to:

```
widgetType=movies | widgetType=episodes | widgetType=tvshows
```

***

## Dynamic Content Sources

For `<content source="...">` elements:

| Source | Description |
|--------|-------------|
| `playlists` | User playlists |
| `addons` | Installed addons |
| `sources` | File sources |
| `favourites` | User favourites |
| `pvr` | PVR channels/recordings |
| `commands` | System commands |
| `settings` | Settings shortcuts |
| `library` | Library database content (genres, years, actors, etc.) |
| `nodes` | Library navigation nodes (Movies, TV Shows, etc.) |

### Library Targets

`genres`, `moviegenres`, `tvgenres`, `musicgenres`, `years`, `movieyears`, `tvyears`, `studios`, `moviestudios`, `tvstudios`, `tags`, `movietags`, `tvtags`, `actors`, `movieactors`, `tvactors`, `directors`, `moviedirectors`, `artists`, `albums`

### Nodes Targets

`videos`, `music`

***

## RunScript Parameters

`type` selects the action and defaults to `buildxml`. Every action accepts `path`, which
defaults to the active skin's `shortcuts` folder.

| Type | Parameters | Description |
|------|------------|-------------|
| `buildxml` | `output`, `force` | Generate the includes file. `force=true` rebuilds even when the config hashes match |
| `manage` | `menu` | Open the management dialog (default `mainmenu`), rebuilding the includes if anything was saved |
| `viewselect` | `content`, `plugin` | Open the view picker for one content type |
| `skinstring` | `skinPath`, `skinLabel`, `skinType`, `skinTarget` | Open the standalone widget picker and store the result in those skin strings |
| `reset` | `menu`, `submenus` | Reset one menu to skin defaults, after a confirmation. `submenus=true` resets its submenus too |
| `resetmenus` | - | Reset every menu, keeping view selections |
| `resetsubmenus` | - | Reset every submenu, after a confirmation |
| `resetviews` | - | Reset every view selection |
| `resetall` | - | Delete all user data for the skin, menus and views alike |
| `clear` | `menu`, `item`, `suffix`, `property` | Clear an item's custom widget menu, and reset the named property if given |
| `playchannel` | `channel` | Play a PVR channel by its ID. Shortcuts picked from a `pvr` content source use it |

```
RunScript(script.skinshortcuts,type=buildxml)
RunScript(script.skinshortcuts,type=manage,menu=mainmenu)
RunScript(script.skinshortcuts,type=reset,menu=mainmenu,submenus=true)
```

### Window Property Parameters

`prop` and `value` pair up by position and work with any `type`. Each pair is set as a Home
window property for the script's lifetime and cleared when it exits, so pickers and groups can
gate on it:

```
RunScript(script.skinshortcuts,type=skinstring,prop=widgetContext,value=spotlight,skinPath=home.widget.path)
```

***

## Window Properties

### Management Dialog Properties

| Property | Description |
|----------|-------------|
| `menuname` | Current menu ID being edited |
| `disableWidgets` | `true` if widgets disabled for this menu (empty if allowed) |
| `disableBackgrounds` | `true` if backgrounds disabled for this menu (empty if allowed) |
| `disableSubmenus` | `true` if submenus disabled for this menu (empty if allowed) |
| `skinshortcuts-menutype` | `widgets` for a widget menu, `submenu` for a submenu, empty for a normal one |
| `skinshortcuts-hasdeleted` | `true` if deleted items exist |
| `additionalDialog` | `true` while a child dialog is stacked on top of this one |

### Dialog Window Properties

| Property | Description |
|----------|-------------|
| `skinshortcuts-dialog` | Current subdialog mode (set on both dialog and Home windows; use `Window(home).Property` for cross-window visibility) |
| `skinshortcuts-suffix` | Current property suffix (e.g., `.2`) (set on both dialog and Home windows; use `Window(home).Property` for cross-window visibility) |

***

## Output Properties

### Widget Properties

| Property | Description |
|----------|-------------|
| `widget` | Widget name |
| `widgetPath` | Content path |
| `widgetLabel` | Display label |
| `widgetTarget` | Target window |
| `widgetType` | Content type |
| `widgetSource` | Source type |

### Background Properties

| Property | Description |
|----------|-------------|
| `background` | Background name |
| `backgroundPath` | Image path |
| `backgroundLabel` | Display label |
| `backgroundType` | Background type |
| `backgroundPlaylistType` | Playlist content type |

Additional properties configured via `properties.xml`.

### Multiple Slots

| Slot | Properties |
|------|------------|
| Widget 1 | `widget`, `widgetPath`, `widgetType`, etc. |
| Widget 2 | `widget.2`, `widgetPath.2`, `widgetType.2`, etc. |
| Widget 3 | `widget.3`, `widgetPath.3`, `widgetType.3`, etc. |
