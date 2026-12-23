#!/usr/bin/env python3
"""VT-012, WP-2: the distribution file of the prototype, the crate list of its
port, and what the service of the rig offers to the build host.

usage: python3 -I -B validation/vt-012/40-port.py

1. Makes vt012-helperd-0.1.0.tar.gz from the files of source/, twice, and fails
   when the two results differ: the members are sorted, with a fixed time,
   owner, and mode, and the gzip header carries no time and no name. The file is
   offered as served/vt-012/distfiles/vt012-helperd-0.1.0.tar.gz.
2. Writes port/vt012-helperd/crates.inc and distinfo. The line of crates.inc and
   the lines of distinfo of a crate are those of the port of the release tree
   that 10-crates.py names; the lines of the distribution file are computed.
   When a file exists and differs from what was computed, the procedure fails
   and offers nothing: the checksum exists on the host before the guest sees the
   file (design rule 3 of H-001-05). After a change of the source, distinfo is
   deleted by name and written again.
3. Offers each crate in the layout of the module devel/cargo:
   served/vt-012/crates-io/NAME/VERSION/download.

The procedure is that of validation/vt-017/40-port.py with the names of this
task.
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
HERE = "validation/vt-012"
CRATE_PORT = os.path.join(WORK, "release", "ports", "security", "pizauth")
CRATES = ("libc",)
SOURCE = os.path.join(HERE, "source")
PORT = os.path.join(HERE, "port", "vt012-helperd")
STORE = os.path.join(WORK, "distfiles", "cargo")
SERVED = os.path.join(WORK, "served", "vt-012")
DISTNAME = "vt012-helperd-0.1.0"
MTIME = calendar.timegm((2026, 12, 23, 0, 0, 0))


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


def lines_of(crate):
    """The lines of crates.inc and distinfo of the crate in the release tree,
    and its version."""
    with open(os.path.join(CRATE_PORT, "crates.inc"), encoding="utf-8") as f:
        inc = [l for l in f.read().split("\n")
               if l.startswith(f"MODCARGO_CRATES +=\t{crate}\t")]
    if len(inc) != 1:
        sys.exit(f"error: {crate} is not listed once")
    version = inc[0].split("\t")[2]
    with open(os.path.join(CRATE_PORT, "distinfo"), encoding="ascii") as f:
        info = f.read().split("\n")
    key = f"(cargo/{crate}-{version}.tar.gz) = "
    sha = [l for l in info if l.startswith("SHA256 " + key)]
    size = [l for l in info if l.startswith("SIZE " + key)]
    if len(sha) != 1 or len(size) != 1:
        sys.exit(f"error: distinfo does not record {crate} {version}")
    return inc[0], sha[0], size[0], version


def main():
    first, second = build_archive(), build_archive()
    if first != second:
        sys.exit("error: two builds of the distribution file differ")
    sha = base64.b64encode(hashlib.sha256(first).digest()).decode()
    size = len(first)

    inc_lines, sha_lines, size_lines, offered = [], [], [], []
    for crate in CRATES:
        inc, csum, csize, version = lines_of(crate)
        archive = os.path.join(STORE, f"{crate}-{version}.tar.gz")
        with open(archive, "rb") as f:
            data = f.read()
        if (csum.split(" = ")[1] != base64.b64encode(hashlib.sha256(data).digest()).decode()
                or int(csize.split(" = ")[1]) != len(data)):
            sys.exit(f"error: {archive} differs from distinfo")
        inc_lines.append(inc)
        sha_lines.append(csum)
        size_lines.append(csize)
        offered.append((crate, version, archive))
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
    for name, version, archive in offered:
        d = os.path.join(SERVED, "crates-io", name, version)
        os.makedirs(d, mode=0o700, exist_ok=True)
        t = os.path.join(d, "download")
        if os.path.exists(t):
            os.unlink(t)
        os.link(archive, t)
    print(f"distribution file: {size} bytes, SHA-256 {sha}")
    print(f"crates offered: {len(offered)}; crates.inc and distinfo agree with the list of the release tree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
