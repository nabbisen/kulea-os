#!/usr/bin/env python3
"""VT-014 (H-003-04): the runs of the rows C-1 to C-5 from the recorded disk state.

usage: python3 -I -B validation/vt-014/30-rows.py NAME RUN [LABEL]

  NAME   the guest of the task (20-guest.py --make, then the stages packages
         and content): vt014-g
  RUN    one of the names in RUNS below. A run starts the guest from the
         recorded disk state with "snapshot" and "transfer" (flows.py of
         VT-015, imported unchanged); the disk state is compared before and
         after. The class files are installed by the job, in the snapshot.

Each run is a job of root (job-class.sh) and the table of actions of the host,
which acts when the job signals: it captures the display, types the account,
and presses keys. Every wait has an end: the limits below, in the time of the
rig, which does not count a pause of the heat guard.
"""

import hashlib
import importlib.util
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
NEW_1, NEW_2 = "rig-class-password-1", "rig-class-password-2"     # test data
LIMIT_RUN = 1500        # s: the end of a run of the rows C (the job has its own ends inside)
WAIT_CONSOLE = 20       # s from the key combination to the capture of the console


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
    time.sleep(0.5)


def click(x, y):
    """A click with the left button of the tablet at (x, y) of the display of 1360 by 768."""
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


def login_shown(c):
    c.guest.wait_still(10, 300, "sign-in screen")
    c.guest.capture(c.current + ".png")


def type_account(c, user, password, key=None):
    g = c.guest
    press(g, "ctrl", "u")
    g.type(user + "\n")
    time.sleep(2)
    if key is None:
        g.type(password + "\n", show=f"(password of {user})")
    else:
        g.type(password, show=f"(password of {user})")
        press(g, *key)
    time.sleep(5)


def type_in_terminal(where, text, show=None):
    """Click into the terminal at WHERE (the focus follows it), type TEXT."""
    def action(c):
        click(*where)(c)
        c.guest.type(text, show=show)
        time.sleep(3)
    return action


def console_login(c):
    """The key combination to the text console, then the account and the password."""
    g = c.guest
    press(g, "ctrl", "alt", "f1")
    time.sleep(WAIT_CONSOLE)
    g.capture("console-prompt.png")
    g.type(USER + "\n")
    time.sleep(2)
    g.type(PASSWORD + "\n", show=f"(password of {USER})")
    time.sleep(6)
    g.capture("console-after-login.png")


def type_limits_console(c):
    """The command that writes the limits of the shell of the console, then the end of the shell."""
    g = c.guest
    g.type(LIMITS_COMMAND.format("console"))
    time.sleep(3)
    g.type("exit\n")
    time.sleep(3)
    g.capture("console-after-limits.png")


def unlock(c):
    """A key wakes the screen lock, then the password and the key Return."""
    g = c.guest
    press(g, "shift")
    time.sleep(3)
    g.capture("c4-locked.png")
    g.type(PASSWORD + "\n", show="(password at the screen lock)")
    time.sleep(5)
    g.capture("c4-after-unlock.png")


def passwd(old, new, step):
    """passwd(1) in the terminal of the session: old password, new twice."""
    def action(c):
        g = c.guest
        click(200, 170)(c)
        g.type(old + "\n", show="(old password)")
        time.sleep(2)
        g.type(new + "\n", show="(new password)")
        time.sleep(2)
        g.type(new + "\n", show="(new password again)")
        time.sleep(1)
        g.capture(f"c4-passwd-{step}.png")
    return action


COMMON = {
    "login-shown*": login_shown,
    "signin-tester": lambda c: type_account(c, USER, PASSWORD),
    "signin-f1": lambda c: type_account(c, USER, PASSWORD, ("f1",)),
}

XTERM_FAILSAFE_AT = (1100, 600)     # the terminal of the fallback session: 80 by 24 at the lower right
LIMITS_COMMAND = "sh /home/tester/.rig/limits.sh > /home/tester/{}-limits.txt 2>&1\n"

RUNS = {
    "c1": dict(COMMON),
    "c2": dict(COMMON, **{
        "type-limits-failsafe": type_in_terminal(XTERM_FAILSAFE_AT, LIMITS_COMMAND.format("failsafe")),
    }),
    "c3": dict(COMMON),
    "c4": dict(COMMON, **{
        "unlock-password": unlock,
        "passwd-1": passwd(PASSWORD, NEW_1, 1),
        "passwd-2": passwd(NEW_1, NEW_2, 2),
    }),
    "c5": dict(COMMON, **{
        "console-login": console_login,
        "type-limits-console": type_limits_console,
    }),
}


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[2] not in RUNS:
        rig.fail("usage: 30-rows.py NAME " + "|".join(RUNS) + " [LABEL]")
    name, run = sys.argv[1], sys.argv[2]
    label = sys.argv[3] if len(sys.argv) == 4 else run
    state = load_guest_module()
    before = state.check_state(name)
    class_file = read(os.path.join(HERE, "classes"), "kulea")
    files = [("job.sh", read(HERE, "job-class.sh")), ("job-lib.sh", read(V15, "job-lib.sh")),
             ("scenario", (run + "\n").encode()),
             ("class-kulea", class_file),
             ("class.sha256", (hashlib.sha256(class_file).hexdigest() + "\n").encode()),
             ("class-kulea-in-login-conf", read(os.path.join(HERE, "classes"), "kulea-in-login-conf")),
             ("limits.sh", read(HERE, "limits.sh")),
             ("t-limits.sh", read(HERE, "t-limits.sh")), ("t-auth.sh", read(HERE, "t-auth.sh"))]
    result = flows.run_job(name, label, files, mode="agent", flow=None, actions=RUNS[run], limit=LIMIT_RUN)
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
