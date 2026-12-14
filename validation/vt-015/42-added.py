#!/usr/bin/env python3
"""VT-015: the packages that the stage "packages" added, with their sizes.

usage: python3 -I -B validation/vt-015/42-added.py

Reads evidence/packages-packages-before.txt and evidence/packages-packages-after.txt
(the output of pkg_info -q in the guest before and after the round) and the
sizes of the package files that the rig's mirror served for them
(.git-exclude/work/phase1/mirror/pub/OpenBSD/8.0/packages/amd64/NAME.tgz).
Writes evidence/packages-added.txt: one line per added package with the size
of its package file in bytes, and the sum. The size of a package file is not
the space that the installed package takes: that is in packages-disk-use.txt
(df of the guest before the first round is not recorded; the file systems
after it are).
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import rig  # noqa: E402

E = os.path.join(HERE, "evidence")
MIRROR = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD", "8.0", "packages", "amd64")


def names(path):
    with open(path, encoding="utf-8") as f:
        return {line.split()[0] for line in f if line.strip()}


def main():
    before = names(os.path.join(E, "packages-packages-before.txt"))
    after = names(os.path.join(E, "packages-packages-after.txt"))
    added = sorted(after - before)
    removed = sorted(before - after)
    lines = [f"packages before: {len(before)}, after: {len(after)}, added: {len(added)}, removed: {len(removed)}", ""]
    total = 0
    for name in added:
        path = os.path.join(MIRROR, name + ".tgz")
        size = os.path.getsize(path) if os.path.exists(path) else None
        total += size or 0
        lines.append(f"{size if size is not None else 'no file in the mirror':>12}  {name}")
    lines += ["", f"{total:>12}  sum of the package files of the added packages"]
    if removed:
        lines += ["", "removed: " + " ".join(removed)]
    with open(os.path.join(E, "packages-added.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:3]), "...", lines[-2:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
