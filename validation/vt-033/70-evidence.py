#!/usr/bin/env python3
"""VT-033: the stored evidence, from the results and runs of the work area.

usage: python3 -I -B validation/vt-033/70-evidence.py

From the run of 20-disks.py, the listing of the disk of the inputs. From
results/CASE of the work area (30-run.py): the command, the status, and
both outputs of each invocation of the prototype, the readings, the outcome,
and the specification as read where it is not media.spec. From the runs of 40-start.py that are named in STARTS: what the shell
of the installer sent, the screens at the first question, at the shell, and
after the halt, the comparison of the image, and for legacy BIOS the screen of
the boot loader without the lines of the firmware.

No stored file holds a time of a step or a duration (H-006-02, section 6): the
dates of "ls -l" are removed, the line in which "dd" says how long it took, the
first word of the identifier of a filesystem in the output of "dumpfs", which
is the time at which the filesystem was made, the time in a warning of a
library, and the first and last line of a transcript of "script".

Left out: every file that holds a time of a step (*.time, *.times), the serial
logs (those of the jobs hold checksums of the files that went in, keys among
them), signature files, and the other screens of a start before the first
question, which can show the banner of the firmware. A line "bios0: vendor" is dropped:
the version string of the legacy BIOS firmware names the distribution of the
host.
"""

import os
import re
import shutil
import struct
import sys
import tarfile
import zlib

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

EVIDENCE = os.path.join(HERE, "evidence")
RESULTS = os.path.join(common.WORK, "results")
KEEP = re.compile(r"(\.(cmd|out|err|status|tty|tty-status)|\.txt|^outcome|^content\.list)$")
# run directory of the work area: name in the evidence (set when the runs exist)
# lines "NAME RUNDIRECTORY [FRAME]"; FRAME is the capture of a start through legacy
# BIOS firmware that shows the boot loader, stored as loader.png without the
# lines of the firmware at its top
STARTS = os.path.join(common.WORK, "starts")
FIRMWARE_ROWS = 96      # six lines of text of 16 rows each
SCREENS = ("first-question.png", "shell.png", "halted.png")


# a line of "ls -l": the date of a file on the image is the time of a step
DATED = re.compile(rb"^([-dl][-rwxsStT]{9} +\d+ +\S+ +\S+ +\d+) +[A-Z][a-z]{2} +\d+ +[\d:]+ (.*)$")


# the identifier of a filesystem: the time at which it was made, and a number
IDENTIFIER = re.compile(rb"^(id\s+\[ )[0-9a-f]+( [0-9a-f]+ \])$")
# the line in which dd says how long it took
TOOK = re.compile(rb"^\d+ bytes transferred in [0-9.]+ secs ")
# the time in a warning of a library of GLib
LOGTIME = re.compile(rb"(\*\*: )\d\d:\d\d:\d\d\.\d+(:)")


def text(data):
    lines = data.replace(b"\r", b"").split(b"\n")
    return b"\n".join(LOGTIME.sub(rb"\1(time)\2",
                                  IDENTIFIER.sub(rb"\1(time)\2", DATED.sub(rb"\1 \2", x)))
                      for x in lines
                      if not x.startswith((b"bios0: vendor", b"Script started on ",
                                           b"Script done on ")) and not TOOK.match(x))


def put(source, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(source, "rb") as f:
        data = f.read()
    if not target.endswith(".png"):
        data = text(data)
    with open(target, "wb") as f:
        f.write(data)


def cut(source, target, rows):
    """The capture SOURCE, a PNG of 8 bits of red, green, and blue, without its
    first ROWS rows of pixels, as the file TARGET."""
    with open(source, "rb") as f:
        data = f.read()
    at, packed = 8, b""
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IHDR":
            width, height, depth, colour, _, _, interlace = struct.unpack(
                ">IIBBBBB", data[at + 8:at + 8 + size])
            if (depth, colour, interlace) != (8, 2, 0):
                rig.fail(f"a capture of another form: {source}")
        elif kind == b"IDAT":
            packed += data[at + 8:at + 8 + size]
        at += 12 + size
    raw, line = zlib.decompress(packed), 3 * width
    above, out = bytearray(line), []
    for y in range(height):
        kind = raw[y * (line + 1)]
        row = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        for x in range(line):
            a = row[x - 3] if x >= 3 else 0
            b, c = above[x], above[x - 3] if x >= 3 else 0
            if kind == 1:
                row[x] = (row[x] + a) & 255
            elif kind == 2:
                row[x] = (row[x] + b) & 255
            elif kind == 3:
                row[x] = (row[x] + (a + b) // 2) & 255
            elif kind == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                row[x] = (row[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        above = row
        if y >= rows:
            out.append(b"\0" + bytes(row))

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(
            ">I", zlib.crc32(kind + body))

    with open(target, "wb") as f:
        f.write(data[:8] + chunk(b"IHDR", struct.pack(">IIBBBBB", width, len(out), 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(b"".join(out), 9)) + chunk(b"IEND", b""))


def main():
    specification = common.read(os.path.join(HERE, "media.spec"))
    shutil.rmtree(EVIDENCE, ignore_errors=True)
    count = 0
    for case in sorted(os.listdir(RESULTS)):
        directory = os.path.join(RESULTS, case)
        if case.endswith(".part"):
            rig.fail(f"an unfinished case: {case}")
        for name in sorted(os.listdir(directory)):
            if name == "media-spec-read.txt" and \
                    common.read(os.path.join(directory, name)) == specification:
                continue
            if KEEP.search(name) and os.path.getsize(os.path.join(directory, name)):
                put(os.path.join(directory, name), os.path.join(EVIDENCE, case, name))
                count += 1
    # the listing of the disk of the inputs, from the one run of 20-disks.py
    image = os.path.join(rig.WORK, "runs", "vt033-asm-disks-1", "transfer.img")
    target = os.path.join(EVIDENCE, "disks", "disks.txt")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with tarfile.open(image) as tar, open(target, "wb") as f:
        f.write(text(tar.extractfile("disks.txt").read()))
    count += 1
    with open(STARTS, encoding="ascii") as f:
        starts = [line.split() for line in f if line.strip()]
    for name, run, *loader in starts:
        source = os.path.join(rig.WORK, "runs", run)
        target = os.path.join(EVIDENCE, name)
        with open(os.path.join(source, "serial.log"), "rb") as f:
            serial = text(f.read())
        os.makedirs(target, exist_ok=True)
        with open(os.path.join(target, "shell.txt"), "wb") as f:
            f.write(serial)
        count += 1
        if loader:
            cut(os.path.join(source, loader[0]), os.path.join(target, "loader.png"),
                FIRMWARE_ROWS)
            count += 1
        for n in ("comparison.txt", *SCREENS):
            if os.path.exists(os.path.join(source, n)):
                put(os.path.join(source, n), os.path.join(target, n))
                count += 1
    print(f"{count} files in {os.path.relpath(EVIDENCE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
