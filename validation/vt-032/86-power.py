#!/usr/bin/env python3
"""VT-032, step 2, WP-8: removal of power at a chosen step.

usage: python3 validation/vt-032/86-power.py NAME WAY [REPETITIONS]

  NAME         a guest with the text console (guests/NAME.qcow2). Its disk
               image is not written: each repetition runs on a new overlay
               image in the directory of the run (qemu-img create -b), with
               a copy of the variable store, so that the disk state survives
               the removal of power and each repetition starts from the
               recorded disk state.
  WAY          start   control: no removal of power. The rig keeps the frames
                       from the start of QEMU to the login prompt, so that
                       the messages that come from the recorded disk state
                       itself are known, and runs the check
               kill    end the QEMU process with SIGKILL, then start QEMU
                       again on the same overlay (a second run directory,
                       RUN-restart)
               reset   system_reset over QMP; the same QEMU process starts
                       the guest again
               kill-writethrough
                       as kill, with the target disk in the mode
                       "writethrough" of 30-guest.sh in both starts
               kill-raw
                       as kill, on a raw copy of the recorded disk image
                       instead of an overlay (qemu-img convert, sparse;
                       option "raw" of 30-guest.sh). The copy is deleted
                       after the repetition. Review of H-001-04, 12.3.
  REPETITIONS  3 by default

The chosen step is a line of the serial port: guest-power.sh prints
"RIGSTEP N written" after it has written chunk N of its file and before the
next write, and the rig removes power when it reads "RIGSTEP 8 written".

The kernel and /etc/rc report the check of the filesystems on the display,
not on the serial port (record, O-46), and the lines can scroll away before
the login prompt. So from the removal of power to the login prompt, the rig
stores every display that differs from the one before, once a second, as
frames/NNN.png in the directory of the run. These frames are looked at by a
person; the program does not read them. guest-power.sh adds a line to
/etc/rc.local of the copy that prints "RIGRC rc.local" on the serial port.
Only when a restart prints it does the rig wait for the login prompt, sign
in as root, and run guest-power-check.sh, which compares the file with what
was written. When the display stays unchanged for STILL seconds without the
line, the start has stopped before the end of /etc/rc, for example in the
single-user shell after a failed check of the filesystems: the rig captures
the display (stopped.png), types nothing, and ends QEMU.

Appends to power.log in the work area, and writes evidence/power.txt from
all runs of both ways found in the work area.
"""

import os
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
STEP = 8
WAYS = ("start", "kill", "reset", "kill-writethrough", "kill-raw")
FIRST_KILL = 12     # kill 1 to 9 and reset 1 to 6 ran with earlier forms of
FIRST_RESET = 7     # guest-power.sh and guest-power-check.sh; kill 10 and 11 failed
                    # by a fault of rig.py (record, O-46)
RC_SIGNAL = r"^RIGRC rc\.local$"
STILL = 60          # seconds of an unchanged display without the signal


class Recording(rig.Guest):
    """A guest whose display is stored as a frame each time it changes,
    while `frames` is True."""
    frames = False
    count = 0
    last = None

    def display_hash(self):
        digest = super().display_hash()
        if self.frames and digest != self.last:
            self.count += 1
            os.makedirs(os.path.join(self.run, "frames"), exist_ok=True)
            path = os.path.abspath(os.path.join(self.run, "frames", f"{self.count:03}.png"))
            self.command("screendump", filename=path, format="png")
        self.last = digest
        return digest


def new_run(name, way):
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-power-{way}-{number}")
        if not os.path.exists(run) and not os.path.exists(run + "-restart"):
            return run
    rig.fail("too many runs")


def raw_copy(name, run):
    """A sparse raw copy of the disk image of NAME, and a copy of its
    variable store, in the directory of the run."""
    base = os.path.join(rig.WORK, "guests", name + ".qcow2")
    os.makedirs(run, mode=0o700)
    disk = os.path.join(run, "disk.raw")
    subprocess.run(["qemu-img", "convert", "-q", "-f", "qcow2", "-O", "raw", base, disk],
                   check=True)
    # 30-guest.sh takes the variable store from the name of the image
    shutil.copyfile(os.path.join(rig.WORK, "guests", name + ".vars.fd"),
                    os.path.join(run, "disk.raw.vars.fd"))
    return disk


