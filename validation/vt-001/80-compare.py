#!/usr/bin/env python3
"""VT-001, rows C-2 and C-3: the comparison with the reference installation.

usage: python3 -I -B validation/vt-001/80-compare.py files LABEL REF
       python3 -I -B validation/vt-001/80-compare.py measure LABEL [passphrase|sr0]
       python3 -I -B validation/vt-001/80-compare.py compare LABEL OTHER
       python3 -I -B validation/vt-001/80-compare.py paths LABEL LABEL...

files    row C-3: the disk of the run LABEL and that of the reference
         installation REF, both as installed and never started, are compared
         file by file in the environment guest (job-compare.sh; a guest: run it
         under the heat guard).
measure  a copy of the disk that "30-run.py start LABEL" left is measured as
         validation/vt-027/50-measure.py measures a guest, after a fixed address
         is given to vio0 of the running system, with the functions of
         its session.py (a guest: run it under the heat guard), and
         55-extract.py of VT-027 checks and stores the measurement. With the
         word "passphrase" the passphrase of the disk is typed at the boot
         loader first, which 50-measure.py cannot do; with "sr0" the boot loader
         is told "boot sr0a:/bsd" before that.
compare  70-compare.py of VT-027 compares the measurement of LABEL with the
         reference list of state A, the installation with the file sets. The
         measurement of OTHER, another installation from the same sets, serves
         as the other start for the check of the relinked files. No rule and no
         entry of a deviation list is added. The output goes to
         evidence/compare/LABEL.txt; nothing is written below validation/vt-027.

paths    every path that one of the measurements of the LABELs holds and another
         does not, with its type and the measurements that hold it, to
         evidence/compare/measured-paths.txt.

A LABEL ref-plain or ref-encrypt is a reference installation (70-reference.py);
its response file is the one that was served to it.
"""

import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

VT027 = os.path.join(common.TOP, "vt-027")
e7 = common.load("evidence007", os.path.join(common.TOP, "vt-007", "50-evidence.py"))
MEASUREMENT = "M"


def guest_of(label):
    return f"vt001-cmp-{label}"


def measurement_of(label):
    path = os.path.join(rig.WORK, "measurements", f"{guest_of(label)}-{MEASUREMENT}.txt")
    if not os.path.exists(path):
        rig.fail(f"{label}: not measured")
    return path


def passphrase_of_the_disk():
    text = common.read(os.path.join(HERE, "response", "encrypt.conf"))
    return next(line.partition(b" = ")[2] for line in text.split(b"\n")
                if line.startswith(b"New passphrase = ")).decode("ascii")


def measure(label, unlock=""):
    if unlock not in ("", "passphrase", "sr0"):
        rig.fail("usage: 80-compare.py measure LABEL [passphrase|sr0]")
    sys.path.insert(0, VT027)
    import session  # noqa: E402  (procedure file of VT-027)
    directory = os.path.join(common.RUNS, label)
    disk = os.path.join(directory, "started.qcow2")
    if not os.path.exists(disk):
        rig.fail(f"{label}: not started")
    name = guest_of(label)
    copy = os.path.join(common.GUESTS, name + ".qcow2")
    if os.path.exists(copy):
        rig.fail(f"{label}: measured already")
    subprocess.run(["cp", "--sparse=always", disk, copy], check=True)
    shutil.copyfile(os.path.join(directory, "started.vars.fd"),
                    os.path.join(common.GUESTS, name + ".vars.fd"))
    run_directory = os.path.join(rig.WORK, "runs", name)
    if os.path.exists(run_directory):
        rig.fail(f"run {name} exists already")
    checksum = session.offer()

    def steps(guest):
        if unlock:
            guest.wait_still(15, 300, "first prompt of the boot loader")
            if unlock == "sr0":
                guest.type("boot sr0a:/bsd\n")
                guest.wait_still(15, 180, "passphrase prompt of the volume")
            guest.type(passphrase_of_the_disk() + "\n", show="(passphrase of the disk)")
        session.start_session(guest)
        # The installations of this task configure no interface. The measuring
        # program is retrieved from the service of the rig, so the interface
        # gets the address of the rig for the running system only: no file of
        # the measured disk is written for it, as autoconfiguration would.
        guest.type("ifconfig vio0 inet 10.0.2.15 netmask 255.255.255.0 up\n")
        guest.wait_still(8, 60, "address of the interface")
        seconds = session.measure(guest, MEASUREMENT, checksum)
        session.note_session(run_directory, [f"{MEASUREMENT}\t{seconds:.0f} s"])
        guest.power_down(session.LONG)

    if not rig.operate(rig.Guest(run_directory, copy, ["snapshot"]), steps):
        return 1
    subprocess.run([sys.executable, "-I", "-B", os.path.join(VT027, "55-extract.py"), name],
                   check=True)
    return 0


