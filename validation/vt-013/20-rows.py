#!/usr/bin/env python3
"""VT-013 (H-003-03): the runs of the rows from the recorded disk state.

usage: python3 -I -B validation/vt-013/20-rows.py NAME RUN [LABEL]

  NAME   the guest (vt015-d for WP-1; the guests of the two variants for the
         rows of WP-3)
  RUN    one of the names in RUNS below. A run starts the guest from the
         recorded disk state with "snapshot" and "transfer", through the
         procedure of VT-015 (flows.py, imported unchanged); the disk state
         is compared before and after.

Each run is a job of root (job-RUN.sh) and the functions of the host that act
when the job signals. A suspended guest is woken by the host over the control
socket (QMP system_wakeup); a hibernated guest, which powers off, is started
again by a reset of the same QEMU process (option "keep" of 30-guest.sh).
Every wait has an end that is stated here before the run (WAIT_*), in the
time of the rig, which does not count a pause of the heat guard.
"""

import os
import sys
import time

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.join(os.path.dirname(HERE), "vt-015")
sys.path.insert(0, V15)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import flows  # noqa: E402  (procedure file of VT-015, imported unchanged)
import rig  # noqa: E402

WAIT_SUSPEND = 120      # s from the request to the event SUSPEND
WAIT_HOLD = 10          # s that the guest stays suspended before the wake event
WAIT_WAKE = 30          # s from system_wakeup to the event WAKEUP
WAIT_OFF = 900          # s from the request of hibernation to the power-off
WAIT_BACK = 900         # s from the reset to the next signal of the job


def read(directory, name):
    with open(os.path.join(directory, name), "rb") as f:
        return f.read()


