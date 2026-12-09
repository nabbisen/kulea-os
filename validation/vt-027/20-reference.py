#!/usr/bin/env python3
"""VT-027, WP-2: the reference list of an installation.

usage: python3 -I validation/vt-027/20-reference.py NAME

NAME is the installation run (of 40-install.py of VT-032) whose log says
which sets and kernels the installer installed. The sets are not taken from
memory or from a document: the order and the names come from the lines
"Installing ..." of the installer log in runs/NAME/serial.log, and the
kernel that becomes /bsd from the line "Multiprocessor machine; using bsd.mp
instead of bsd." of the same log.

The sets and the kernels are verified with signify against the signed
checksum list of the local copy immediately before they are read. They are
read as data: the members are listed and the content of each file is hashed,
and nothing is extracted or run. The two archives that the installer
extracts from the base sets (var/sysmerge/etc.tgz and xetc.tgz) are read the
same way, in the order in which the installer extracts them
(distrib/miniroot/install.sub, lines 1819 to 1831 of the release).

The third archive of base80.tgz, usr/share/relink/kernel.tgz, is read the same
way. At the end of the installation the installer unpacks from it only the
directory of the kernel that became /bsd (GENERIC.MP for bsd.mp, GENERIC for
bsd), into /usr/share/relink/kernel, and deletes the archive (install.sub,
lines 2935 to 2936, 2990 to 2991, and 3036 to 3041). It extracts with tar -x
and without -p, as root, under the umask 022 of the installer
(distrib/miniroot/dot.profile, line 44). tar then does not apply owner and
group of the archive (bin/pax/file_subs.c, lines 139 to 149): the file gets the
owner of the process, root, and the group of its directory
(sys/ufs/ufs/ufs_vnops.c, lines 1766 to 1767). The directory is made by mkdir
-p below /usr/share/relink and takes its group in the same way (lines 1117 to
1118). The mode is the mode of the archive without set-user-ID and
set-group-ID (file_subs.c, lines 148 to 149) and without the bits of the umask
(file_subs.c, lines 87 to 89). The reference states these values: owner 0,
the group of /usr/share/relink in base80.tgz, and that mode.

Writes, in the work area, reference/NAME.txt with one record per path (the
format of records.py, with the origin of the member as tenth field), and
evidence/reference.txt (E-2).
"""

import collections
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records  # noqa: E402

KEY = records.WORK + "/keys/openbsd-80-base.pub"
ARCH_DIR = records.LOCAL + "/amd64"
NESTED = {"base80.tgz": "var/sysmerge/etc.tgz", "xbase80.tgz": "var/sysmerge/xetc.tgz"}
KERNEL_SET = "base80.tgz"
KERNEL_ARCHIVE = "usr/share/relink/kernel.tgz"
KERNEL_DIR = b"/usr/share/relink/kernel"
INSTALLER_UMASK = 0o022
SET_ID_BITS = 0o6000


def installed_from(run):
    """Return the ordered list of installed files and the name of the kernel
    that became /bsd, both from the installer log."""
    path = os.path.join(records.WORK, "runs", run, "serial.log")
    with open(path, "rb") as f:
        text = f.read().decode("latin-1").replace("\r", "")
    names = []
    for match in re.finditer(r"^Installing (\S+)\s+\d+%", text, re.M):
        if match.group(1) not in names:
            names.append(match.group(1))
    kernel = None
    if re.search(r"^Multiprocessor machine; using bsd\.mp instead of bsd\.$", text, re.M):
        kernel = "bsd.mp"
    elif "bsd" in names:
        kernel = "bsd"
    if not names or kernel is None:
        records.fail(f"the installer log of {run} does not say what was installed")
    return names, kernel


def verify(names):
    """signify -C of the files against the signed list of the local copy."""
    key = os.path.abspath(KEY)
    result = subprocess.run(
        ["signify", "-C", "-q", "-p", key, "-x", "SHA256.sig"] + names,
        cwd=ARCH_DIR, capture_output=True, text=True)
    if result.returncode != 0:
        records.fail("a file does not match the signed checksum list:\n"
                     + result.stdout + result.stderr)


def normal(name):
    """The absolute path of a member, as bytes."""
    raw = os.fsencode(name)
    while raw.startswith(b"./"):
        raw = raw[2:]
    raw = raw.rstrip(b"/")
    return b"/" + (b"" if raw in (b"", b".") else raw)


