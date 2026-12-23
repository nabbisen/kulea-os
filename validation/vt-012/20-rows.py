#!/usr/bin/env python3
"""VT-012: the runs of the rows in the session guest.

usage: python3 -I -B validation/vt-012/20-rows.py RUN

  RUN   one of the names in RUNS below. A run starts the guest vt012-s from its
        recorded disk state with "snapshot" and "transfer"; the state is
        compared before and after.

Each run is a job of root (job-RUN.sh, the part of the name before the first
"-") and, where the job asks, the host: it types the sign-in of the session user
and the keys of the text console, and captures the display. The job is carried
out by validation/vt-015/flows.py, unchanged; the functions for the disk state
are those of 10-guest.py. Every wait in the guest has its end in the job; the
limit of a run is stated in RUNS before it starts.
"""

import importlib.util
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def guest_module():
    spec = importlib.util.spec_from_file_location("guest012", os.path.join(HERE, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guest = guest_module()
flows, rig = guest.flows, guest.rig


def password(name):
    """A password of job-accounts.sh: its two parts, joined."""
    with open(os.path.join(HERE, "job-accounts.sh"), encoding="ascii") as f:
        found = re.search(rf"^{name}=(\w+); {name}=\${{{name}}}(\w+)$", f.read(), re.M)
    return found.group(1) + found.group(2)


def vt013_module():
    """validation/vt-013/20-rows.py, used unchanged for the actions of the host
    at a suspend and at a hibernation (row K-1)."""
    path = os.path.join(os.path.dirname(HERE), "vt-013", "20-rows.py")
    spec = importlib.util.spec_from_file_location("rows13", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sign_in(account, variable):
    """The action for the signal of a job: the sign-in window is shown, and the
    account signs in. The capture stays in the work area."""
    def action(context):
        g = context.guest
        g.wait_still(10, 300, "sign-in window")
        g.capture(context.current + ".png")
        rig.sign_in(g, account, password(variable))
    return action


def press(g, *keys):
    """Keys pressed together, as key events of the guest keyboard."""
    g.log("keys: " + "+".join(keys))
    g.command("send-key", keys=[{"type": "qcode", "data": k} for k in keys], **{"hold-time": 40})
    time.sleep(0.5)


def shortcut(context):
    """Row D-2: the key of the shortcut that the test of the session defined."""
    press(context.guest, "ctrl", "alt", "j")
    time.sleep(5)


def text_console(context):
    """Row D-2: the session user signs in at a text console (ttyC1), runs the
    file of the job there, signs out, and returns to the graphical session."""
    g = context.guest
    press(g, "ctrl", "alt", "f2")
    g.wait_still(5, 120, "text console")
    g.type("tester\n")
    time.sleep(3)
    g.type(password("PW_TESTER") + "\n", show="(password of tester)")
    time.sleep(8)
    g.type("sh /tmp/t/console.sh\n")
    time.sleep(8)
    g.capture("text-console.png")
    g.type("exit\n")
    time.sleep(2)
    press(g, "ctrl", "alt", "f5")
    time.sleep(3)


def unlock_prompt(path):
    """Row K-1: the action PATH of VT-013, then one key that brings up the
    unlock dialog of the locked and blanked screen, and a capture. Nothing is
    typed into the dialog."""
    def action(context):
        path(context)
        press(context.guest, "shift")
        time.sleep(3)
        context.guest.capture(context.current + "-locked.png")
    return action


def window(context):
    """The screen as it stands, once it is still (rows R). An action returns
    the text of its answer, or nothing."""
    context.guest.wait_still(10, 300, context.current)
    context.guest.capture(context.current + ".png")


ACTIONS = {
    "login-tester*": sign_in("tester", "PW_TESTER"),
    "login-second*": sign_in("second", "PW_SECOND"),
    "d2-shortcut": shortcut,
    "d2-console": text_console,
    "window*": window,
}

TRIAL = "vt012-helperd-0.1.0-trial.tgz"

# run: (packages and further files of the job, limit in seconds of the rig
# clock, stated before the run)
RUNS = {
    "h2": (["vt012-helperd-0.1.0.tgz"], 600),
    "s1-search": ([], 900),
    "s1-final": ([], 900),
    "g1": (["t-g1.py"], 900),
    "d1": (["t-hold.py"], 900),
    "d2": (["t-d2.sh"], 1200),
    "d3": (["t-exec.py"], 900),
    "d4": ([], 900),
    "d5": ([TRIAL], 900),
    "p1": ([TRIAL, "t-hold.py"], 900),
    "s2": ([TRIAL], 900),
    "s3": ([TRIAL], 900),
    "k2": ([], 900),
    "k3": (["t-reader.py"], 900),
    "k4": (["t-exec.py"], 900),
    "k5": (["t-k5.sh"], 900),
    "k6": (["t-k5.sh", "t-search.py", "t-exec.py"], 1800),
    "l1": ([], 900),
    "x1": ([TRIAL, "t-exec.py"], 900),
    "r1": (["job-session.sh", "t-exec.py"], 900),
    "r2": (["job-session.sh", "t-exec.py"], 1500),
    "r3": (["job-session.sh", "t-exec.py"], 1500),
    "r4": (["job-session.sh", "t-exec.py"], 1500),
    "r5": (["job-session.sh", "t-exec.py"], 900),
    "r6": (["job-session.sh", "t-exec.py"], 1200),
    "w1": ([], 900),
    "k1-suspend": ([("case", "sleep-k1"), ("t-case", "sleep-k1"), "t-k1.sh"], 1500),
    "k1-hibernate": ([("case", "hib-k1"), ("t-case", "hib-k1"), "t-k1.sh"], 3000),
    "k1-refused": ([("case", "silent-k1"), ("t-case", "silent-k1"), "t-k1.sh"], 900),
}

# runs in the second session guest: guest, options of the rig, environment
SECOND = {
    "k1-suspend": ("vt012-k", ["snapshot", "acpi-wake", "ahci", "ps2-kbd"], {}),
    "k1-hibernate": ("vt012-k", ["snapshot", "keep", "ahci", "ps2-kbd"], {"KULEA_RIG_MEMORY": "2048"}),
    # without the table that names a wake-up device: the guest does not
    # suspend, and zzz(8) does not say so (VT-013, row P-1)
    "k1-refused": ("vt012-k", ["snapshot", "ahci", "ps2-kbd"], {}),
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in RUNS:
        rig.fail("usage: 20-rows.py " + "|".join(RUNS))
    run = sys.argv[1]
    extra, limit = RUNS[run]
    name, options, environment = SECOND.get(run, (guest.GUEST, ["snapshot"], {}))
    os.environ.update(environment)
    actions = dict(ACTIONS)
    if run in SECOND:
        vt013 = vt013_module()
        actions["sleep-k1"] = unlock_prompt(vt013.sleep_path(typing=False))
        actions["hib-k1"] = unlock_prompt(vt013.hibernate_path(typing=False))
        actions["silent-k1"] = vt013.sleep_path(typing=False)
    state = guest.state_module()
    before = state.check_state(name)
    files = [("job.sh", guest.read(os.path.join(HERE, f"job-{run.split('-')[0]}.sh"))),
             ("job-lib.sh", guest.read(os.path.join(guest.VT015, "job-lib.sh"))),
             ("job-accounts.sh", guest.read(os.path.join(HERE, "job-accounts.sh"))),
             ("job-common.sh", guest.read(os.path.join(HERE, "job-common.sh")))]
    for item in extra:
        if isinstance(item, tuple):
            files.append((item[0], item[1].encode() + b"\n"))
        elif item.endswith(".tgz"):
            files.append((item, guest.package(item)))
        else:
            files.append((item, guest.read(os.path.join(HERE, item))))
    result = flows.run_job(name, run, files, mode="agent", actions=actions, limit=limit, options=options)
    if state.check_state(name) != before:
        rig.fail("the disk state changed during the run")
    if result is None:
        return 1
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" problems: {result.problems or 'none'}")
    # a job goes on after a sign-in that did not happen: its status does not tell
    missed = re.findall(rb"^(?:no ack of the host within .*|session record after \d+ s: cat: .*)",
                        result.serial(), re.M)
    if missed:
        print(f"{os.path.basename(result.run)}: not valid: {missed[0].decode(errors='replace')}")
    return 0 if result.status == 0 and not result.problems and not missed else 1


if __name__ == "__main__":
    sys.exit(main())
