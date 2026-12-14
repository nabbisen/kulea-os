#!/usr/bin/env python3
"""VT-032, H-003-01: vmd(8) in a guest of the build host.

usage: python3 validation/vt-032/98-vmd.py --make NAME
       python3 validation/vt-032/98-vmd.py NAME STAGE
       python3 validation/vt-032/98-vmd.py --evidence NAME STAGE

  NAME   the outer guest: vt032-build itself, or a guest made from it by
         "make" (an image on vt032-build.qcow2 as its base)
  STAGE  probe, prepare, install, info, ... (guest-vmd.sh)

--make makes the outer guest NAME: an image on the base vt032-build.qcow2, a
copy of its variable store, and a second disk of 40 GB for the files of the
inner guests. It records the state.

The outer guest is started with the options "nested" and, for a guest with a
second disk, "second-disk". A stage that changes the guest is run without
"snapshot" and records the disk state afterwards (guests/NAME.state); every
other stage starts from the recorded state with "snapshot", and the checksum
of the state must be the same before and after the run. vt032-build.qcow2,
the base, is compared with its recorded checksum before and after every run.

The service of the rig offers the file of the stage. The host does not name
its virtualization extension or its paging feature anywhere: evidence files
are written by withhold(), which replaces every line that names one, the mode
that vmm(4) reports, or a line of processor features by a marker.
"""

import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import time

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"     # test account, as in install.conf
STAGES = ("probe", "prepare", "install", "info", "debug", "firmware", "netcut", "control",
          "shutdown", "memory", "disks", "derived", "xsets", "build")
PERSIST = ("prepare", "install", "xsets")         # stages that change the guest
# The limit of each stage in seconds of the rig clock (review 2.6 and 3, item 3;
# stated before the runs). A stage that passes its limit is stopped by the rig,
# the recorded disk state is put back, and the row is "Not determined" with what
# was seen. The guest script has its own, shorter limits for each wait.
LIMITS = {"probe": 600, "prepare": 1800, "install": 2400, "info": 900, "debug": 600,
          "firmware": 900, "netcut": 900, "control": 900, "shutdown": 900,
          "memory": 900, "disks": 900, "derived": 1500, "xsets": 900, "build": 5400}
# Stages whose evidence includes what the serial port shows after the end line
# (the outer guest shuts down while an inner guest runs).
AFTER_END = ("shutdown",)
GUESTS = os.path.join(rig.WORK, "guests")
BASE = "vt032-build"
RELEASE = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD", "8.0")
FIRMWARE = os.path.join(rig.WORK, "mirror", "firmware.openbsd.org", "firmware", "8.0")
SERVED = os.path.join(rig.WORK, "served")
KEY = os.path.join(rig.WORK, "keys", "openbsd-80-base.pub")
PORT = os.path.join(rig.HERE, "testport", "vt032probe")
SMALL = ("vmd-vm.conf", "vmd-httpd.conf", "vmd-install.conf", "vmd-job.sh",
         "vmd-rc.local", "vmd-pf.conf")
ARCH_FILES = ("bsd", "bsd.mp", "bsd.rd", "base80.tgz", "comp80.tgz", "man80.tgz", "BUILDINFO", "SHA256.sig")
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
STEP = re.compile(rb"RIGSTEP ([a-z0-9-]{1,40}) ([0-9]{1,12})")
END = re.compile(rb"=== guest-vmd end ([0-9]{1,3})")
MARKER = "[a value of the processor was withheld]"
# What may not be published (H-003-01, WP-7; review 2.4, F-1 and F-2: a name
# inside an identifier, and the fingerprint of a key). "Named side by side" is allowed
# in the text of the record and of the procedure files, not in evidence.
WITHHELD = re.compile(
    r"(?<![A-Za-z])(vmx|svm|ept|npt|rvi|vt-x|amd-v)(?![A-Za-z])"
    r"|nested paging|extended page|rapid virtuali[sz]ation|hardware-assisted"
    r"|\bMHz\b|\bGHz\b|^[\s|]*cpu\d+\s*:|vmm0 at"
    r"|SHA256:[A-Za-z0-9+/]{20,}",
    re.IGNORECASE)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def withhold(line):
    """Replace a line that would show the processor of the host."""
    return MARKER if WITHHELD.search(line) else line


def state_files(name):
    names = [name + ".qcow2", name + ".vars.fd"]
    if os.path.exists(os.path.join(GUESTS, name + "-second.qcow2")):
        names.append(name + "-second.qcow2")
    return names


