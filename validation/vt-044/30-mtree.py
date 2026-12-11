#!/usr/bin/env python3
"""VT-044, WP-3: the mtree(8) specifications of the release and the objects
outside the sets.

usage: python3 -I validation/vt-044/30-mtree.py [--evidence NAME] JUDGMENT...

Reads etc/mtree/4.4BSD.dist and etc/mtree/special of release/src, after a
check that they equal the installed /etc/mtree files of the reference. For
every object outside the sets of each JUDGMENT (the results that 70-judge.py
wrote to the work area), the program looks for an entry of the
specifications. Where an entry states type, mode, owner, or group, it
compares them with the measured object (names of owners and groups from
/etc/passwd and /etc/group of the sets). The line of the specification is
the citation. Exit status 1 when a stated attribute differs.
"""

import hashlib
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

HERE = "validation/vt-044"
EVIDENCE = HERE + "/evidence"
JUDGE_WORK = os.path.join(records.WORK, "vt044-judge")
REFERENCE = os.path.join(records.WORK, "reference", "vt027-a.txt")
ETC = os.path.join(records.WORK, "reference", "vt027-a-etc")
SPECS = ("etc/mtree/4.4BSD.dist", "etc/mtree/special")
TYPES = {"dir": "d", "file": "f", "link": "l", "char": "c", "block": "b", "fifo": "p",
         "socket": "s"}


def installed(relative, reference):
    with open(os.path.join(records.RELEASE_SRC, relative), "rb") as f:
        data = f.read()
    ref = reference.get("/" + relative)
    if ref is None or ref[6] != hashlib.sha256(data).hexdigest():
        records.fail(f"release/src/{relative} is not the installed /{relative}")
    return data.decode("ascii")


def parse(relative, data):
    """Entries of an mtree(8) specification: path -> (attributes, line)."""
    entries, stack, defaults = {}, [], {}
    for number, raw in enumerate(data.split("\n"), 1):
        line = raw.split("#", 1)[0] if raw.lstrip().startswith("#") else raw
        if " #" in line or "\t#" in line:
            line = line.split("#", 1)[0]
        tokens = line.split()
        if not tokens:
            continue
        if tokens[0] == "/set":
            defaults.update(t.split("=", 1) for t in tokens[1:] if "=" in t)
            continue
        if tokens[0] == "/unset":
            for t in tokens[1:]:
                defaults.pop(t, None)
            continue
        if tokens[0] == "..":
            stack.pop()
            continue
        attributes = dict(defaults)
        attributes.update(t.split("=", 1) for t in tokens[1:] if "=" in t)
        attributes["optional"] = "optional" in tokens[1:]
        name = tokens[0]
        path = "/" if name == "." and not stack else "/" + "/".join(stack + [name])
        entries[path] = (attributes, f"{relative}:{number}")
        if attributes.get("type") == "dir" and name != ".":
            stack.append(name)
    return entries


def ids(data, field):
    found = {}
    for line in data.split("\n"):
        f = line.split(":")
        if len(f) > field and f[field].isdigit():
            found[f[0]] = f[field]
    return found


def main():
    args = sys.argv[1:]
    evidence = None
    if args[:1] == ["--evidence"]:
        evidence, args = args[1], args[2:]
    if not args:
        records.fail("usage: 30-mtree.py [--evidence NAME] JUDGMENT...")
    records.check_place()
    reference = {records.decode(p).decode("latin-1"): f
                 for p, f in records.read_records(REFERENCE).items()}
    entries = {}
    for relative in SPECS:
        entries.update(parse(relative, installed(relative, reference)))
    with open(os.path.join(ETC, "\\057etc\\057passwd"), encoding="latin-1") as f:
        users = ids(f.read(), 2)
    with open(os.path.join(ETC, "\\057etc\\057group"), encoding="latin-1") as f:
        groups = ids(f.read(), 2)

    lines = ["The mtree(8) specifications and the objects outside the sets (VT-044, WP-3)", "",
             f"Specifications: {', '.join(SPECS)} of release/src, equal to the installed files.",
             "", "judgment\tpath\tspecification\tstated\tmeasured\tagrees"]
    failed = False
    for name in args:
        with open(os.path.join(JUDGE_WORK, f"{name}-results.txt"), encoding="utf-8") as f:
            for line in f:
                path, obj = line.split("\t")[:2]
                if path not in entries or obj == "absent":
                    continue
                attributes, where = entries[path]
                kind, mode, uid, gid = obj.split(" ")[:4]
                stated, measured, ok = [], [], True
                checks = (("type", TYPES.get(attributes.get("type")), kind),
                          ("mode", attributes.get("mode") and "%04o" % int(attributes["mode"], 8), mode),
                          ("owner", users.get(attributes.get("uname")), uid),
                          ("group", groups.get(attributes.get("gname")), gid))
                for label, want, have in checks:
                    if want is None:
                        continue
                    stated.append(f"{label} {want}")
                    measured.append(f"{label} {have}")
                    ok &= want == have
                failed |= not ok
                lines.append(f"{name}\t{path}\t{where}{' (optional)' if attributes['optional'] else ''}"
                             f"\t{', '.join(stated)}\t{', '.join(measured)}\t{'yes' if ok else 'NO'}")
    lines += ["", "Result: " + ("a stated attribute DIFFERS" if failed else
                                "every attribute that a specification states agrees")]
    print("\n".join(lines))
    if evidence:
        records.write_text(f"{EVIDENCE}/{evidence}.txt", lines)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
