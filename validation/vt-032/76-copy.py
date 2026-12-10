#!/usr/bin/env python3
"""VT-032, step 2: copy the state of a guest to a new name.

usage: python3 validation/vt-032/76-copy.py SOURCE NAME

Copies the disk image guests/SOURCE.qcow2 and the variable store
guests/SOURCE.vars.fd of the firmware to guests/NAME.qcow2 and
guests/NAME.vars.fd. It refuses when one of the targets exists, and it
prints the SHA-256 of each file, which is the same for the source and the
copy. No guest may run with SOURCE while the copy is made.

Uses: the guest for the text console (a copy of the session guest after its
installation, before its packages), and the saved states of a guest before
a stage changes it, from which a stage can be repeated.
"""

import hashlib
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,40}")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    if len(sys.argv) != 3 or not all(NAME.fullmatch(a) for a in sys.argv[1:]):
        rig.fail("usage: 76-copy.py SOURCE NAME (lower-case letters, digits, -)")
    source, name = sys.argv[1:]
    guests = os.path.join(rig.WORK, "guests")
    pairs = [(os.path.join(guests, source + ext), os.path.join(guests, name + ext))
             for ext in (".qcow2", ".vars.fd")]
    for src, dst in pairs:
        if not os.path.isfile(src):
            rig.fail(f"missing {src}")
        if os.path.exists(dst):
            rig.fail(f"exists already: {dst}")
    for src, dst in pairs:
        shutil.copyfile(src, dst + ".new")
        os.chmod(dst + ".new", 0o600)
        os.replace(dst + ".new", dst)
        a, b = sha256(src), sha256(dst)
        if a != b:
            rig.fail(f"the copy differs: {dst}")
        print(f"{os.path.basename(src)} -> {os.path.basename(dst)}: SHA-256 {a}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
