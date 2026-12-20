#!/usr/bin/env python3
"""VT-017, WP-1, item 3: the package files that this task added to the local copy.

usage: python3 -I -B validation/vt-017/30-packages.py

Compares the package files of the local copy with the list that was taken
before the first stage (vt017-packages-before.txt in the work area) and writes
evidence/packages-added.txt: for each added file its size and its SHA-256, and
the result of the check of the host against the signed list of the package
directory (signify -C, as 22-packages.sh makes it). The host does not unpack a
package; the guests verify them with pkg_add(1).
"""

import hashlib
import os
import subprocess
import sys

sys.dont_write_bytecode = True
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
PKGS = os.path.join(WORK, "mirror", "pub", "OpenBSD", "8.0", "packages", "amd64")
KEY = os.path.join(WORK, "release", "src", "etc", "signify", "openbsd-80-pkg.pub")
HERE = "validation/vt-017"


def main():
    with open(os.path.join(WORK, "vt017-packages-before.txt"), encoding="ascii") as f:
        before = set(f.read().split())
    now = sorted(n for n in os.listdir(PKGS) if n.endswith(".tgz"))
    added = [n for n in now if n not in before]
    key = os.path.abspath(KEY)
    total = 0
    lines = ["Package files that VT-017 added to the local copy (H-003-05, WP-1, item 3)",
             f"Before the first stage the local copy held {len(before)} package files; now {len(now)}.",
             "Each file was added by 22-packages.sh missing after a guest asked for it; the check on",
             "the host is signify -C against the signed list, repeated here. The host does not unpack",
             "a package; the guests verify them with pkg_add(1).", "",
             "package file\tsize in bytes\tSHA-256\tresult"]
    for name in added:
        path = os.path.join(PKGS, name)
        with open(path, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        done = subprocess.run(["signify", "-C", "-q", "-p", key, "-x", "SHA256.sig", name],
                              cwd=PKGS, capture_output=True)
        size = os.path.getsize(path)
        total += size
        lines.append(f"{name}\t{size}\t{digest}\t"
                     + ("checksum agrees with the signed list" if done.returncode == 0 else "DIFFERS"))
    lines += ["", f"package files added: {len(added)}; total size in bytes: {total}"]
    path = os.path.join(HERE, "evidence", "packages-added.txt")
    with open(path + ".new", "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print(f"written: {path}; {len(added)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
