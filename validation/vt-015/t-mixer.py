"""VT-015, rows A-3 and A-4: the volume control of the panel through AT-SPI.

Runs as the session user, inside the session. It opens each button of the
panel in turn by its accessible action, looks for a slider in the
accessibility tree, and, where it finds one, reads it and sets it through the
Value interface (the volume control of the panel is a button that opens a
slider and a mute switch). The host closes each opened popup with the key
Escape. It also writes the named elements that each popup shows (menu
entries, labels, switches). It writes what it did to OUTDIR/mixer.txt.

usage: python3 t-mixer.py OUTDIR [LEVEL]
"""

import os
import sys
import time

import pyatspi

out = sys.argv[1]
level = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
log = open(os.path.join(out, "mixer.txt"), "a")


def level_now():
    import subprocess
    return subprocess.run(["sndioctl", "output.level", "output.mute"], capture_output=True, text=True).stdout.replace("\n", " ")


def say(text):
    log.write(text + "\n")
    log.flush()


def application(name):
    for app in pyatspi.Registry.getDesktop(0):
        if app is not None and app.name == name:
            return app
    return None


def hostcall(what):
    open(os.path.join(out, f"signal-{what}"), "w").close()
    for _ in range(150):
        if os.path.exists(os.path.join(out, f"ack-{what}")):
            return
        time.sleep(1)


def walk(node, found, depth=0):
    try:
        role = node.getRoleName()
        found.append((depth, role, node.name or "", node))
        for child in node:
            if child is not None and depth < 14:
                walk(child, found, depth + 1)
    except Exception:
        pass


app = application("xfce4-panel")
if app is None:
    say("the application xfce4-panel is not in the accessibility tree")
    sys.exit(1)
# The tree of the panel is read again until all buttons of the panel are in it
# (at least 9 are showing with the two entries of variant A), at most 90 s:
# a tree that was read early lacks elements that the panel built later.
nodes = []
for _ in range(45):
    app = application("xfce4-panel")
    nodes = []
    if app is not None:
        walk(app, nodes)
    count = sum(1 for _, r, _, n in nodes if r in ("toggle button", "button", "push button")
                and n.getState().contains(pyatspi.STATE_SHOWING))
    if count >= 9:
        break
    time.sleep(2)
say(f"the tree of the panel holds {count} buttons that are showing")
buttons = [n for _, r, _, n in nodes
           if r in ("toggle button", "button", "push button")
           and n.getState().contains(pyatspi.STATE_SHOWING)]
say(f"buttons of the panel that are showing: {len(buttons)}")
done = 0
for index, button in enumerate(buttons):
    try:
        action = button.queryAction()
        label = button.name or "(no name)"
        if label.startswith(("Applications", "Test Account", "Suspend")) or label[:2] == "20":
            continue
        say(f"--- button {index}: {label!r} actions {[action.getName(i) for i in range(action.nActions)]}")
        action.doAction(0)
        time.sleep(2)
        shown = []
        for a in pyatspi.Registry.getDesktop(0):
            if a is not None:
                walk(a, shown)
        sliders = [(r, n, node) for _, r, n, node in shown
                   if r in ("slider", "scroll bar", "spin button") and node.getState().contains(pyatspi.STATE_SHOWING)]
        switches = [(r, n, node) for _, r, n, node in shown
                    if r in ("check box", "toggle button", "check menu item") and node.getState().contains(pyatspi.STATE_SHOWING)
                    and ("ute" in n)]
        say(f"    sliders: {[(r, n) for r, n, _ in sliders]}; mute switches: {[(r, n) for r, n, _ in switches]}")
        items = [(r, n.strip()) for _, r, n, node in shown
                 if r in ("menu item", "check menu item", "label", "list item", "table cell", "push button", "check box",
                          "radio button", "combo box", "toggle button")
                 and n.strip() and node.getState().contains(pyatspi.STATE_SHOWING)
                 and not n.startswith(("Applications", "Test Account"))]
        say(f"    elements showing with a name: {items[:40]}")
        for r, n, node in sliders:
            value = node.queryValue()
            say(f"    slider {n!r}: {value.minimumValue}..{value.maximumValue}, now {value.currentValue}")
            target = value.minimumValue + level * (value.maximumValue - value.minimumValue)
            value.currentValue = target
            time.sleep(1)
            say(f"    set to {target}: now {value.currentValue}; sndioctl: {level_now()}")
            # The same control with real key events: the host presses Down
            # three times while the slider has the focus.
            hostcall(f"slider-keys-{index}")
            time.sleep(1)
            say(f"    after three key presses Down: slider {value.currentValue}; sndioctl: {level_now()}")
            done += 1
        hostcall(f"capture-mixer-{index}")
        hostcall(f"close-menu-mixer-{index}")
    except Exception as error:
        say(f"    error: {error}")
say(f"sliders set: {done}")
