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

# run: (job file, extra files of this directory, flow, actions, limit s, options)
RUNS = {
    # WP-1: P-1 (zzz in a session), P-2 (ZZZ), P-3 (the power button)
    "p1": ("job-p1.sh", [], flow_session, COMMON, 900, ["snapshot"]),
    "p2": ("job-p2.sh", [], flow_session, COMMON, 2700, ["snapshot", "keep"]),
    "p3-default": ("job-p3.sh", [("pwraction", "default")], flow_none, COMMON, 600, ["snapshot", "keep"]),
    "p3-suspend": ("job-p3.sh", [("pwraction", "2")], flow_none, COMMON, 600, ["snapshot", "keep"]),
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
        if isinstance(item, str):
            files.append((item, read(HERE, item)))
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
