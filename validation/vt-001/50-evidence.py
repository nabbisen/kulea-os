#!/usr/bin/env python3
"""VT-001: the evidence of a run, from the work area into the repository.

usage: python3 -I -B validation/vt-001/50-evidence.py NAME RUN [LABEL] [brief]

RUN is the directory name of a run in the work area (runs/RUN). It is written
to evidence/NAME/:

  job.txt      what the job printed on the serial port, from its start to its
               end; control sequences and overwritten progress lines are
               removed, with the functions of validation/vt-007/50-evidence.py;
  the text files that the job returned (.txt, .list, .out, .err), and
  disks.txt of the run when the host wrote one;
  markers.txt  with LABEL: what "30-run.py search LABEL" found on the disks;
  paths.txt    when the job measured the environment guest before and after:
               every path that differs, with the comparison of
               validation/vt-007/50-evidence.py. The measurements themselves
               stay in the work area.

With "brief", for the rows that repeat a run with one thing changed (V-1, V-2,
E-4, E-5, F-1 to F-5), only the files of BRIEF are written: what the run did,
where it ended, and what it left. Of the state of the system only the part
before the start of the script is kept, as state-before.txt. Of the trace of the
programs, which is large,
the calls of the programs that work on the disk and of the test site script are
kept as phase-execs.txt: they show how far the phase had come when the run was
stopped. When the run set a
keyboard layout, the calls that did it are kept as keyboard-execs.txt.

No stored file holds a time of a step or a duration of an invocation, or a
figure from which one follows (the function without_times): steps.txt has the
names of the steps in their order; "exit status N" has no duration; a progress
meter keeps its last state and no time; the programs of execs.txt and of the
two files taken from it have no count, since a program that is called at every
poll counts the polls; trace.txt states no number of records; and the line
"Script done on" of a console has no date. The times stay in the work area.
A list of the files of the changed root holds no checksum of
var/run/dmesg.boot, which records what the kernel printed on this host.

What the job wrote comes from the guest and is read as data. Nothing is
written when a file holds a line of a property of the host or of its
processor: the program names the file and stops.
"""

import hashlib
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

e7 = common.load("evidence007", os.path.join(TOP, "vt-007", "50-evidence.py"))
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,31}")
COPIED = (".txt", ".list", ".out", ".err")
# The line of the list of the changed root whose checksum is not stored.
DMESG_SUM = re.compile(rb"^(\./var/run/dmesg\.boot\|.*\|)[0-9a-f]{64}$", re.M)
# The programs that show how far a phase had come (rows F-1 to F-5).
PHASE = re.compile(rb"\t(bioctl|installboot|newfs|newfs_msdos|fdisk) -|\tdisklabel -w"
                   rb"|\ttar -zxphf|install\.site|sleep 120")
# The calls that change the keyboard layout (row N-5), kept as keyboard-execs.txt.
KEYBOARD = re.compile(rb"\tkbd -q |\tmv kbdtype ")
BRIEF = ("job.txt", "report.txt", "steps.txt", "invocation.txt", "release.txt",
         "readback.txt", "script.out", "script.err", "answers.txt", "unused.txt",
         "tree-markers.txt", "disks-before.txt", "disks-after.txt", "paths.txt",
         "host-disks.txt", "markers.txt", "variant.txt", "volume.txt",
         "left.txt", "processes-before.txt", "processes-after.txt", "outside.txt")
# Written by hand from a command that the record states; never removed here.
BY_HAND = ("further-written.txt", "target-written.txt")


# A line of the progress meter of ftp(1) and its kind: name, percent, bar, size,
# then the time that is left or that it took.
METER_TIME = re.compile(rb"(\| *[0-9]+(?:\.[0-9]+)?(?: [KMGT]B)?) +"
                        rb"(?:- stalled -|(?:--:--|(?:[0-9]+:)?[0-9]+:[0-9][0-9])(?: ETA)?) *")


def last_states(line):
    """A progress meter rewrites its line about once a second, so that the
    number of its states is a duration. Only the last state of each name is
    kept."""
    parts = line.split(b"\r")
    last = {part.partition(b"% |")[0].rstrip(b"0123456789").strip(): i
            for i, part in enumerate(parts) if b"% |" in part}
    return b"\r".join(part for i, part in enumerate(parts)
                      if b"% |" not in part or i in last.values())


def without_times(name, data):
    """The stored copy of the file NAME with DATA."""
    lines = []
    for line in data.split(b"\n"):
        if b"% |" in line:
            line = METER_TIME.sub(rb"\1", last_states(line))
        line = re.sub(rb"(exit status [0-9]+) after [0-9]+(?:\.[0-9]+)? s\b", rb"\1", line)
        line = re.sub(rb"(Script (?:started|done) on) [A-Z][a-z]{2} .*[0-9]{4}",
                      rb"\1 (date not stored)", line)
        if name == "steps.txt":
            line = re.sub(rb"^[0-9]+ ", b"", line)
        if name.endswith("execs.txt"):
            line = re.sub(rb"^[0-9]+\t", b"", line)
        if name == "trace.txt":
            line = re.sub(rb"^(records of [a-z ]+): [0-9]+$", rb"\1: (number not stored)", line)
            line = re.sub(rb" \([0-9]+\)", b"", line)
        lines.append(line)
    return b"\n".join(lines)


