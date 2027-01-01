#!/usr/bin/env python3
"""VT-001: the sectors that a run changed on a disk that it got as a copy.

usage: python3 -I -B validation/vt-001/65-sectors.py LABEL/DISK LABEL/DISK

The first is the disk of a run, an overlay on the disk that it was a copy of;
the second is that disk. LABEL names the directory of the run below run-disks
in the work area, DISK is env-second (the target) or env-fourth (the further
disk). Over the parts that the overlay holds (qemu-img map), both disks are read
with qemu-io and compared sector by sector of 512 bytes. The other parts of the
overlay are read from the disk below it and cannot differ.
"""

import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

DISK = re.compile(r"[a-z0-9][a-z0-9-]{0,31}/env-(second|fourth)")
LINE = re.compile(r"^[0-9a-f]{8,}:\s+((?:[0-9a-f]{2} )+)")
CHUNK = 65536


def read(image, offset, length):
    out = subprocess.run(["qemu-io", "-U", "-r", "-c", f"read -v {offset} {length}", image],
                         capture_output=True, text=True, check=True).stdout
    data = bytearray()
    for line in out.splitlines():
        match = LINE.match(line)
        if match:
            data += bytes.fromhex(match.group(1))
    if len(data) != length:
        rig.fail(f"{image}: {len(data)} bytes read at {offset}, {length} asked for")
    return bytes(data)


def main():
    if len(sys.argv) != 3 or not all(DISK.fullmatch(x) for x in sys.argv[1:]):
        rig.fail("usage: 65-sectors.py LABEL/DISK LABEL/DISK")
    images = [os.path.join(common.RUNS, x + ".qcow2") for x in sys.argv[1:]]
    parts = json.loads(subprocess.run(["qemu-img", "map", "-U", "--output=json", images[0]],
                                      capture_output=True, text=True, check=True).stdout)
    held, differing = [], []
    for part in parts:
        if part["depth"] != 0 or not part["present"]:
            continue
        held.append((part["start"], part["length"]))
        for offset in range(part["start"], part["start"] + part["length"], CHUNK):
            length = min(CHUNK, part["start"] + part["length"] - offset)
            a, b = (read(x, offset, length) for x in images)
            differing += [(offset + i) // 512 for i in range(0, length, 512)
                          if a[i:i + 512] != b[i:i + 512]]
    print(f"{sys.argv[1]} against {sys.argv[2]}")
    for start, length in held:
        print(f"held by the overlay: offset {start} length {length}")
    print("sectors of 512 bytes that differ:",
          " ".join(str(x) for x in differing) or "(none)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
