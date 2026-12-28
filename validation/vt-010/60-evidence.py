#!/usr/bin/env python3
"""VT-010: the evidence of the runs, from the work area into the repository.

usage: python3 -I -B validation/vt-010/60-evidence.py CASE...

CASE is a case of 50-rows.py that has a good result. For each, the last good
run is taken and written to evidence/CASE/, in the form of
validation/vt-007/50-evidence.py, whose functions are used unchanged: the
command lines, both outputs, the exit statuses and times, the captured
packets, the installed packages and their recorded signer and origin, the
space of the filesystems, paths-A-B.txt for each two successive measurements,
and service.log, the requests that the service of the rig received.

Of a list of differing paths with more than LONG lines, which is that of an
installation of the working set, the evidence holds the paths outside
/usr/local and, of those below it, the number in each directory of up to three
components; the full list stays in the state of the task. Of a case that
installs the working set, against-closure.txt states the installed packages
against the closure of row C-1.

No package and no key is copied. Nothing is written when a file holds a line
of a property of the host, or a string of the form of a public key or of a
signature of signify(1), a certificate, or a private key: the program names
the file and stops.
"""

import collections
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

e7 = common.load("evidence007", os.path.join(common.TOP, "vt-007", "50-evidence.py"))
KEY_TEXT = re.compile(rb"\bRW[A-Za-z0-9+/]{52,}|-----BEGIN [A-Z ]*(CERTIFICATE|PRIVATE KEY)")


def last_good(case):
    found = None
    with open(os.path.join(common.WORK, "results.txt"), encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) == 3 and fields[0] == case and fields[2] == "good":
                found = fields[1]
    if not found:
        rig.fail(f"{case}: no good run")
    return os.path.join(rig.WORK, "runs", found)


LONG = 20000
BELOW_LOCAL = re.compile(rb"^(added|removed|changed)\s+/usr/local/[^\n]*\n", re.M)


def shorten(case, directory):
    for name in sorted(os.listdir(directory)):
        if not name.startswith("paths-"):
            continue
        path = os.path.join(directory, name)
        lines = common.read(path).decode("utf-8").splitlines()
        if len(lines) <= LONG:
            continue
        full = os.path.join(common.WORK, "paths")
        os.makedirs(full, exist_ok=True)
        with open(os.path.join(full, f"{case}-{name}"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        outside, below = [], collections.Counter()
        for line in lines[1:]:
            action, what = line.split(None, 1)
            what = what.split(" (")[0]
            if what.startswith("/usr/local/"):
                parts = what.split("/")[1:-1][:3]
                below[action, "/" + "/".join(parts)] += 1
            else:
                outside.append(line)
        out = [lines[0], "",
               "The list is long: the paths outside /usr/local are listed, those below it are",
               "counted by directory. The full list stays in the work area.", "",
               f"Outside /usr/local: {len(outside)}"] + outside
        out += ["", f"Below /usr/local: {sum(below.values())}"]
        out += [f"{action}\t{count}\t{directory_}" for (action, directory_), count
                in sorted(below.items())]
        text = "\n".join(out) + "\n"
        if Forbidden().search(text.encode("utf-8")):
            rig.fail(f"{case}: the summary of {name} holds a line that may not be published")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)


def against_closure(directory):
    """The installed packages of an installation of the working set against
    the files that row C-1 computed for the medium."""
    path = os.path.join(directory, "install-after-installed.txt")
    if not os.path.isfile(path):
        return
    installed = set(common.read(path).decode("ascii").split())
    computed = set()
    with open(os.path.join(HERE, "evidence", "closure", "c1.tsv"), encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) == 5 and fields[2] != "file on the medium":
                computed.add(fields[2])
    computed |= {n + v for n, v in (("kulea-test-daemon", "-0.1.0"), ("kulea-test-same", "-0.1.0"),
                                    ("kulea-test-config", "-80.0.0"))}
    out = [f"computed (row C-1, with the three test packages): {len(computed)}",
           f"installed: {len(installed)}",
           f"computed and installed: {len(computed & installed)}",
           "computed and not installed:"] + sorted(computed - installed)
    out += ["installed and not computed:"] + sorted(installed - computed)
    with open(os.path.join(directory, "against-closure.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(out) + "\n")


class Forbidden:
    """The patterns of VT-007 and the keys, as one test."""

    host = e7.FORBIDDEN

    def search(self, data):
        # A long list of paths is checked as it is written: shorten() counts
        # the paths below /usr/local by directory and checks what it wrote.
        # A file of a package may carry a name that a pattern matches.
        if data.startswith(b"Paths that differ") and data.count(b"\n") > LONG:
            data = BELOW_LOCAL.sub(b"", data)
        return self.host.search(data) or KEY_TEXT.search(data)


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 60-evidence.py CASE...")
    e7.HERE = HERE
    e7.last_good = last_good
    e7.FORBIDDEN = Forbidden()
    for case in sys.argv[1:]:
        e7.evidence_of(case)
        directory = os.path.join(HERE, "evidence", case)
        shorten(case, directory)
        against_closure(directory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