def load_guest_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("guest10", os.path.join(V15, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def press(g, *keys):
    g.log("keys: " + "+".join(keys))
    g.command("send-key", keys=[{"type": "qcode", "data": k} for k in keys], **{"hold-time": 40})
    time.sleep(0.5)


def status(g):
    return g.command("query-status")["status"]


# -- flows ----------------------------------------------------------------------

def flow_session(c):
    """The login window is captured, the account signs in (as VT-015)."""
    g = c.guest
    c.wait("login-shown", 600)
    g.wait_still(10, 300, "login window of xenodm")
    g.capture("login-window.png")
    c.sign_in()
    c.ack("login-shown")
    c.signal("signed-in tester", 300)


def flow_signin_screen(c):
    """The sign-in screen only: it is captured and nobody signs in."""
    g = c.guest
    c.wait("login-shown", 600)
    g.wait_still(10, 300, "login window of xenodm")
    g.capture("login-window.png")
    c.ack("login-shown")


def flow_none(c):
    """No sign-in: the job runs at once."""


# -- actions: what the host does at a signal of the job -------------------------

def after_wake(g, name):
    """The first captures after the wake event, before any input."""
    g.capture(f"{name}-wake-0.png")
    for seconds in (3, 6, 12):
        time.sleep(seconds if seconds == 3 else seconds / 2)
        g.capture(f"{name}-wake-{seconds}.png")


def suspend_cycle(c):
    """The job is about to run a suspend (the name of the signal tells the
    path). The host answers first, so that the job goes on; then it waits for
    the event SUSPEND, holds WAIT_HOLD seconds, wakes the guest, and takes the
    captures of the first seconds. No input is sent."""
    g = c.guest
    name = c.current
    g.forget_events()
    c.ack(name)
    event = g.next_event("SUSPEND", WAIT_SUSPEND)
    if event is None:
        g.log(f"MOMENT {name}: no event SUSPEND within {WAIT_SUSPEND} s; state {status(g)}")
        return
    g.log(f"MOMENT {name}: the guest is suspended (state {status(g)})")
    g.capture(f"{name}-suspended.png")
    time.sleep(WAIT_HOLD)
    g.command("system_wakeup")
    g.log(f"MOMENT {name}: wake event sent")
    event = g.next_event("WAKEUP", WAIT_WAKE)
    g.log(f"MOMENT {name}: event WAKEUP {'seen' if event else 'NOT seen'}; state {status(g)}")
    after_wake(g, name)


def hibernate_cycle(c):
    """The job is about to run ZZZ. The guest writes the image and powers off;
    QEMU stays (keep). The host waits for the event SHUTDOWN, captures, resets
    the machine, and starts it again."""
    g = c.guest
    name = c.current
    g.forget_events()
    c.ack(name)
    event = g.next_event("SHUTDOWN", WAIT_OFF)
    if event is None:
        g.log(f"MOMENT {name}: no event SHUTDOWN within {WAIT_OFF} s; state {status(g)}")
        return
    g.log(f"MOMENT {name}: the guest powered off (state {status(g)}): {event.get('data')}")
    g.capture(f"{name}-off.png")
    time.sleep(5)
    g.command("system_reset")
    g.command("cont")
    g.log(f"MOMENT {name}: reset and cont sent; state {status(g)}")


def power_button(c):
    """The power button of the rig (QMP system_powerdown): the host waits for
    the event SUSPEND or SHUTDOWN and says which came."""
    g = c.guest
    name = c.current
    g.forget_events()
    c.ack(name)
    time.sleep(2)
    g.command("system_powerdown")
    g.log(f"MOMENT {name}: power button event sent")
    deadline = rig.CLOCK.now() + WAIT_SUSPEND
    while rig.CLOCK.now() < deadline:
        for wanted in ("SUSPEND", "SHUTDOWN"):
            event = g.next_event(wanted, 2)
            if event:
                g.log(f"MOMENT {name}: event {wanted} after the power button (state {status(g)})")
                g.capture(f"{name}-{wanted.lower()}.png")
                if wanted == "SUSPEND":
                    time.sleep(WAIT_HOLD)
                    g.command("system_wakeup")
                    g.log(f"MOMENT {name}: wake event sent")
                    g.next_event("WAKEUP", WAIT_WAKE)
                    after_wake(g, name)
                    return
                raise rig.RigError(f"the guest powered off after the power button ({name}); end of the run")
    g.log(f"MOMENT {name}: neither SUSPEND nor SHUTDOWN within {WAIT_SUSPEND} s (state {status(g)})")


COMMON = {
    "login-shown*": lambda c: (c.guest.wait_still(10, 300, "sign-in screen"),
                               c.guest.capture(c.current + ".png")),
    "zzz-*": suspend_cycle,
    "hib-*": hibernate_cycle,
    "button-*": power_button,
}

def click(x, y):
    """A click with the left button of the usb tablet at (x, y) of the display
    of 1360 by 768 pixels."""
    def action(c):
        g = c.guest
        g.log(f"pointer: {x},{y} left click")
        g.command("input-send-event", events=[
            {"type": "abs", "data": {"axis": "x", "value": round(x * 32767 / 1359)}},
            {"type": "abs", "data": {"axis": "y", "value": round(y * 32767 / 767)}}])
        time.sleep(0.5)
        for down in (True, False):
            g.command("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": "left"}}])
            time.sleep(0.1)
        time.sleep(1)
    return action


def escape(c):
    press(c.guest, "esc")
    time.sleep(2)


# the button of the plugin "actions" (the account name, right in the panel)
ACTIONS_AT = (1310, 14)
# the entries of that menu, as the capture of the run "explore" shows them
MENU_LOCK_AT = (1282, 46)
MENU_SWITCH_AT = (1282, 72)
MENU_SUSPEND_AT = (1268, 100)
MENU_SHUTDOWN_AT = (1278, 128)
MENU_LOGOUT_AT = (1272, 156)
# the settings dialog of the notification service: its tab "Log" and the list
# "Log notifications" (captures of the runs "explore" and "explore2")
LOGTAB_AT = (868, 129)
LOGCOMBO_AT = (724, 170)

