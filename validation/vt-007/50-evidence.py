#!/usr/bin/env python3
"""VT-007: the evidence of the runs, from the work area into the repository.

usage: python3 -I -B validation/vt-007/50-evidence.py RUN...

RUN is a name of 40-rows.py that has a good result. For each, the last good
run is taken and written to evidence/RUN/:

  the outputs of the job: command lines, both outputs, exit statuses, times,
  requests with their sizes, transcripts of the console (of an overwritten
  line, the last text), read-backs;
  paths-A-B.txt for each two successive measurements A and B: every path that
  was added, removed or changed, with the attributes that differ (also when
  there is none; the measurements themselves stay in the work area);
  service.log: the requests that the service of the rig received, without the
  requests of the rig itself (/rig/);
  m-durations.txt (the runs of rows M): of each command of the check the first
  five runs whose duration no pause of the heat guard touched (H-005-01,
  section 10), with the bytes received. Of rows M the files of those runs are
  stored under the numbers 1 to 5 of their order, and service.log holds the
  requests of those runs and of the commands at the console and of the other
  user; the other requests are left out. Which runs of the guest they are
  follows from rig.log and http.log in the work area. The service.log of these
  two rows is ordered by command and has no times; no amount and no duration
  is taken from it.

What the job wrote comes from the guest and is read as data. Nothing is
written when a line states a property of the host or of its processor
(H-005-01, section 10): the program names the file and stops.
"""

import calendar
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-027"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import records  # noqa: E402
import rig  # noqa: E402

COPIED = (".cmd", ".out", ".err", ".status", ".time", ".net", ".tty", ".tty-status", ".txt")
NOT_COPIED = {"dbupdate.sh"}       # a file of OpenBSD; the record states its SHA-256
FORBIDDEN = re.compile(rb"cpu[0-9]+:|\b[0-9.]+ ?[MG]Hz\b|\b(vmx|svm)\b|(VMX|SVM)/"
                       rb"|load average|temperature|^guard:|pause detected", re.I | re.M)
ESCAPE = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b[=>]")


def shown(data):
    """A transcript of the console as text: without the control sequences,
    and of a line that the tool overwrote (a progress meter), the last text
    that is not blank."""
    data = ESCAPE.sub(b"", data).replace(b"\r\n", b"\n")
    return b"\n".join(next((part for part in reversed(line.split(b"\r")) if part.strip()), b"")
                      for line in data.split(b"\n"))


def read(path):
    with open(path, "rb") as f:
        return f.read()


def last_good(run):
    found = None
    with open(os.path.join(rig.WORK, "vt-007", "results.txt"), encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) == 3 and fields[0] == run and fields[2] in ("good", "recovered"):
                found = fields[1]
    if not found:
        rig.fail(f"{run}: no good run")
    return os.path.join(rig.WORK, "runs", found)


def measurement(path):
    """The records of a measurement, by what they name."""
    objects, inside = {}, False
    for line in read(path).decode("ascii").splitlines():
        if line.startswith("=== measurement begin"):
            inside = True
        elif line == "=== measurement end":
            return objects
        elif inside and not line.startswith("#"):
            fields = line.split(" ")
            if fields[0] == "x":
                objects["content of " + fields[1]] = fields[2:]
            elif fields[0] == "v":
                objects["value " + fields[1]] = fields[2:]
            else:
                objects[fields[1]] = fields
    rig.fail(f"{path}: the measurement has no end")


def differences(first, second):
    a, b = measurement(first), measurement(second)
    lines = []
    for key in sorted(set(a) | set(b)):
        if key not in b:
            lines.append(f"removed {key}")
        elif key not in a:
            lines.append(f"added   {key}")
        elif a[key] != b[key]:
            if len(a[key]) == len(records.FIELDS):
                names = [n for n, x, y in zip(records.FIELDS, a[key], b[key]) if x != y]
                lines.append(f"changed {key} ({', '.join(names)})")
            else:
                lines.append(f"changed {key}")
    return len(a), len(b), lines


M_RUN = re.compile(r"(m[0-9]+)-(syspatch|pkg-add|fw-update)\.")
M_USED = 5
M_CHECK = re.compile(r"m[0-9]+-(syspatch|pkg-add|fw-update)")
M_TOOLS = ("syspatch", "pkg-add", "fw-update")


def pauses(directory):
    """The pauses that the rig detected, as intervals of the clock of the
    host. rig.log counts from the start of QEMU; its last line was written when
    the file was last changed."""
    path = os.path.join(directory, "rig.log")
    lines = read(path).decode("utf-8", "replace").splitlines()
    times = [float(m.group(1)) for m in (re.match(r" *([0-9.]+)s ", x) for x in lines) if m]
    start = os.path.getmtime(path) - times[-1]
    found = []
    for line in lines:
        m = re.match(r" *([0-9.]+)s  pause detected \(.*\): ([0-9.]+) s", line)
        if m:
            end = start + float(m.group(1))
            found.append((end - float(m.group(2)), end))
    return found


