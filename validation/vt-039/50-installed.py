"""VT-039, WP-6: three facts on an installed OpenBSD 8.0.

usage: python3 validation/vt-039/50-installed.py NAME RUN

  NAME   name of an installation run of VT-032 whose disk image is used
  RUN    name of this run; its files are in runs/RUN in the work area

Starts the installed guest of VT-032 with writes that do not reach the disk
image, and reads with the rig of VT-032:

  1. the owner, group, and mode of the video device nodes and of the other
     device nodes of a console session, while root is signed in, while the
     account "tester" is signed in, and after that session;
  2. the user and groups of a session on the console, for both accounts;
  3. the SHA-256 of the default /etc/ntpd.conf, compared with the file
     etc/ntpd.conf of the release sources.

Writes evidence/installed.txt. Fails when the guest did not answer or when
the two checksums of ntpd.conf differ.
"""

import hashlib
import os
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(os.path.dirname(HERE), "vt-032"))
import common  # noqa: E402
import rig  # noqa: E402  (procedure file of VT-032, used as it is)

ROOT_PASSWORD = "rig-root-password"      # test accounts of VT-032
USER_PASSWORD = "rig-user-password"
DONE = "RIG-VT039-COMPLETE"

NODES = ("ls -l /dev/console /dev/ttyC0 /dev/video* /dev/audio* /dev/audioctl*"
         " /dev/dri/* /dev/wskbd* /dev/wsmouse* /dev/wsmux*")
# What the session of the user writes. The user cannot write to the serial
# port, so the output goes to a file that root reads afterwards.
FROM_USER = "/tmp/session-of-tester"

AS_ROOT_FIRST = [
    ("session of root on the console", "id; tty"),
    ("device nodes while root is signed in on the console", NODES),
    # Only the lines that the record needs: no whole file of the system is
    # stored in the evidence.
    ("rules for the device nodes of a session, /etc/fbtab", "grep -v '^#' /etc/fbtab"),
    ("groups of the installed system: count of lines, count of lines of a group"
     " wscons, and the groups of the two accounts",
     "grep -c . /etc/group; grep -c '^wscons:' /etc/group;"
     " grep -E '^(wheel|tester):' /etc/group"),
    ("default ntpd.conf: file and revision line", "ls -l /etc/ntpd.conf; head -1 /etc/ntpd.conf"),
    ("checksum of ntpd.conf", "sha256 -q /etc/ntpd.conf"),
]
AS_ROOT_LAST = [
    ("session of tester on the console, and the device nodes during it",
     f"cat {FROM_USER}"),
    ("device nodes after the session of tester", NODES),
]


def main():
    if len(sys.argv) != 3:
        rig.fail("usage: 50-installed.py NAME RUN")
    common.check_place()
    name, run_name = sys.argv[1], sys.argv[2]
    run = os.path.join(rig.WORK, "runs", run_name)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if os.path.exists(run):
        rig.fail(f"run {run_name} exists already")
    sections = {}

    def observe(guest):
        guest.wait_still(20, 600, "login prompt")
        rig.sign_in(guest, "root", ROOT_PASSWORD)
        for title, command in AS_ROOT_FIRST:
            rig.to_serial(guest, title, command)
        guest.type("exit\n")
        guest.wait_still(5, 120, "login prompt after the session of root")

        rig.sign_in(guest, "tester", USER_PASSWORD)
        guest.type(f"{{ id; tty; {NODES}; }} >{FROM_USER} 2>&1\n")
        guest.wait_still(5, 120, "prompt of tester")
        guest.capture("1-session-of-tester.png")
        guest.type("exit\n")
        guest.wait_still(5, 120, "login prompt after the session of tester")

        rig.sign_in(guest, "root", ROOT_PASSWORD)
        for title, command in AS_ROOT_LAST:
            rig.to_serial(guest, title, command)
        guest.type(f"echo {DONE} >{rig.SERIAL}\n")
        rig.wait_for_serial(guest, DONE, 120)
        for title, _ in AS_ROOT_FIRST + AS_ROOT_LAST:
            sections[title] = rig.serial_section(guest, title)
        guest.power_down()

    if not rig.operate(rig.Guest(run, disk, ["snapshot"]), observe):
        sys.exit(1)

    with open(os.path.join(common.RELEASE["src"], "etc/ntpd.conf"), "rb") as source:
        expected = hashlib.sha256(source.read()).hexdigest()
    observed = "".join(sections["checksum of ntpd.conf"]).strip()
    same = observed == expected
    lines = ["Three facts on an installed OpenBSD 8.0 (VT-039, WP-6)",
             f"Guest: disk image of the installation run {name} of VT-032, started",
             f"with writes that do not reach the image. Run: {run_name}.", ""]
    for title, command in AS_ROOT_FIRST + AS_ROOT_LAST:
        shown = "id; tty; " + NODES if command.startswith("cat " + FROM_USER) else command
        lines += [f"--- {title}", f"$ {shown}"] + sections[title] + [""]
    lines += ["--- comparison of ntpd.conf with the release sources",
              f"SHA-256 of /etc/ntpd.conf in the guest:        {observed}",
              f"SHA-256 of etc/ntpd.conf in the release sources: {expected}",
              "result: " + ("equal" if same else "NOT EQUAL")]
    common.write_lines(common.EVID + "/installed.txt", lines)
    if not same:
        sys.exit("error: ntpd.conf of the guest differs from the release sources")


if __name__ == "__main__":
    main()
