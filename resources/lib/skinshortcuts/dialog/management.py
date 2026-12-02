"""Management dialog window, composed from the dialog mixins."""

from __future__ import annotations

try:
    import xbmcvfs

    IN_KODI = True
except ImportError:
    IN_KODI = False

from .base import DialogBaseMixin, get_shortcuts_path
from .items import ItemsMixin
from .pickers import PickersMixin
from .properties import PropertiesMixin
from .subdialogs import SubdialogsMixin


class ManagementDialog(
    SubdialogsMixin,
    PropertiesMixin,
    PickersMixin,
    ItemsMixin,
    DialogBaseMixin,
):
    """Dialog for managing menu shortcuts."""


def show_management_dialog(
    menu_id: str = "mainmenu",
    shortcuts_path: str | None = None,
) -> bool:
    """Show the management dialog on a menu; True when it saved changes."""
    if not IN_KODI:
        return False

    if shortcuts_path is None:
        shortcuts_path = get_shortcuts_path()

    skin_path = xbmcvfs.translatePath("special://skin/")
    dialog_xml = "script-skinshortcuts.xml"

    dialog = ManagementDialog(
        dialog_xml,
        skin_path,
        "Default",
        menu_id=menu_id,
        shortcuts_path=shortcuts_path,
    )
    dialog.doModal()
    changes_saved = dialog.changes_saved
    del dialog
    return changes_saved
