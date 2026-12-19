#!/usr/bin/env python3
"""VT-014 (H-003-04): a run of the reference workload (WP-2) from the recorded disk state.

usage: python3 -I -B validation/vt-014/50-workload.py NAME LABEL CLASS ACTIVITY

  NAME      the guest of the task (vt014-g, after the stages packages and content)
  LABEL     the label of the run, e.g. w3-1
  CLASS     the login class of the test account: "default" or "staff" (the classes
            of the release, in /etc/login.conf), or the name of a class file in
            classes/ (the job installs it in /etc/login.conf.d, in the snapshot)
  ACTIVITY  yes: the twenty minutes of steps; no: only the opening of all programs
            (the calibration of the positions, and the check that everything opens);
            a number N: only the first N steps, with a capture after each (the check
            of the positions of the clicks)

The run is the job job-workload.sh (root) and the table of actions below. The
host performs a step every 30 s of the guest clock (rig.CLOCK, which does not
count a pause of the heat guard) for twenty minutes, once all programs are
open: the cycle of four steps of the Handoff (WP-2). The host reaches a program
by a click on its button in the window list of the panel (WINDOW_BUTTONS,
read from the capture of the calibration run) and then uses keys.
"""

import hashlib
import importlib.util
import json
import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.join(os.path.dirname(HERE), "vt-015")
sys.path.insert(0, V15)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import flows  # noqa: E402
import rig  # noqa: E402

USER, PASSWORD = "tester", "rig-user-password"
STEPS = 40              # twenty minutes in steps of 30 s
PERIOD = 30             # s of the guest clock between two steps
CAPTURE_AT = (0, 20, 39)
LIMIT_RUN = 7200        # s: the end of a run (the job has its own ends inside)
POSITIONS = os.path.join(HERE, "window-buttons.json")


def read(directory, name):
    with open(os.path.join(directory, name), "rb") as f:
        return f.read()


def load_guest_module():
    spec = importlib.util.spec_from_file_location("guest10", os.path.join(V15, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def press(g, *keys):
    g.log("keys: " + "+".join(keys))
    g.command("send-key", keys=[{"type": "qcode", "data": k} for k in keys], **{"hold-time": 40})
    time.sleep(0.4)


def click_at(g, x, y):
    g.log(f"pointer: {x},{y} left click")
    g.command("input-send-event", events=[
        {"type": "abs", "data": {"axis": "x", "value": round(x * 32767 / 1359)}},
        {"type": "abs", "data": {"axis": "y", "value": round(y * 32767 / 767)}}])
    time.sleep(0.4)
    for down in (True, False):
        g.command("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": "left"}}])
        time.sleep(0.1)
    time.sleep(0.8)


def login_shown(c):
    c.guest.wait_still(10, 300, "sign-in screen")
    c.guest.capture(c.current + ".png")


def type_account(c):
    g = c.guest
    press(g, "ctrl", "u")
    g.type(USER + "\n")
    time.sleep(2)
    g.type(PASSWORD + "\n", show=f"(password of {USER})")
    time.sleep(5)


def buttons():
    with open(POSITIONS, encoding="utf-8") as f:
        return {k: tuple(v) for k, v in json.load(f).items() if not k.startswith("_")}


def focus(c, program):
    """A click on the button of the program in the window list. The two windows of
    the office suite share one button: it opens a list, and the host clicks the entry."""
    b = buttons()
    if program in ("writer", "calc"):
        click_at(c.guest, *b["office"])
        time.sleep(1)
        click_at(c.guest, *b[f"office-{program}-entry"])
    else:
        click_at(c.guest, *b[program])


def start_media(c):
    """The page of the video starts on a click of the user (the page reacts to it):
    the host shows the tab of the video, clicks into the page, and returns to the first tab."""
    g = c.guest
    # the first start of the office suite shows a dialog ("Welcome to LibreOffice!")
    # on the window of the text document; the user closes it with the key Escape
    focus(c, "writer")
    time.sleep(2)
    g.capture("welcome-before.png")
    press(g, "esc")
    time.sleep(2)
    g.capture("welcome-after.png")
    focus(c, "firefox")
    press(g, "alt", "7")
    time.sleep(2)
    click_at(g, *buttons()["video-page"])
    time.sleep(3)
    press(g, "alt", "1")
    time.sleep(1)
    g.capture("open.png")
    # the first cell that the spreadsheet step changes is A2 (below the headings)
    focus(c, "calc")
    press(g, "ctrl", "home")
    press(g, "down")


