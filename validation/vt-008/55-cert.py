#!/usr/bin/env python3
"""VT-008, rows U-10, M, and U-12: the certificate bundle /etc/ssl/cert.pem in
the two releases, read from the files of the local copy.

usage: python3 -I -B validation/vt-008/55-cert.py

The four files are the reference of sysmerge(8) in the base set of 7.9 and of
8.0 (var/sysmerge/etc.tgz, member etc/ssl/cert.pem) and the file that base
patch 040 of 7.9 and base patch 005 of 8.0 install. The archives are read in
memory: nothing is unpacked into a directory. Written to evidence/cert/:
bundles.txt, with the first line, the size, the SHA-256, and the number of
certificates of each file, the names of the certificates by which two files
differ, and the comment lines of the patched files that carry a date of
2026-10. No certificate is written.
"""

import hashlib
import io
import os
import sys
import tarfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

COPY = os.path.join(rig.WORK, "served", "pub", "OpenBSD")
FILES = [
    ("set 7.9", "7.9/amd64/base79.tgz", True),
    ("patch 040 of 7.9", "syspatch/7.9/amd64/syspatch79-040_dbupdate.tgz", False),
    ("set 8.0", "8.0/amd64/base80.tgz", True),
    ("patch 005 of 8.0", "syspatch/8.0/amd64/syspatch80-005_dbupdate.tgz", False),
]
PAIRS = [("set 7.9", "patch 040 of 7.9"), ("patch 040 of 7.9", "patch 005 of 8.0"),
         ("set 8.0", "patch 040 of 7.9"), ("set 8.0", "patch 005 of 8.0")]


def member(archive, name):
    """The content of one member of an open archive, as bytes."""
    for entry in archive:
        if entry.isfile() and entry.name.removeprefix("./") == name:
            return archive.extractfile(entry).read()
    rig.fail(f"no member {name}")


def bundle(path, in_set):
    with tarfile.open(os.path.join(COPY, path), "r:gz") as outer:
        if not in_set:
            return member(outer, "etc/ssl/cert.pem")
        inner = member(outer, "var/sysmerge/etc.tgz")
    with tarfile.open(fileobj=io.BytesIO(inner), mode="r:gz") as etc:
        return member(etc, "etc/ssl/cert.pem")


def certificates(data):
    """The certificates of a bundle: for each the name under which it is
    listed, keyed by the SHA-256 of its encoded form."""
    found, name, block = {}, "", None
    for line in data.decode("utf-8", "replace").split("\n"):
        if line.startswith("=== "):
            name = line[4:].strip()
        elif line.startswith("-----BEGIN "):
            block = []
        elif line.startswith("-----END "):
            found[hashlib.sha256("".join(block).encode()).hexdigest()] = name
            block = None
        elif block is not None:
            block.append(line.strip())
    return found


def main():
    data = {label: bundle(path, in_set) for label, path, in_set in FILES}
    certs = {label: certificates(d) for label, d in data.items()}
    out = ["file\tfirst line\tsize\tcertificates\tSHA-256"]
    for label, d in data.items():
        out.append("\t".join([label, d.split(b"\n", 1)[0].decode().replace("\t", " "), str(len(d)),
                              str(len(certs[label])), hashlib.sha256(d).hexdigest()]))
    for a, b in PAIRS:
        only_a = sorted(certs[a][k] for k in set(certs[a]) - set(certs[b]))
        only_b = sorted(certs[b][k] for k in set(certs[b]) - set(certs[a]))
        rest_a = data[a].split(b"\n", 1)[1]
        rest_b = data[b].split(b"\n", 1)[1]
        out.append("")
        out.append(f"{a} against {b}: {len(only_a)} only in the first, {len(only_b)} only in the"
                   f" second; the files without their first lines are"
                   f" {'the same' if rest_a == rest_b else 'different'}")
        out += [f"  only in {a}: {n}" for n in only_a]
        out += [f"  only in {b}: {n}" for n in only_b]
    out.append("")
    out.append("comment lines of the file of patch 005 of 8.0 that hold '2026-10':")
    lines = data["patch 005 of 8.0"].decode("utf-8", "replace").split("\n")
    for i, line in enumerate(lines):
        if line.startswith("#") and "2026-10" in line:
            while i > 0 and lines[i - 1].startswith("#"):
                i -= 1
            j = i
            while j < len(lines) and lines[j].startswith("#"):
                out.append("  " + lines[j])
                j += 1
            break
    directory = os.path.join(HERE, "evidence", "cert")
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, "bundles.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
