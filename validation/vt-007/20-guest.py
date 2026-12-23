#!/usr/bin/env python3
"""VT-007, WP-2: the guests of the task and their recorded states.

usage: python3 -I -B validation/vt-007/20-guest.py make
       python3 -I -B validation/vt-007/20-guest.py setup-s
       python3 -I -B validation/vt-007/20-guest.py stage NAME JOB
       python3 -I -B validation/vt-007/20-guest.py copy SOURCE NAME
       python3 -I -B validation/vt-007/20-guest.py check NAME...

make     vt007-s, a copy of the installed guest of VT-027 (vt027-a: OpenBSD
         8.0 as installed, without base patches and without packages), and
         vt007-d, a copy of the recorded state of the guest of VT-015
         (vt015-d).
setup-s  signs in as root on the text console of vt007-s and runs
         setup-s.sh: the agent of the rig and /etc/installurl.
stage    a job of root in NAME that changes the guest; the new state is
         recorded when the job ends well, and the old one is put back
         otherwise. The job is JOB of this directory (job-JOB.sh).
copy     a new guest from the recorded state of SOURCE.
check    compares the disk state of each guest, of its base, and of the guest
         it was made from with the record.

The state of a guest is recorded in guests/NAME.state: the SHA-256 of its
image and of its variable store, and of the base of its image, if it has one.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TOP, "vt-015"))
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import common  # noqa: E402
import rig  # noqa: E402

GUESTS = os.path.join(rig.WORK, "guests")
SOURCES = {"vt007-s": "vt027-a", "vt007-d": "vt015-d"}
BASES = {"vt015-d": "vt032-g.qcow2"}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def image(name):
    return os.path.join(GUESTS, name + ".qcow2")


def backing(name):
    info = json.loads(subprocess.run(["qemu-img", "info", "--output=json", image(name)],
                                     check=True, capture_output=True, text=True).stdout)
    return info.get("backing-filename")


def state_lines(name):
    lines = [f"recorded {name}{ext} {sha256(os.path.join(GUESTS, name + ext))}"
             for ext in (".qcow2", ".vars.fd")]
    base = backing(name)
    if base:
        lines.append(f"base {base} {sha256(os.path.join(GUESTS, base))}")
    return lines


def state_path(name):
    return os.path.join(GUESTS, name + ".state")


def record(name):
    lines = state_lines(name)
    with open(state_path(name), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def check(name):
    with open(state_path(name), encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    if state_lines(name) != recorded:
        rig.fail(f"the disk state of {name}, or its base, is not the recorded one")
    return recorded


def copy(source, name):
    if os.path.exists(image(name)) or os.path.exists(state_path(name)):
        rig.fail(f"{name} exists already")
    if os.path.exists(state_path(source)):
        check(source)
    for ext in (".qcow2", ".vars.fd"):
        subprocess.run(["cp", "--sparse=always", os.path.join(GUESTS, source + ext),
                        os.path.join(GUESTS, name + ext)], check=True)
    print("\n".join(record(name)))


def make():
    # vt027-a has no recorded state: the state of its files is recorded here,
    # before the copy, so that "check" shows that they stay as they were.
    if not os.path.exists(state_path("vt027-a")):
        print("\n".join(record("vt027-a")))
    for name, source in SOURCES.items():
        copy(source, name)
    return 0


def persist(name, run):
    """Carry out run() on the guest and record its new state when it returns
    True; put the old state back otherwise."""
    check(name)
    backup = os.path.join(GUESTS, name + ".backup")
    shutil.rmtree(backup, ignore_errors=True)
    os.makedirs(backup, mode=0o700)
    files = [name + ".qcow2", name + ".vars.fd"]
    for n in files:
        subprocess.run(["cp", "--sparse=always", os.path.join(GUESTS, n), os.path.join(backup, n)], check=True)
    ok = False
    try:
        ok = run()
    finally:
        if ok:
            print("\n".join(record(name)))
        else:
            print("the run did not end well: the recorded state is put back")
            for n in files:
                subprocess.run(["cp", "--sparse=always", os.path.join(backup, n),
                                os.path.join(GUESTS, n)], check=True)
            check(name)
        shutil.rmtree(backup)
    return 0 if ok else 1


def setup_s():
    name = "vt007-s"

    def run():
        directory = common.new_run(name, "setup")
        rig.offer(os.path.join(TOP, "vt-015", "agent.sh"), "vt007-agent.sh")

        def steps(guest):
            guest.wait_still(20, 900, "login prompt")
            rig.sign_in(guest, "root", common.ROOT_PASSWORD)
            status = rig.run_file(guest, os.path.join(HERE, "setup-s.sh"), 600)
            if status != 0:
                raise rig.RigError(f"setup-s.sh ended with status {status}")
            guest.power_down()

        return rig.operate(rig.Guest(directory, image(name)), steps)

    return persist(name, run)


def stage(name, job):
    def run():
        result = common.run_job(name, f"stage-{job}", job, options=[])
        return result is not None and result.status == 0 and not result.problems

    return persist(name, run)


def main():
    a = sys.argv[1:]
    if a == ["make"]:
        return make()
    if a == ["setup-s"]:
        return setup_s()
    if len(a) == 3 and a[0] == "stage":
        return stage(a[1], a[2])
    if len(a) == 3 and a[0] == "copy":
        copy(a[1], a[2])
        return 0
    if len(a) > 1 and a[0] == "check":
        for name in a[1:]:
            check(name)
            print(f"{name}: as recorded")
        return 0
    rig.fail("usage: 20-guest.py make | setup-s | stage NAME JOB | copy SOURCE NAME | check NAME...")


if __name__ == "__main__":
    sys.exit(main())