KEEP_LIMIT = 1 << 20      # content of a member of the archives of /etc is kept up to this size


def digest_member(tar, member, keep=None):
    """SHA-256 of a member. When keep is a dict, the content of a member up to
    KEEP_LIMIT bytes is stored in it under the path of the member."""
    sha = hashlib.sha256()
    source = tar.extractfile(member)
    data = [] if keep is not None and member.size <= KEEP_LIMIT else None
    while True:
        block = source.read(1 << 20)
        if not block:
            break
        sha.update(block)
        if data is not None:
            data.append(block)
    if data is not None:
        keep[normal(member.name)] = b"".join(data)
    return sha.hexdigest()


def one_member(tar, member, origin, out, problems, seen, keep=None):
    """Append the record of one member of an open tar stream to out. A member
    that is a hard link takes size and checksum of its target."""
    path = normal(member.name)
    mode = member.mode & 0o7777
    uid, gid = member.uid, member.gid
    if member.isreg():
        sha = digest_member(tar, member, keep)
        fields = records.record("f", path, mode, uid, gid, member.size, sha)
    elif member.islnk():
        target = seen.get(normal(member.linkname))
        if target is None:
            problems.append(f"{origin}: hard link {path!r} to a member that "
                            f"was not seen: {member.linkname!r}")
            return
        fields = records.record("f", path, mode, uid, gid, target[0], target[1])
    elif member.isdir():
        fields = records.record("d", path, mode, uid, gid)
    elif member.issym():
        fields = records.record("l", path, mode, uid, gid,
                                target=os.fsencode(member.linkname))
    elif member.ischr() or member.isblk():
        fields = records.record("c" if member.ischr() else "b", path, mode,
                                uid, gid, rdev=f"{member.devmajor}:{member.devminor}")
    elif member.isfifo():
        fields = records.record("p", path, mode, uid, gid)
    else:
        problems.append(f"{origin}: member of unknown type {member.type!r}: {path!r}")
        return
    if fields[0] == "f":
        seen[path] = (fields[5], fields[6])
    out.append(fields + [origin])


class HashingReader:
    """A file object that hashes what is read through it."""

    def __init__(self, source):
        self.source = source
        self.sha = hashlib.sha256()
        self.size = 0

    def read(self, size=-1):
        block = self.source.read(size)
        self.sha.update(block)
        self.size += len(block)
        return block

    def drain(self):
        while self.read(1 << 20):
            pass


def read_kernel_archive(tar, member, kernel_name, problems):
    """Read the kernel archive of base80.tgz as a stream. Return the SHA-256
    of the archive and the members of the directory kernel_name, as tuples
    (path, mode of the archive, size, SHA-256)."""
    reader = HashingReader(tar.extractfile(member))
    found = []
    origin = f"{KERNEL_SET}:{KERNEL_ARCHIVE}"
    with tarfile.open(fileobj=reader, mode="r|gz") as inner:
        for item in inner:
            if not (item.name == kernel_name or item.name.startswith(kernel_name + "/")):
                continue
            if not item.isreg():
                problems.append(f"{origin}: member {item.name!r} is not a regular file; "
                                "this procedure states only regular files")
                continue
            sha = hashlib.sha256()
            source = inner.extractfile(item)
            while True:
                block = source.read(1 << 20)
                if not block:
                    break
                sha.update(block)
            found.append((KERNEL_DIR + b"/" + os.fsencode(item.name), item.mode & 0o7777,
                          item.size, sha.hexdigest()))
    reader.drain()
    if reader.size != member.size:
        problems.append(f"{origin}: read {reader.size} bytes, the set states {member.size}")
    if not found:
        problems.append(f"{origin}: no member of the directory {kernel_name}")
    return reader.sha.hexdigest(), found


