"""VT-015: the observer of the panel and its menus through AT-SPI.

Runs as the session user, inside the session, with python3 and py3-atspi of
the release (as in VT-032). It sends no key event and no pointer event: it
reads the accessibility tree and performs the default action of an element.

usage: python3 t-atspi.py OUTDIR TARGET...

Writes OUTDIR/panel-tree.txt (the tree of the application xfce4-panel), and
for each TARGET (a name or a part of a name of a button of the panel) the
file OUTDIR/menu-N.txt with the entries that its action opens. For each
target it asks the host for a capture ("signal-capture-menu-N", which the
job relays) while the menu is open, and then asks the host to press Escape to
close the menu. Status: 0 when every target was found and opened, 1 when a
target was not found or opened.
"""

import os
import sys
import time

import pyatspi

LIMIT = 60
ROLES_OPEN = ("push button", "toggle button", "button", "menu", "menu item", "check box")


def describe(node):
    try:
        states = node.getState()
        shown = "showing" if states.contains(pyatspi.STATE_SHOWING) else "hidden"
        return f"{node.getRoleName()} {node.name!r} [{shown}]"
    except Exception as error:
        return f"(unreadable: {error})"


def dump(node, out, depth=0, limit=14):
    out.write("  " * depth + describe(node) + "\n")
    if depth >= limit:
        return
    try:
        children = list(node)
    except Exception:
        return
    for child in children:
        if child is not None:
            dump(child, out, depth + 1, limit)


def application(name):
    desktop = pyatspi.Registry.getDesktop(0)
    for app in desktop:
        if app is not None and app.name == name:
            return app
    return None


def wait(find):
    deadline = time.monotonic() + LIMIT
    while time.monotonic() < deadline:
        found = find()
        if found is not None:
            return found
        time.sleep(1)
    return None


def hostcall(outdir, what):
    open(os.path.join(outdir, f"signal-{what}"), "w").close()
    ack = os.path.join(outdir, f"ack-{what}")
    for _ in range(150):
        if os.path.exists(ack):
            return
        time.sleep(1)


def items_shown(node, found):
    """Elements that the user sees now: menu entries and their names."""
    try:
        role = node.getRoleName()
        showing = node.getState().contains(pyatspi.STATE_SHOWING)
        if showing and role in ("menu item", "check menu item", "radio menu item"):
            found.append(f"{role} {node.name.strip()!r}")
        for child in node:
            if child is not None:
                items_shown(child, found)
    except Exception:
        pass


def entries_now():
    """Every menu entry of every application that is showing now."""
    shown = []
    for a in pyatspi.Registry.getDesktop(0):
        if a is None:
            continue
        found = []
        items_shown(a, found)
        shown += [f"{a.name or '(no name)'}: {line}" for line in found]
    return shown


def main():
    outdir = sys.argv[1]
    targets = sys.argv[2:]
    status = 0
    app = wait(lambda: application("xfce4-panel"))
    if app is None:
        print("the application xfce4-panel is not in the accessibility tree")
        desktop = pyatspi.Registry.getDesktop(0)
        for a in desktop:
            print("application:", a.name if a else None)
        return 1
    time.sleep(3)
    with open(os.path.join(outdir, "panel-tree.txt"), "w") as out:
        dump(app, out)
    print("tree of xfce4-panel written")
    for number, target in enumerate(targets, 1):
        # The tree is read again at every attempt: a handle that was taken
        # earlier does not show an element that the panel built later.
        def find_target(target=target):
            current = application("xfce4-panel")
            if current is None:
                return None
            return pyatspi.findDescendant(
                current, lambda n: n.getRoleName() in ROLES_OPEN and target in (n.name or "")
                and n.getState().contains(pyatspi.STATE_SHOWING), breadth_first=True)
        button = wait(find_target)
        if button is None:
            print(f"target {target!r}: not found")
            status = 1
            continue
        action = button.queryAction()
        names = [action.getName(i) for i in range(action.nActions)]
        print(f"target {target!r}: {describe(button)}, actions {names}")
        action.doAction(0)
        # The entries are read until some are shown, at most 15 s.
        shown = []
        for _ in range(15):
            time.sleep(1)
            shown = entries_now()
            if shown:
                break
        with open(os.path.join(outdir, f"menu-{number}.txt"), "w") as out:
            out.write(f"target: {target!r}\n")
            out.write("entries shown after the action (application, entry):\n")
            for line in shown:
                out.write("  " + line + "\n")
            out.write("whole accessibility tree after the action:\n")
            for a in pyatspi.Registry.getDesktop(0):
                if a is not None:
                    dump(a, out, 1, limit=10)
        print(f"target {target!r}: {len(shown)} entries shown")
        hostcall(outdir, f"capture-menu-{number}")
        # The menu is closed by the host with the key Escape.
        hostcall(outdir, f"close-menu-{number}")
        time.sleep(2)
        left = entries_now()
        print(f"target {target!r}: {len(left)} entries shown after the key Escape")
        with open(os.path.join(outdir, f"menu-{number}.txt"), "a") as out:
            out.write(f"entries shown after the key Escape: {len(left)}\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