def record(name):
    lines = [f"recorded {n} {sha256(os.path.join(GUESTS, n))}" for n in state_files(name)]
    with open(os.path.join(GUESTS, name + ".state"), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def backup_dir(name):
    return os.path.join(GUESTS, name + ".backup")


def save_state(name):
    """A stage that changes the guest starts from a copy of its recorded state,
    which is put back when the stage fails."""
    import shutil
    shutil.rmtree(backup_dir(name), ignore_errors=True)
    os.makedirs(backup_dir(name), mode=0o700)
    for n in state_files(name):
        subprocess.run(["cp", "--sparse=always", os.path.join(GUESTS, n), os.path.join(backup_dir(name), n)],
                       check=True)


def restore_state(name):
    import shutil
    for n in state_files(name):
        subprocess.run(["cp", "--sparse=always", os.path.join(backup_dir(name), n), os.path.join(GUESTS, n)],
                       check=True)
    shutil.rmtree(backup_dir(name))
    return check_state(name)


def check_state(name):
    with open(os.path.join(GUESTS, name + ".state"), encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    found = [f"recorded {n} {sha256(os.path.join(GUESTS, n))}" for n in state_files(name)]
    if found != recorded:
        rig.fail(f"the disk state of {name} is not the recorded one")
    return found


def check_base():
    """vt032-build.qcow2 is the base of every outer guest and must not change."""
    state = os.path.join(GUESTS, BASE + ".state")
    with open(state, encoding="ascii") as f:
        for line in f.read().split("\n"):
            parts = line.split(" ")
            if len(parts) == 3 and parts[1] == BASE + ".qcow2":
                found = sha256(os.path.join(GUESTS, parts[1]))
                if found != parts[2]:
                    rig.fail("the image vt032-build.qcow2 has changed")
                return f"base {parts[1]} {found}"
    rig.fail("no recorded checksum of the base")


def link(source, target):
    os.makedirs(os.path.dirname(target), mode=0o700, exist_ok=True)
    if os.path.exists(target):
        os.remove(target)
    os.link(source, target)


def offer_files(stage):
    """What the service of the rig offers for the stage; the checks of the host."""
    lines = []
    if stage == "xsets":
        # xbase holds /usr/X11R6/man/mandoc.db, which the framework of the ports
        # checks (bsd.port.mk, line 135); xshare holds /usr/local/lib/X11/app-defaults,
        # which it checks too (line 2778). The installation of the inner guest did
        # not select the sets x*.
        directory = os.path.join(RELEASE, "amd64")
        names = ("xbase80.tgz", "xshare80.tgz")
        done = subprocess.run(["signify", "-C", "-p", os.path.abspath(KEY), "-x", "SHA256.sig", *names],
                              cwd=directory, capture_output=True, text=True)
        if done.returncode != 0:
            rig.fail("the sets x do not verify: " + done.stderr.strip())
        for n in names:
            link(os.path.join(directory, n), os.path.join(SERVED, "pub", "OpenBSD", "8.0", "amd64", n))
        lines.append("offered: xbase80.tgz and xshare80.tgz of the verified list")
    if stage == "prepare":
        for directory, names in ((os.path.join(RELEASE, "amd64"), [n for n in ARCH_FILES if n != "SHA256.sig"]),
                                 (RELEASE, ["ports.tar.gz"])):
            done = subprocess.run(["signify", "-C", "-p", os.path.abspath(KEY), "-x", "SHA256.sig", *names],
                                  cwd=directory, capture_output=True, text=True)
            if done.returncode != 0:
                rig.fail("the files of the local copy do not verify: " + done.stderr.strip())
        for n in ARCH_FILES:
            link(os.path.join(RELEASE, "amd64", n), os.path.join(SERVED, "pub", "OpenBSD", "8.0", "amd64", n))
        link(os.path.join(RELEASE, "SHA256.sig"), os.path.join(SERVED, "pub", "OpenBSD", "8.0", "SHA256.sig"))
        link(os.path.join(RELEASE, "ports.tar.gz"), os.path.join(SERVED, "pub", "OpenBSD", "8.0", "ports.tar.gz"))
        fw = sorted(n for n in os.listdir(FIRMWARE) if n.startswith("vmm-firmware-") and n.endswith(".tgz"))
        if len(fw) != 1:
            rig.fail("the local copy does not hold exactly one package vmm-firmware")
        for n in ("SHA256.sig", fw[0]):
            link(os.path.join(FIRMWARE, n), os.path.join(SERVED, "firmware", "8.0", n))
        done = subprocess.run([sys.executable, "-I", os.path.join(rig.HERE, "95-distfile.py")],
                              capture_output=True, text=True)
        if done.returncode != 0:
            sys.stderr.write(done.stdout + done.stderr)
            rig.fail("95-distfile.py failed")
        os.makedirs(os.path.join(SERVED, "vt-032"), mode=0o700, exist_ok=True)
        with open(os.path.join(SERVED, "vt-032", "probe.txt"), "w", encoding="ascii") as f:
            f.write("VT-032 probe file\n")
        port = os.path.join(rig.WORK, "runs", "vmd-port.tar")
        port_archive(port)
        rig.offer(port, "port.tar")
        rig.offer(os.path.join(rig.HERE, "guest-build.sh"))
        rig.offer(os.path.join(rig.HERE, "guest-ports.sh"))
        rig.offer_text("build-mode", "privsep\n")
        lines.append("offered: the verified files of the release, the firmware package, the test port")
    return lines


def port_archive(path):
    files = {}
    for top, _, names in os.walk(PORT):
        for n in names:
            full = os.path.join(top, n)
            with open(full, "rb") as f:
                files[os.path.relpath(full, PORT)] = f.read()
    with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT) as tar:
        for d in ("", "pkg"):
            info = tarfile.TarInfo("vt032probe" + (f"/{d}" if d else ""))
            info.type, info.mode, info.mtime = tarfile.DIRTYPE, 0o755, int(time.time())
            tar.addfile(info)
        for rel in sorted(files):
            info = tarfile.TarInfo(f"vt032probe/{rel}")
            info.size, info.mode, info.mtime = len(files[rel]), 0o644, int(time.time())
            tar.addfile(info, io.BytesIO(files[rel]))


def small_files(path):
    """The small procedure files of the stage and the name of the firmware package."""
    fw = sorted(n for n in os.listdir(FIRMWARE) if n.startswith("vmm-firmware-") and n.endswith(".tgz"))
    with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT) as tar:
        for n in SMALL:
            info = tar.gettarinfo(os.path.join(rig.HERE, n), n)
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            info.mode = 0o644
            with open(os.path.join(rig.HERE, n), "rb") as f:
                tar.addfile(info, f)
        data = (fw[0] + "\n").encode()
        info = tarfile.TarInfo("fw-name")
        info.size, info.mode, info.mtime = len(data), 0o644, int(time.time())
        tar.addfile(info, io.BytesIO(data))
    return path


