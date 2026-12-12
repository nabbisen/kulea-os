#!/usr/bin/env python3
"""VT-032, step 3, WP-3 to WP-6: one build of the test port in the build host.

usage: python3 validation/vt-032/96-build.py NAME MODE
       python3 validation/vt-032/96-build.py --evidence NAME MODE

  NAME   the build host of 94-build-host.py; it is started with "snapshot"
         from its recorded disk state, which must be unchanged before and
         after the run (guests/NAME.state)
  MODE   privsep, changed, missing, noprivsep, defects, escape, strict,
         checklib, dpb, dpb2, or nomad (the trial of WP-10, item 4)
         (guest-build.sh)

What the service of the rig offers for the run:
  - vt-032/distfiles/vt032probe-1.0.tar.gz, made by 95-distfile.py, which
    fails when distinfo of the port differs. For "changed", one byte in
    the middle of the file is changed (XOR 1); for "missing", the file is
    removed. After the run, 95-distfile.py offers the right file again.
  - vt-032/probe.txt, the file of the retrievals of WP-4 and of the build.
  - The port as a tar archive; for "defects" also two variants, each with
    one defect: "libs" without the line WANTLIB, and "extra" with a stray
    file Makefile.orig in the port directory; for "checklib" the variant
    "libs"; for "dpb" and "dpb2" the variant "attempts", whose build repeats the
    attempts of the review of H-001-05, section 3.2 (ATTEMPTS).
  - For "strict", the rule set of the task, pf-strict.conf.
  - For "nomad", the files of the directory nomad/ as nomad.tar; the
    package nomad comes from the local copy of the packages.

The rig signs in as root, delivers the mode and the archives, and runs
guest-build.sh. While it waits for the end, it notes each line
"RIGSTEP NAME SECONDS" of the guest with the time of the rig, in which a
pause of the process group by the guard is not counted (rig.CLOCK), and
writes the durations to steps.txt of the run. The run is NAME-build-MODE-N.

With --evidence, evidence/build-MODE.txt is written from the last stored
run of that mode, without a guest. Terminal sequences and other control
characters are removed from the output of the guest.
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
MODES = ("privsep", "changed", "missing", "noprivsep", "defects", "escape", "strict",
         "checklib", "dpb", "dpb2", "nomad")
PORT = os.path.join(rig.HERE, "testport", "vt032probe")
SERVED = os.path.join(rig.WORK, "served", "vt-032")
DISTFILE = os.path.join(SERVED, "distfiles", "vt032probe-1.0.tar.gz")
PROBE = os.path.join(SERVED, "probe.txt")
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
STEP = re.compile(rb"RIGSTEP ([a-z-]{1,40}) ([0-9]{1,12})")
END = re.compile(rb"=== guest-build end ([0-9]{1,3})")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check_state(name):
    """The disk image and the variable store must be the recorded state."""
    guests = os.path.join(rig.WORK, "guests")
    with open(os.path.join(guests, name + ".state"), encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    found = [f"recorded {n} {sha256(os.path.join(guests, n))}"
             for n in (name + ".qcow2", name + ".vars.fd")]
    if found != recorded:
        rig.fail(f"the disk state of {name} is not the recorded one")
    return found


def offer_distfile(mode):
    done = subprocess.run([sys.executable, "-I", os.path.join(rig.HERE, "95-distfile.py")],
                          capture_output=True, text=True)
    if done.returncode != 0:
        sys.stderr.write(done.stdout + done.stderr)
        rig.fail("95-distfile.py failed; nothing is offered")
    if mode == "changed":
        with open(DISTFILE, "rb") as f:
            data = bytearray(f.read())
        at = len(data) // 2
        data[at] ^= 1
        with open(DISTFILE, "wb") as f:
            f.write(data)
        return f"distribution file with byte {at} of {len(data)} changed (XOR 1)"
    if mode == "missing":
        os.remove(DISTFILE)
        return "no distribution file"
    return "the distribution file of 95-distfile.py"


def port_archive(path, change=None):
    """A tar archive of the port directory as vt032probe/. change(files)
    may change the dictionary of file names and contents."""
    files = {}
    for top, _, names in os.walk(PORT):
        for n in names:
            full = os.path.join(top, n)
            with open(full, "rb") as f:
                files[os.path.relpath(full, PORT)] = f.read()
    if change:
        change(files)
    with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT) as tar:
        for d in ("", "pkg"):
            info = tarfile.TarInfo("vt032probe" + (f"/{d}" if d else ""))
            info.type, info.mode, info.mtime = tarfile.DIRTYPE, 0o755, int(time.time())
            tar.addfile(info)
        for rel in sorted(files):
            info = tarfile.TarInfo(f"vt032probe/{rel}")
            info.size, info.mode, info.mtime = len(files[rel]), 0o644, int(time.time())
            tar.addfile(info, io.BytesIO(files[rel]))
    return path


def without_wantlib(files):
    lines = files["Makefile"].split(b"\n")
    kept = [l for l in lines if not l.startswith(b"WANTLIB")]
    if len(kept) != len(lines) - 1:
        rig.fail("the port has not exactly one line WANTLIB")
    files["Makefile"] = b"\n".join(kept)


def with_stray_file(files):
    files["Makefile.orig"] = files["Makefile"]

ATTEMPTS = b"""
# VT-032, step 3: the attempts of the review of H-001-05, section 3.2, made
# by the build itself, for the run "dpb" (WP-8, item 2). Variant of the
# test port; never committed as the port. Every attempt records its own
# status, and the recipe ends with status 0 (the second run of "dpb2": make
# runs the lines with a shell that ends on the first error, which ended the
# first run at its first attempt).
post-build:
	@echo "VT032ATTEMPT account: $$(id -un), uid $$(id -u)"
	@echo "VT032ATTEMPT mounts:"; mount | sed 's/^/VT032ATTEMPT   /'
	@ls -l /sbin/ping /sbin/ping6 /usr/sbin/traceroute /usr/sbin/traceroute6 \\
	    /usr/sbin/smtpctl 2>&1 | sed 's/^/VT032ATTEMPT   /'
	@for a in "ftp -V -w 10 -o /dev/null http://10.0.2.100/vt-032/probe.txt" \\
	    "nc -z -v -w 3 10.0.2.100 80" "ping -n -c 1 -w 3 10.0.2.100" \\
	    "ping -n -c 1 -w 3 10.0.2.2" "traceroute -n -q 1 -w 2 -m 1 10.0.2.100" \\
	    "ping6 -n -c 1 -w 3 fe80::2%vio0" "ping6 -n -c 1 -w 3 ff02::1%vio0" \\
	    "traceroute6 -n -q 1 -w 2 -m 1 fe80::2%vio0" "host -W 3 vt032-probe.invalid" \\
	    "nc -z -v -w 3 127.0.0.1 25" "lpq"; do \\
		out=$$($$a 2>&1) && st=0 || st=$$?; \\
		echo "VT032ATTEMPT $$a: status $$st"; \\
		echo "$$out" | sed 's/^/VT032ATTEMPT   > /'; \\
	done
	@out=$$(printf 'Subject: VT-032 probe\\n\\nwritten in the build\\n' | \\
	    sendmail 'probe@[10.0.2.100]' 2>&1) && st=0 || st=$$?; \\
	    echo "VT032ATTEMPT mail to probe@[10.0.2.100]: status $$st"; \\
	    echo "$$out" | sed 's/^/VT032ATTEMPT   > /'
	@exit 0

