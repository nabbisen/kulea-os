#!/usr/bin/env python3
"""VT-027, WP-5: state B, the installed system after syspatch(8).

usage: python3 validation/vt-027/60-patch.py FROM TO RUN

  FROM   installed guest of state A (a disk image of 40-install.py of VT-032)
  TO     name of the copy that becomes state B. It must not exist.
  RUN    name of this run: runs/RUN in the work area

The disk image and the variable store of the firmware of FROM are copied to
TO. The copy is started with writes that reach it (no "snapshot"). The image
of FROM is not written. In the guest, as root:

  1. the file /etc/installurl is recorded (is there one, what does it say)
  2. /etc/installurl is set to the service of the rig
     (http://10.0.2.100/pub/OpenBSD)
  3. syspatch(8) runs until syspatch -c lists nothing more. It may update
     itself and then asks to be run again: the loop runs it again.
  4. the guest restarts, waits until the relinking of the kernel has ended,
     records what syspatch -l lists, and shuts down.

The output of the guest is runs/RUN/serial.log. 65-patch-evidence.py reads
it. State B is guests/TO.qcow2.
"""

import os
import shutil
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import session  # noqa: E402
from session import rig  # noqa: E402

PATCH_WAIT = session.LONG   # longest wait for all patches, seconds (see session.py)
INSTALLURL = "http://10.0.2.100/pub/OpenBSD"


def main():
    if len(sys.argv) != 4:
        rig.fail("usage: 60-patch.py FROM TO RUN")
    source, target, run_name = sys.argv[1:4]
    guests = os.path.join(rig.WORK, "guests")
    run = os.path.join(rig.WORK, "runs", run_name)
    if os.path.exists(run):
        rig.fail(f"run {run_name} exists already")
    pairs = [(f"{source}.qcow2", f"{target}.qcow2"), (f"{source}.vars.fd", f"{target}.vars.fd")]
    for old, new in pairs:
        if not os.path.exists(os.path.join(guests, old)):
            rig.fail(f"missing {old}")
        if os.path.exists(os.path.join(guests, new)):
            rig.fail(f"{new} exists already")
    for old, new in pairs:
        shutil.copyfile(os.path.join(guests, old), os.path.join(guests, new))
        os.chmod(os.path.join(guests, new), 0o600)
    disk = os.path.join(guests, target + ".qcow2")
    session.offer()

    def steps(guest):
        session.start_session(guest)
        rig.to_serial(guest, "installurl before", "ls -l /etc/installurl; cat /etc/installurl; "
                      "ls -d /var/syspatch; syspatch -l; echo 'syspatch -l status' $?")
        time.sleep(8)
        guest.type(f"echo {INSTALLURL} >/etc/installurl\n")
        time.sleep(2)
        rig.to_serial(guest, "installurl set", "ls -l /etc/installurl; cat /etc/installurl")
        time.sleep(5)
        offset = session.serial_size(guest)
        started = time.monotonic()
        rig.to_serial(guest, "syspatch",
                      'while :; do syspatch; echo "=== syspatch exit $?"; '
                      '[ -n "$(syspatch -c)" ] || break; done; echo SYSPATCH-FINISHED')
        session.wait_after(guest, offset, "SYSPATCH-FINISHED", PATCH_WAIT)
        guest.log(f"syspatch ran for {time.monotonic() - started:.0f} s")
        session.note_session(run, [f"syspatch\t{time.monotonic() - started:.0f} s"])
        guest.type("sync; sync\n")
        time.sleep(5)
        rig.to_serial(guest, "after syspatch", "ls -l /etc/installurl; cat /etc/installurl; "
                      "syspatch -l; df -k")
        time.sleep(8)
        guest.forget_events()
        guest.type("reboot\n")
        guest.wait_event("RESET", session.LONG)
        guest.log("the guest restarted")
        guest.forget_events()
        session.start_session(guest)
        rig.to_serial(guest, "state B", "syspatch -l; echo 'syspatch -c lists:'; syspatch -c; "
                      "cat /var/db/kernel.SHA256; sha256 /bsd; sysctl kern.version")
        time.sleep(10)
        rig.to_serial(guest, "end of the run", "echo STATE-B-RECORDED")
        rig.wait_for_serial(guest, "STATE-B-RECORDED", session.LONG)
        guest.power_down(session.LONG)

    if not rig.operate(rig.Guest(run, disk, []), steps):
        sys.exit(1)


if __name__ == "__main__":
    main()