def make(name):
    """The outer guest: an image on vt032-build.qcow2, and a second disk."""
    import shutil
    target = os.path.join(GUESTS, name + ".qcow2")
    if os.path.exists(target) or os.path.exists(os.path.join(GUESTS, name + ".state")):
        rig.fail(f"{name} exists already")
    check_base()
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-b", BASE + ".qcow2", "-F", "qcow2", target],
                   check=True)
    shutil.copyfile(os.path.join(GUESTS, BASE + ".vars.fd"), os.path.join(GUESTS, name + ".vars.fd"))
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", os.path.join(GUESTS, name + "-second.qcow2"), "40G"],
                   check=True)
    print("\n".join(record(name)))
    print(check_base())
    return 0


@rig.waits
def follow(guest, offset, timeout):
    """Wait for the end line; note each step line with the time of the rig."""
    path = os.path.join(guest.run, "serial.log")
    deadline = rig.CLOCK.now() + timeout
    pos, rest, seen = offset, b"", []
    while True:
        rig.CLOCK.poll(guest)
        if rig.CLOCK.now() >= deadline:
            raise rig.RigError(f"guest-vmd.sh did not end within {timeout} s")
        guest.check_running()
        with open(path, "rb") as f:
            f.seek(pos)
            data = f.read()
        pos += len(data)
        *lines, rest = (rest + data.replace(b"\r", b"")).split(b"\n")
        for line in lines:
            step = STEP.fullmatch(line)
            if step:
                seen.append((step.group(1).decode(), int(step.group(2)), rig.CLOCK.now(),
                             rig.CLOCK.pauses))
                guest.log(f"step {seen[-1][0]}")
            end = END.fullmatch(line)
            if end:
                return int(end.group(1)), seen
        time.sleep(rig.POLL)


