#!/usr/bin/env python3
"""VT-008, rows U-12 and E-3: the session of VT-044 (50-session.py) on a
guest of this task.

usage: python3 -I -B validation/vt-008/70-measure.py NAME RUN LABEL

The program of VT-044 runs unchanged, with one step replaced: the way to a
shell of root. VT-044 signs in as root on the text console. On a guest of
this task the password of root is disabled (DEV-08), and xenodm has the
display. So at the sign-in screen the console is switched with
Ctrl+Alt+F1, the test user signs in there, and starts a shell of root with
doas(1), as DEV-04 permits it. The measuring program of VT-027, the programs
of VT-044, the extraction, and the judgment are the files of those tasks.

The guests of this task hold an agent (agent.sh) that keeps the serial port
open, which VT-044 needs for the measurement. It is stopped in the session:
a process of the test ends, and no file is changed.

The sign-in leaves entries in the records of logins, and doas(1) a line in
/var/log: both are under /var/log or /var/run, as those of the sign-in of
VT-044.
"""

import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

vt044 = common.load("session044", os.path.join(TOP, "vt-044", "50-session.py"))
session = vt044.session
USER, PASSWORD = "tester", "rig-user-password"      # test data, stated in the record


def start_session(guest, relink=True):
    """As session.start_session, to a shell of root by way of the test user."""
    ready = guest.wait_still(60, session.LONG, "sign-in screen")
    guest.log(f"start of the installed system took {ready:.0f} s")
    guest.capture("sign-in-screen.png")
    guest.log("keys: ctrl+alt+f1")
    guest.command("send-key", keys=[{"type": "qcode", "data": k}
                                    for k in ("ctrl", "alt", "f1")], **{"hold-time": 40})
    guest.wait_still(10, session.LONG, "login prompt")
    rig.sign_in(guest, USER, PASSWORD)
    guest.type("doas ksh -l\n")
    time.sleep(3)
    guest.type(PASSWORD + "\n", show=f"(password of {USER})")
    time.sleep(3)
    guest.type("pkill -f /root/rig/agent.sh; sleep 3\n")
    time.sleep(6)
    guest.capture("signed-in.png")
    if relink:
        session.wait_relink(guest)


plain_wait = rig.wait_for_serial
LOOK_EVERY = 600         # seconds of the clock of the rig


def watched_wait(guest, text, timeout):
    """As rig.wait_for_serial, with a capture of the display after every
    LOOK_EVERY seconds, so that a wait that does not end can be seen."""
    waited = 0
    while True:
        part = min(LOOK_EVERY, timeout - waited)
        try:
            return plain_wait(guest, text, part)
        except rig.RigError:
            waited += part
            guest.check_running()
            if waited >= timeout:
                raise
            guest.capture("waiting.png")


if __name__ == "__main__":
    session.start_session = start_session
    rig.wait_for_serial = watched_wait
    common.ask_passphrase_at_start()
    vt044.main()