"""


def with_attempts(files):
    if files["Makefile"].count(b".include <bsd.port.mk>") != 1:
        rig.fail("the port has not exactly one .include <bsd.port.mk>")
    files["Makefile"] = files["Makefile"].replace(b".include <bsd.port.mk>",
                                                  ATTEMPTS.lstrip(b"\n") + b".include <bsd.port.mk>")


@rig.waits
def follow(guest, offset, timeout):
    """Wait for the end line; note each step line with the time of the rig."""
    path = os.path.join(guest.run, "serial.log")
    deadline = rig.CLOCK.now() + timeout
    pos, rest, seen = offset, b"", []
    while True:
        rig.CLOCK.poll(guest)
        if rig.CLOCK.now() >= deadline:
            raise rig.RigError(f"guest-build.sh did not end within {timeout} s")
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


def runs_of(name, mode):
    prefix = f"{name}-build-{mode}-"
    found = [r for r in os.listdir(os.path.join(rig.WORK, "runs"))
             if r.startswith(prefix) and r[len(prefix):].isdigit()]
    return sorted(found, key=lambda r: int(r[len(prefix):]))


def evidence(name, mode):
    runs = runs_of(name, mode)
    if not runs:
        rig.fail(f"no run of {name} in mode {mode}")
    run = os.path.join(rig.WORK, "runs", runs[-1])
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        # Terminal sequences of the progress displays of the package tools
        # and other control characters are removed (as 70-evidence.py does).
        text = CONTROL.sub("", ESCAPE.sub("", f.read().replace("\r", "")))
    if "=== guest-build begin" not in text:
        rig.fail(f"no output of guest-build.sh in {run}")
    part = text[text.rindex("=== guest-build begin"):].split("\n")
    for i, line in enumerate(part):
        if line.startswith("=== guest-build end"):
            part = part[:i + 1]
            break
    with open(os.path.join(run, "http.log"), encoding="utf-8") as f:
        requests = [line.split(" ", 1)[1] for line in f.read().split("\n") if line]
    with open(os.path.join(run, "offer.txt"), encoding="ascii") as f:
        offer = f.read().split("\n")[:-1]
    lines = [f"A build of the test port, mode {mode} (VT-032, step 3)", "",
             f"Run {runs[-1]}: guest {name}, started with snapshot from its recorded disk state.",
             "What the run offered and checked:"] + ["  " + l for l in offer]
    steps = os.path.join(run, "steps.txt")
    if os.path.exists(steps):
        with open(steps, encoding="ascii") as f:
            lines += ["", "Durations of the steps in seconds: from the line RIGSTEP of the step to the",
                      "line of the next one. Guest: the clock of the guest. Rig: the time of the rig,",
                      "noted when the rig read the line (every second), without the pauses of the guard."]
            lines += ["  " + l for l in f.read().split("\n") if l]
    lines += ["", "Requests of the guest to the service of the rig (status, request):"]
    lines += ["  " + r for r in requests]
    lines += ["", "Output of guest-build.sh:"] + ["  | " + l for l in part if l.strip()]
    rig.write_evidence(f"build-{mode}.txt", lines)
    return 0


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--evidence":
        return evidence(sys.argv[2], sys.argv[3])
    if len(sys.argv) != 3 or sys.argv[2] not in MODES:
        rig.fail("usage: 96-build.py NAME " + "|".join(MODES))
    name, mode = sys.argv[1], sys.argv[2]
    state = check_state(name)
    number = len(runs_of(name, mode)) + 1
    run = os.path.join(rig.WORK, "runs", f"{name}-build-{mode}-{number}")
    os.makedirs(run, mode=0o700)
    offer = [f"disk state before the run: {s}" for s in state]
    try:
        offer.append("offered: " + offer_distfile(mode))
        os.makedirs(SERVED, mode=0o700, exist_ok=True)
        with open(PROBE, "w", encoding="ascii") as f:
            f.write("VT-032 probe file\n")
        archives = [("port.tar", None)]
        if mode == "defects":
            archives += [("port-libs.tar", without_wantlib), ("port-extra.tar", with_stray_file)]
        if mode == "checklib":
            archives += [("port-libs.tar", without_wantlib)]
        if mode in ("dpb", "dpb2"):
            archives += [("port-attempts.tar", with_attempts)]
        for file, change in archives:
            port_archive(os.path.join(run, file), change)
        if mode == "nomad":
            with tarfile.open(os.path.join(run, "nomad.tar"), "w",
                              format=tarfile.USTAR_FORMAT) as tar:
                for n in sorted(os.listdir(os.path.join(rig.HERE, "nomad"))):
                    info = tar.gettarinfo(os.path.join(rig.HERE, "nomad", n), n)
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mode = 0o644
                    with open(os.path.join(rig.HERE, "nomad", n), "rb") as f:
                        tar.addfile(info, f)
            archives.append(("nomad.tar", None))
        with open(os.path.join(run, "mode"), "w", encoding="ascii") as f:
            f.write(mode + "\n")

        def steps(g):
            g.wait_still(20, 900, "login prompt")
            rig.sign_in(g, "root", ROOT_PASSWORD)
            rig.deliver(g, os.path.join(run, "mode"), "build-mode", "/tmp/rig-mode")
            for file, _ in archives:
                rig.deliver(g, os.path.join(run, file), file, "/tmp/rig-" + file)
            if mode == "strict":
                rig.deliver(g, os.path.join(rig.HERE, "pf-strict.conf"), "pf-strict.conf",
                            "/tmp/rig-pf-strict.conf")
            stem = rig.deliver(g, os.path.join(rig.HERE, "guest-build.sh"))
            offset = rig.start_delivered(g, stem)
            status, seen = follow(g, offset, 10800 if mode in ("dpb", "dpb2") else 5400)
            g.log(f"guest-build.sh ended with status {status}")
            for line in write_steps(run, seen):
                g.log(line.replace("\t", "  "))
            g.power_down(600)

        ok = rig.operate(rig.Guest(run, os.path.join(rig.WORK, "guests", name + ".qcow2"),
                                   ["snapshot"]), steps)
    finally:
        offer_distfile("privsep")
    offer += [f"disk state after the run: {s}" for s in check_state(name)]
    with open(os.path.join(run, "offer.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(offer) + "\n")
    print("\n".join(offer))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