def write_steps(run, seen):
    lines = ["step\tguest seconds\trig seconds\tpauses of the guard during the step"]
    for i, (name, guest_time, rig_time, pauses) in enumerate(seen[:-1]):
        nxt = seen[i + 1]
        lines.append(f"{name}\t{nxt[1] - guest_time}\t{nxt[2] - rig_time:.0f}\t"
                     f"{nxt[3] - pauses}")
    with open(os.path.join(run, "steps.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def runs_of(name, stage):
    prefix = f"{name}-vmd-{stage}-"
    found = [r for r in os.listdir(os.path.join(rig.WORK, "runs"))
             if r.startswith(prefix) and r[len(prefix):].isdigit()]
    return sorted(found, key=lambda r: int(r[len(prefix):]))


def evidence(name, stage):
    runs = runs_of(name, stage)
    if not runs:
        rig.fail(f"no run of {name} in stage {stage}")
    run = os.path.join(rig.WORK, "runs", runs[-1])
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = CONTROL.sub("", ESCAPE.sub("", f.read().replace("\r", "")))
    if "=== guest-vmd begin" not in text:
        rig.fail(f"no output of guest-vmd.sh in {run}")
    part = text[text.rindex("=== guest-vmd begin"):].split("\n")
    for i, line in enumerate(part):
        if line.startswith("=== guest-vmd end") and stage not in AFTER_END:
            part = part[:i + 1]
            break
    with open(os.path.join(run, "http.log"), encoding="utf-8") as f:
        requests = [line.split(" ", 1)[1] for line in f.read().split("\n") if line]
    with open(os.path.join(run, "offer.txt"), encoding="ascii") as f:
        offer = f.read().split("\n")[:-1]
    lines = [f"The outer guest, stage {stage} (VT-032, H-003-01)", "",
             f"Run {runs[-1]}: guest {name}.", "What the run checked:"]
    lines += ["  " + l for l in offer]
    steps = os.path.join(run, "steps.txt")
    if os.path.exists(steps):
        with open(steps, encoding="ascii") as f:
            lines += ["", "Durations of the steps in seconds (guest clock; rig clock without the",
                      "pauses of the guard; pauses). They are figures of the guest under the rig."]
            lines += ["  " + l for l in f.read().split("\n") if l]
    lines += ["", "Requests of the guest to the service of the rig (status, request):"]
    lines += ["  " + r for r in requests]
    lines += ["", "Output of guest-vmd.sh (lines that show the processor are withheld):"]
    lines += ["  | " + withhold(l) for l in part if l.strip()]
    rig.write_evidence(f"vmd-{stage}.txt", lines)
    return 0


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--evidence":
        return evidence(sys.argv[2], sys.argv[3])
    if len(sys.argv) == 3 and sys.argv[1] == "--make":
        return make(sys.argv[2])
    if len(sys.argv) != 3 or sys.argv[2] not in STAGES:
        rig.fail("usage: 98-vmd.py NAME " + "|".join(STAGES))
    name, stage = sys.argv[1], sys.argv[2]
    persist = stage in PERSIST
    number = len(runs_of(name, stage)) + 1
    run = os.path.join(rig.WORK, "runs", f"{name}-vmd-{stage}-{number}")
    os.makedirs(run, mode=0o700)
    offer = [check_base()]
    offer += [f"disk state before the run: {s}" for s in check_state(name)]
    if persist:
        save_state(name)
    with open(os.path.join(run, "mode"), "w", encoding="ascii") as f:
        f.write(stage + "\n")
    options = ["nested"] if persist else ["nested", "snapshot"]
    if os.path.exists(os.path.join(GUESTS, name + "-second.qcow2")):
        options.append("second-disk")
    offer += offer_files(stage)
    files = small_files(os.path.join(run, "files.tar"))

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        rig.deliver(g, os.path.join(run, "mode"), "vmd-mode", "/tmp/rig-mode")
        rig.deliver(g, files, "vmd-files.tar", "/tmp/rig-files.tar")
        stem = rig.deliver(g, os.path.join(rig.HERE, "guest-vmd.sh"))
        offset = rig.start_delivered(g, stem)
        status, seen = follow(g, offset, LIMITS[stage])
        g.log(f"guest-vmd.sh ended with status {status}")
        for line in write_steps(run, seen):
            g.log(line.replace("\t", "  "))
        g.power_down(600)
        if status != 0:
            raise rig.RigError(f"guest-vmd.sh ended with status {status}")

    ok = rig.operate(rig.Guest(run, os.path.join(GUESTS, name + ".qcow2"), options), steps)
    offer.append(check_base())
    if persist and ok:
        offer += [f"disk state after the run, recorded: {s}" for s in record(name)]
        import shutil
        shutil.rmtree(backup_dir(name))
    elif persist:
        offer += [f"the run failed; the recorded disk state is put back: {s}" for s in restore_state(name)]
    else:
        offer += [f"disk state after the run: {s}" for s in check_state(name)]
    with open(os.path.join(run, "offer.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(offer) + "\n")
    print("\n".join(offer))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
