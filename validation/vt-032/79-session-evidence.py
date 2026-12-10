#!/usr/bin/env python3
"""VT-032, step 2: evidence of the package rounds, of the documentation run,
and of the setup run of the guest of the session, as extracts.

usage: python3 validation/vt-032/79-session-evidence.py NAME SETUP-RUN

  NAME        the guest of the session; its runs NAME-packages-N and
              NAME-docs-1 are read
  SETUP-RUN   the setup run whose changes are the recorded disk state

The serial output of these runs holds whole files of packages and of the
release: readme files and manual pages. They are not committed (acceptance
criterion 7 of H-001-04). This program stores what the record needs:

  packages-guest.txt   for each round of 80-session.py packages: what the
                       guest printed between the markers of guest-packages.sh,
                       and the requests for package files with their status;
                       from the documentation run: the packages installed on
                       request, the number of packages with a signature in
                       their packing list, and their signature lines
  session-setup.txt    the output of guest-setup.sh: each change with the
                       documentation that it follows (quoted lines), without
                       the manual page of xfce4-session that it prints at the
                       end; of the example autostart entry of at-spi2-core
                       only the keys that the launcher entry uses
"""

import os
import re
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

PREFIX = "/pub/OpenBSD/8.0/packages/amd64/"


def serial(run):
    with open(os.path.join(rig.WORK, "runs", run, "serial.log"), "rb") as f:
        return f.read().decode("utf-8", "replace").replace("\r", "").split("\n")


def section(lines, begin, end):
    start = next(i for i, line in enumerate(lines) if line == begin)
    stop = next(i for i in range(start, len(lines)) if lines[i].startswith(end))
    return lines[start:stop + 1]


def packages(name):
    out = ["Package rounds in the guest of the session (VT-032, step 2, WP-1)", "",
           "Each round: 80-session.py packages starts the guest, delivers guest-packages.sh",
           "(design rule 1), and the guest runs pkg_add -v -I xfce mousepad py3-atspi.",
           "After a failed round the host added the package files that the guest had asked",
           "for and the local copy lacked (22-packages.sh missing).", ""]
    number = 1
    while os.path.isdir(os.path.join(rig.WORK, "runs", f"{name}-packages-{number}")):
        run = f"{name}-packages-{number}"
        out.append(f"=== round {number}: {run}")
        out += ["  | " + line for line in section(serial(run), "=== guest-packages begin",
                                                   "=== guest-packages end")]
        with open(os.path.join(rig.WORK, "runs", run, "http.log"), encoding="utf-8") as f:
            requests = [line.split() for line in f]
        files = [(r[1], r[3][len(PREFIX):]) for r in requests
                 if len(r) > 3 and r[3].startswith(PREFIX) and r[3].endswith(".tgz")]
        others = [f"{r[1]} {r[3]}" for r in requests
                  if len(r) > 3 and not (r[3].startswith(PREFIX) and r[3].endswith(".tgz"))]
        out.append(f"  requests for package files: {len(files)}, answered "
                   f"{sum(1 for s, _ in files if s == '200')}, not found "
                   f"{sum(1 for s, _ in files if s == '404')}")
        missing = sorted({n for s, n in files if s == "404"})
        if missing:
            out.append("  not found: " + " ".join(missing))
        out.append("  other requests: " + "; ".join(others))
        out.append("")
        number += 1

    docs = serial(f"{name}-docs-1")
    out.append(f"=== state after the rounds, from the documentation run {name}-docs-1")
    part = section(docs, "--- packages installed on request (pkg_info -m)",
                   "--- readme files of the packages")
    out += ["  | " + line for line in part[:-1]]
    out.append("  | --- names of the readme files that the packages installed")
    listing = section(docs, "--- readme files of the packages", "--- /usr/local/share")
    out += ["  | " + line.split()[-1] for line in listing[2:-1] if line.strip()]
    return out


def setup(run):
    lines = section(serial(run), "=== guest-setup begin", "=== documentation of the session")
    out = ["Changes of the guest for the graphical session (VT-032, step 2, WP-3)", "",
           f"Run: {run}. Output of guest-setup.sh on the serial port. Each change S-2 to S-5 (S-1 was dropped)",
           "is preceded by the lines of the documentation in the guest that it follows.",
           "Removed here: the example autostart entry of at-spi2-core except the keys that",
           "the entry of the launcher uses, and the manual page of xfce4-session, which the",
           "program prints at the end.", ""]
    example = False
    for line in lines[:-1]:
        if line.startswith("--- form of an autostart entry"):
            example = True
            out.append(line)
            continue
        if example and line.startswith("--- "):
            example = False
        if example and not re.match(r"\[Desktop Entry\]|Type=|Name=|Exec=", line):
            continue
        out.append(line)
    tail = serial(run)
    groups = section(tail, "=== groups of the test user, unchanged", "=== guest-setup end")
    out += ["[manual page of xfce4-session removed]"] + groups
    return out


def main():
    if len(sys.argv) != 3:
        rig.fail("usage: 79-session-evidence.py NAME SETUP-RUN")
    rig.write_evidence("packages-guest.txt", packages(sys.argv[1]))
    rig.write_evidence("session-setup.txt", setup(sys.argv[2]))


if __name__ == "__main__":
    main()
