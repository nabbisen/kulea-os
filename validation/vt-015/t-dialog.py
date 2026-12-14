"""VT-015: the observer of a dialog that is showing, through AT-SPI.

Runs as the session user, inside the session. It sends no key event and no
pointer event: it reads the accessibility tree of every application on the
display and writes the elements that are showing, with their role, name and
(for a combo box, a list item, a check box) their state.

usage: python3 t-dialog.py OUTFILE [all]

With "all" the elements that are not showing (scrolled out of a list) are
written too, marked "(not showing)".

For every application except the desktop and the panel buttons the program
writes the showing elements of the roles that make up a dialog: dialog,
frame, label, check box, combo box, menu item, list item, page tab, push
button, slider, table cell. A dialog that is not found is an empty list.
"""

import sys

import pyatspi

ROLES = {"dialog", "frame", "label", "check box", "combo box", "menu item", "list item",
         "page tab", "push button", "slider", "table cell", "radio button", "spin button"}


def walk(node, out, app, everything, depth=0):
    if depth > 16:
        return
    try:
        role = node.getRoleName()
        shown = node.getState().contains(pyatspi.STATE_SHOWING)
        if (shown or everything) and role in ROLES and (node.name or role in ("dialog", "frame")):
            checked = ""
            if role in ("check box", "radio button"):
                checked = " [checked]" if node.getState().contains(pyatspi.STATE_CHECKED) else " [unchecked]"
            out.write(f"{app}: {role} {node.name!r}{checked}{'' if shown else ' (not showing)'}\n")
        for i in range(node.childCount):
            walk(node.getChildAtIndex(i), out, app, everything, depth + 1)
    except Exception:
        return


def main():
    everything = len(sys.argv) > 2 and sys.argv[2] == "all"
    desktop = pyatspi.Registry.getDesktop(0)
    with open(sys.argv[1], "w") as out:
        for i in range(desktop.childCount):
            app = desktop.getChildAtIndex(i)
            name = app.name or "(no name)"
            if name in ("xfdesktop",):
                continue
            walk(app, out, name, everything)
    return 0


if __name__ == "__main__":
    sys.exit(main())
