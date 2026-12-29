#!/usr/bin/env python3
"""VT-008: unattended installation of a guest of OpenBSD 7.9 or 8.0, without
or with disk encryption.

usage: python3 -I -B validation/vt-008/10-install.py NAME REL [encrypt]

  NAME     name of the guest; the disk image is guests/NAME.qcow2 and the
           files of the run are in runs/NAME, both in the work area
  REL      79 or 80
  encrypt  the root disk is encrypted with the passphrase below (test data)

The guest is the one of validation/vt-032/30-guest.sh, unchanged. Its option
"install" knows the medium of OpenBSD 8.0 only, so the installation medium is
attached through the option "second-disk": guests/NAME-second.qcow2 is an
overlay over the verified installation image, and the image is not written.
The guest then sees the empty target as sd0 and the medium as sd1, as the
response file of VT-032 expects. The overlay is deleted when the run ends.

The medium is verified on the host against the signed list of its directory
with the base key of its release before it is used.

The response file is that of VT-032 with the pathname of the sets of REL, and
with "encrypt" the two lines below. No step needs manual input.

Waits, each with its end: the prompt of the installer 300 s; the question for
the response file 120 s; an unchanged display during the installation 300 s;
the passphrase prompt 180 s; the first start 1200 s; the output of each
command after it 90 s, with the command typed at most three times.
"""

import os
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import rig  # noqa: E402  (the rig, unchanged)

FW_VARS = os.environ.get("KULEA_FW_VARS", "/usr/share/edk2/x64/OVMF_VARS.4m.fd")
DISK_SIZE = "40G"                        # as 40-install.py of VT-032
STALLED = 300
ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
PASSPHRASE = "rig-disk-passphrase"       # test data, stated in the record
VERSIONS = {"79": "7.9", "80": "8.0"}


def medium_of(rel):
    version = VERSIONS[rel]
    directory = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD", version, "amd64")
    name = f"install{rel}.img"
    key = os.path.abspath(os.path.join(rig.WORK, "release", "src", "etc", "signify",
                                       f"openbsd-{rel}-base.pub"))
    done = subprocess.run(["signify", "-C", "-q", "-p", key, "-x", "SHA256.sig", name],
                          cwd=directory, capture_output=True, text=True)
    if done.returncode != 0:
        rig.fail(f"the installation medium does not verify: {directory}/{name}")
    print(f"{version}/amd64/{name} verified against its signed list with openbsd-{rel}-base.pub")
    return os.path.abspath(os.path.join(directory, name))


def response_for(rel, encrypt):
    with open(os.path.join(TOP, "vt-032", "install.conf"), encoding="ascii") as f:
        response = f.read()
    path = "Pathname to the sets = 8.0/amd64\n"
    if response.count(path) != 1:
        rig.fail("install.conf has no line for the pathname of the sets")
    response = response.replace(path, f"Pathname to the sets = {VERSIONS[rel]}/amd64\n")
    if encrypt:
        response += f"Encrypt the root disk = passphrase\nNew passphrase = {PASSPHRASE}\n"
    return response


def main():
    a = sys.argv[1:]
    if len(a) not in (2, 3) or a[1] not in VERSIONS or a[2:] not in ([], ["encrypt"]):
        rig.fail("usage: 10-install.py NAME 79|80 [encrypt]")
    name, rel, encrypt = a[0], a[1], len(a) == 3
    run = os.path.join(rig.WORK, "runs", name)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    overlay = disk[:-len(".qcow2")] + "-second.qcow2"
    variables = os.path.join(rig.WORK, "guests", name + ".vars.fd")
    served = os.path.join(rig.WORK, "served")
    if os.path.exists(disk) or os.path.exists(run) or os.path.exists(overlay):
        rig.fail(f"run {name} exists already")

    medium = medium_of(rel)
    # The installer takes the mode (install or upgrade) from the name of the
    # response file, which therefore ends in "install.conf".
    os.makedirs(os.path.join(served, name), mode=0o700, exist_ok=True)
    with open(os.path.join(served, name, "install.conf"), "w", encoding="ascii") as f:
        f.write(response_for(rel, encrypt))
    shutil.copyfile(FW_VARS, variables)
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", disk, DISK_SIZE], check=True)
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", "raw", "-b", medium, overlay],
                   check=True)
    url = f"http://10.0.2.100/{name}/install.conf"
    try:
        guest = rig.Guest(run, disk, ["second-disk"])
        ok = rig.operate(guest, lambda g: install(g, url, encrypt))
    finally:
        os.remove(overlay)
    return 0 if ok else 1


def passphrase(guest, what):
    """The boot loader asks for the passphrase before it loads the kernel: the
    display then stays the same."""
    guest.wait_still(15, 180, what)
    guest.capture(f"{what.replace(' ', '-')}.png")
    guest.type(PASSPHRASE + "\n", show="(passphrase of the disk)")


def record(guest, title, command):
    """The output of a command on the serial port. A pause of the guard that
    falls between the press and the release of a key can double a character,
    and the shell then waits for more input: the line is abandoned with
    Control-C and typed again, at most three times."""
    for attempt in (1, 2, 3):
        offset = rig.serial_offset(guest)
        rig.to_serial(guest, title, command)
        try:
            rig.wait_serial_match(guest, offset, r"^=== end$", 90)
            return
        except rig.RigError:
            if attempt == 3:
                raise
            guest.log(f"no output of {title!r}: the line is typed again")
            guest.command("send-key", keys=[{"type": "qcode", "data": k} for k in ("ctrl", "c")])
            time.sleep(3)


def install(guest, url, encrypt):
    guest.wait_still(12, 300, "prompt of the installer")
    guest.capture("1-installer-prompt.png")
    guest.type("a\n")

    guest.wait_still(12, 120, "question for the response file")
    guest.capture("2-response-file-question.png")
    guest.forget_events()
    guest.type(url + "\n")
    installing = guest.elapsed()

    last_change, last_hash = guest.elapsed(), None
    while guest.next_event("RESET", 10) is None:
        now = guest.display_hash()
        if now != last_hash:
            last_hash, last_change = now, guest.elapsed()
        elif guest.elapsed() - last_change > STALLED:
            guest.capture("failed-stalled.png")
            raise rig.RigError(f"display unchanged for {STALLED} s during the installation")
    restarted = guest.elapsed()
    guest.log(f"installer restarted the machine after {restarted - installing:.0f} s of installation")
    guest.capture("3-after-restart.png")

    if encrypt:
        passphrase(guest, "passphrase at the first start")
    ready = guest.wait_still(30, 1200, "first start of the installed system")
    guest.capture("4-first-start.png")
    guest.log(f"first start took {ready - restarted:.0f} s")

    rig.sign_in(guest, "root", ROOT_PASSWORD)
    record(guest, "release", "sysctl -n kern.osrelease")
    record(guest, "disks", "sysctl -n hw.disknames; df -k; swapctl -l")
    record(guest, "softraid", "bioctl softraid0")
    record(guest, "disklabel sd0", "disklabel -p m sd0")
    record(guest, "disklabel root", "disklabel -p m $(df / | sed -n 's|^/dev/\\(sd[0-9]\\)a .*|\\1|p')")
    guest.power_down()


if __name__ == "__main__":
    sys.exit(main())