# the button "Shut Down" of the dialog that the menu entry opens, and the
# buttons of the dialog "Log Out" (captures of the runs "explore*")
CONFIRM_AT = (808, 466)
DIALOG_RESTART_AT = (678, 348)

WAIT_DOWN = 300         # s from the last click to the event SHUTDOWN or RESET
WAIT_STAYS = 30         # s after which a guest that stays up is taken to stay


def choose(clicks, confirm, wait):
    """Click through the menu, capture what is shown, click CONFIRM, and watch
    for WAIT seconds whether the guest powers off (event SHUTDOWN; then the
    host starts it again in the same QEMU process) or restarts (RESET)."""
    def action(c):
        g = c.guest
        name = c.current
        g.forget_events()
        for position in clicks:
            click(*position)(c)
            time.sleep(1)
        time.sleep(3)
        g.capture(name + "-shown.png")
        click(*confirm)(c)
        g.log(f"MOMENT {name}: the choice is clicked")
        deadline = rig.CLOCK.now() + wait
        while rig.CLOCK.now() < deadline:
            rig.CLOCK.poll(g)
            event = g.next_event("SHUTDOWN", 2)
            if event:
                g.log(f"MOMENT {name}: the guest powered off: {event.get('data')}")
                g.capture(name + "-off.png")
                time.sleep(5)
                g.command("system_reset")
                g.command("cont")
                g.log(f"MOMENT {name}: reset and cont sent: the host starts the guest again")
                return
            event = g.next_event("RESET", 2)
            if event:
                g.log(f"MOMENT {name}: the guest restarted by itself: {event.get('data')}")
                return
        g.capture(name + "-after.png")
        g.log(f"MOMENT {name}: after {wait} s the guest is still up (state {status(g)})")
    return action


def open_logout(c):
    click(*ACTIONS_AT)(c)
    time.sleep(1)
    click(*MENU_LOGOUT_AT)(c)
    time.sleep(5)


SHUTDOWN_CLICKS = [ACTIONS_AT, MENU_SHUTDOWN_AT]
LOGOUT_CLICKS = [ACTIONS_AT, MENU_LOGOUT_AT]
O_ACTIONS = dict(COMMON, **{
    "open-logout": open_logout,
    "close-menu*": escape,
    "go-shutdown": choose(SHUTDOWN_CLICKS, CONFIRM_AT, WAIT_DOWN),
    "go-restart": choose(LOGOUT_CLICKS, DIALOG_RESTART_AT, WAIT_DOWN),
    "try-shutdown": choose(SHUTDOWN_CLICKS, CONFIRM_AT, WAIT_STAYS),
    "try-restart": choose(LOGOUT_CLICKS, DIALOG_RESTART_AT, WAIT_STAYS),
})


def flow_account(user):
    """The sign-in of USER, for the runs of group C."""
    def flow(c):
        g = c.guest
        c.wait("login-shown", 600)
        g.wait_still(10, 300, "login window of xenodm")
        g.capture("login-window.png")
        c.sign_in(user, "rig-user-password")
        c.ack("login-shown")
        c.signal(f"signed-in {user}", 300)
    return flow


# the settings dialog of the notification service (rows N-1): the entry
# "always" of the list, the button "Close"; and the bell of the panel
ALWAYS_AT = (724, 202)
CLOSE_AT = (1043, 661)
BELL_AT = (1015, 14)
# the entry "Clear log" of the plugin's menu (capture of the run n1)
CLEAR_AT = (726, 128)
CLEAR_CONFIRM_AT = (932, 421)
# the arrow of the one launcher of row M-3 (capture of the run m23x)
LAUNCHER_ARROW_AT = (1247, 14)


def move(g, x, y):
    """The pointer is moved to (x, y); no button."""
    g.log(f"pointer: {x},{y} moved")
    g.command("input-send-event", events=[
        {"type": "abs", "data": {"axis": "x", "value": round(x * 32767 / 1359)}},
        {"type": "abs", "data": {"axis": "y", "value": round(y * 32767 / 767)}}])


