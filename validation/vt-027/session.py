"""Guest sessions of VT-027. This file is imported by the procedure files.

It adds to the rig of VT-032 (validation/vt-032/rig.py) the parts that this
task needs: the offer of the measuring program, the measurement over the
first serial port, and the check of what arrives.

The rig is used as it is. The guest definition is not changed.
"""

import hashlib
import os
import shutil
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-032")
import rig  # noqa: E402

PROGRAM = "validation/vt-027/measure.pl"
OFFER_DIR = os.path.join(rig.WORK, "served", "vt-027")
URL = "http://10.0.2.100/vt-027/measure.pl"
ROOT_PASSWORD = "rig-root-password"      # test account of the response file
# The heat guard (guard.py) stops the whole run while the host is hot. The
# clocks of the procedure go on, so the limits below are long: they are
# there to end a run in which the guest is stuck, not to measure speed.
LONG = 6 * 3600          # seconds
RELINK_WAIT = LONG       # longest wait for the kernel relinking
MEASURE_WAIT = LONG      # longest wait for one measurement


def offer(name="measure.pl", source=PROGRAM):
    """Offer a program of the repository to the guest and return its
    SHA-256, which the guest prints before it runs the program."""
    os.makedirs(OFFER_DIR, exist_ok=True)
    target = os.path.join(OFFER_DIR, name)
    shutil.copyfile(source, target + ".new")
    os.replace(target + ".new", target)
    with open(target, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def start_session(guest, relink=True):
    """Wait for the login prompt, sign in as root, and wait until the
    relinking of the kernel (reorder_kernel(8), started by rc(8)) has ended."""
    ready = guest.wait_still(20, LONG, "login prompt")
    guest.log(f"start of the installed system took {ready:.0f} s")
    rig.sign_in(guest, "root", ROOT_PASSWORD)
    guest.capture("signed-in.png")
    if relink:
        wait_relink(guest)


def wait_relink(guest):
    """The guest reports when no relinking of the kernel runs any more. The
    command that syspatch(8) uses to find it is used here (syspatch.sh, in
    the test of -r)."""
    guest.type("while pgrep -U 0 -qxf '/bin/ksh .*reorder_kernel$'; do sleep 5; done;"
               " echo RELINK-ENDED >/dev/cua00\n")
    rig.wait_for_serial(guest, "RELINK-ENDED", RELINK_WAIT)
    guest.log("no relinking of the kernel runs any more")


def serial_size(guest):
    return os.path.getsize(os.path.join(guest.run, "serial.log"))


def wait_after(guest, offset, text, timeout):
    """Wait until the serial log holds the text after the offset."""
    path = os.path.join(guest.run, "serial.log")
    deadline = time.monotonic() + timeout
    needle = text.encode()
    while time.monotonic() < deadline:
        guest.check_running()
        with open(path, "rb") as f:
            f.seek(offset)
            if needle in f.read():
                return
        time.sleep(1.0)
    raise rig.RigError(f"no {text!r} on the serial port within {timeout} s")


def measure(guest, label, expected_sha256, extra=""):
    """Let the guest retrieve the measuring program, print its checksum, and
    run it. The output goes to the first serial port, where the rig stores
    it in serial.log. Returns the seconds that the measurement took.

    The program is kept in a shell variable: no file of the guest is written
    by the procedure. The checksum that the guest prints belongs to the text
    that it runs. The host compares it with the file that it offered, in
    the extraction (55-extract.py)."""
    guest.log(f"program offered, SHA-256 {expected_sha256}")
    guest.type(f"S=$(ftp -V -o - {URL})\n")
    time.sleep(3)
    offset = serial_size(guest)
    started = time.monotonic()
    guest.type("{ echo \"=== script $(print -r -- \"$S\" | sha256 -q)\"; "
               f"perl -e \"$S\" {label}{extra}; echo '=== finished'; "
               "} >/dev/cua00 2>&1\n")
    wait_after(guest, offset, "=== finished", MEASURE_WAIT)
    seconds = time.monotonic() - started
    guest.log(f"measurement {label} took {seconds:.0f} s")
    return seconds


def note_session(run, lines):
    """Add lines about timing to session.txt of the run."""
    with open(os.path.join(run, "session.txt"), "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def run_patchfiles(guest, measure_sha256):
    """WP-6: let the guest verify and measure the members of the installed
    patches. The script is retrieved like the measuring program; the guest
    prints its checksum before it runs it. Returns the seconds."""
    script = offer("patchfiles.sh", "validation/vt-027/patchfiles.sh")
    guest.log(f"patch script offered, SHA-256 {script}")
    note_session(guest.run, [f"patchfiles-script\t{script}"])
    guest.type(f"S=$(ftp -V -o - {URL}); export S\n")
    time.sleep(3)
    guest.type(f"P=$(ftp -V -o - {URL.replace('measure.pl', 'patchfiles.sh')})\n")
    time.sleep(3)
    offset = serial_size(guest)
    started = time.monotonic()
    guest.type("{ echo \"=== patchfiles script $(print -r -- \"$P\" | sha256 -q)\"; "
               "ksh -c \"$P\"; } >/dev/cua00 2>&1\n")
    wait_after(guest, offset, "=== patch files done", MEASURE_WAIT)
    seconds = time.monotonic() - started
    guest.log(f"patch files took {seconds:.0f} s")
    return seconds
