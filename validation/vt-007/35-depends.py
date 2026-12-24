#!/usr/bin/env python3
"""VT-007, row K-3: whether an update among those of the desktop guest needs a
newer version of a dependency, or a newer shared library, than the guest has
before the update. Such a dependency, left out of the source, would be the
failure "a package that another needs is missing" in the form in which the
installed version does not serve.

    python3 -I -B validation/vt-007/35-depends.py BEFORE AFTER

BEFORE and AFTER are the folders of the runs libs-d (before the update) and
libs-du (after it): installed.txt, depends.txt, libs-provided.txt and
libs-wanted.txt. A version bound is compared by its numbers and letters in
order, which is enough for the bounds of these packages; each bound that the
comparison takes is printed.
"""

import re
import sys


def lines(folder, name):
    with open(f"{folder}/{name}", encoding="ascii") as f:
        return [line.split() for line in f if line.strip()]


def split(package):
    match = re.match(r"(.+?)-(\d[^-]*)(-.*)?$", package)
    return match[1], match[2]


def key(version):
    return [(1, int(x), "") if x.isdigit() else (0, 0, x)
            for x in re.findall(r"\d+|[a-z]+", version)]


def libraries(folder):
    found = {}
    for package, path in lines(folder, "libs-provided.txt"):
        match = re.match(r"(?:.*/)?lib([^/]+)\.so\.(\d+)\.(\d+)$", path)
        if match:
            found[match[1]] = ((int(match[2]), int(match[3])), split(package)[0])
    return found


def main():
    before, after = sys.argv[1], sys.argv[2]
    old = dict(split(p[0]) for p in lines(before, "installed.txt"))
    new = dict(split(p[0]) for p in lines(after, "installed.txt"))
    updated = sorted(name for name in new if name in old and old[name] != new[name])
    print(f"updated packages: {len(updated)}")
    print(f"packages that the update adds: {sorted(set(new) - set(old)) or 'none'}")

    unmet = bounds = 0
    for package, dependency in lines(after, "depends.txt"):
        pattern = dependency.split(":")[1]
        match = re.match(r"(.+)->=?([0-9][^<,]*)", pattern)
        if not match or split(package)[0] not in updated or match[1] not in old:
            continue
        bounds += 1
        state = "meets it"
        if key(old[match[1]]) < key(match[2]):
            state = "does not meet it"
            unmet += 1
        print(f"  {package} needs {pattern}: before the update {old[match[1]]} {state}")
    print(f"version bounds of the updated packages: {bounds}, not met before the update: {unmet}")

    was, now = libraries(before), libraries(after)
    raised = sorted(n for n in now if n in was and was[n][0] < now[n][0])
    print(f"libraries with a higher version after the update: {raised or 'none'}")
    newer = 0
    for package, wanted in lines(after, "libs-wanted.txt"):
        match = re.match(r"(?:.*/)?([^/]+)\.(\d+)\.(\d+)$", wanted)
        if not match or split(package)[0] not in updated or match[1] not in was:
            continue
        if (int(match[2]), int(match[3])) > was[match[1]][0] and was[match[1]][1] != split(package)[0]:
            newer += 1
            print(f"  {package} wants {wanted}, which only the newer {was[match[1]][1]} has")
    print(f"libraries that an updated package wants of another only in the newer version: {newer}")


main()