def switch_user(c):
    """The entry "Switch User" of the session menu, then captures. No input
    after the click."""
    g = c.guest
    click(*ACTIONS_AT)(c)
    time.sleep(1)
    move(g, *MENU_SWITCH_AT)
    time.sleep(1)
    g.capture(c.current + "-menu.png")
    click(*MENU_SWITCH_AT)(c)
    g.log(f"MOMENT {c.current}: Switch User clicked")
    for seconds in (2, 8, 20):
        time.sleep(seconds if seconds == 2 else seconds / 2)
        g.capture(f"{c.current}-{seconds}.png")


# -- the rows of the groups L, Z, and H (answer 1.2 of the review) -------------
#
# After a resume the network device of the guest does not work (vio(4) has no
# resume function), so no job step after a resume waits for an answer of the
# host. The host acts at the moment of the wake event and tells the job
# nothing: it takes the captures, types text, and the job reads its states
# after a stated time.

LAUNCH_SUSPEND_AT = (1212, 14)      # the launcher "Suspend" of the profile (variant A and B)
LAUNCH_HIBERNATE_AT = (1242, 14)
DIALOG_SUSPEND_AT = (596, 442)
DIALOG_HIBERNATE_AT = (760, 442)
WAIT_RESUMED = 900      # s from the reset of a hibernated guest to the line of the job that says it runs
PASSWORD = "rig-user-password"


def type_after_wake(g, name):
    """Observer 3 of design rule 6: text that the host types after the wake
    event, then the password (which unlocks a locked session), then text
    again. The job reads what reached the program that had the focus."""
    g.type("kulea1\n")
    time.sleep(3)
    g.capture(f"{name}-typed-1.png")
    g.type(PASSWORD + "\n", show="(password of tester)")
    time.sleep(5)
    g.capture(f"{name}-typed-2.png")
    g.type("kulea2\n")
    time.sleep(3)
    g.capture(f"{name}-typed-3.png")


def sleep_path(trigger=None, typing=True, pwraction=False):
    """A suspend path. The host answers the signal at once (so that the job
    goes on), does TRIGGER (clicks), waits for the event SUSPEND, holds,
    wakes the guest, captures, and types."""
    def action(c):
        g = c.guest
        name = c.current
        g.forget_events()
        c.ack(name)
        time.sleep(2)
        if trigger:
            trigger(c)
        event = g.next_event("SUSPEND", WAIT_SUSPEND)
        if event is None:
            g.log(f"MOMENT {name}: no event SUSPEND within {WAIT_SUSPEND} s; state {status(g)}")
            g.capture(f"{name}-nosuspend.png")
            return
        g.log(f"MOMENT {name}: the guest is suspended (state {status(g)})")
        g.capture(f"{name}-suspended.png")
        time.sleep(WAIT_HOLD)
        g.command("system_wakeup")
        g.log(f"MOMENT {name}: wake event sent")
        event = g.next_event("WAKEUP", WAIT_WAKE)
        g.log(f"MOMENT {name}: event WAKEUP {'seen' if event else 'NOT seen'}; state {status(g)}")
        after_wake(g, name)
        if typing:
            type_after_wake(g, name)
    return action


