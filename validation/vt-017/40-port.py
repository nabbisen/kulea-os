#!/usr/bin/env python3
"""VT-017, B-1 and B-2: the distribution file of the prototype, the crate lists
of its port, and what the service of the rig offers to the build host.

usage: python3 -I -B validation/vt-017/40-port.py

1. Makes vt017-proto-0.1.0.tar.gz from the files of source/ (except a directory
   target), twice, and fails when the two results differ: the members are sorted,
   with a fixed time, owner, and mode, and the gzip header carries no time and no
   name. The file is offered as served/vt-017/distfiles/vt017-proto-0.1.0.tar.gz.
2. Writes port/vt017-proto/crates.inc and port/vt017-proto/distinfo. A line of
   crates.inc is the line of the port of the release tree that records the same
   crate with the same version, and a line of distinfo (SHA-256 and size) is the
   line of that port's distinfo file, so that the crate list of the port is the
   list of evidence/crates.txt and nothing else. The lines of the distribution
   file are computed. When a file exists and differs from what was computed, the
   procedure fails and offers nothing: the checksum exists on the host before the
   guest sees the file (design rule 3 of H-001-05).
3. Offers each crate of the list in the layout of the module devel/cargo, which
   fetches NAME/VERSION/download below the site of the crates:
   served/vt-017/crates-io/NAME/VERSION/download.
"""

import base64
import calendar
import gzip
import hashlib
import io
import os
import re
import sys
import tarfile

sys.dont_write_bytecode = True
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
HERE = "validation/vt-017"
PORTS = os.path.join(WORK, "release", "ports")
SOURCES = (("multimedia/pipewire/helvum"), ("security/pizauth"))
SOURCE = os.path.join(HERE, "source")
PORT = os.path.join(HERE, "port", "vt017-proto")
STORE = os.path.join(WORK, "distfiles", "cargo")
SERVED = os.path.join(WORK, "served", "vt-017")
DISTNAME = "vt017-proto-0.1.0"
MTIME = calendar.timegm((2026, 12, 21, 0, 0, 0))


def member(name, mode, data=None):
    info = tarfile.TarInfo(f"{DISTNAME}/{name}" if name else DISTNAME)
    info.mtime, info.uid, info.gid, info.uname, info.gname, info.mode = MTIME, 0, 0, "", "", mode
    if data is None:
        info.type = tarfile.DIRTYPE
    else:
        info.size = len(data)
    return info


def build_archive():
    files = {}
    for top, dirs, names in os.walk(SOURCE):
        dirs[:] = sorted(d for d in dirs if d != "target")
        for n in names:
            full = os.path.join(top, n)
            with open(full, "rb") as f:
                files[os.path.relpath(full, SOURCE)] = f.read()
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        made = set()
        tar.addfile(member("", 0o755))
        for rel in sorted(files):
            parent = os.path.dirname(rel)
            parts = parent.split("/") if parent else []
            for i in range(1, len(parts) + 1):
                d = "/".join(parts[:i])
                if d not in made:
                    made.add(d)
                    tar.addfile(member(d, 0o755))
            tar.addfile(member(rel, 0o644, files[rel]), io.BytesIO(files[rel]))
    out = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=out, mtime=0, compresslevel=9) as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def port_lines(port):
    with open(os.path.join(PORTS, port, "crates.inc"), encoding="utf-8") as f:
        inc = f.read().split("\n")
    with open(os.path.join(PORTS, port, "distinfo"), encoding="ascii") as f:
        info = f.read().split("\n")
    return inc, info


def main():
    first, second = build_archive(), build_archive()
    if first != second:
        sys.exit("error: two builds of the distribution file differ")
    sha = base64.b64encode(hashlib.sha256(first).digest()).decode()
    size = len(first)

    crates = []
    with open(os.path.join(HERE, "evidence", "crates.txt"), encoding="ascii") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) == 6 and p[2].isdigit():
                crates.append((p[0], p[1], int(p[2]), p[3]))
    lists = {port: port_lines(port) for port in SOURCES}
    inc_lines, sha_lines, size_lines = [], [], []
    for name, version, csize, csum in sorted(crates):
        for port, (inc, info) in lists.items():
            found = [l for l in inc if re.match(rf"MODCARGO_CRATES \+=\t{re.escape(name)}\t{re.escape(version)}\t", l)]
            if found:
                inc_lines.append(found[0])
                key = f"cargo/{name}-{version}.tar.gz"
                s = f"SHA256 ({key}) = {csum}"
                z = f"SIZE ({key}) = {csize}"
                if s not in info or z not in info:
                    sys.exit(f"error: {port}/distinfo does not hold the lines of {name} {version}")
                sha_lines.append(s)
                size_lines.append(z)
                break
        else:
            sys.exit(f"error: no crates.inc of the release tree records {name} {version}")
    sha_lines.append(f"SHA256 ({DISTNAME}.tar.gz) = {sha}")
    size_lines.append(f"SIZE ({DISTNAME}.tar.gz) = {size}")
    distinfo = "\n".join(sha_lines + size_lines) + "\n"
    crates_inc = "\n".join(inc_lines) + "\n"

    for name, content in (("crates.inc", crates_inc), ("distinfo", distinfo)):
        path = os.path.join(PORT, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                if f.read() != content:
                    sys.exit(f"error: {path} differs from what the procedure computed; nothing is offered")
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            print("written:", path)

    os.makedirs(os.path.join(SERVED, "distfiles"), mode=0o700, exist_ok=True)
    target = os.path.join(SERVED, "distfiles", DISTNAME + ".tar.gz")
    with open(target + ".new", "wb") as f:
        f.write(first)
    os.replace(target + ".new", target)
    for name, version, _, _ in crates:
        d = os.path.join(SERVED, "crates-io", name, version)
        os.makedirs(d, mode=0o700, exist_ok=True)
        t = os.path.join(d, "download")
        if os.path.exists(t):
            os.unlink(t)
        os.link(os.path.join(STORE, f"{name}-{version}.tar.gz"), t)
    print(f"distribution file: {size} bytes, SHA-256 {sha}")
    print(f"crates offered: {len(crates)}; crates.inc and distinfo agree with the lists of the release tree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