def compare(label, other):
    if label.startswith("ref-"):
        response = os.path.join(rig.WORK, "served", "vt-001", "reference",
                                label[len("ref-"):] + ".conf")
    else:
        cipher = common.read(os.path.join(common.WORK, f"param-{label}")).decode("ascii")
        cipher = "encrypt" if "CIPHER=encrypt\n" in cipher else "plain"
        response = os.path.join(HERE, "response", cipher + ".conf")
    result = subprocess.run(
        [sys.executable, "-I", "-B", os.path.join(VT027, "70-compare.py"),
         "--response", response, "--other", measurement_of(other), "A",
         os.path.join(rig.WORK, "reference", "vt027-a.txt"), measurement_of(label)],
        capture_output=True)
    print(result.stderr.decode("utf-8", "replace"), file=sys.stderr, end="")
    found = e7.FORBIDDEN.search(result.stdout)
    if found or not result.stdout:
        rig.fail(f"nothing is written: {found.group(0) if found else 'no output'!r}")
    target = os.path.join(HERE, "evidence", "compare")
    os.makedirs(target, exist_ok=True)
    with open(os.path.join(target, label + ".txt"), "wb") as f:
        f.write(result.stdout)
    print("\n".join(result.stdout.decode("utf-8", "replace").splitlines()[:16]))
    print(f"exit status of 70-compare.py: {result.returncode}")
    return 0


def paths(labels):
    measured = {}
    for label in labels:
        lines = (line.split(b" ") for line in common.read(measurement_of(label)).splitlines())
        measured[label] = {p[1]: p[0] for p in lines if len(p) > 1 and p[1].startswith(b"/")}
    every = set.intersection(*(set(m) for m in measured.values()))
    some = sorted(set.union(*(set(m) for m in measured.values())) - every)
    text = [b"Paths that are not in all of the measurements named here, with the type of",
            b"each and the measurements that hold it.",
            b""]
    text += [f"{label}: {len(m)} objects".encode("ascii") for label, m in measured.items()]
    text += [f"paths in all of them: {len(every)}".encode("ascii"), b""]
    for path in some:
        holders = [label for label, m in measured.items() if path in m]
        kinds = sorted({measured[label][path] for label in holders})
        text.append(path + b"  " + b",".join(kinds) + b"  " + " ".join(holders).encode("ascii"))
    result = b"".join(line + b"\n" for line in text)
    found = e7.FORBIDDEN.search(result)
    if found:
        rig.fail(f"nothing is written: {found.group(0)!r}")
    target = os.path.join(HERE, "evidence", "compare", "measured-paths.txt")
    with open(target, "wb") as f:
        f.write(result)
    print(result.decode("utf-8", "replace"), end="")
    return 0


def files(label, reference):
    disk = os.path.join(common.RUNS, label, "env-second.qcow2")
    other = os.path.join(common.RUNS, reference, "env-second.qcow2")
    for path in (disk, other):
        if not os.path.exists(path):
            rig.fail(f"no such disk: {path}")
    cipher = common.read(os.path.join(common.WORK, f"param-{reference}")).decode("ascii")
    cipher = "encrypt" if "CIPHER=encrypt\n" in cipher else "plain"
    passphrase = passphrase_of_the_disk()
    env = common.disks(f"files-{label}", source=other, target=disk)
    param = f"CIPHER={cipher}\nPASSPHRASE={passphrase}\n"
    result = common.run_job(f"files-{label}", "compare", env, limit=3600,
                            extra=[("param", param.encode("ascii"))])
    return 0 if result is not None and result.status == 0 and not result.problems else 1


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "files":
        return files(sys.argv[2], sys.argv[3])
    if len(sys.argv) in (3, 4) and sys.argv[1] == "measure":
        return measure(*sys.argv[2:])
    if len(sys.argv) == 4 and sys.argv[1] == "compare":
        return compare(sys.argv[2], sys.argv[3])
    if len(sys.argv) >= 4 and sys.argv[1] == "paths":
        return paths(sys.argv[2:])
    rig.fail("usage: 80-compare.py files LABEL REF | measure LABEL [passphrase|sr0]"
             " | compare LABEL OTHER | paths LABEL LABEL...")


if __name__ == "__main__":
    sys.exit(main())