def hibernate_path(trigger=None, typing=True):
    """A hibernation path: the guest powers off (QEMU stays), the host resets
    the machine, waits for the line of the job that says that the guest runs
    again, captures at once, and types."""
    def action(c):
        g = c.guest
        name = c.current
        g.forget_events()
        c.ack(name)
        time.sleep(2)
        if trigger:
            trigger(c)
        event = g.next_event("SHUTDOWN", WAIT_OFF)
        if event is None:
            g.log(f"MOMENT {name}: no event SHUTDOWN within {WAIT_OFF} s; state {status(g)}")
            g.capture(f"{name}-noshutdown.png")
            return
        g.log(f"MOMENT {name}: the guest powered off (state {status(g)}): {event.get('data')}")
        g.capture(f"{name}-off.png")
        time.sleep(5)
        offset = len(c.result.serial())
        g.command("system_reset")
        g.command("cont")
        g.log(f"MOMENT {name}: reset and cont sent; state {status(g)}")
        try:
            rig.wait_serial_match(g, 0, rf"^RIGSIGNAL test resumed-{name}$", WAIT_RESUMED)
        except rig.RigError as error:
            g.log(f"MOMENT {name}: {error}")
            g.capture(f"{name}-noresume.png")
            return
        g.log(f"MOMENT {name}: the job reports that the guest runs again")
        g.capture(f"{name}-wake-0.png")
        for seconds in (3, 6, 12):
            time.sleep(seconds if seconds == 3 else seconds / 2)
            g.capture(f"{name}-wake-{seconds}.png")
        if typing:
            type_after_wake(g, name)
    return action


def clicks(*positions):
    def trigger(c):
        for position in positions:
            click(*position)(c)
            time.sleep(1)
    return trigger


def clicks_shot(*positions):
    """Clicks, then a capture 3 s and one 15 s after the last click: what the
    user is shown (row Z-8)."""
    def trigger(c):
        clicks(*positions)(c)
        time.sleep(3)
        c.guest.capture(f"{c.current}-clicked-3.png")
        time.sleep(12)
        c.guest.capture(f"{c.current}-clicked-15.png")
    return trigger


def press_power_button(c):
    c.guest.command("system_powerdown")
    c.guest.log(f"MOMENT {c.current}: power button event sent")


def idle_wait(c):
    c.guest.log(f"MOMENT {c.current}: the host sends no input and waits for the idle suspend")


SUSPEND_OPTIONS = ["snapshot", "acpi-wake", "ahci"]
HIBERNATE_OPTIONS = ["snapshot", "keep", "ahci"]
# review of Part 3, section 3.3: the same with a PS/2 keyboard and no USB keyboard
PS2_SUSPEND_OPTIONS = SUSPEND_OPTIONS + ["ps2-kbd"]
PS2_HIBERNATE_OPTIONS = HIBERNATE_OPTIONS + ["ps2-kbd"]


def type_keys(c):
    """The key check of section 3.3: a word typed at the sign-in screen."""
    g = c.guest
    g.type("kbdcheck")
    time.sleep(2)
    g.capture("keys-typed.png")
    c.ack(c.current)
S_ACTIONS = {
    "z1": dict(COMMON, **{"sleep-z1": sleep_path()}),
    "z2": dict(COMMON, **{"sleep-z2": sleep_path(clicks(LAUNCH_SUSPEND_AT))}),
    "z3m": dict(COMMON, **{"sleep-z3m": sleep_path(clicks(ACTIONS_AT, MENU_SUSPEND_AT))}),
    "z3d": dict(COMMON, **{"sleep-z3d": sleep_path(clicks(ACTIONS_AT, MENU_LOGOUT_AT, DIALOG_SUSPEND_AT))}),
    "z4": dict(COMMON, **{"sleep-z4": sleep_path(idle_wait)}),
    "z5": dict(COMMON, **{"sleep-z5": sleep_path(press_power_button)}),
    "l4": dict(COMMON, **{"sleep-l4": sleep_path()}),
    "l3": dict(COMMON, **{"sleep-l3": sleep_path(typing=False)}),
    "h1": dict(COMMON, **{"hib-h1": hibernate_path()}),
    "h2": dict(COMMON, **{"hib-h2": hibernate_path(clicks(LAUNCH_HIBERNATE_AT))}),
}

