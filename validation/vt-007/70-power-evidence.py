#!/usr/bin/env python3
"""VT-007, second part: the evidence of the references and of the rows, from
the work area into the repository.

usage: python3 -I -B validation/vt-007/70-power-evidence.py ref TOOL...
       python3 -I -B validation/vt-007/70-power-evidence.py row ROW...

ref TOOL   evidence/x-ref-TOOL/, from the two starts without a run and the two
           control runs of the tool:
             replaced.txt   what an uninterrupted run changes: every path that
                            differs between the first start without a run and
                            the first control run, without the paths of
                            varying.txt
             varying.txt    every path that differs between the two starts
                            without a run, or between the two control runs
             the outputs, statuses, read-backs, and requests of the first of
             each.
row ROW    evidence/x-ROW-N/ for each repetition of the row, numbered 1 to 3
           in the order of the repetitions that count:
             point.txt      where the run was when the power was removed
             state.txt      every path of replaced.txt as old, new, or neither
                            after the start, and every other path that differs
                            from the state without a run
             means1.txt, means2.txt
                            every path that differs from the state after an
                            uninterrupted run, after that means of repair
             the outputs, statuses, read-backs, and requests.

No file that is written holds a time of the clock or a duration: a log with
times from which a repetition is missing would show where a pause of the heat
guard was (review of H-005-01, sections 4 and 5), and the form is the same for
every row. The program stops when a line holds one, or states a property of the
host or of its processor.
"""

import importlib.util
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-027"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import rig  # noqa: E402


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


first = module("evidence007", os.path.join(HERE, "50-evidence.py"))
measurement, records = first.measurement, first.records

EVIDENCE = os.path.join(HERE, "evidence")
STATE = os.path.join(rig.WORK, "vt-007", "power.txt")
# a time of the clock; the signature date that pkg_add(1) prints is a property
# of a package, not of the run
CLOCK = re.compile(rb"\b[0-2][0-9]:[0-5][0-9]:[0-5][0-9]\b"
                   rb"|\b[A-Z][a-z]{2} +[0-9]{1,2} +[0-2][0-9]:[0-5][0-9]\b")
# the modification time that fsck_ffs(8) prints for a file that it repairs
MTIME = re.compile(rb"MTIME=[A-Z][a-z]{2} +[0-9]+ +[0-9]{2}:[0-9]{2} [0-9]{4}")
DATED = b"signed on "
OF_THE_RIG = re.compile(r"/tmp/(job\.|rig-)")
# what a start writes by itself, beside what differs between the references:
# the copy of the booted kernel, the copy of ld.so, and the message of the day
# that rc(8) writes, and the queue of smtpd(8)
OF_A_START = re.compile(r"/bsd\.booted$|/usr/libexec/ld\.so\.save$|/etc/motd$"
                        r"|/var/spool/smtpd/purge/")
# outputs of a job that are copied; .time (durations) and measurements are not
COPIED = (".cmd", ".out", ".err", ".status", ".txt")


def noted():
    with open(STATE, encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f]


def directory_of(run):
    return os.path.join(rig.WORK, "runs", run)


def good(key):
    found = [x[1] for x in noted() if x[0] == key and x[-1] == "good"]
    if not found:
        rig.fail(f"{key}: no good run")
    return directory_of(found[-1])


def put(target, name, data):
    data = MTIME.sub(b"MTIME=(left out)", data)
    for line in data.split(b"\n"):
        if first.FORBIDDEN.search(line) or (CLOCK.search(line) and DATED not in line):
            rig.fail(f"{target}/{name}: a line that is not published: {line[:80]!r}")
    os.makedirs(target, exist_ok=True)
    path = os.path.join(target, name)
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


def text(lines):
    return "".join(x + "\n" for x in lines).encode("ascii")


def requests(run):
    """The requests of a run, without the times and without those of the rig."""
    path = os.path.join(run, "http.log")
    if not os.path.exists(path):
        return b""
    lines = []
    for line in first.read(path).split(b"\n"):
        if line and b" /rig/" not in line and b"/vt-007-mark/" not in line:
            lines.append(line.split(b" ", 1)[1] + b"\n")
    return b"".join(lines)


def outputs(run, target, prefix=""):
    source = os.path.join(run, "o")
    for name in sorted(os.listdir(source)):
        if name.endswith(COPIED) and name not in ("times.txt",):
            put(target, prefix + name, first.read(os.path.join(source, name)))


def keys_that_differ(one, other):
    return {k for k in set(one) | set(other)
            if one.get(k) != other.get(k) and not OF_THE_RIG.match(k)}


