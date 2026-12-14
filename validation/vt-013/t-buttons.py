"""VT-013: the push buttons that are showing, through AT-SPI, with their state
"sensitive" (enabled). It sends no input. usage: python3 t-buttons.py OUTFILE
"""

import sys

import pyatspi


def walk(node, out, app, depth=0):
    if depth > 16:
        return
    try:
        state = node.getState()
        if node.getRoleName() == "push button" and node.name and state.contains(pyatspi.STATE_SHOWING):
            enabled = "enabled" if state.contains(pyatspi.STATE_SENSITIVE) else "NOT enabled"
            out.write(f"{app}: button {node.name!r} {enabled}\n")
        for i in range(node.childCount):
            walk(node.getChildAtIndex(i), out, app, depth + 1)
    except Exception:
        return


def main():
    desktop = pyatspi.Registry.getDesktop(0)
    with open(sys.argv[1], "w") as out:
        for i in range(desktop.childCount):
            app = desktop.getChildAtIndex(i)
            if (app.name or "") in ("xfce4-session", "xfce4-session-logout"):
                walk(app, out, app.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
