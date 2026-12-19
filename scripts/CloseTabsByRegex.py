"""Close Notepad++ tabs whose names match a Python regular expression."""

import ntpath
import re

from Npp import MESSAGEBOXFLAGS, editor, notepad


# Set to False to keep the usual save prompts for untitled tabs.
DISCARD_UNTITLED_CHANGES = True


def confirm_close_prompt(title, filenames):
    """Show the matching paths in a prefilled Notepad++ prompt."""
    tab_list = "\r\n".join(filenames)
    response = notepad.prompt("Close the following tabs ({})?".format(len(filenames)),
                              title, tab_list)
    # Cancel returns None. OK confirms even if the preview was cleared.
    return response is not None


def confirm_close(title, filenames):
    """Show a standard Notepad++ message box with the matching paths."""
    tab_list = "\r\n".join(filenames)
    message = "Close the following tabs ({})?\r\nPress Ctrl+C to copy this dialog.\r\n\r\n{}".format(
        len(filenames), tab_list
    )
    flags = MESSAGEBOXFLAGS.OKCANCEL | MESSAGEBOXFLAGS.DEFBUTTON2
    return notepad.messageBox(message, title, flags) == MESSAGEBOXFLAGS.RESULTOK


# Set to confirm_close to use the standard Notepad++ message box.
CONFIRMATION_DIALOG = confirm_close_prompt


def is_untitled(filename):
    # Notepad++ supplies a full path for file-backed tabs and a bare name for untitled tabs.
    return bool(filename) and not ntpath.dirname(filename)


def close_tabs_by_regex():
    title = "Close Tabs by Regex"
    pattern = notepad.prompt("Enter a regular expression to match tab names:", title, "")
    if not pattern:
        return

    try:
        regex = re.compile(pattern)
    except (re.error, OverflowError) as error:
        notepad.messageBox("Invalid regular expression: {}".format(error), title)
        return

    matches = [
        (view, index, buffer_id, filename)
        for filename, buffer_id, index, view in notepad.getFiles()
        if regex.search(ntpath.basename(filename))
    ]
    if not matches:
        notepad.messageBox("No tab names matched the regular expression.", title)
        return

    filenames = [filename for _, _, _, filename in matches]
    discard_untitled = DISCARD_UNTITLED_CHANGES and any(is_untitled(name) for name in filenames)
    if discard_untitled:
        title = "Close Tabs - Discard Untitled Contents"
    if not CONFIRMATION_DIALOG(title, filenames):
        return

    # Close from right to left so lower tab indices in each view stay valid.
    for view, index, buffer_id, filename in sorted(matches, reverse=True):
        notepad.activateIndex(view, index)
        if (notepad.getCurrentView(), notepad.getCurrentBufferID()) != (view, buffer_id):
            continue

        # Clear only the last view of an untitled buffer. Empty untitled tabs close without a save prompt.
        clear_contents = (
            discard_untitled and is_untitled(filename)
            and notepad.getCurrentFilename() == filename
            and editor.getLength() > 0 and not editor.getReadOnly() and editor.getUndoCollection()
            and sum(1 for _, tab_id, _, _ in notepad.getFiles() if tab_id == buffer_id) == 1
        )
        if clear_contents:
            editor.beginUndoAction()
            try:
                editor.clearAll()
            finally:
                editor.endUndoAction()

        try:
            notepad.close()
        finally:
            still_active = (notepad.getCurrentView(), notepad.getCurrentBufferID()) == (view, buffer_id)
            if still_active and clear_contents and editor.getLength() == 0 and editor.canUndo():
                editor.undo()
        # A canceled or failed close leaves the target tab active.
        if still_active:
            break


close_tabs_by_regex()
