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
  requests of the rig itself (/rig/).

What the job wrote comes from the guest and is read as data. Nothing is
written when a line states a property of the host or of its processor
(H-005-01, section 10): the program names the file and stops.
"""

import os
import re
import sys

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
            if len(fields) == 3 and fields[0] == run and fields[2] == "good":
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


def evidence_of(run):
    directory = last_good(run)
    source = os.path.join(directory, "o")
    files = {}
    groups = {}
    for name in sorted(os.listdir(source)):
        path = os.path.join(source, name)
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
            files[name] = data
    for labels in groups.values():
        for a, b in zip(labels, labels[1:]):
            count_a, count_b, lines = differences(os.path.join(source, a + ".measure"),
                                                  os.path.join(source, b + ".measure"))
            text = (f"Paths that differ between the measurements {a} ({count_a} objects) and"
                    f" {b} ({count_b} objects): {len(lines)}\n") + "".join(x + "\n" for x in lines)
            files[f"paths-{a}-{b}.txt"] = text.encode("ascii")
    requests = [x for x in read(os.path.join(directory, "http.log")).splitlines(keepends=True)
                if b" /rig/" not in x]
    files["service.log"] = b"".join(requests)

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