def read_set(name, kept, kernel_name):
    """Return the records of the members of a set, those of its archive of
    /etc, the members of the kernel archive (base80.tgz only), and the problems
    found. The content of the small members of the archive of /etc is stored in
    the dict kept."""
    out, inner, problems, nested, kernel_members = [], [], [], None, []
    seen = {}
    nested_path = b"/" + NESTED[name].encode() if name in NESTED else None
    kernel_path = b"/" + KERNEL_ARCHIVE.encode() if name == KERNEL_SET else None
    with tarfile.open(os.path.join(ARCH_DIR, name), "r|gz") as tar:
        for member in tar:
            if normal(member.name) == kernel_path and member.isreg():
                member_sha, kernel_members = read_kernel_archive(tar, member, kernel_name, problems)
                fields = records.record("f", normal(member.name), member.mode & 0o7777,
                                        member.uid, member.gid, member.size, member_sha)
                seen[normal(member.name)] = (fields[5], fields[6])
                out.append(fields + [name])
                continue
            if normal(member.name) == nested_path and member.isreg():
                nested = tar.extractfile(member).read()
                # the archive is also a member of the set: hash its bytes
                member_sha = hashlib.sha256(nested).hexdigest()
                fields = records.record("f", normal(member.name), member.mode & 0o7777,
                                        member.uid, member.gid, member.size, member_sha)
                seen[normal(member.name)] = (fields[5], fields[6])
                out.append(fields + [name])
                continue
            one_member(tar, member, name, out, problems, seen)
    if nested is not None:
        seen = {}
        with tarfile.open(fileobj=io.BytesIO(nested), mode="r:gz") as tar:
            for member in tar:
                one_member(tar, member, f"{name}:{NESTED[name]}", inner, problems, seen, kept)
    elif name in NESTED:
        problems.append(f"{name} does not contain {NESTED[name]}")
    if name == KERNEL_SET and kernel_path is not None and not any(
            o[1] == records.encode(kernel_path) for o in out):
        problems.append(f"{name} does not contain {KERNEL_ARCHIVE}")
    return out, inner, kernel_members, problems