def check_durations(directory, source):
    """m-durations.txt, and the runs of the commands that are stored: from the
    name that the job gave to the name under which they are stored."""
    marks = {}
    for line in read(os.path.join(directory, "http.log")).decode("ascii", "replace").splitlines():
        m = re.match(r"(\S+) \d+ GET /vt-007-mark/(m[0-9]+-[a-z-]+)-(begin|end) ", line)
        if m:
            stamp = calendar.timegm(time.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ"))
            marks.setdefault(m.group(2), {})[m.group(3)] = stamp
    stopped = pauses(directory)
    stored, text = {}, []
    for tool in M_TOOLS:
        chosen = []
        for i in range(1, 100):
            name = f"m{i}-{tool}"
            if name not in marks or len(chosen) == M_USED:
                continue
            # the stamps of the log have whole seconds
            begin, end = marks[name]["begin"] - 1, marks[name]["end"] + 2
            if any(a < end and b > begin for a, b in stopped):
                continue
            chosen.append(name)
        if len(chosen) < M_USED:
            rig.fail(f"{tool}: only {len(chosen)} runs without a pause; run the row again")
        stored.update({name: f"m{n}-{tool}" for n, name in enumerate(chosen, 1)})
        seconds, received, requests = [], [], []
        for name in chosen:
            one = lambda suffix: read(os.path.join(source, name + suffix)).decode("ascii")
            seconds.append(float(one(".time")))
            total = re.search(r"sum: (\d+) bytes in (\d+) connections", one(".net"))
            received.append(int(total.group(1)))
            requests.append(int(total.group(2)))
        text.append(f"{read(os.path.join(source, chosen[0] + '.cmd')).decode('ascii').strip()}\n"
                    f"  duration in seconds: {' '.join(f'{x:.1f}' for x in seconds)}"
                    f" (from {min(seconds):.1f} to {max(seconds):.1f})\n"
                    f"  bytes received: {' '.join(map(str, received))}\n"
                    f"  connections: {' '.join(map(str, requests))}\n")
    head = ("The complete check: of each command the first five runs whose duration no\n"
            "pause of the heat guard touched, numbered in their order.\n\n")
    return stored, (head + "".join(text)).encode("ascii")


def service_log(lines, stored):
    """The requests of a run. Of rows M (STORED is not None) only those of the
    stored checks, under their new names, and of the commands at the console
    and of the other user; grouped by command, inside a command in their order,
    and without the times."""
    if stored is None:
        return b"".join(lines)
    blocks, window = {}, None
    for line in lines:
        request = line.split(b" ", 1)[1]
        mark = re.search(rb"GET /vt-007-mark/([a-z0-9-]+)-(begin|end) ", request)
        if mark and mark.group(2) == b"begin":
            window = mark.group(1).decode("ascii")
        if window is None:
            rig.fail(f"a request outside every command: {line!r}")
        name = stored.get(window) if M_CHECK.fullmatch(window) else window
        if name is not None:
            if mark:
                request = request.replace(f"/vt-007-mark/{window}-".encode("ascii"),
                                          f"/vt-007-mark/{name}-".encode("ascii"))
            blocks.setdefault(name, []).append(request)
        if mark and mark.group(2) == b"end":
            window = None
    order = [f"m{n}-{tool}" for tool in M_TOOLS for n in range(1, M_USED + 1)]
    order += [f"m-{tool}-tty" for tool in M_TOOLS] + [f"m-user-{tool}" for tool in M_TOOLS]
    if sorted(blocks) != sorted(order):
        rig.fail(f"the commands of the log are not those of the rows: {sorted(blocks)}")
    return b"".join(line for name in order for line in blocks[name])


def evidence_of(run):
    directory = last_good(run)
    source = os.path.join(directory, "o")
    files = {}
    groups = {}
    stored = None
    if run.startswith("m-"):
        stored, files["m-durations.txt"] = check_durations(directory, source)
    for name in sorted(os.listdir(source)):
        path = os.path.join(source, name)
        m = M_RUN.match(name)
        target_name = name
        if stored is not None and m:
            check = f"{m.group(1)}-{m.group(2)}"
            if check not in stored:
                continue
            target_name = stored[check] + name[len(check):]
        if name.endswith(".measure"):
            label = name[:-len(".measure")]
            groups.setdefault(label.rsplit("-", 1)[0], []).append(label)
        elif name.endswith(".measure-err"):
            if os.path.getsize(path):
                files[name + ".txt"] = read(path)
        elif name.endswith(COPIED) and name not in NOT_COPIED:
            data = read(path)
            if name.endswith(".tty"):
                data = shown(data)
            files[target_name] = data
    for labels in groups.values():
        for a, b in zip(labels, labels[1:]):
            count_a, count_b, lines = differences(os.path.join(source, a + ".measure"),
                                                  os.path.join(source, b + ".measure"))
            text = (f"Paths that differ between the measurements {a} ({count_a} objects) and"
                    f" {b} ({count_b} objects): {len(lines)}\n") + "".join(x + "\n" for x in lines)
            files[f"paths-{a}-{b}.txt"] = text.encode("ascii")
    requests = [x for x in read(os.path.join(directory, "http.log")).splitlines(keepends=True)
                if b" /rig/" not in x]
    files["service.log"] = service_log(requests, stored)

    for name, data in files.items():
        found = FORBIDDEN.search(data)
        if found:
            rig.fail(f"{run}: {name} holds {found.group(0)!r}; nothing was written")
    target = os.path.join(HERE, "evidence", run)
    os.makedirs(target, exist_ok=True)
    for name in os.listdir(target):
        if name not in files:
            os.unlink(os.path.join(target, name))
    for name, data in files.items():
        with open(os.path.join(target, name), "wb") as f:
            f.write(data)
    print(f"{run}: {len(files)} files from {os.path.basename(directory)},"
          f" {sum(len(d) for d in files.values())} bytes")


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 50-evidence.py RUN...")
    for run in sys.argv[1:]:
        evidence_of(run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
