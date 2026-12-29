#!/usr/bin/env python3
"""VT-008: the files of the local copy that the guests of the task receive over
the service of the rig, at the paths of a mirror (served/pub/OpenBSD/).

usage: python3 -I -B validation/vt-008/32-serve.py

7.9/packages/amd64, 7.9/packages-stable/amd64
              the signed list and a listing (index.html) of every package
              name of that list, as validation/vt-032/22-packages.sh makes it
              for 8.0: a file that the local copy lacks is answered with 404
              and logged. The package files of the local copy.
syspatch/7.9/amd64
              the signed list and the base patches.
7.9/ports.tar.gz
              the ports tree of 7.9 with the signed list of its directory, for the build of the series 79.
7.9/amd64     the signed list of 7.9, which sysupgrade(8) of 7.9 asks for
              when the list of the next release cannot be retrieved.
8.0/amd64     the file sets and kernels of 8.0, for sysupgrade(8).

Only files of the local copy are offered, as hard links. They were verified in
a guest before they entered the copy. The host unpacks none of them.
"""

import base64
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

MIRROR = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD")
OFFER = os.path.join(rig.WORK, "served", "pub", "OpenBSD")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]*\Z")


def signed_names(path):
    """The names of the lines of a signed list. The signature is not checked
    here: the guest checks it with its own tools."""
    found = []
    for line in common.read(path).decode("ascii").splitlines():
        match = re.fullmatch(r"SHA256 \(([^)]+)\) = [A-Za-z0-9+/=]+", line)
        if match:
            if not NAME.match(match[1]):
                rig.fail(f"unexpected name in {path}: {match[1]!r}")
            found.append(match[1])
    return found


def link(relative):
    source, target = os.path.join(MIRROR, relative), os.path.join(OFFER, relative)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(target):
        if os.path.samefile(source, target):
            return
        os.remove(target)
    os.link(source, target)


def directory(relative, listing):
    """Offer the signed list of a directory and the files of it that the local
    copy holds; with LISTING also the index.html of every signed package."""
    held = 0
    link(relative + "/SHA256.sig")
    names = signed_names(os.path.join(MIRROR, relative, "SHA256.sig"))
    for name in names:
        if os.path.isfile(os.path.join(MIRROR, relative, name)):
            link(f"{relative}/{name}")
            held += 1
    if listing:
        with open(os.path.join(OFFER, relative, "index.html"), "w", encoding="ascii") as f:
            f.write(f"<html><head><title>Index of /pub/OpenBSD/{relative}/</title></head><body><pre>\n")
            f.write("".join(f'<a href="{n}">{n}</a>\n' for n in names if n.endswith(".tgz")))
            f.write("</pre></body></html>\n")
    print(f"{relative}: {held} of {len(names)} files of the signed list")


def main():
    if sys.argv[1:]:
        rig.fail("usage: 32-serve.py")
    directory("7.9/packages/amd64", True)
    directory("7.9/packages-stable/amd64", True)
    directory("syspatch/7.9/amd64", False)
    link("7.9/SHA256.sig")
    link("7.9/ports.tar.gz")
    print("7.9/ports.tar.gz")
    directory("7.9/amd64", False)
    directory("8.0/amd64", False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
