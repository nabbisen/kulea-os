#!/usr/bin/env python3
"""VT-017: a development build of the prototype with cargo, in the scratch guest.

usage: python3 -I -B validation/vt-017/25-dev.py MODE      (MODE: check, test, trial, x, inspect)

Runs guest-dev.sh in the guest vt017-d, a copy of the build host (made with
10-guest.py --make vt017-d, an image on vt017-b) whose disk keeps what a run
writes, so that a build after a change of the source compiles the changed
crate only. These builds find the errors of the source. They are not row B-2
and no row runs on this guest. The files of source/ are delivered as a tar
archive; the crates are those of the lock file (evidence/crates.txt). The
output of the guest is in the run (runs/vt017-d-dev-N/serial.log) and is
written to evidence/dev-MODE.txt without the control characters of the
terminal.

Wait: a run ends at the latest 7200 s after the start of the program (time of
the rig, which does not count a pause of the guard).
"""

import io
import os
import re
import sys
import tarfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import rig  # noqa: E402  (procedure file of the rig, imported unchanged)

NAME = "vt017-d"
ROOT_PASSWORD = "rig-root-password"
STORE = os.path.join(rig.WORK, "distfiles", "cargo")
OFFER = os.path.join(rig.WORK, "served", "vt-017", "crates")
LIMIT = 7200
MODES = ("check", "test", "trial", "x", "inspect")
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def lock_crates():
    """name, version, SHA-256 base64 of each crate of evidence/crates.txt."""
    rows = []
    with open(os.path.join(HERE, "evidence", "crates.txt"), encoding="ascii") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) == 6 and parts[2].isdigit():
                rows.append((parts[0], parts[1], parts[3]))
    return rows


def source_tar():
    out = io.BytesIO()
    root = os.path.join(HERE, "source")
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for top, dirs, names in os.walk(root):
            dirs.sort()
            for n in sorted(names):
                full = os.path.join(top, n)
                rel = os.path.relpath(full, root)
                with open(full, "rb") as f:
                    data = f.read()
                info = tarfile.TarInfo(rel)
                info.size, info.mode, info.mtime = len(data), 0o644, 0
                tar.addfile(info, io.BytesIO(data))
    return out.getvalue()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in MODES:
        rig.fail("usage: 25-dev.py " + "|".join(MODES))
    mode = sys.argv[1]
    rows = lock_crates()
    os.makedirs(OFFER, mode=0o700, exist_ok=True)
    for n, v, _ in rows:
        target = os.path.join(OFFER, f"{n}-{v}.tar.gz")
        if os.path.exists(target):
            os.unlink(target)
        os.link(os.path.join(STORE, f"{n}-{v}.tar.gz"), target)
    runs = os.path.join(rig.WORK, "runs")
    number = len([r for r in os.listdir(runs) if r.startswith(NAME + "-dev-")]) + 1
    run = os.path.join(runs, f"{NAME}-dev-{number}")
    os.makedirs(run, mode=0o700)
    with open(os.path.join(run, "source.tar"), "wb") as f:
        f.write(source_tar())
    with open(os.path.join(run, "crates.txt"), "w", encoding="ascii") as f:
        for n, v, s in rows:
            f.write(f"{n} {v} {s}\n")
    with open(os.path.join(run, "mode"), "w", encoding="ascii") as f:
        f.write(mode + "\n")
    result = {}

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        rig.deliver(g, os.path.join(run, "mode"), "dev-mode", "/tmp/rig-mode")
        rig.deliver(g, os.path.join(run, "source.tar"), "source.tar", "/tmp/rig-source.tar")
        rig.deliver(g, os.path.join(run, "crates.txt"), "crates.txt", "/tmp/rig-crates.txt")
        result["status"] = rig.run_file(g, os.path.join(HERE, "guest-dev.sh"), LIMIT)
        g.power_down()

    guest = rig.Guest(run, os.path.join(rig.WORK, "guests", NAME + ".qcow2"), [])
    if not rig.operate(guest, steps):
        return 1
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = CONTROL.sub("", ESCAPE.sub("", f.read().replace("\r", "")))
    part = text[text.rindex("=== guest-dev begin"):]
    lines = [f"A development build of the prototype, mode {mode} (VT-017)", "",
             f"Run {os.path.basename(run)}; guest-dev.sh ended with status {result['status']}", ""]
    lines += ["  | " + l for l in part.split("\n") if l.strip()]
    path = os.path.join(HERE, "evidence", f"dev-{mode}.txt")
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print(f"guest-dev.sh ended with status {result['status']}; written: {path}")
    return 0 if result["status"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
