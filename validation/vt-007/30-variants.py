#!/usr/bin/env python3
"""VT-007: the variants of the source that a failure needs (H-005-01, section
5, design item 3).

usage: python3 -I -B validation/vt-007/30-variants.py syspatch

Each variant is a directory below served/vt-007/ with the layout of the
mirror. Its files are hard links to the files of the local copy, except the
one that the failure changes: that one is written as a new file. No file of
the local copy is opened for writing. The output says which file of each
variant differs, and how.
"""

import hashlib
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import rig  # noqa: E402

SERVED = os.path.join(rig.WORK, "served", "vt-007")
MIRROR = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD")
PATCHES = os.path.join(MIRROR, "syspatch", "8.0", "amd64")


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def tree(variant, sub, source):
    """A new directory of the variant with hard links to every file of
    source."""
    top = os.path.join(SERVED, variant)
    shutil.rmtree(top, ignore_errors=True)
    target = os.path.join(top, sub)
    os.makedirs(target)
    for name in sorted(os.listdir(source)):
        path = os.path.join(source, name)
        if os.path.isfile(path):
            os.link(path, os.path.join(target, name))
    return target


def replace(path, data):
    """Write data to path as a new file: the link to the local copy goes."""
    os.unlink(path)
    with open(path, "wb") as f:
        f.write(data)


def flipped(data, at):
    changed = bytearray(data)
    changed[at] ^= 0x01
    return bytes(changed)


def syspatch():
    names = sorted(n for n in os.listdir(PATCHES) if n.endswith(".tgz"))
    patch = names[9]                     # the tenth in the order of the list
    for variant in ("badlist", "badpatch", "short"):
        target = tree(variant, os.path.join("syspatch", "8.0", "amd64"), PATCHES)
        if variant == "badlist":
            name = "SHA256.sig"
            path = os.path.join(target, name)
            data = open(path, "rb").read()
            # one character of the checksum of the last line
            at = len(data) - 10
            while data[at:at + 1] in (b"=", b"\n", b")"):
                at -= 1
            replace(path, data[:at] + (b"A" if data[at:at + 1] != b"A" else b"B") + data[at + 1:])
        else:
            name = patch
            path = os.path.join(target, name)
            data = open(path, "rb").read()
            replace(path, flipped(data, len(data) // 2) if variant == "badpatch" else data[:len(data) // 2])
        print(f"{variant}: {name}: {os.path.getsize(path)} bytes, SHA-256 {digest(path)}; "
              f"of the local copy {os.path.getsize(os.path.join(PATCHES, name))} bytes")


def firmware():
    source = os.path.join(rig.WORK, "mirror", "firmware.openbsd.org", "firmware", "8.0")
    name = [n for n in os.listdir(source) if n.endswith(".tgz")][0]
    for variant in ("badlist", "badpkg", "nopkg"):
        target = tree("fw-" + variant, "8.0", source)
        if variant == "nopkg":
            os.unlink(os.path.join(target, name))
            print(f"fw-{variant}: {name} is missing")
            continue
        changed = "SHA256.sig" if variant == "badlist" else name
        path = os.path.join(target, changed)
        data = open(path, "rb").read()
        if variant == "badlist":
            at = len(data) - 10
            while data[at:at + 1] in (b"=", b"\n", b")"):
                at -= 1
            new = data[:at] + (b"A" if data[at:at + 1] != b"A" else b"B") + data[at + 1:]
        else:
            new = flipped(data, len(data) // 2)
        replace(path, new)
        print(f"fw-{variant}: {changed}: {os.path.getsize(path)} bytes, SHA-256 {digest(path)}; "
              f"of the local copy {os.path.getsize(os.path.join(source, changed))} bytes")


if __name__ == "__main__":
    what = {"syspatch": syspatch, "firmware": firmware}
    if len(sys.argv) == 2 and sys.argv[1] in what:
        what[sys.argv[1]]()
    else:
        rig.fail("usage: 30-variants.py syspatch|firmware")
