#!/usr/bin/env python3
"""VT-032, step 3, WP-2: the distribution file of the test port.

usage: python3 -I validation/vt-032/95-distfile.py [--evidence]

Makes vt032probe-1.0.tar.gz from the files of testport/source, twice, and
fails when the two results differ. The archive is the same for every run:
its members are sorted by name, with a fixed time, owner, and mode, and the
gzip header carries no time and no name. The file is written to
served/vt-032/distfiles/ of the work area, where the service of the rig
offers it to the guest (SITES of the port).

The same procedure computes the lines of distinfo (SHA-256 in base64, and
the size, in the form of the ports tree). When testport/vt032probe/distinfo
does not exist, it is written. When it exists and differs from what was
computed, the procedure fails, and nothing is offered: the checksum exists
on the host before the guest sees the file (H-001-05, design rule 3).

With --evidence, evidence/distfile.txt is written, and a control is run:
the computed lines are compared with a copy of distinfo in the work area
whose checksum has one character changed, and the comparison must refuse
it.
"""

import base64
import calendar
import gzip
import hashlib
import io
import os
import sys
import tarfile

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

DISTNAME = "vt032probe-1.0"
ARCHIVE = DISTNAME + ".tar.gz"
SOURCE = os.path.join(rig.HERE, "testport", "source")
DISTINFO = os.path.join(rig.HERE, "testport", "vt032probe", "distinfo")
OFFER = os.path.join(rig.WORK, "served", "vt-032", "distfiles")
MTIME = calendar.timegm((2026, 12, 11, 0, 0, 0))     # fixed time of every member


def member(name, mode, data=None):
    info = tarfile.TarInfo(f"{DISTNAME}/{name}" if name else DISTNAME)
    info.mtime = MTIME
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    info.mode = mode
    if data is None:
        info.type = tarfile.DIRTYPE
    else:
        info.size = len(data)
    return info


def build():
    """Return the bytes of the archive, made from the files as they are now."""
    names = sorted(os.listdir(SOURCE))
    for name in names:
        if not os.path.isfile(os.path.join(SOURCE, name)) or name.startswith("."):
            rig.fail(f"not a plain source file: {name}")
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        tar.addfile(member("", 0o755))
        for name in names:
            with open(os.path.join(SOURCE, name), "rb") as f:
                data = f.read()
            tar.addfile(member(name, 0o644, data), io.BytesIO(data))
    packed = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=packed, mtime=0, compresslevel=9) as z:
        z.write(raw.getvalue())
    return packed.getvalue(), names


def distinfo_lines(data):
    digest = base64.b64encode(hashlib.sha256(data).digest()).decode()
    return [f"SHA256 ({ARCHIVE}) = {digest}", f"SIZE ({ARCHIVE}) = {len(data)}"]


def differs(path, computed):
    """True when the distinfo file at path differs from the computed lines."""
    with open(path, encoding="ascii") as f:
        return f.read().split("\n")[:-1] != computed


def control(computed):
    """A copy of distinfo with one changed character must be refused."""
    copy = os.path.join(rig.WORK, "vt032-distinfo-changed")
    with open(DISTINFO, encoding="ascii") as f:
        text = f.read()
    at = text.index(" = ") + 3
    changed = text[:at] + ("B" if text[at] != "B" else "C") + text[at + 1:]
    with open(copy, "w", encoding="ascii") as f:
        f.write(changed)
    refused = differs(copy, computed)
    return ["", "Control: a copy of distinfo whose checksum has its first character changed",
            f"(work area, {os.path.basename(copy)}): "
            + ("refused, as the procedure refuses a committed distinfo that differs."
               if refused else "NOT refused")], refused


def main():
    evidence = sys.argv[1:] == ["--evidence"]
    if sys.argv[1:] and not evidence:
        rig.fail("usage: 95-distfile.py [--evidence]")
    first, names = build()
    second, _ = build()
    lines = ["The distribution file of the test port (VT-032, step 3, WP-2, E-2)", "",
             f"Members, in this order: {DISTNAME}/ and " + ", ".join(names) + " of testport/source;",
             "time 2026-12-11 00:00 UTC, owner 0, group 0, mode 0644 (directory 0755);",
             "gzip without time and name, level 9.", "",
             f"First build:  {len(first)} bytes, SHA-256 {hashlib.sha256(first).hexdigest()}",
             f"Second build: {len(second)} bytes, SHA-256 {hashlib.sha256(second).hexdigest()}"]
    if first != second:
        print("\n".join(lines))
        rig.fail("the two builds of the distribution file differ")
    lines.append("The two builds are equal.")
    computed = distinfo_lines(first)
    if os.path.exists(DISTINFO):
        with open(DISTINFO, encoding="ascii") as f:
            committed = f.read().split("\n")[:-1]
        if differs(DISTINFO, computed):
            print("\n".join(lines + ["computed distinfo:"] + computed + ["distinfo of the port:"]
                            + committed))
            rig.fail(f"{DISTINFO} differs from the distribution file")
        lines.append("distinfo of the port equals the computed lines:")
    else:
        with open(DISTINFO, "w", encoding="ascii") as f:
            f.write("\n".join(computed) + "\n")
        lines.append("distinfo of the port did not exist and was written:")
    lines += ["  " + line for line in computed]
    os.makedirs(OFFER, mode=0o700, exist_ok=True)
    target = os.path.join(OFFER, ARCHIVE)
    with open(target + ".new", "wb") as f:
        f.write(first)
    os.replace(target + ".new", target)
    lines.append(f"Offered to the guest: vt-032/distfiles/{ARCHIVE} of the service of the rig.")
    if evidence:
        more, refused = control(computed)
        lines += more
        if not refused:
            print("\n".join(lines))
            rig.fail("the control was not refused")
    print("\n".join(lines))
    if evidence:
        rig.write_evidence("distfile.txt", lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