def step(c, n):
    """One step of the cycle of four (WP-2)."""
    g = c.guest
    kind = n % 4
    if kind == 0:       # the next tab of the browser, five pages down
        focus(c, "firefox")
        press(g, "ctrl", "pgdn")
        time.sleep(2)
        for _ in range(5):
            press(g, "pgdn")
    elif kind == 1:     # one changed cell in the spreadsheet
        focus(c, "calc")
        g.type(str(100 + n) + "\n")
    elif kind == 2:     # five pages down in the text document
        focus(c, "writer")
        for _ in range(5):
            press(g, "pgdn")
    else:               # a change of the folder in the file manager: up, then back
        focus(c, "thunar")
        press(g, "alt", "up" if (n // 4) % 2 == 0 else "left")


def activity(c, steps=STEPS, every_step=False):
    g = c.guest
    start = rig.CLOCK.now()
    for n in range(steps):
        due = start + n * PERIOD
        while rig.CLOCK.now() < due:
            rig.CLOCK.poll(g)
            time.sleep(0.5)
        g.log(f"MOMENT step {n} (kind {n % 4}), {rig.CLOCK.now() - start:.1f} s after the start of the activity")
        step(c, n)
        if n in CAPTURE_AT or every_step:
            g.capture(f"activity-{n:02d}.png")
    g.log(f"MOMENT the activity ended after {rig.CLOCK.now() - start:.1f} s")


# the buttons of the window list in the capture open.png of the first calibration
# run (the window list of the panel: the browser, the office suite (one button for
# its two windows), the text editor, the file manager, the terminal)
CANDIDATES = {"firefox": (200, 14), "office": (360, 14), "mousepad": (510, 14), "thunar": (660, 14),
              "xterm": (810, 14)}


def capture_open(c):
    """The calibration run: the display with everything open, then a click on each button
    of the window list and a capture after it, and on the button of the office suite twice
    (the first click shows what a button of two windows does)."""
    g = c.guest
    time.sleep(20)
    g.capture("open.png")
    for name, (x, y) in CANDIDATES.items():
        click_at(g, x, y)
        time.sleep(2)
        g.capture(f"focus-{name}.png")
    click_at(g, *CANDIDATES["office"])
    time.sleep(2)
    g.capture("focus-office-again.png")
    press(g, "esc")


def capture_end(c):
    c.guest.capture("end.png")


def tick(c):
    """A key (Shift) in the time before the activity: the user is at the computer."""
    press(c.guest, "shift")


ACTIONS = {
    "login-shown*": login_shown,
    "tick*": tick,
    "signin-tester": type_account,
    "workload-open": start_media,
    "activity": activity,
}


def main():
    if len(sys.argv) != 5 or not (sys.argv[4] in ("yes", "no") or sys.argv[4].isdigit()):
        rig.fail(__doc__.split("\n")[2])
    name, label, klass, active = sys.argv[1:5]
    state = load_guest_module()
    before = state.check_state(name)
    files = [("job.sh", read(HERE, "job-workload.sh")), ("job-lib.sh", read(V15, "job-lib.sh")),
             ("class", (klass + "\n").encode()), ("activity", (active + "\n").encode()),
             ("limits.sh", read(HERE, "limits.sh")), ("readings.sh", read(HERE, "readings.sh")),
             ("firefox-user.js", read(HERE, "firefox-user.js")), ("t-workload.sh", read(HERE, "t-workload.sh"))]
    if klass not in ("default", "staff"):
        files.append(("classfile", read(os.path.join(HERE, "classes"), klass)))
    actions = dict(ACTIONS)
    if active.isdigit():
        actions["activity"] = lambda c: activity(c, int(active), every_step=True)
    if active == "no":
        # the calibration run: the programs open, the display is captured, nothing else
        actions["workload-open"] = capture_open
        actions["activity"] = capture_end
    result = flows.run_job(name, label, files, mode="agent", flow=None, actions=actions, limit=LIMIT_RUN)
    after = state.check_state(name)
    if after != before:
        rig.fail("the disk state changed during the run")
    if result is None:
        return 1
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" problems: {result.problems or 'none'}")
    return 0 if result.status == 0 and not result.problems else 1


if __name__ == "__main__":
    sys.exit(main())