def job_output(serial):
    lines = e7.shown(serial).split(b"\n")
    try:
        start = next(i for i, x in enumerate(lines) if x == b"RIGSIGNAL job-start")
        end = next(i for i, x in enumerate(lines) if i > start and re.fullmatch(rb"=== job end [0-9]+", x))
    except StopIteration:
        rig.fail("the serial log holds no complete job")
    return b"\n".join(lines[start + 1:end + 1]) + b"\n"


def returned(run, serial):
    """The files that a job returned one by one, stored as result-N in the
    directory of the run, under the names that the job gave them: each name is
    matched with a stored file by the SHA-256 that the job printed for it."""
    names = {m.group(3).decode("ascii"): m.group(2).decode("ascii")
             for m in common.flows.RIGFILE.finditer(serial.replace(b"\r", b""))
             if m.group(1) == b"out"}
    stored = {}
    for entry in os.listdir(run):
        if entry.startswith("result-"):
            data = common.read(os.path.join(run, entry))
            stored[hashlib.sha256(data).hexdigest()] = data
    for name, digest in sorted(names.items()):
        if digest not in stored:
            rig.fail(f"{name}: no stored file of the run has its checksum")
        yield name, stored[digest]


def main():
    brief = sys.argv[3:][-1:] == ["brief"]
    if brief:
        sys.argv.pop()
    if len(sys.argv) not in (3, 4) or not NAME.fullmatch(sys.argv[1]):
        rig.fail("usage: 50-evidence.py NAME RUN [LABEL] [brief]")
    name, run = sys.argv[1], os.path.join(rig.WORK, "runs", sys.argv[2])
    serial = common.read(os.path.join(run, "serial.log"))
    files = {"job.txt": job_output(serial)}
    source = os.path.join(run, "o")
    if os.path.isdir(source):                   # the files of an archive
        for entry in sorted(os.listdir(source)):
            if entry.endswith(COPIED):
                files[entry] = common.read(os.path.join(source, entry))
    else:                                       # files returned one by one
        for entry, data in returned(run, serial):
            if entry.endswith(COPIED):
                files[entry] = data
    before, after = (os.path.join(source, n + ".measure") for n in ("before", "after"))
    if os.path.exists(before) and os.path.exists(after):
        a, b, lines = e7.differences(before, after)
        text = (f"Paths of the environment guest, outside the changed root, that differ between\n"
                f"the measurement before the run ({a} objects) and after it ({b} objects).\n\n")
        files["paths.txt"] = (text + "".join(x + "\n" for x in lines or ["(none)"])).encode("ascii")
    host = os.path.join(run, "disks.txt")
    if os.path.exists(host):
        files["host-disks.txt"] = common.read(host)
    if len(sys.argv) == 4:
        files["markers.txt"] = common.read(os.path.join(common.RUNS, sys.argv[3], "markers.txt"))
    if brief:
        phase = [x for x in files.get("execs.txt", b"").splitlines(keepends=True)
                 if PHASE.search(x)]
        keyboard = [x for x in files.get("execs.txt", b"").splitlines(keepends=True)
                    if KEYBOARD.search(x)]
        before_start = re.search(rb"^--- before the start of the script\n.*?(?=^--- )",
                                 files.get("state.txt", b""), re.M | re.S)
        files = {entry: data for entry, data in files.items() if entry in BRIEF}
        if before_start:
            files["state-before.txt"] = before_start.group(0)
        if phase:
            files["phase-execs.txt"] = b"".join(phase)
        if keyboard:
            files["keyboard-execs.txt"] = b"".join(keyboard)
    files = {entry: without_times(entry, data) for entry, data in files.items()}
    files = {entry: DMESG_SUM.sub(rb"\1(checksum not stored)", data)
             for entry, data in files.items()}
    for entry, data in files.items():
        found = e7.FORBIDDEN.search(data)
        if found:
            rig.fail(f"{entry} holds {found.group(0)!r}; nothing is written")
    target = os.path.join(HERE, "evidence", name)
    os.makedirs(target, exist_ok=True)
    for entry in os.listdir(target):
        if entry not in files and entry not in BY_HAND:
            os.unlink(os.path.join(target, entry))
    for entry, data in files.items():
        with open(os.path.join(target, entry), "wb") as f:
            f.write(data)
        print(f"evidence/{name}/{entry}: {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
