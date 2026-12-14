#!/usr/bin/env python3
"""VT-015 (H-003-02): the runs of the rows from the recorded disk state.

usage: python3 -I -B validation/vt-015/20-rows.py NAME RUN [LABEL]

  NAME   the guest of this task (10-guest.py --make), after the stages
         packages and install
  RUN    the run: one of the names in RUNS below. A run starts the guest from
         the recorded disk state with "snapshot" and "transfer" (flows.py,
         mode "agent"); the disk state is compared before and after.

Each run is a job of root (job-RUN.sh) and a function of the host (flow) that
acts when the job signals: it types the sign-in, captures the display, and
answers. The evidence of a row is the output of the job, written by
40-evidence.py from the stored run.
"""

import os
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import time

import flows  # noqa: E402  (beside this file)
import rig  # noqa: E402


def load_guest_module():
    """10-guest.py as a module: its checks of the disk state."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("guest10", os.path.join(HERE, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(name):
    with open(os.path.join(HERE, name), "rb") as f:
        return f.read()


# -- flows: what the host does while the job runs -----------------------------

def flow_probe(c):
    g = c.guest
    c.wait("login-shown", 600)
    g.wait_still(10, 300, "login window of xenodm")
    g.capture("login-window.png")
    c.sign_in()
    c.ack("login-shown")
    c.signal("signed-in tester", 300)
    g.wait_still(20, 600, "desktop of the session")
    g.capture("desktop.png")


def flow_session(c):
    """The login window is captured, the account signs in, and the job goes on
    inside the session (in_session of job-lib.sh)."""
    g = c.guest
    c.wait("login-shown", 600)
    g.wait_still(10, 300, "login window of xenodm")
    g.capture("login-window.png")
    c.sign_in()
    c.ack("login-shown")
    c.signal("signed-in tester", 300)


def press(g, *keys):
    """One key, or keys pressed together, as key events of the guest keyboard."""
    g.log("keys: " + "+".join(keys))
    g.command("send-key", keys=[{"type": "qcode", "data": k} for k in keys], **{"hold-time": 40})
    time.sleep(0.5)


def login_shown(c):
    """The sign-in screen is shown: wait until it is still, capture it. The
    capture has the name of the signal."""
    c.guest.wait_still(10, 300, "sign-in screen")
    c.guest.capture(c.current + ".png")


def type_account(c, user, password, key=None):
    g = c.guest
    # The field may hold a character that an earlier key typed (S-7): Ctrl+U
    # erases the line, a key that both tables of the widget bind.
    press(g, "ctrl", "u")
    g.type(user + "\n")
    time.sleep(2)
    if key is None:
        g.type(password + "\n", show=f"(password of {user})")
    else:
        g.type(password, show=f"(password of {user})")
        press(g, *key)
    time.sleep(5)


def key_ctrl_shift_plus(c):
    """The key combination of the built-in translation table of the widget
    that disables the access control (Ctrl and the plus key)."""
    press(c.guest, "ctrl", "shift", "equal")
    time.sleep(3)


SIGNIN_ACTIONS = {
    "login-shown*": login_shown,
    "key-ctrl-shift-plus*": key_ctrl_shift_plus,
    "root-signin": lambda c: type_account(c, "root", "rig-root-password"),
    "signin-tester*": lambda c: type_account(c, "tester", "rig-user-password"),
    "signin-f1": lambda c: type_account(c, "tester", "rig-user-password", ("f1",)),
    "signin-ctrl-return": lambda c: type_account(c, "tester", "rig-user-password", ("ctrl", "ret")),
}


def unlock(password):
    def action(c):
        """The password is typed at the screen lock, and the key Return."""
        c.guest.type(password + "\n", show="(password at the screen lock)")
        time.sleep(4)
    return action


def close_menu(c):
    """The key Escape closes an open menu."""
    press(c.guest, "esc")
    time.sleep(2)


def wake_lock(c):
    """A key wakes the screen lock, which blanks the screen first."""
    press(c.guest, "shift")
    time.sleep(3)


SESSION_ACTIONS = {
    "close-menu*": close_menu,
    "wake-lock": wake_lock,
    "close-menu*": close_menu,
    "login-shown*": login_shown,
    "unlock-wrong": unlock("wrong-password-of-the-test"),
    "unlock-right": unlock("rig-user-password"),
}


def volume_keys(*qcodes):
    def action(c):
        """Keys of the keyboard of the guest: the volume keys."""
        for q in qcodes:
            press(c.guest, q)
            time.sleep(0.8)
        time.sleep(2)
    return action


# The volume control of the panel in the default layout of the profile
# (the position in the display of 1360 by 768 pixels, seen in the captures).
VOLUME_AT = (1044, 14)


def pointer(*steps):
    """The usb tablet of the guest: each step is (x, y, button, times): the
    pointer moves to the position (absolute axes, 0 to 32767 over the display)
    and the button is pressed and released that many times."""
    def action(c):
        g = c.guest
        for x, y, button, times in steps:
            g.log(f"pointer: {x},{y} button {button} x{times}")
            g.command("input-send-event", events=[
                {"type": "abs", "data": {"axis": "x", "value": round(x * 32767 / 1359)}},
                {"type": "abs", "data": {"axis": "y", "value": round(y * 32767 / 767)}}])
            time.sleep(0.5)
            for _ in range(times):
                g.command("input-send-event", events=[{"type": "btn", "data": {"down": True, "button": button}}])
                time.sleep(0.08)
                g.command("input-send-event", events=[{"type": "btn", "data": {"down": False, "button": button}}])
                time.sleep(0.3)
        time.sleep(0.5)
    return action


AUDIO_ACTIONS = {
    "login-shown*": login_shown,
    "close-menu*": close_menu,
    "volume-keys-down": volume_keys("volumedown", "volumedown", "volumedown", "volumedown"),
    "volume-keys-up": volume_keys("volumeup", "volumeup"),
    "volume-key-mute": volume_keys("audiomute"),
    "panel-click-volume": pointer((*VOLUME_AT, "left", 1)),
    "panel-wheel-down": pointer((*VOLUME_AT, "wheel-down", 3)),
    "panel-wheel-up": pointer((*VOLUME_AT, "wheel-up", 3)),
    "panel-middle-*": pointer((*VOLUME_AT, "middle", 1)),
    "panel-right-click*": pointer((*VOLUME_AT, "right", 1)),
    "panel-menu-properties": pointer((1113, 128, "left", 1)),
    "panel-menu-run-mixer": pointer((1138, 100, "left", 1)),
    # the window of the mixer program, as it opens (seen in the capture run-mixer.png)
    "mixer-card-combo": pointer((738, 249, "left", 1)),
    "mixer-select-controls": pointer((730, 599, "left", 1)),
    "mixer-quit": pointer((948, 599, "left", 1)),
}


# Part C of the addition of the review of 2026-12-14 (run "more"): the host
# presses the key of the shortcut that the revised profile defines.
MORE_ACTIONS = {
    "login-shown*": login_shown,
    "close-menu*": close_menu,
    "press-shortcut": lambda c: press(c.guest, "ctrl", "alt", "k"),
}

# Part B, the repeat of V-3 (run "confirm"): the bell of the notification plugin
# in the panel (position seen in the capture audio-volume-popup.png: the bell is
# left of the volume control)
CONFIRM_ACTIONS = {
    "login-shown*": login_shown,
    "close-menu*": close_menu,
    "panel-click-bell*": pointer((1015, 14, "left", 1)),
}

# runs that always unpack the profile of the working tree in their snapshot
# (the added files of the profile are not in the recorded state): the label
# is not changed, and the record states it
OVERLAY_RUNS = ("more",)

# run: (job file, extra files, flow, actions, limit in seconds of the rig clock)
RUNS = {
    "signin-main": ("job-signin.sh", [("scenario", "main")], None, SIGNIN_ACTIONS, 900),
    "signin-failsafe": ("job-signin.sh", [("scenario", "failsafe")], None, SIGNIN_ACTIONS, 900),
    "signin-exits": ("job-signin.sh", [("scenario", "exits")], None, SIGNIN_ACTIONS, 900),
    "signin-noprog": ("job-signin.sh", [("scenario", "noprog")], None, SIGNIN_ACTIONS, 900),
    "session": ("job-session.sh", ["t-session.sh", "t-atspi.py", "t-tray.py", "t-mixer.py"], flow_session, SESSION_ACTIONS, 1500),
    "audio": ("job-audio.sh", ["t-audio.sh", "t-mixer.py", "t-atspi.py", "t-dialog.py"], flow_session, AUDIO_ACTIONS, 1500,
              ["snapshot", "audio-out"]),
    # row V-7: a click with the pointer on each launcher button of variant A
    # (the positions are those of the capture panel.png of the run session)
    "entries": ("job-entries.sh", ["t-entries.sh"], flow_session, {
        "entry-suspend": pointer((1211, 14, "left", 1)),
        "entry-hibernate": pointer((1241, 14, "left", 1)),
    }, 900),
    # rows R-1 and R-2: the limit is stated before the runs, 1500 s of the rig clock
    # (the sign-in, 60 s to the first reading, 600 s of idle session, the end)
    "measure": ("job-measure.sh", [], flow_session, {}, 1500),
    # the addition of the review of 2026-12-14, on the guest with the default service set
    # part A: the session test and the root readings (limit as "session", 1500 s, with the lock)
    "bus": ("job-bus.sh", ["t-session.sh", "t-atspi.py", "t-tray.py", "t-mixer.py", "t-bus.sh"], flow_session, SESSION_ACTIONS, 1800),
    # part B: the three trials of the log of notifications
    "notify": ("job-notify.sh", ["t-notify.sh"], flow_session, {}, 900),
    # part B: the repeat of V-3 with the setting of trial 2, the plugin as the observer
    "confirm": ("job-confirm.sh", ["t-confirm.sh", "t-dialog.py"], flow_session, CONFIRM_ACTIONS, 900),
    # part C: the added defaults of the profile (overlay of the working tree)
    "more": ("job-more.sh", ["t-more.sh"], flow_session, MORE_ACTIONS, 900),
    "peek": ("job-peek.sh", [], None, {}, 600),
    "probe": ("job-probe.sh", [], flow_probe, {}, 900),
    "panel": ("job-panel.sh", ["t-panel.sh", "t-atspi.py"], flow_session, {}, 900),
    "defaults": ("job-defaults.sh", ["t-defaults.sh"], flow_session, {}, 900),
}


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[2] not in RUNS:
        rig.fail("usage: 20-rows.py NAME " + "|".join(RUNS) + " [LABEL]")
    name, run = sys.argv[1], sys.argv[2]
    label = sys.argv[3] if len(sys.argv) == 4 else run
    job, extra, flow, actions, limit = RUNS[run][:5]
    options = RUNS[run][5] if len(RUNS[run]) > 5 else ["snapshot"]
    state = load_guest_module()
    before = state.check_state(name)
    files = [("job.sh", read(job)), ("job-lib.sh", read("job-lib.sh"))] + [(n, read(n)) if isinstance(n, str) else (n[0], n[1].encode() + b"\n") for n in extra]
    if os.environ.get("VT015_OVERLAY") == "1" or run in OVERLAY_RUNS:
        # exploratory: the profile of the working tree, in the snapshot only
        files.append(("overlay.tar", state.make_archive()))
        if run not in OVERLAY_RUNS:
            label += "x"
    result = flows.run_job(name, label, files, mode="agent", flow=flow, actions=actions, limit=limit,
                           options=options)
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
