#!/usr/bin/env python3
"""VT-007, WP-1: the list of the files to be added to the local copy.

usage: python3 -I -B validation/vt-007/11-list.py INSTALLED LISTS DBSIZE

  INSTALLED  the packages of the guest with the profile (pkg_info -q of
             VT-015)
  LISTS      the directory with the listings of 10-inputs.sh list
  DBSIZE     the size that the mirror states for dbupdates.tgz

An updated package is taken when its name without the version, with its
flavor, is that of an installed package and its version differs. Two branches
of a port have the same name without the version; which of them pkg_add takes
is decided by pkg_add in the guest, and a file that it asks for and that the
list lacks is added by "10-inputs.sh missing".
"""

import os
import re
import sys

NAME = re.compile(r"^(.*?)-(\d[^-]*)(-.*)?$")


def parts(name):
    found = NAME.match(name)
    return (found.group(1), found.group(3) or ""), found.group(2)


def listing(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            fields = line.split()
            if fields and fields[-1].endswith(".tgz"):
                out[fields[-1]] = int(fields[4])
    return out


def main():
    installed_file, lists, db_size = sys.argv[1], sys.argv[2], int(sys.argv[3])
    with open(installed_file, encoding="utf-8") as f:
        installed = [n for n in f.read().split() if NAME.match(n)]
    stable = listing(os.path.join(lists, "stable.index.txt"))
    release = listing(os.path.join(lists, "packages.index.txt"))
    by_stem = {}
    for name in stable:
        stem, version = parts(name[:-4])
        by_stem.setdefault(stem, []).append(name)

    print("What VT-007 adds to the local copy (H-005-01, WP-1), before the retrieval.")
    print("Sizes: as the listing of the mirror states them.")
    print(f"Installed packages compared: {len(installed)}; files in packages-stable: {len(stable)};")
    print(f"files in packages: {len(release)}.")
    print()
    print("kind\tinstalled\tfile\tsize in bytes")
    total = 0
    for name in installed:
        stem, _ = parts(name)
        for candidate in sorted(by_stem.get(stem, [])):
            if candidate != name + ".tgz":
                print(f"update\t{name}\t{candidate}\t{stable[candidate]}")
                total += stable[candidate]
    portslist = sorted(n for n in release if n.startswith("portslist-"))
    if len(portslist) != 1:
        raise SystemExit("not exactly one portslist in the listing")
    print(f"release package\t{portslist[0]}\t{release[portslist[0]]}")
    total += release[portslist[0]]
    extra = [("index of the package directory", os.path.getsize(os.path.join(lists, "packages.index.txt"))),
             ("signed list of packages-stable", os.path.getsize(os.path.join(lists, "stable.SHA256.sig"))),
             ("dbupdates/80/SHA256.sig", os.path.getsize(os.path.join(lists, "db.SHA256.sig"))),
             ("dbupdates/dbupdates.tgz", db_size)]
    for what, size in extra:
        print(f"other\t{what}\t{size}")
        total += size
    print()
    print(f"sum: {total} bytes")
    print("Not in the sum: packages that pkg_add asks for in a run and that the local")
    print("copy lacks, for example a new dependency of an updated package.")


if __name__ == "__main__":
    main()
