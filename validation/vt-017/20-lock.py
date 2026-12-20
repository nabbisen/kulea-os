#!/usr/bin/env python3
"""VT-017, WP-1: the lock file of the prototype, made in the build host.

usage: python3 -I -B validation/vt-017/20-lock.py [vt017-b]

Offers the archives of the candidate crates (evidence/crates-candidates.txt,
made by 10-crates.py) to the guest through the service of the rig, delivers
the manifest of the prototype (source/Cargo.toml, source/src/main.rs) and the
list of the candidates with their checksums, and runs guest-lock.sh in the
build host, from its recorded disk state with "snapshot". The guest compares
each archive with the checksum of the distinfo file and lets cargo make
Cargo.lock without a network. The host takes the lock file from the serial
port and compares its SHA-256 with the one that the guest printed; then it
writes source/Cargo.lock and evidence/guest-lock.txt.

Wait: the run ends at the latest 1800 s after the start of the program
(time of the rig, which does not count a pause of the guard).
"""

import hashlib
import io
import os
import re
import sys
import tarfile

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-032"))
sys.path.insert(0, HERE)
import rig  # noqa: E402  (procedure file of the rig, imported unchanged)

NAME = "vt017-b"
ROOT_PASSWORD = "rig-root-password"
STORE = os.path.join(rig.WORK, "distfiles", "cargo")
OFFER = os.path.join(rig.WORK, "served", "vt-017", "crates")
LIMIT = 1800
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def candidates():
    """name, version, SHA-256 base64 of each candidate: from the distinfo
    file of the release tree, by the names in evidence/crates-candidates.txt."""
    sys.path.insert(0, HERE)
    import importlib.util
    spec = importlib.util.spec_from_file_location("crates10", os.path.join(HERE, "10-crates.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lists = {mod.PORT_GTK: mod.read_port(mod.PORT_GTK), mod.PORT_SANDBOX: mod.read_port(mod.PORT_SANDBOX)}
    rows = []
    with open(os.path.join(HERE, "evidence", "crates-candidates.txt"), encoding="ascii") as f:
        in_table = False
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("name\tversion"):
                in_table = True
                continue
            if in_table:
                if not line:
                    break
                name, version, size, distinfo = line.split("\t")
                port = os.path.dirname(distinfo)
                rec = lists[port][name]
                assert rec[0] == version and rec[1] == int(size)
                rows.append((name, version, rec[2]))
    return rows


def source_tar():
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for rel in ("Cargo.toml", "src/main.rs"):
            with open(os.path.join(HERE, "source", rel), "rb") as f:
                data = f.read()
            info = tarfile.TarInfo(rel)
            info.size, info.mode, info.mtime = len(data), 0o644, 0
            tar.addfile(info, io.BytesIO(data))
    return out.getvalue()


def main():
    name = sys.argv[1] if len(sys.argv) == 2 else NAME
    if name != NAME:
        rig.fail("usage: 20-lock.py [vt017-b]")
    rows = candidates()
    os.makedirs(OFFER, mode=0o700, exist_ok=True)
    for n, v, _ in rows:
        target = os.path.join(OFFER, f"{n}-{v}.tar.gz")
        if os.path.exists(target):
            os.unlink(target)
        os.link(os.path.join(STORE, f"{n}-{v}.tar.gz"), target)
    run = os.path.join(rig.WORK, "runs", f"{name}-lock-{len([r for r in os.listdir(os.path.join(rig.WORK, 'runs')) if r.startswith(name + '-lock-')]) + 1}")
    os.makedirs(run, mode=0o700)
    with open(os.path.join(run, "source.tar"), "wb") as f:
        f.write(source_tar())
    with open(os.path.join(run, "crates.txt"), "w", encoding="ascii") as f:
        for n, v, s in rows:
            f.write(f"{n} {v} {s}\n")
    result = {}

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        rig.deliver(g, os.path.join(run, "source.tar"), "source.tar", "/tmp/rig-source.tar")
        rig.deliver(g, os.path.join(run, "crates.txt"), "crates.txt", "/tmp/rig-crates.txt")
        result["status"] = rig.run_file(g, os.path.join(HERE, "guest-lock.sh"), LIMIT)
        g.power_down()

    guest = rig.Guest(run, os.path.join(rig.WORK, "guests", name + ".qcow2"), ["snapshot"])
    ok = rig.operate(guest, steps)
    if not ok:
        return 1
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = CONTROL.sub("", ESCAPE.sub("", f.read().replace("\r", "")))
    part = text[text.rindex("=== guest-lock begin"):]
    part = part[:part.index("=== guest-lock end")] if "=== guest-lock end" in part else part
    print(f"guest-lock.sh ended with status {result['status']}")
    m = re.search(r"--- Cargo.lock sha256 ([0-9a-f]{64})\n--- Cargo.lock begin\n(.*?)\n--- Cargo.lock end\n", part, re.S)
    lines = [f"The lock file of the prototype, made in the build host {name} (VT-017, WP-1)", "",
             f"Run {os.path.basename(run)}; guest-lock.sh ended with status {result['status']}", ""]
    if m:
        lock = (m.group(2) + "\n").encode()
        if hashlib.sha256(lock).hexdigest() != m.group(1):
            lines.append("the lock file as read from the serial port differs from the checksum of the guest")
            print("error: checksum of the lock file read from the serial port differs")
            result["status"] = 1
        else:
            with open(os.path.join(HERE, "source", "Cargo.lock"), "wb") as f:
                f.write(lock)
            lines.append(f"source/Cargo.lock written; SHA-256 {m.group(1)} (agrees with the guest)")
    lines += [""] + ["  | " + l for l in part.split("\n") if l.strip()
                      and not re.match(r"^\s*(name|version|source|checksum|dependencies|\[\[package\]\]|\"|\])", l)]
    path = os.path.join(HERE, "evidence", "guest-lock.txt")
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print("written:", path)
    return 0 if result["status"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
