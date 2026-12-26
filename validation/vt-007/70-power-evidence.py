#!/usr/bin/env python3
"""VT-007, second part: the evidence of the references and of the rows, from
the work area into the repository.

usage: python3 -I -B validation/vt-007/70-power-evidence.py ref TOOL...
       python3 -I -B validation/vt-007/70-power-evidence.py row ROW...
       python3 -I -B validation/vt-007/70-power-evidence.py xr3 | xr2 | v1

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
                            from the state without a run. A list of
                            dependencies (+REQUIRED_BY, +REQUIRING) is marked,
                            here and below, when its checksum with the lines
                            sorted was taken: the same lines as after an
                            uninterrupted run in another order, or other lines
             means1.txt, means2.txt
                            every path that differs from the state after an
                            uninterrupted run, after that means of repair
             the outputs, statuses, read-backs, and requests.
xr3        evidence/x-XR-3-1/: the output of fsck(8) at the prompt, and then
           as for a row.
xr2        evidence/x-XR-2-N/: the outputs of the check of the packages, and
           the paths that each of its two modes changes; 1 on the state of
           XR-3, 2 on the state of XK-6.

v1         evidence/x-V-1-N/: the outputs of the two preview modes, the bytes
           that the guest received, the requests with the sizes of the files,
           and the paths that differ after each mode; 1 for vlc, 2 for
           firefox-esr.

An output with a byte outside printable ASCII, tab, and line end is not copied
as it is (review of H-005-02, section 1.3): it can carry bytes of other blocks
of the disk of the guest. In its place stands NAME.left-out, which says what it
was and counts its lines by kind.

The random characters at the end of the name of a temporary directory of
fw_update(8) are written as XXXXXXXXXX.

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
# the directory that fw_update(8) makes for a package while it installs it: its
# name ends in characters at random, which can spell a word that must not
# be published
TEMPORARY = re.compile(rb"(\.firmware-)[A-Za-z0-9]+")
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


RAW = re.compile(rb"[^\t\n\x20-\x7e]")
# the kinds of the lines of an output that is left out; the first that fits
KINDS = (
    ("a checksum that does not match", rb"^checksum for .* does not match"),
    ("a path that should exist", rb"should exist"),
    ("a file that does not exist", rb"does not exist"),
    ("a packing list without a name", rb"[Nn]o pkgname in (plist|packing-list)"),
    ("a bad packing list", rb"bad packing-list"),
    ("a name that does not match the entry", rb"pkgname does not match"),
    ("an unknown element of a packing list", rb"^Unknown element"),
    ("a packing list that cannot be read", rb"couldn't read packing-list"),
    ("an invalid character in a path name", rb"^Invalid .* character in pathname"),
    ("the heading of a package", rb"^--- "),
    ("something that is not found", rb"not found"),
    ("a collision of files", rb"Collision|from .*checksum\)"),
    ("a package that cannot be installed", rb"^Can't install|^Couldn't install"),
)


def counted(name, data):
    lines = data.split(b"\n")
    if lines and not lines[-1]:
        lines.pop()
    number = dict.fromkeys([k for k, _ in KINDS] + ["another line"], 0)
    for line in lines:
        number[next((k for k, p in KINDS if re.search(p, line)), "another line")] += 1
    raw = sum(1 for line in lines if RAW.search(line))
    return text([f"# {name} is not copied: it holds bytes outside printable ASCII, tab, and",
                 "# line end, which can be bytes of other blocks of the disk of the guest.",
                 f"# It has {len(lines)} lines; {raw} of them hold such a byte. By kind:"]
                + [f"{n:6d}  {k}" for k, n in number.items() if n])


def put(target, name, data):
    data = data.replace(b"\r\n", b"\n")
    if RAW.search(data):
        data, name = counted(name, data), name + ".left-out"
    data = MTIME.sub(b"MTIME=(left out)", data)
    data = TEMPORARY.sub(rb"\1XXXXXXXXXX", data)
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
        if (name.endswith(COPIED) and name != "times.txt"
                and not name.endswith("-sorted.txt")):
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
        # the sorted lists after an uninterrupted run, of the latest control
        # run that took them
        self.listed = {}
        for entry in noted():
            if entry[0].startswith(f"control {tool} ") and entry[-1] == "good":
                self.listed = sorted_of(directory_of(entry[1])) or self.listed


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


def classify(r, state, run):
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
    lines += [f"neither {described(k, r.before, state)}" + order(r, run, k) for k in neither]
    lines += [f"other   {described(k, r.before, state)}" + order(r, run, k) for k in other]
    return lines


def point_of(data):
    """point.txt of a run. Where the end of the output that it quotes holds
    bytes outside printable ASCII, the quotation is left out and the lines
    above it stand."""
    mark = b"the output of the tool ends with:\n"
    head, found, tail = data.replace(b"\r\n", b"\n").partition(mark)
    if not found or not RAW.search(tail):
        return data
    return head + text(["the end of the output of the tool is not copied: it holds bytes outside",
                        "printable ASCII, which can be bytes of other blocks of the disk of the",
                        "guest"])


def row(name):
    reps = [x for x in noted() if x[0] == name and x[1] == "rep"]
    if not reps:
        rig.fail(f"{name}: no repetition")
    rows = module("power007", os.path.join(HERE, "60-power.py")).ROWS
    entry = rows[name.removeprefix("trial-")]
    tool = entry.get("repair", entry["tool"])
    r = Reference(tool)
    for number, entry in enumerate(reps[:3], 1):
        _, _, cut, state, means1, means2, status = entry
        target = os.path.join(EVIDENCE, f"x-{name}-{number}")
        put(target, "point.txt", point_of(first.read(os.path.join(directory_of(cut),
                                                                  "point.txt"))))
        put(target, "service.log", requests(directory_of(cut)))
        if state == "-":
            put(target, "state.txt", text([status]))
            # the last screen of a start that stopped, written down by hand
            # from the capture of the run (work area)
            screen = os.path.join(directory_of(cut), "start-screen.txt")
            if os.path.exists(screen):
                put(target, "start-screen.txt", first.read(screen))
            continue
        states(r, target, state, means1, means2)
    print(f"{name}: {len(reps[:3])} repetitions written")


def states(r, target, state, means1, means2):
    """The state after a start, and after each means of repair."""
    outputs(directory_of(state), target)
    if os.path.getsize(os.path.join(directory_of(state), "o", "start.txt")) == 0:
        put(target, "start.txt", text(
            ["# not taken: the first lines of this start had left the message buffer"]))
    put(target, "state.txt", text(classify(
        r, measurement(os.path.join(directory_of(state), "o", "state.measure")), state)))
    for label, run in (("means1", means1), ("means2", means2)):
        if run == "-":
            continue
        outputs(directory_of(run), target, label + "-")
        put(target, label + "-service.log", requests(directory_of(run)))
        repaired = measurement(os.path.join(directory_of(run), "o", "repaired.measure"))
        left = changed(r, r.after, repaired)
        put(target, label + ".txt", text(
            [f"# {len(left)} paths differ from the state after an uninterrupted run"]
            + [described(k, r.after, repaired) + order(r, run, k) for k in left]))


def sorted_of(run):
    """The checksums with the lines sorted of the lists of dependencies."""
    found = [os.path.join(run, "o", label + "-sorted.txt")
             for label in ("repaired", "after", "state")]
    found = [path for path in found if os.path.exists(path)]
    if not found:
        return {}
    return dict(line.rsplit(" ", 1) for line in first.read(found[0]).decode("ascii").split("\n")
                if line)


def order(r, run, key):
    """For a list of dependencies that differs: whether the order of its lines
    is all that differs from the list after an uninterrupted run, or whether it
    holds other lines than that one."""
    if not r.listed:
        return ""
    after, here = r.listed.get(key), sorted_of(directory_of(run)).get(key)
    if after is None or here is None:
        return ""
    return ": the same lines in another order" if after == here else ": other lines"


def changed(r, one, other):
    return sorted(k for k in keys_that_differ(one, other) - r.varying
                  if not OF_A_START.search(k))


def xr3():
    found = [x for x in noted() if x[0] == "XR-3" and x[1] == "rep"]
    if not found:
        rig.fail("XR-3: no repetition")
    _, _, cut, state, means1, means2, _ = found[-1]
    target = os.path.join(EVIDENCE, "x-XR-3-1")
    serial = first.read(os.path.join(directory_of(state), "serial.log")).replace(b"\r", b"")
    # what the serial port received after the kernel was loaded and before the
    # status line: the output of fsck(8)
    begin = serial.index(b"\n", serial.index(b"entry point at")) + 1
    status = re.compile(rb"^XR3-fsck-status ([0-9]+)$", re.M).search(serial, begin)
    put(target, "fsck.txt", serial[begin:status.start()])
    number = [x[2] for x in noted() if x[0] == "XK-2" and x[1] == "rep"].index(cut) + 1
    put(target, "point.txt", text(
        [f"the disk of XK-2, repetition {number}, as the removal of power left it",
         "at the prompt of the failed check: RETURN for a shell, fsck -y, reboot",
         f"fsck -y ended with status {status.group(1).decode()}",
         "the guest then started without an input"]))
    put(target, "service.log", requests(directory_of(state)))
    states(Reference("pkg-add"), target, state, means1, means2)
    print("XR-3 written")


def xr2():
    done = {x[2]: x[3] for x in noted()
            if x[0] == "XR-2" and x[1] == "rep" and x[-1] == "good"}
    if not done:
        rig.fail("XR-2: no repetition")
    r = Reference("pkg-add")
    for which, number, state in (
            ("base", 1, "the state of XR-3 after its start, which XR-1 uses"),
            ("xk6", 2, "the state of XK-6 after the start")):
        if which not in done:
            continue
        run = directory_of(done[which])
        target = os.path.join(EVIDENCE, f"x-XR-2-{number}")
        put(target, "point.txt", text([state, "no removal of power"]))
        outputs(run, target)
        put(target, "service.log", requests(run))
        m = {label: measurement(os.path.join(run, "o", label + ".measure"))
             for label in ("state", "after-check-n", "after-check-f")}
        for label, one, other in (("check-n", "state", "after-check-n"),
                                  ("check-f", "after-check-n", "after-check-f")):
            keys = changed(r, m[one], m[other])
            put(target, f"changes-of-{label}.txt", text(
                [f"# {len(keys)} paths changed while this check ran"]
                + [described(k, m[one], m[other]) for k in keys]))
    print("XR-2 written")


def sizes(run, mode):
    """The requests that the run of a preview mode made, between the two marks
    of the job, each with the size of the file in the local copy that answered
    it."""
    lines, inside = [], False
    for entry in first.read(os.path.join(run, "http.log")).decode("ascii").splitlines():
        words = entry.split()
        path = words[3]
        if path.startswith("/vt-007-mark/"):
            inside = path == f"/vt-007-mark/preview-{mode}-begin"
            continue
        if not inside:
            continue
        file = os.path.join(rig.WORK, "served", path.lstrip("/"))
        if path.endswith("/"):
            file = os.path.join(file, "index.html")
        size = os.path.getsize(file) if os.path.isfile(file) else "-"
        lines.append(f"{size!s:>12}  {' '.join(words[1:])}")
    return lines


def v1():
    done = {x[2]: x[3] for x in noted()
            if x[0] == "V-1" and x[1] == "rep" and x[-1] == "good"}
    if not done:
        rig.fail("V-1: no run")
    r = Reference("pkg-add")
    for which, number, state in (
            ("vlc", 1, "vlc, in the state from which XK-6 starts"),
            ("firefox", 2, "firefox-esr, removed for the purpose from vt007-du")):
        if which not in done:
            continue
        run = directory_of(done[which])
        target = os.path.join(EVIDENCE, f"x-V-1-{number}")
        put(target, "point.txt", text(["the preview of " + state, "no removal of power"]))
        outputs(run, target)
        for mode in ("s", "n"):
            put(target, f"requests-{mode}.txt", text(
                [f"# pkg_add -{mode}: size of the file in the local copy, and the request. The",
                 "# guest can have read less of a file than its size (received-*.txt, bytes",
                 "# that its network interface received)"] + sizes(run, mode)))
            m = [measurement(os.path.join(run, "o", f"{when}-{mode}.measure"))
                 for when in ("before", "after")]
            # every path: the two measurements are of one start, so that nothing
            # is taken out as varying
            keys = sorted(keys_that_differ(*m))
            put(target, f"changes-of-{mode}.txt", text(
                [f"# {len(keys)} paths differ after pkg_add -{mode} from before it"]
                + [described(k, *m) for k in keys]))
    print("V-1 written")


def main():
    a = sys.argv[1:]
    if len(a) > 1 and a[0] == "ref":
        for tool in a[1:]:
            reference(tool)
    elif len(a) > 1 and a[0] == "row":
        for name in a[1:]:
            row(name)
    elif a in (["xr3"], ["xr2"], ["v1"]):
        {"xr3": xr3, "xr2": xr2, "v1": v1}[a[0]]()
    else:
        rig.fail("usage: 70-power-evidence.py ref TOOL... | row ROW... | xr3 | xr2 | v1")
    return 0


if __name__ == "__main__":
    sys.exit(main())
