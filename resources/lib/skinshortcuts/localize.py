"""Label localization utilities."""

from __future__ import annotations

import re

try:
    import xbmc
    import xbmcaddon

    IN_KODI = True
    _ADDON = xbmcaddon.Addon()
except ImportError:
    IN_KODI = False
    _ADDON = None

ADDON_PATTERN = re.compile(r"\$ADDON\[([^\s\]]+)\s+(\d+)\]")
LOCALIZE_PATTERN = re.compile(r"\$LOCALIZE\[(\d+)\]")
NUMBER_PATTERN = re.compile(r"\$NUMBER\[([0-9]+)\]")


def number_label(text: str) -> str:
    """Wrap a digit-only label in $NUMBER; Kodi reads a bare one as a string ID."""
    return f"$NUMBER[{text}]" if text.isascii() and text.isdigit() else text


def LANGUAGE(string_id: int) -> str:
    """Get localized string from this addon."""
    if not IN_KODI or not _ADDON:
        return str(string_id)
    return _ADDON.getLocalizedString(string_id)


def resolve_label(label: str) -> str:
    """Resolve $LOCALIZE, $ADDON, $NUMBER, info label or string ID; plain text passes through."""
    if not label or not IN_KODI:
        return label

    if label.startswith("$ADDON["):
        return _addon_string(label) or label

    if "$LOCALIZE[" in label:
        return LOCALIZE_PATTERN.sub(lambda m: _kodi_string(m.group(1)) or m.group(0), label)

    number = NUMBER_PATTERN.fullmatch(label)
    if number:
        return number.group(1)

    if label.startswith("$"):
        result = xbmc.getInfoLabel(label)
        if result:
            return result
        return label

    if label.isdecimal():
        num = int(label)
        result = LANGUAGE(num) if 32000 <= num < 33000 else _kodi_string(label)
        return result or label

    return label


def _addon_string(label: str) -> str:
    """Look up an $ADDON[id number] string; empty if malformed, or add-on or string missing."""
    match = ADDON_PATTERN.match(label)
    if not match:
        return ""
    string_id = int(match.group(2))
    try:
        return xbmcaddon.Addon(match.group(1)).getLocalizedString(string_id)
    except RuntimeError:
        return ""


def _kodi_string(string_id: str) -> str:
    """Look up a Kodi string by ID, falling back to $LOCALIZE."""
    return xbmc.getLocalizedString(int(string_id)) or xbmc.getInfoLabel(f"$LOCALIZE[{string_id}]")