def main():
    if len(sys.argv) != 2:
        records.fail("usage: 20-reference.py NAME")
    records.check_place()
    run = sys.argv[1]
    names, kernel = installed_from(run)
    sets = [n for n in names if n.endswith(".tgz")]
    kernels = [n for n in names if n.startswith("bsd")]
    verify(sets + kernels)
    print("verified against the signed checksum list:", " ".join(sets + kernels))

    # The directory of the kernel archive that the installer unpacks
    # (install.sub, lines 2936 and 2991).
    kernel_name = "GENERIC.MP" if kernel == "bsd.mp" else "GENERIC"
    ordered, problems, kept, kernel_members = [], [], {}, []
    members_by_set = collections.OrderedDict()
    for name in sets:
        outer, inner, from_kernel, issues = read_set(name, kept, kernel_name)
        problems += issues
        members_by_set[name] = (len(outer), len(inner))
        ordered += outer + inner
        kernel_members += from_kernel
        print(f"read {name}: {len(outer)} members, {len(inner)} in its archive of /etc"
              + (f", {len(from_kernel)} of {kernel_name} in its kernel archive" if from_kernel else ""))

    # Kernels: the installer writes bsd.mp to /bsd, bsd to /bsd.sp, and
    # bsd.rd to /bsd.rd (install.sub, lines 2990 to 2994). The attributes are
    # not stated by a set: they stay "-" and a rule of the installer states
    # them.
    placed = {"bsd.rd": "/bsd.rd"}
    if kernel == "bsd.mp":
        placed.update({"bsd.mp": "/bsd", "bsd": "/bsd.sp"})
    else:
        placed.update({"bsd": "/bsd"})
    for file_name, path in placed.items():
        full = os.path.join(ARCH_DIR, file_name)
        fields = ["f", path, "-", "-", "-", str(os.path.getsize(full)),
                  records.sha256_file(full), "-", "-"]
        ordered.append(fields + [f"{file_name} (installed as {path})"])

    # The kernel archive is unpacked at the end of the installation, after the
    # kernels are in place (install.sub, lines 3036 to 3041). See the
    # description at the top for the attributes.
    relink_dir = [o for o in ordered if o[1] == "/usr/share/relink" and o[0] == "d"]
    if len(relink_dir) != 1 and kernel_members:
        problems.append("no single directory /usr/share/relink in the sets: "
                        "the group of the kernel members is not known")
    else:
        group = relink_dir[-1][4]
        origin = f"{KERNEL_SET}:{KERNEL_ARCHIVE} ({kernel_name})"
        for path, archive_mode, size, sha in kernel_members:
            mode = archive_mode & ~SET_ID_BITS & ~INSTALLER_UMASK
            fields = records.record("f", path, mode, 0, int(group), size, sha)
            ordered.append(fields + [origin])

    # Final state of a path: the last member that the installer extracted.
    occurrences = collections.OrderedDict()
    for fields in ordered:
        occurrences.setdefault(fields[1], []).append(fields)
    final = {path: occ[-1] for path, occ in occurrences.items()}
    differing = {path: occ for path, occ in occurrences.items()
                 if len(occ) > 1 and any(o[:9] != occ[0][:9] for o in occ)}
    repeated = [path for path, occ in occurrences.items() if len(occ) > 1]

    os.makedirs(os.path.join(records.WORK, "reference"), mode=0o700, exist_ok=True)
    listing = os.path.join(records.WORK, "reference", run + ".txt")
    with open(listing + ".new", "w", encoding="ascii") as out:
        for path in sorted(final, key=records.decode):
            out.write(" ".join(final[path]) + "\n")
    os.replace(listing + ".new", listing)
    checksum = records.sha256_file(listing)

    # Content of the members of the archives of /etc, for the checks of rules.
    # A path that both archives hold takes the content of the one that the
    # installer extracts last.
    content_dir = os.path.join(records.WORK, "reference", run + "-etc")
    os.makedirs(content_dir, mode=0o700, exist_ok=True)
    for old_file in os.listdir(content_dir):
        os.unlink(os.path.join(content_dir, old_file))
    for path, data in kept.items():
        with open(os.path.join(content_dir, records.encode(path).replace("/", "\\057")), "wb") as out:
            out.write(data)

    by_origin = collections.Counter()
    by_type = collections.defaultdict(collections.Counter)
    for fields in final.values():
        by_origin[fields[9]] += 1
        by_type[fields[9]][fields[0]] += 1
    lines = [
        "Reference list (VT-027, WP-2)",
        "",
        f"Installation run: {run} (the installer log is runs/{run}/serial.log in the work area)",
        "Files that the installer installed, in this order: " + " ".join(names),
        f"Kernel that became /bsd: {kernel}"
        + (" (bsd.mp is installed as /bsd, bsd as /bsd.sp)" if kernel == "bsd.mp" else ""),
        "Verification: signify -C against SHA256.sig of the local copy, with the base key,",
        "immediately before the files were read.",
        "Order of extraction, as in distrib/miniroot/install.sub, lines 1819 to 1831:",
        "each set; after base80.tgz its var/sysmerge/etc.tgz; after xbase80.tgz its",
        "var/sysmerge/xetc.tgz. The final state of a path is that of the last member.",
        f"At the end, the directory {kernel_name} of usr/share/relink/kernel.tgz of base80.tgz into",
        "/usr/share/relink/kernel (install.sub, lines 3036 to 3041), with tar -x without -p as",
        "root under umask 022: owner 0, the group of /usr/share/relink, the mode of the archive",
        "without set-ID bits and without the bits of the umask (see 20-reference.py).",
        "",
        f"Reference list: {len(final)} paths, SHA-256 {checksum}",
        "(the list stays in the work area; its format is that of records.py)",
        f"Content kept for the checks of rules: {len(kept)} members of the two archives of /etc "
        "(work area, reference/" + run + "-etc)",
        "Members read from the sets: "
        + str(sum(o for o, _ in members_by_set.values()))
        + "; from their archives of /etc: "
        + str(sum(i for _, i in members_by_set.values()))
        + f"; from the kernel archive ({kernel_name}): {len(kernel_members)}",
        "",
        "Paths by origin and type (the final state of each path):",
    ]
    for origin in by_origin:
        kinds = ", ".join(f"{k} {n}" for k, n in sorted(by_type[origin].items()))
        lines.append(f"  {origin}: {by_origin[origin]} ({kinds})")
    lines += ["", f"Paths that occur more than once: {len(repeated)}; "
                  f"with different attributes: {len(differing)}.",
              "The final state of a path is that of its last occurrence, because the installer",
              "extracts with tar -p, which replaces a file and sets the attributes of a directory."]
    for path in repeated:
        if path not in differing:
            origins = ", ".join(o[9] for o in occurrences[path])
            lines.append(f"  same attributes in all occurrences: "
                         f"{records.decode(path).decode('latin-1')} ({origins})")
    for path in differing:
        lines.append(f"  {records.decode(path).decode('latin-1')}")
        for occ in differing[path]:
            lines.append("    " + " ".join(occ[:1] + occ[2:5] + occ[5:8]) + "   from " + occ[9])
    if problems:
        lines += ["", "Problems while reading:"] + ["  " + p for p in problems]
    records.write_text(records.EVID + "/reference.txt", lines)
    if problems:
        records.fail("problems while reading the sets: see the evidence file")


if __name__ == "__main__":
    main()