def described(key, one, other):
    """One line for a path that differs from "one" to "other"."""
    if key not in other:
        return f"removed {key}"
    if key not in one:
        return f"added   {key}"
    if len(one[key]) == len(records.FIELDS):
        names = [n for n, x, y in zip(records.FIELDS, one[key], other[key]) if x != y]
        return f"changed {key} ({', '.join(names)})"
    return f"changed {key}"


class Reference:
    """The measurements of the references of a tool."""

    def __init__(self, tool):
        self.tool = tool
        self.before_run = [good(f"before {tool} {n}") for n in (1, 2)]
        self.after_run = [good(f"control {tool} {n}") for n in (1, 2)]
        b = [measurement(os.path.join(r, "o", "state.measure")) for r in self.before_run]
        a = [measurement(os.path.join(r, "o", "after.measure")) for r in self.after_run]
        self.before, self.after = b[0], a[0]
        self.varying = keys_that_differ(b[0], b[1]) | keys_that_differ(a[0], a[1])
        self.varying |= {k for m in (*a, *b) for k in m if OF_A_START.search(k)}
        self.replaced = keys_that_differ(self.before, self.after) - self.varying


def reference(tool):
    r = Reference(tool)
    target = os.path.join(EVIDENCE, f"x-ref-{tool}")
    put(target, "replaced.txt", text(
        [f"# {len(r.replaced)} paths that an uninterrupted run changes"]
        + [described(k, r.before, r.after) for k in sorted(r.replaced)]))
    put(target, "varying.txt", text(
        [f"# {len(r.varying)} paths that differ between two runs of the same kind"]
        + sorted(r.varying)))
    outputs(r.before_run[0], target, "before-")
    outputs(r.after_run[0], target)
    put(target, "service.log", requests(r.after_run[0]))
    print(f"x-ref-{tool}: {len(r.replaced)} replaced, {len(r.varying)} varying")


def classify(r, state):
    old, new, neither = [], [], []
    for key in sorted(r.replaced):
        value = state.get(key)
        if value == r.before.get(key):
            old.append(key)
        elif value == r.after.get(key):
            new.append(key)
        else:
            neither.append(key)
    other = sorted(k for k in keys_that_differ(r.before, state) - r.replaced - r.varying
                   if not OF_A_START.search(k))
    lines = [f"# of the {len(r.replaced)} paths that an uninterrupted run changes: "
             f"{len(old)} old, {len(new)} new, {len(neither)} neither",
             f"# other paths that differ from the state without a run: {len(other)}"]
    lines += [f"old     {k}" for k in old]
    lines += [f"new     {k}" for k in new]
    lines += [f"neither {described(k, r.before, state)}" for k in neither]
    lines += [f"other   {described(k, r.before, state)}" for k in other]
    return lines


def row(name):
    reps = [x for x in noted() if x[0] == name and x[1] == "rep"]
    if not reps:
        rig.fail(f"{name}: no repetition")
    rows = module("power007", os.path.join(HERE, "60-power.py")).ROWS
    tool = rows[name.removeprefix("trial-")]["tool"]
    r = Reference(tool)
    for number, entry in enumerate(reps[:3], 1):
        _, _, cut, state, means1, means2, status = entry
        target = os.path.join(EVIDENCE, f"x-{name}-{number}")
        put(target, "point.txt", first.read(os.path.join(directory_of(cut), "point.txt")))
        put(target, "service.log", requests(directory_of(cut)))
        if state == "-":
            put(target, "state.txt", text([status]))
            # the last screen of a start that stopped, written down by hand
            # from the capture of the run (work area)
            screen = os.path.join(directory_of(cut), "start-screen.txt")
            if os.path.exists(screen):
                put(target, "start-screen.txt", first.read(screen))
            continue
        outputs(directory_of(state), target)
        put(target, "state.txt", text(classify(
            r, measurement(os.path.join(directory_of(state), "o", "state.measure")))))
        for label, run in (("means1", means1), ("means2", means2)):
            if run == "-":
                continue
            outputs(directory_of(run), target, label + "-")
            put(target, label + "-service.log", requests(directory_of(run)))
            repaired = measurement(os.path.join(directory_of(run), "o", "repaired.measure"))
            left = sorted(k for k in keys_that_differ(r.after, repaired) - r.varying
                          if not OF_A_START.search(k))
            put(target, label + ".txt", text(
                [f"# {len(left)} paths differ from the state after an uninterrupted run"]
                + [described(k, r.after, repaired) for k in left]))
    print(f"{name}: {len(reps[:3])} repetitions written")


def main():
    a = sys.argv[1:]
    if len(a) > 1 and a[0] == "ref":
        for tool in a[1:]:
            reference(tool)
    elif len(a) > 1 and a[0] == "row":
        for name in a[1:]:
            row(name)
    else:
        rig.fail("usage: 70-power-evidence.py ref TOOL... | row ROW...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