def overlay(name, run):
    """A new overlay image on the disk image of NAME, and a copy of its
    variable store, in the directory of the run."""
    base = os.path.abspath(os.path.join(rig.WORK, "guests", name + ".qcow2"))
    os.makedirs(run, mode=0o700)
    disk = os.path.join(run, "disk.qcow2")
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", "qcow2",
                    "-b", base, disk], check=True)
    shutil.copyfile(os.path.join(rig.WORK, "guests", name + ".vars.fd"),
                    os.path.join(run, "disk.vars.fd"))
    return disk


@rig.waits
def wait_rc(g, offset, timeout=900):
    """Wait for the signal of /etc/rc.local. Return False when the display
    has not changed for STILL seconds without it."""
    regex = re.compile(RC_SIGNAL.encode(), re.M)
    path = os.path.join(g.run, "serial.log")
    deadline = rig.CLOCK.now() + timeout
    last, since = g.display_hash(), rig.CLOCK.now()
    while rig.CLOCK.now() < deadline:
        g.check_running()
        with open(path, "rb") as f:
            f.seek(offset)
            if regex.search(f.read().replace(b"\r", b"")):
                return True
        time.sleep(rig.POLL)
        now = g.display_hash()
        if rig.CLOCK.poll(g) or now != last:
            last, since = now, rig.CLOCK.now()
        elif rig.CLOCK.now() - since >= STILL:
            return False
    raise rig.RigError(f"display still changing after {timeout} s without the signal")


def check(g, offset=None):
    """After the start: keep the frames until the login prompt, sign in, and
    run the check. With an offset, sign in only after the signal of
    /etc/rc.local on the serial port after that offset."""
    g.frames = True
    if offset is not None and not wait_rc(g, offset):
        g.frames = False
        g.log(f"frames stored: {g.count}; no signal of /etc/rc.local, and the display "
              f"unchanged for {STILL} s: the start stopped, nothing is typed")
        g.capture("stopped.png")
        g.quit()
        return "start stopped"
    g.wait_still(20, 900, "login prompt after the restart")
    g.frames = False
    g.log(f"frames stored from the removal of power to the login prompt: {g.count}")
    rig.sign_in(g, "root", ROOT_PASSWORD)
    status = rig.run_file(g, os.path.join(rig.HERE, "guest-power-check.sh"), 300)
    g.power_down()
    return status


def one(name, way):
    run = new_run(name, way)
    if way == "kill-raw":
        disk = raw_copy(name, run)
        try:
            return run_ways(name, way, run, disk, ["raw"])
        finally:
            os.unlink(disk)
    disk = overlay(name, run)
    options = ["writethrough"] if way == "kill-writethrough" else []
    return run_ways(name, way, run, disk, options)


def run_ways(name, way, run, disk, options):
    result = {"run": os.path.basename(run)}

    def first(g):
        if way == "start":
            result["check"] = check(g)
            return
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        stem = rig.deliver(g, os.path.join(rig.HERE, "guest-power.sh"))
        offset = rig.serial_offset(g)
        rig.start_delivered(g, stem)
        rig.wait_serial_match(g, offset, rf"^RIGSTEP {STEP} written$", 300)
        if way.startswith("kill"):
            g.process.kill()
            g.process.wait()
            g.ended = True
            g.log(f"step {STEP} seen: power removed, QEMU ended with SIGKILL")
        else:
            offset = rig.serial_offset(g)
            g.command("system_reset")
            g.log(f"step {STEP} seen: power removed, system_reset")
            result["check"] = check(g, offset)

    if not rig.operate(Recording(run, disk, options), first):
        result["failed"] = "first start"
        return result
    if way.startswith("kill") and "failed" not in result:
        def restart(g):
            result["check"] = check(g, 0)
        if not rig.operate(Recording(run + "-restart", disk, options), restart):
            result["failed"] = "restart"
    return result


def serial(run):
    path = os.path.join(rig.WORK, "runs", run, "serial.log")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().replace("\r", "")