# run: (job file, extra files of this directory, flow, actions, limit s, options)
RUNS = {
    # WP-1: P-1 (zzz in a session), P-2 (ZZZ), P-3 (the power button)
    "p1": ("job-p1.sh", [], flow_session, COMMON, 900, ["snapshot"]),
    "p1w": ("job-p1w.sh", [], flow_session, COMMON, 900, ["snapshot", "acpi-wake"]),
    "p1w-ahci": ("job-p1w.sh", [], flow_session, COMMON, 900, ["snapshot", "acpi-wake", "ahci"]),
    "p2a-ahci": ("job-p2a.sh", [], flow_session, COMMON, 2700, ["snapshot", "keep", "ahci"]),
    "p2": ("job-p2.sh", [], flow_session, COMMON, 2700, ["snapshot", "keep"]),
    "p3-default": ("job-p3.sh", [("pwraction", "default")], flow_none, COMMON, 600, ["snapshot", "keep"]),
    "p3-suspend": ("job-p3.sh", [("pwraction", "2")], flow_none, COMMON, 600, ["snapshot", "keep"]),
    "explore2": ("job-explore2.sh", ["t-explore2.sh"], flow_session,
                 dict(COMMON, **{"click-logtab": click(*LOGTAB_AT)}), 900, ["snapshot"]),
    "explore3": ("job-explore3.sh", ["t-explore3.sh"], flow_session,
                 dict(COMMON, **{"click-menu": click(*ACTIONS_AT), "click-menu-shutdown": click(*MENU_SHUTDOWN_AT),
                                 "click-logtab": click(*LOGTAB_AT), "click-logcombo": click(*LOGCOMBO_AT),
                                 "close-menu*": escape}), 900, ["snapshot"]),
    **{f"c-{case}": ("job-c.sh", [("account", case)],
                     flow_account("tester2" if case == "tester2" else "tester"), COMMON, 900, ["snapshot"])
       for case in ("wheel", "shutdown", "tester2")},
    **{f"o-{case}": ("job-o.sh", [("case", case), ("t-case", case), "t-o.sh", "t-buttons.py"], flow_session,
                     O_ACTIONS, 1500, ["snapshot", "keep"])
       for case in ("member-shutdown", "member-restart", "nonmember", "nonmember-restart")},
    "m1": ("job-m1.sh", ["t-m1.sh"], flow_session, dict(COMMON, **{"try-switch": switch_user}), 900, ["snapshot"]),
    "m23": ("job-m23.sh", ["t-m23.sh", "test-m23/default.xml"], flow_session, dict(COMMON, **{
        "open-actions": click(*ACTIONS_AT), "open-launcher": click(*LAUNCHER_ARROW_AT),
        "close-menu*": escape}), 900, ["snapshot"]),
    "n1": ("job-n1.sh", ["t-n1.sh", ("../vt-015/t-dialog.py", "t-dialog.py")], flow_session, dict(COMMON, **{
        "click-logtab": click(*LOGTAB_AT), "click-logcombo": click(*LOGCOMBO_AT), "click-always": click(*ALWAYS_AT),
        "click-close": click(*CLOSE_AT), "panel-click-bell": click(*BELL_AT), "close-menu*": escape}),
        900, ["snapshot"]),
    "m4": ("job-m4.sh", ["t-m4.sh", "default-xfce4-session.xml"], flow_session, O_ACTIONS, 900, ["snapshot"]),
    "n2": ("job-n2.sh", ["t-n2.sh", "default-xfce4-notifyd.xml", ("../vt-015/t-dialog.py", "t-dialog.py")], flow_session,
           dict(COMMON, **{"panel-click-bell": click(*BELL_AT), "panel-click-bell2": click(*BELL_AT),
                           "click-clear": click(*CLEAR_AT), "click-clear-confirm": click(*CLEAR_CONFIRM_AT), "close-menu*": escape}), 900, ["snapshot"]),
    # WP-3, groups L, Z, H (answer 1.2): suspend with the table of the task and
    # the target disk on the AHCI controller; hibernation with the same disk
    # and 2048 MB of memory (KULEA_RIG_MEMORY)
    **{f"s-{case}": ("job-s.sh", [("case", case), ("t-case", case), "t-s.sh"],
                     flow_session, S_ACTIONS[case], 1500 if case != "z4" else 2400, SUSPEND_OPTIONS)
       for case in ("z1", "z2", "z3m", "z3d", "z4", "z5", "l4")},
    **{f"s-{case}": ("job-s.sh", [("case", case), ("t-case", case), "t-s.sh"],
                     flow_session, S_ACTIONS[case], 3000, HIBERNATE_OPTIONS)
       for case in ("h1", "h2")},
    # L-5: the same paths with apmd(8) stopped (the case file names it)
    **{f"s-l5-{case}": ("job-s.sh", [("case", f"l5-{case}"), ("t-case", case), "t-s.sh"],
                        flow_session, S_ACTIONS[case], 1500 if case != "z4" else 2400, SUSPEND_OPTIONS)
       for case in ("z1", "z2", "z3m", "z3d", "z4", "z5")},
    # row Z-8 (section 3.4 of the review): the Suspend entry of the Xfce menu for tester2, with a PS/2 keyboard
    "k-z8": ("job-z8.sh", [], flow_account("tester2"), dict(COMMON, **{"sleep-z8": sleep_path(clicks_shot(ACTIONS_AT, MENU_SUSPEND_AT))}),
             1500, PS2_SUSPEND_OPTIONS),
    # section 3.3 of the review: the same paths with a PS/2 keyboard (k-), and the key check
    "k-keys": ("job-keys.sh", [], flow_signin_screen, dict(COMMON, **{"keys-ps2": type_keys}), 600, PS2_SUSPEND_OPTIONS),
    **{f"k-{case}": ("job-s.sh", [("case", case), ("t-case", case), "t-s.sh"],
                     flow_session, S_ACTIONS[case], 1500 if case != "z4" else 2400, PS2_SUSPEND_OPTIONS)
       for case in ("z1", "z2", "z3m", "z3d", "z4", "z5", "l4")},
    **{f"k-{case}": ("job-s.sh", [("case", case), ("t-case", case), "t-s.sh"],
                     flow_session, S_ACTIONS[case], 3000, PS2_HIBERNATE_OPTIONS)
       for case in ("h1", "h2")},
    "s-l3": ("job-s.sh", [("case", "l3"), ("t-case", "l3"), "t-s.sh"], flow_signin_screen, S_ACTIONS["l3"], 900, SUSPEND_OPTIONS),
    "z67": ("job-z67.sh", [], flow_none, COMMON, 600, SUSPEND_OPTIONS),
    "acpi-build": ("job-acpi-build.sh", [("acpi/kulea-wake.asl", "kulea-wake.asl")], flow_none, COMMON, 900, ["snapshot"]),
    "acpi-read": ("job-acpi.sh", [], flow_none, COMMON, 900, ["snapshot"]),
    "explore4": ("job-explore4.sh", ["t-explore4.sh"], flow_session, COMMON, 900, ["snapshot"]),
    "explore": ("job-explore.sh", ["t-explore.sh"], flow_session,
                dict(COMMON, **{"click-menu": click(*ACTIONS_AT), "close-menu*": escape}), 900, ["snapshot"]),
}


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[2] not in RUNS:
        rig.fail("usage: 20-rows.py NAME " + "|".join(RUNS) + " [LABEL]")
    name, run = sys.argv[1], sys.argv[2]
    label = sys.argv[3] if len(sys.argv) == 4 else run
    job, extra, flow, actions, limit, options = RUNS[run]
    state = load_guest_module()
    before = state.check_state(name)
    files = [("job.sh", read(HERE, job)), ("job-lib.sh", read(V15, "job-lib.sh"))]
    for item in extra:
        if isinstance(item, tuple) and item[0].startswith("acpi/"):
            files.append((item[1], read(HERE, item[0])))
        elif isinstance(item, str):
            files.append((item.rsplit("/", 1)[-1], read(HERE, item)))
        elif item[0].startswith("../"):
            files.append((item[1], read(HERE, item[0])))
        else:
            files.append((item[0], item[1].encode() + b"\n"))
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
