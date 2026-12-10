#!/usr/bin/env python3
"""VT-032, WP-5: unattended installation of OpenBSD 8.0 in the guest.

Creates an empty target disk, starts the guest from the unmodified
installation image, chooses the automatic installation at the prompt of the
installer, names the response file, and waits until the installer has
restarted the machine and the installed system has started for the first
time. Then it presses the power button.

No step needs manual input. The only input before the installer reads the
response file is sent as key events.

usage: python3 validation/vt-032/40-install.py NAME

  NAME   name of the run; the disk image is guests/NAME.qcow2 and the files
         of the run are in runs/NAME, both in the work area

environment (step 2, WP-10, the variants of the virtual reference machine):
  KULEA_RIG_DISK_SIZE    size of the target disk, 40G by default
  KULEA_RIG_MEMORY       memory in MB (30-guest.sh)
  KULEA_RIG_SECOND_DISK  size of a second target disk,
                         guests/NAME-second.qcow2 (option second-disk of
                         30-guest.sh). The second disk attaches before the
                         installation medium, so the response file then names
                         sd2 as the disk of the installation medium. That is
                         the only answer that differs.
"""

import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

FW_VARS = os.environ.get("KULEA_FW_VARS", "/usr/share/edk2/x64/OVMF_VARS.4m.fd")
DISK_SIZE = os.environ.get("KULEA_RIG_DISK_SIZE", "40G")
SECOND_DISK = os.environ.get("KULEA_RIG_SECOND_DISK", "")
RESPONSE_URL = "http://10.0.2.100/install.conf"

# Longest time in which the display may stay the same during the installation
# before the run is given up, in seconds.
STALLED = 300

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
DONE = "RIG-FIRST-START-RECORDED"


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 40-install.py NAME")
    name = sys.argv[1]
    run = os.path.join(rig.WORK, "runs", name)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    variables = os.path.join(rig.WORK, "guests", name + ".vars.fd")
    served = os.path.join(rig.WORK, "served")
    if os.path.exists(disk) or os.path.exists(run):
        rig.fail(f"run {name} exists already")

    os.makedirs(served, mode=0o700, exist_ok=True)
    os.makedirs(os.path.dirname(disk), mode=0o700, exist_ok=True)
    with open(os.path.join(rig.HERE, "install.conf"), encoding="ascii") as f:
        response = f.read()
    options = ["install"]
    if SECOND_DISK:
        medium = "Which disk contains the install media = sd1\n"
        if response.count(medium) != 1:
            rig.fail("install.conf has no line for the disk of the medium")
        response = response.replace(medium, medium.replace("sd1", "sd2"))
        subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2",
                        disk[:-len(".qcow2")] + "-second.qcow2", SECOND_DISK], check=True)
        options.append("second-disk")
    with open(os.path.join(served, "install.conf"), "w", encoding="ascii") as f:
        f.write(response)
    shutil.copyfile(FW_VARS, variables)
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", disk, DISK_SIZE],
                   check=True)

    guest = rig.Guest(run, disk, options)
    if not rig.operate(guest, install):
        sys.exit(1)


def install(guest):
    # 1. The installer waits at "(I)nstall, (U)pgrade, (A)utoinstall or
    #    (S)hell?". The boot loader waits 5 s before, so the display must
    #    be unchanged for longer than that.
    guest.wait_still(12, 300, "prompt of the installer")
    guest.capture("1-installer-prompt.png")
    guest.type("a\n")

    # 2. Without a response file location from DHCP, the installer asks
    #    for it.
    guest.wait_still(12, 120, "question for the response file")
    guest.capture("2-response-file-question.png")
    guest.forget_events()
    guest.type(RESPONSE_URL + "\n")
    installing = guest.elapsed()

    # 3. The installer works through the response file and restarts the
    #    machine at the end.
    last_change = guest.elapsed()
    last_hash = None
    while guest.next_event("RESET", 10) is None:
        now = guest.display_hash()
        if now != last_hash:
            last_hash, last_change = now, guest.elapsed()
        elif guest.elapsed() - last_change > STALLED:
            guest.capture("failed-stalled.png")
            raise rig.RigError(
                f"display unchanged for {STALLED} s during the installation")
    restarted = guest.elapsed()
    guest.log(f"installer restarted the machine after "
              f"{restarted - installing:.0f} s of installation")
    guest.capture("3-after-restart.png")

    # 4. First start of the installed system. It is complete when the
    #    login prompt stays on the display.
    ready = guest.wait_still(60, 1200, "first start of the installed system")
    guest.capture("4-first-start.png")
    guest.log(f"first start took {ready - restarted:.0f} s")
    guest.log(f"from the start of QEMU to the login prompt: {ready:.0f} s")

    # 5. Read the state of the first start. The installer writes the
    #    name of the account that it created to /root/.forward, so the
    #    log of the installation is expected in the mailbox of that
    #    account. Both mailboxes are read.
    rig.sign_in(guest, "root", ROOT_PASSWORD)
    rig.to_serial(guest, "kernel message buffer of the first start",
                  "cat /var/run/dmesg.boot")
    rig.to_serial(guest, "messages of the first start", "cat /var/log/messages")
    rig.to_serial(guest, "mailbox of root", "cat /var/mail/root")
    rig.to_serial(guest, "mailbox of tester", "cat /var/mail/tester")
    guest.type(f"echo {DONE} >{rig.SERIAL}\n")
    rig.wait_for_serial(guest, DONE, 180)

    guest.power_down()


if __name__ == "__main__":
    main()