def describe(run, way):
    """The lines of the evidence for one stored repetition."""
    first = serial(run)
    after = serial(run + "-restart") if way.startswith("kill") else first
    if way == "start":
        cut = first.find("=== guest-power-check begin")
        after = first[cut:] if cut >= 0 else ""
    if way == "reset":
        cut = first.find(f"RIGSTEP {STEP} written")
        after = first[cut:] if cut >= 0 else ""
    steps = re.findall(r"^RIGSTEP ([0-9]+)", first, re.M)
    out = [f"{run}: last step printed before the removal: {steps[-1] if steps else 'none'}"
           if way != "start" else f"{run}: no removal of power"]
    restart = run + "-restart" if way.startswith("kill") else run
    frames = os.path.join(rig.WORK, "runs", restart, "frames")
    count = len(os.listdir(frames)) if os.path.isdir(frames) else 0
    out.append(f"  frames of the display from the {'start' if way == 'start' else 'removal'} "
               f"to the login prompt: {count} "
               f"(runs/{restart}/frames, work area; the check of the filesystems is "
               f"transcribed in power-display.txt)")
    size = re.search(r"^RIGSIZE (\S+)$", after, re.M)
    chunks = re.findall(r"^RIGCHUNK ([0-9]+) (\S+)$", after, re.M)
    out.append(f"  file after the restart: size {size.group(1) if size else 'not reported'}")
    if chunks:
        groups = []
        for number, state in chunks:
            if groups and groups[-1][2] == state:
                groups[-1][1] = number
            else:
                groups.append([number, number, state])
        out.append("  chunks: " + ", ".join(
            f"{a}-{b} {s}" if a != b else f"{a} {s}" for a, b, s in groups))
    tail = re.search(r"in the part after the last complete chunk\n\s*([0-9]+)", after)
    if tail:
        out.append(f"  bytes other than zero after the last complete chunk: {tail.group(1)}")
    end = re.search(r"^=== guest-power-check end ([0-9]+)$", after, re.M)
    signal = re.search(RC_SIGNAL, after, re.M) if way != "start" else None
    if way != "start":
        out.append("  signal of /etc/rc.local after the removal: "
                   + ("yes" if signal else "no; the start stopped (stopped.png, work area)"))
    out.append("  check: " + (f"ended with status {end.group(1)}" if end else "not run"))
    fs = re.search(r"^--- messages of the kernel about the filesystems\n(.*?)^--- ", after,
                   re.M | re.S)
    if fs:
        out.append("  messages of the kernel about the filesystems after the restart:")
        out += ["    | " + line for line in fs.group(1).rstrip("\n").split("\n") if line]
    return out


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[2] not in WAYS:
        rig.fail("usage: 86-power.py NAME start|kill|reset [REPETITIONS]")
    name, way = sys.argv[1], sys.argv[2]
    count = int(sys.argv[3]) if len(sys.argv) == 4 else 3
    if not os.path.isfile(os.path.join(rig.WORK, "guests", name + ".qcow2")):
        rig.fail(f"no guest {name}")
    for _ in range(count):
        result = one(name, way)
        with open(os.path.join(rig.WORK, "power.log"), "a", encoding="utf-8") as f:
            f.write(f"{result}\n")
        print(result)

    lines = ["Removal of power at a chosen step (VT-032, step 2, WP-8)", "",
             f"Guest {name}; each repetition on a new overlay image of its recorded disk state.",
             f"Chosen step: the line \"RIGSTEP {STEP} written\" of guest-power.sh. The program wrote",
             "chunks of 1 MiB, one each second, and called sync(8) after chunk 4.",
             f"Runs {name}-power-kill-1 to -{FIRST_KILL - 1} and -reset-1 to -{FIRST_RESET - 1} "
             "are not listed: earlier forms of the",
             "programs wrote no data or wrote it to /var/tmp, and kill-10 and -11 failed by a",
             "fault of the rig (record, O-46).",
             "start: control, no removal of power; frames from the start of QEMU.",
             "kill: QEMU ended with SIGKILL, then started again (run RUN-restart).",
             "reset: system_reset over QMP; the same QEMU process started the guest again.",
             "kill-writethrough: as kill, with the target disk in the mode writethrough.",
             "kill-raw: as kill, on a raw copy of the recorded disk image (deleted after the run).", ""]
    runs = sorted(os.listdir(os.path.join(rig.WORK, "runs")))
    first_run = {"start": 1, "kill": FIRST_KILL, "reset": FIRST_RESET, "kill-writethrough": 1,
                 "kill-raw": 1}
    for w in WAYS:
        lines.append(f"Way: {w}")
        for run in runs:
            found = re.fullmatch(rf"{re.escape(name)}-power-{w}-([0-9]+)", run)
            if found and int(found.group(1)) >= first_run[w]:
                lines += describe(run, w)
        lines.append("")
    rig.write_evidence("power.txt", lines[:-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
