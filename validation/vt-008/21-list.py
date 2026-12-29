#!/usr/bin/env python3
"""VT-008, row K-2: the list of what is retrieved of OpenBSD 7.9, from the
signed lists and the directory listings in LISTS. Called by 20-inputs.sh.

usage: python3 -I -B validation/vt-008/21-list.py PROFILE LISTS

PROFILE is the list of installed packages of VT-015 (OpenBSD 8.0). Each of
them is looked for in the package directory of 7.9 under its stem and its
flavour; where a stem has several branches, the one whose version begins most
like that of 8.0 is taken. A newer version of the directory of updated
packages of 7.9 replaces it. The listing of the mirror is not signed; a name
is used only when the signed list of its directory has it too.
"""

import os
import re
import sys

NAME = re.compile(r"(?P<stem>.+?)-(?P<version>[0-9][^-]*)(?P<flavor>(-[A-Za-z][A-Za-z0-9_]*)*)\Z")
# What the test packages of the profile's system need beside the profile
# (validation/vt-009/ports, RUN_DEPENDS of the test daemon).
EXTRA = [("json-c", "")]
# A package of the profile that 7.9 has under another stem.
RENAMED = {("nettle", ""): "libnettle"}


def signed_names(path):
    with open(path, encoding="ascii") as f:
        return set(re.findall(r"^SHA256 \(([^)]+)\) = [A-Za-z0-9+/=]+$", f.read(), re.M))


def sizes(path):
    found = {}
    with open(path, encoding="ascii", errors="replace") as f:
        for line in f:
            fields = line.split()
            if len(fields) >= 10 and fields[4].isdigit():
                found[fields[-1]] = int(fields[4])
    return found


def split(name):
    match = NAME.match(name)
    if match is None:
        sys.exit(f"error: not a package name: {name}")
    return match["stem"], match["version"], match["flavor"]


def common_prefix(a, b):
    return len(os.path.commonprefix([a.split("."), b.split(".")]))


def numbers(version):
    return [int(n) for n in re.findall(r"[0-9]+", version)]


def main():
    profile, lists = sys.argv[1], sys.argv[2]
    with open(profile, encoding="ascii") as f:
        wanted = [split(line.strip()) for line in f if line.strip()]
    wanted += [(stem, "", flavor) for stem, flavor in EXTRA]

    directories = {}
    for label in ("packages", "stable"):
        names = signed_names(os.path.join(lists, f"{label}.SHA256"))
        size = sizes(os.path.join(lists, f"{label}.index.txt"))
        table = {}
        for name in names:
            if not name.endswith(".tgz"):
                continue
            stem, version, flavor = split(name[:-4])
            if name not in size:
                continue
            table.setdefault((stem, flavor), []).append((version, name, size[name]))
        directories[label] = table

    chosen, absent, renamed, several = [], [], [], []
    for stem, version, flavor in wanted:
        candidates = []
        if (stem, flavor) in RENAMED:
            stem = RENAMED[stem, flavor]
        for label in ("packages", "stable"):
            for found, name, size in directories[label].get((stem, flavor), []):
                candidates.append((common_prefix(found, version), numbers(found), label, found, name, size))
        if not candidates:
            absent.append(f"{stem}-{version}{flavor}" if version else f"{stem}{flavor}")
            continue
        best = max(candidates)
        branches = sorted({c[4] for c in candidates if c[2] == "packages"})
        if len(branches) > 1:
            several.append(f"{stem}{flavor}: {' '.join(branches)}; taken {best[4]}")
        chosen.append((best[2], best[4], best[5]))
        if version and best[3] != version:
            renamed.append((f"{stem}{flavor}", version, best[3]))

    rows = []
    top = sizes(os.path.join(lists, "top.index.txt"))
    for name in ("ports.tar.gz",):
        rows.append(("source", f"7.9/{name}", top[name]))
    rows.append(("list", "7.9/SHA256.sig", os.path.getsize(os.path.join(lists, "top.SHA256.sig"))))

    sets_size = sizes(os.path.join(lists, "sets.index.txt"))
    release = sorted(n for n in signed_names(os.path.join(lists, "sets.SHA256"))
                     if re.fullmatch(r"(base|comp|game|man|xbase|xfont|xserv|xshare)79\.tgz|bsd|bsd\.mp|bsd\.rd|BUILDINFO|install79\.img", n))
    for name in release:
        rows.append(("release", f"7.9/amd64/{name}", sets_size[name]))
    rows.append(("list", "7.9/amd64/SHA256.sig", os.path.getsize(os.path.join(lists, "sets.SHA256.sig"))))

    patch_size = sizes(os.path.join(lists, "syspatch.index.txt"))
    for name in sorted(n for n in signed_names(os.path.join(lists, "syspatch.SHA256")) if n.endswith(".tgz")):
        rows.append(("base patch", f"syspatch/7.9/amd64/{name}", patch_size[name]))
    rows.append(("list", "syspatch/7.9/amd64/SHA256.sig", os.path.getsize(os.path.join(lists, "syspatch.SHA256.sig"))))

    for label, name, size in sorted(chosen):
        directory = "packages" if label == "packages" else "packages-stable"
        rows.append(("package" if label == "packages" else "updated package",
                     f"7.9/{directory}/amd64/{name}", size))
    for directory, stem in (("packages", "packages"), ("packages-stable", "stable")):
        rows.append(("list", f"7.9/{directory}/amd64/SHA256.sig",
                     os.path.getsize(os.path.join(lists, f"{stem}.SHA256.sig"))))

    print("VT-008, row K-2: what is to be retrieved of OpenBSD 7.9, before the retrieval")
    print("Source: https://cdn.openbsd.org/pub/OpenBSD (the default mirror of OpenBSD).")
    print("Sizes as the directory listings of the mirror state them. Dependencies that")
    print("only 7.9 has are not in this list: they are found when the guest asks for them.")
    print()
    print("kind\tpath below pub/OpenBSD\tsize in bytes")
    for row in rows:
        print("%s\t%s\t%d" % row)
    print()
    totals = {}
    for kind, _, size in rows:
        count, total = totals.get(kind, (0, 0))
        totals[kind] = (count + 1, total + size)
    for kind, (count, total) in totals.items():
        print(f"sum of kind \"{kind}\": {count} files, {total} bytes")
    print(f"sum: {len(rows)} files, {sum(r[2] for r in rows)} bytes")
    print()
    print(f"Packages of the profile of VT-015 (and json-c): {len(wanted)}; found in 7.9: {len(chosen)}.")
    print("Without a package of that stem and flavour in 7.9:")
    for name in absent or ["none"]:
        print(f"  {name}")
    print("Packages that 7.9 has under another stem:")
    for (stem, flavor), other in RENAMED.items():
        print(f"  {stem}{flavor} of 8.0 is {other}{flavor} in 7.9")
    print("Stems with several versions in 7.9:")
    for name in several or ["none"]:
        print(f"  {name}")
    print(f"Versions that differ from the profile of VT-015: {len(renamed)}")
    print("stem\tversion of 8.0 (VT-015)\tversion of 7.9")
    for row in sorted(renamed):
        print("%s\t%s\t%s" % row)


if __name__ == "__main__":
    main()
