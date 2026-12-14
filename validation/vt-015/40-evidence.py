#!/usr/bin/env python3
"""VT-015: copies the evidence of the final runs from the work area.

usage: python3 -I -B validation/vt-015/40-evidence.py NAME RUN [RUN ...]

For each RUN (a name of 20-rows.py) the last stored run vt015-g-RUN-N of the
guest NAME gives (for "measure" the last five runs, each as measure-N):

  evidence/RUN-job.txt        what the job printed, from its begin marker on
  evidence/RUN-host.txt       what the host did (the log of the rig)
  evidence/RUN-FILE           each file that the job returned, by its name
  evidence/captures/RUN-N.png each capture of the display of the guest
  evidence/RUN-sound.txt      for a run with sound: 30-audio.py on audio.wav

The runs are read as data. Nothing of the host is copied: the guard's lines
(load, duration, temperature) are not part of a run directory, and the files
are searched by 90-check.sh of VT-032 before a commit. The result files are
mapped to their names by the checksums that the job reported
("RIGFILE out SHA256 NAME" in the serial log).
"""

import hashlib
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import rig  # noqa: E402

EVIDENCE = os.path.join(HERE, "evidence")
# The evidence of the runs of the guest with the default service set (the
# addition of the review of 2026-12-14) has the prefix "ds-" in its names, so
# that it does not replace the evidence of the guest without the two services:
# VT015_EVIDENCE_PREFIX=ds-
PREFIX = os.environ.get("VT015_EVIDENCE_PREFIX", "")
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
OUT = re.compile(r"^RIGFILE out ([0-9a-f]{64}) (\S+)\s*$", re.M)


# captures that show artwork of OpenBSD (the greeting of the release
# configuration in the control of S-7): they stay in the work area
SKIP_CAPTURES = ("after-key-control.png", "login-shown-control.png")


# a line that holds a clock rate of the processor is the clock rate of the
# host (apm(8) prints it as the performance adjustment mode): not copied
CLOCK = re.compile(r"[0-9.]+ ?[MG]Hz", re.I)


def clean(data):
    text = data.decode("utf-8", errors="replace").replace("\r", "")
    text = CONTROL.sub("", ESCAPE.sub("", text))
    return "\n".join("(line not copied: it holds a clock rate of the host)" if CLOCK.search(l) else l
                     for l in text.split("\n"))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    os.replace(path + ".new", path)
    print("written:", os.path.relpath(path))


def runs_of(name, run):
    prefix = f"{name}-{run}-"
    runs = os.path.join(rig.WORK, "runs")
    found = [r for r in os.listdir(runs) if r.startswith(prefix) and r[len(prefix):].isdigit()]
    if not found:
        rig.fail(f"no run {prefix}N")
    return [os.path.join(runs, r) for r in sorted(found, key=lambda r: int(r[len(prefix):]))]


def copy_run(directory, run):
    print(f"{run}: {os.path.basename(directory)}")
    with open(os.path.join(directory, "serial.log"), "rb") as f:
        serial = clean(f.read())
    # the jobs of the rows print "=== run NAME begin", the jobs of the stages
    # "=== guest-STAGE begin", at their start
    starts = [m.start() for m in re.finditer(r"^=== (?:run .*|guest-\S+) begin", serial, re.M)]
    if not starts:
        rig.fail(f"{run}: the job did not print its begin marker")
    text = serial[starts[-1]:]
    write(os.path.join(EVIDENCE, f"{run}-job.txt"), "\n".join(l for l in text.split("\n") if l.strip()))
    with open(os.path.join(directory, "rig.log"), encoding="utf-8", errors="replace") as f:
        write(os.path.join(EVIDENCE, f"{run}-host.txt"), clean(f.read().encode()))
    # files with the same content have the same checksum: the names of one
    # checksum are used in the order in which the job reported them
    names = {}
    for m in OUT.finditer(serial):
        names.setdefault(m.group(1), []).append(m.group(2))
    for entry in sorted(os.listdir(directory)):
        path = os.path.join(directory, entry)
        if entry.startswith("result-"):
            with open(path, "rb") as f:
                data = f.read()
            listed = names.get(hashlib.sha256(data).hexdigest())
            if not listed or not data:
                continue
            member = listed.pop(0)
            if member in ("job-status",) or member.endswith(".txt") or member.endswith(".log") or "." not in member:
                write(os.path.join(EVIDENCE, f"{run}-{member}"), clean(data))
        elif entry.endswith(".png") and entry in SKIP_CAPTURES:
            print("not copied (artwork of OpenBSD, KOS-OPS-06 section 8):", entry)
        elif entry.endswith(".png"):
            target = os.path.join(EVIDENCE, "captures", f"{run}-{entry}")
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(path, "rb") as f, open(target, "wb") as g:
                g.write(f.read())
            print("copied:", os.path.relpath(target))
    # what reached the rig service: the requests other than the polls of the test
    http = os.path.join(directory, "http.log")
    if os.path.exists(http):
        with open(http, encoding="utf-8", errors="replace") as f:
            requests = [l.rstrip("\n") for l in f if l.strip()]
        others = [l for l in requests if " /rig/" not in l]
        write(os.path.join(EVIDENCE, f"{run}-http.txt"),
              f"requests that the rig service answered: {len(requests)}\n"
              f"requests for a path other than /rig/ (the polls of the test): {len(others)}\n"
              + "\n".join(others[:40]))
    if os.path.exists(os.path.join(directory, "audio.wav")):
        out = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "30-audio.py"), directory],
                             capture_output=True, text=True, check=True).stdout
        write(os.path.join(EVIDENCE, f"{run}-sound.txt"), out)


def main():
    if len(sys.argv) < 3:
        rig.fail(__doc__.split("\n")[2])
    for run in sys.argv[2:]:
        directories = runs_of(sys.argv[1], run)
        if run == "measure":
            # every run is a reading of R-1 and R-2: the last FIVE are copied
            # (the number is the number of the run in the work area)
            count = int(os.environ.get("VT015_MEASURE_RUNS", "5"))
            for directory in directories[-count:]:
                copy_run(directory, f"{PREFIX}measure-{directory.rsplit('-', 1)[1]}")
        else:
            copy_run(directories[-1], PREFIX + run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
