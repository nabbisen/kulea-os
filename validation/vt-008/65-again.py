#!/usr/bin/env python3
"""VT-008: what rows U-6, U-9, and U-11 read in the start that ran the upgrade,
and the runs at the console of design item 8.

usage: python3 -I -B validation/vt-008/65-again.py start [GUEST]
       python3 -I -B validation/vt-008/65-again.py console GUEST JOB [nolink]

start    one start of vt008-a (armed, with the completion script), in a
         snapshot, with the second disk of the rig, so that the agent of the
         task runs job-r.sh as soon as /etc/rc of that start has ended. The
         second disk is in the machine during the upgrade environment too.
         Until the job starts, the display is captured when it changes, at
         most once a second; captures.txt in the directory of the run holds
         for each capture the seconds of the clock of the rig and the number
         of restarts before it. The waits end after 1800 s each.
         With GUEST, the same start of that armed guest with job-r2.sh: at its
         signal "console-view" the text console of Ctrl+Alt+F1 is captured.
console  job-JOB.sh in a snapshot of GUEST. At its signal "console-NAME" the
         test user signs in at the text console of Ctrl+Alt+F1 and runs, with
         doas(1), the script that the job has written: on these guests the
         password of root is disabled (DEV-08). With nolink, the link of the
         network card is down from the start and is set up when the start has
         ended, before the job runs. The waits end after 1800 s each.

The captures stay in the work area.
"""

import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

flows = common.flows
boot = common.load("boot008", os.path.join(HERE, "60-boot.py"))
USER, PASSWORD = "tester", "rig-user-password"      # test data, stated in the record
LIMIT = 1800


def watch_the_start():
    """Capture the display while the rig waits, until the job has started."""
    seen = {"hash": None, "at": 0.0, "number": 0, "restarts": 0, "ready": False}
    plain_start = rig.Guest.start
    plain_check = rig.Guest.check_running
    plain_go = flows.Context.go

    def start(guest):
        plain_start(guest)          # the control socket is connected after this
        seen["ready"] = True

    def check_running(guest):
        plain_check(guest)
        now = rig.CLOCK.now()
        if not seen["ready"] or now - seen["at"] < 1.0 or seen["number"] >= 900:
            return
        seen["at"] = now
        current = guest.display_hash()
        while guest.next_event("RESET", 0) is not None:
            seen["restarts"] += 1
            guest.log(f"restart {seen['restarts']} of the machine")
        if current == seen["hash"]:
            return
        seen["hash"] = current
        seen["number"] += 1
        name = f"b{seen['number']:03d}.png"
        guest.capture(name)
        with open(os.path.join(guest.run, "captures.txt"), "a", encoding="ascii") as f:
            f.write(f"{name} {now:.1f} {seen['restarts']}\n")

    def go(context):
        seen["ready"] = False       # no captures once the job runs
        context.guest.log(f"restarts before the job: {seen['restarts']}")
        plain_go(context)

    rig.Guest.start = start
    rig.Guest.check_running = check_running
    flows.Context.go = go


def set_link(guest, up):
    request = {"execute": "set_link", "arguments": {"name": "net", "up": up}}
    guest.sock.sendall(json.dumps(request).encode() + b"\n")
    while True:
        message = guest._read_message(60)
        if message is None or "error" in message:
            raise rig.RigError(f"set_link: {message}")
        if "event" not in message:
            guest.log(f"the link of the network card is {'up' if up else 'down'}")
            return


def without_link():
    plain_start = rig.Guest.start
    plain_go = flows.Context.go

    def start(guest):
        plain_start(guest)
        boot.link_down(guest)

    def go(context):
        set_link(context.guest, True)
        plain_go(context)

    rig.Guest.start = start
    flows.Context.go = go


def console(context):
    guest = context.guest
    name = context.current[len("console-"):]
    guest.log("keys: ctrl+alt+f1")
    guest.command("send-key", keys=[{"type": "qcode", "data": k}
                                    for k in ("ctrl", "alt", "f1")], **{"hold-time": 40})
    guest.wait_still(5, 300, "login prompt of the text console")
    rig.sign_in(guest, USER, PASSWORD)
    time.sleep(3)
    guest.type(f"doas sh /tmp/console-{name}.sh\n")
    time.sleep(3)
    guest.type(PASSWORD + "\n", show=f"(password of {USER})")
    deadline = rig.CLOCK.now() + LIMIT
    pattern = re.compile(rb"^CONSOLE-DONE " + name.encode() + rb"$", re.M)
    while not pattern.search(context.result.serial()):
        rig.CLOCK.poll(guest)
        guest.check_running()
        if rig.CLOCK.now() >= deadline:
            raise rig.RigError(f"the command at the console did not end within {LIMIT} s")
        time.sleep(rig.POLL)
    guest.capture(f"console-{name}.png")
    guest.type("exit\n")


def view(context):
    guest = context.guest
    guest.log("keys: ctrl+alt+f1")
    guest.command("send-key", keys=[{"type": "qcode", "data": k}
                                    for k in ("ctrl", "alt", "f1")], **{"hold-time": 40})
    guest.wait_still(5, 300, "the text console")
    guest.capture("console-of-the-start.png")


def carry_out(guest_name, label, job, actions=None):
    result = common.run_job(guest_name, label, job, actions=actions, limit=LIMIT)
    return 0 if result is not None and result.status == 0 and not result.problems else 1


def main():
    a = sys.argv[1:]
    if a == ["start"]:
        watch_the_start()
        return carry_out("vt008-a", "r", "r")
    if len(a) == 2 and a[0] == "start":
        watch_the_start()
        return carry_out(a[1], "r2", "r2", actions={"console-view": view})
    if len(a) in (3, 4) and a[0] == "console" and a[3:] in ([], ["nolink"]):
        if a[3:]:
            without_link()
        return carry_out(a[1], a[2], a[2], actions={"console-*": console})
    rig.fail("usage: 65-again.py start [GUEST] | console GUEST JOB [nolink]")


if __name__ == "__main__":
    sys.exit(main())
