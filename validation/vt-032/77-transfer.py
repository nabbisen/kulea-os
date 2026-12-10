#!/usr/bin/env python3
"""VT-032, step 2, WP-4: transfer of files with the second disk.

usage: python3 validation/vt-032/77-transfer.py NAME

  NAME   the guest of the session (guests/NAME.qcow2). It starts with
         "snapshot": nothing reaches its disk image.

1. The host builds an archive of a text file and a binary file and writes it
   to the raw image of the second disk (transfer.py).
2. The guest reads it, prints the SHA-256 of each file, makes two result
   files, prints their SHA-256, and writes their archive to the raw device
   (guest-transfer.sh, delivered under design rule 1).
3. The host compares the checksums of both directions. It reads the archive
   of the guest as data under design rule 2 and stores the files under names
   that it chooses: runs/NAME-transfer-N/result-1 and result-2.
4. The host builds an archive with members that break design rule 2 and
   shows that the reader rejects each of them. No guest takes part.

Writes evidence/transfer.txt.
"""

import hashlib
import io
import os
import re
import sys
import tarfile

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure files beside this one)
import transfer  # noqa: E402

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
TEXT = ("Text file of the host for the second disk of the guest.\n"
        "Second line, with characters that a shell would treat: $HOME * ; | &\n").encode()
RIGFILE = re.compile(r"RIGFILE (in|out) ([0-9a-f]{64}) ([a-z0-9][a-z0-9._-]{0,63})")


def binary():
    """64 KiB that the host can make again: a chain of SHA-256 values."""
    block, data = b"kulea VT-032 WP-4", b""
    while len(data) < 64 * 1024:
        block = hashlib.sha256(block).digest()
        data += block
    return data[:64 * 1024]


def bad_archives():
    """Archives that break design rule 2, each built on the host."""
    def build(*members):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for name, kind, data in members:
                info = tarfile.TarInfo(name)
                info.type = kind
                if kind == tarfile.SYMTYPE:
                    info.linkname = "/etc/passwd"
                info.size = len(data) if kind == tarfile.REGTYPE else 0
                archive.addfile(info, io.BytesIO(data) if kind == tarfile.REGTYPE else None)
        return buffer.getvalue()
    regular = tarfile.REGTYPE
    return [
        ("a member whose name leaves the directory",
         build(("out-text.txt", regular, b"x\n"), ("../outside.txt", regular, b"x\n"))),
        ("a member with a directory in its name", build(("sub/out.txt", regular, b"x\n"))),
        ("a symbolic link", build(("link", tarfile.SYMTYPE, b""))),
        ("a directory", build(("dir", tarfile.DIRTYPE, b""))),
        ("a name with a character outside the set", build(("Out.txt", regular, b"x\n"))),
        ("the same name twice", build(("a.txt", regular, b"1\n"), ("a.txt", regular, b"2\n"))),
        ("a member larger than the limit",
         build(("big.bin", regular, bytes(transfer.MAX_FILE + 1)))),
    ]


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 77-transfer.py NAME")
    name = sys.argv[1]
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-transfer-{number}")
        if not os.path.exists(run):
            break

    sent = [("in-text.txt", TEXT), ("in-binary.bin", binary())]
    guest = rig.Guest(run, disk, ["snapshot", "transfer"])
    image = os.path.join(run, "transfer.img")
    transfer.write_archive(image, sent)
    result = {}

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        result["status"] = rig.run_file(g, os.path.join(rig.HERE, "guest-transfer.sh"), 600)
        g.power_down()

    if not rig.operate(guest, steps):
        sys.exit(1)

    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = f.read().replace("\r", "")
    section = text[text.rindex("=== guest-transfer begin"):]
    section = section[:section.index("=== guest-transfer end")]
    reported = {"in": {}, "out": {}}
    for line in section.split("\n"):
        found = RIGFILE.fullmatch(line)
        if found:
            reported[found.group(1)][found.group(3)] = found.group(2)

    problems = []
    lines = ["Transfer of files with the second disk (VT-032, step 2, WP-4)", "",
             f"Run: {os.path.basename(run)}, guest {name} with \"snapshot\" and \"transfer\".",
             f"Exit status of guest-transfer.sh: {result['status']}", "",
             "Into the guest: file, size, SHA-256 on the host, SHA-256 in the guest, result"]
    for file_name, data in sent:
        mine = transfer.sha256(data)
        theirs = reported["in"].get(file_name, "(none)")
        verdict = "agrees" if mine == theirs else "DIFFERS"
        problems += [] if mine == theirs else [f"into the guest: {file_name}"]
        lines.append(f"  {file_name}\t{len(data)}\t{mine}\t{theirs}\t{verdict}")
    if sorted(reported["in"]) != sorted(n for n, _ in sent):
        problems.append("the guest received other files than the host sent")

    lines += ["", "Out of the guest: member, size, SHA-256 printed by the guest, SHA-256 on the host,",
              "name on the host, result"]
    try:
        received = transfer.read_archive(image)
    except transfer.Rejected as error:
        received = []
        problems.append(f"the archive of the guest was rejected: {error}")
    for index, (member, data) in enumerate(received, 1):
        stored = f"result-{index}"
        with open(os.path.join(run, stored), "wb") as f:
            f.write(data)
        mine = transfer.sha256(data)
        theirs = reported["out"].get(member, "(none)")
        verdict = "agrees" if mine == theirs else "DIFFERS"
        problems += [] if mine == theirs else [f"out of the guest: {member}"]
        lines.append(f"  {member}\t{len(data)}\t{theirs}\t{mine}\t{stored}\t{verdict}")
    names = [member for member, _ in received]
    if sorted(names) != sorted(reported["out"]):
        problems.append("the archive holds other files than the guest reported")
    data = dict(received)
    if data.get("out-binary.bin") != sent[1][1] * 2:
        problems.append("out-binary.bin is not the binary file of the host twice")
    lines += ["", "The binary result is the binary file of the host twice: "
              + ("confirmed on the host" if "out-binary.bin" in data and
                 data["out-binary.bin"] == sent[1][1] * 2 else "NOT confirmed")]
    lines += ["", "Text result of the guest (result-1 if it is out-text.txt):"]
    lines += ["  | " + line for line in data.get("out-text.txt", b"").decode(
        "ascii", "replace").rstrip("\n").split("\n")]

    lines += ["", "Device and accounts in the guest (serial port):"]
    keep = False
    for line in section.split("\n"):
        if line.startswith("--- disks"):
            keep = True
        elif line.startswith("--- into the guest"):
            keep = False
        if keep:
            lines.append("  | " + line)

    lines += ["", "Archives that break design rule 2, built on the host, read by the same reader:"]
    bad = os.path.join(run, "bad.img")
    for title, content in bad_archives():
        with open(bad, "wb") as f:
            f.write(content)
        try:
            transfer.read_archive(bad)
            lines.append(f"  {title}: ACCEPTED")
            problems.append(f"accepted: {title}")
        except transfer.Rejected as error:
            lines.append(f"  {title}: rejected ({error})")
    os.unlink(bad)

    lines += ["", "Result: " + ("both directions agree, and each bad archive was rejected"
                                if not problems else "FAILED: " + "; ".join(problems))]
    rig.write_evidence("transfer.txt", lines)
    if problems or result["status"] != 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
