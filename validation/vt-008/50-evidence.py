#!/usr/bin/env python3
"""VT-008: the evidence of a run, from the work area into the repository.

usage: python3 -I -B validation/vt-008/50-evidence.py NAME RUN

RUN is the directory name of a run in the work area (runs/RUN). It is written
to evidence/NAME/:

  job.txt      what the job printed on the serial port, from its start to its
               end; control sequences and overwritten progress lines are
               removed, with the functions of validation/vt-007/50-evidence.py;
  the files that the job returned (command lines, outputs, statuses, times,
  requests, texts);
  paths-A-B.txt for two measurements A.measure and B.measure that the job
               made (NAME-a, NAME-b): every path that differs, with the
               function of validation/vt-007/50-evidence.py; the measurements
               themselves stay in the work area;
  service.log  the requests that the service of the rig received, without the
               requests of the rig itself (/rig/).

What the job wrote comes from the guest and is read as data. Nothing is
written when a file holds a line of a property of the host or of its
processor, or a string of the form of a public key or of a signature of
signify(1), a certificate, or a private key (H-005-05, section 10): the
program names the file and stops.

For a NAME that begins with "keys", "build", or "sign", every line with a
checksum is left out, because the archives of these runs hold public keys or
signed packages (H-005-03, section 10, item 7).
"""

import importlib.util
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
KEY_TEXT = re.compile(rb"\bRW[A-Za-z0-9+/]{52,}|-----BEGIN [A-Z ]*(CERTIFICATE|PRIVATE KEY)")


def job_output(serial):
    lines = e7.shown(serial).split(b"\n")
    try:
        start = next(i for i, x in enumerate(lines) if x == b"RIGSIGNAL job-start")
        end = next(i for i, x in enumerate(lines) if i > start and re.fullmatch(rb"=== job end [0-9]+", x))
    except StopIteration:
        rig.fail("the serial log holds no complete job")
    return b"\n".join(lines[start + 1:end + 1]) + b"\n"


def main():
    if len(sys.argv) != 3 or not common.common7.NAME.fullmatch(sys.argv[1]):
        rig.fail("usage: 50-evidence.py NAME RUN")
    name, run = sys.argv[1], os.path.join(rig.WORK, "runs", sys.argv[2])
    files = {"job.txt": job_output(common.read(os.path.join(run, "serial.log")))}
    source = os.path.join(run, "o")
    if os.path.isdir(source):
        for entry in sorted(os.listdir(source)):
            if entry.endswith(e7.COPIED):
                files[entry] = e7.shown(common.read(os.path.join(source, entry)))
        labels = sorted(n[:-len(".measure")] for n in os.listdir(source) if n.endswith(".measure"))
        groups = {}
        for label in labels:
            groups.setdefault(label.rsplit("-", 1)[0], []).append(label)
        for group in groups.values():
            for a, b in zip(group, group[1:]):
                count_a, count_b, lines = e7.differences(os.path.join(source, a + ".measure"),
                                                         os.path.join(source, b + ".measure"))
                text = (f"Paths that differ between the measurements {a} ({count_a} objects) and"
                        f" {b} ({count_b} objects): {len(lines)}\n") + "".join(x + "\n" for x in lines)
                files[f"paths-{a}-{b}.txt"] = text.encode("ascii")
    log = os.path.join(run, "http.log")
    if os.path.exists(log):
        files["service.log"] = b"".join(x for x in common.read(log).splitlines(True)
                                        if b" /rig/" not in x)
    if name.startswith(("keys", "build", "sign")):
        files = {entry: b"".join(x for x in data.splitlines(True)
                                 if not x.startswith((b"SHA256 (", b"RIGFILE ")))
                 for entry, data in files.items()}
    for entry, data in files.items():
        for pattern in (e7.FORBIDDEN, KEY_TEXT):
            if pattern.search(data):
                rig.fail(f"{entry} holds a line that may not be published; nothing is written")
    directory = os.path.join(HERE, "evidence", name)
    os.makedirs(directory, mode=0o755, exist_ok=True)
    for entry, data in files.items():
        path = os.path.join(directory, entry)
        with open(path, "wb") as f:
            f.write(data)
        os.chmod(path, 0o644)
    print(f"written: evidence/{name}/ ({' '.join(sorted(files))})")


if __name__ == "__main__":
    main()
