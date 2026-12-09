"""Record format of VT-027, shared by the procedure files on the host.

This file is imported by the other files. It is not run by itself.

A record describes one object of a filesystem or one member of a file set.
It is one line of nine fields, separated by one space:

  type  path  mode  uid  gid  size  sha256  target  rdev

  type    f file, d directory, l symbolic link, c character device,
          b block device, p named pipe, s socket
  path    absolute path, encoded (see encode)
  mode    permission bits including set-user-ID, set-group-ID, and sticky,
          four octal digits
  uid     numeric owner
  gid     numeric group
  size    size in bytes of a file, otherwise "-"
  sha256  SHA-256 of the content of a file, otherwise "-"
  target  target of a symbolic link, encoded, otherwise "-"
  rdev    major:minor of a device, otherwise "-"

A reference record has a tenth field, the origin of the member.
A field that a source does not state is "-".

Names. A byte of a path or of a target is written as it is when it is a
printable ASCII character other than the space and the backslash. Every
other byte is written as a backslash and three octal digits. The encoding is
the same in the measuring program of the guest (measure.pl).
"""

import hashlib
import os
import sys

sys.dont_write_bytecode = True

TYPES = "fdlcbps"
FIELDS = ("type", "path", "mode", "uid", "gid", "size", "sha256", "target", "rdev")
ATTRIBUTES = ("type", "mode", "uid", "gid", "size", "sha256", "target")


def encode(raw):
    """Encode a name given as bytes."""
    out = []
    for byte in raw:
        if 0x21 <= byte <= 0x7e and byte != 0x5c:
            out.append(chr(byte))
        else:
            out.append("\\%03o" % byte)
    return "".join(out)


def decode(text):
    """Return the bytes of an encoded name. Raises ValueError when the text
    is not a correct encoding."""
    raw = bytearray()
    i = 0
    while i < len(text):
        c = text[i]
        if c == "\\":
            digits = text[i + 1:i + 4]
            if len(digits) != 3 or any(d not in "01234567" for d in digits):
                raise ValueError("bad escape")
            value = int(digits, 8)
            if value > 255:
                raise ValueError("bad escape")
            raw.append(value)
            i += 4
        else:
            if not 0x21 <= ord(c) <= 0x7e:
                raise ValueError("character that must be escaped")
            raw.append(ord(c))
            i += 1
    return bytes(raw)


def record(kind, path, mode, uid, gid, size="-", sha="-", target=None, rdev="-"):
    """Return the fields of a record. path and target are bytes."""
    return [kind, encode(path), "%04o" % mode, str(uid), str(gid), str(size),
            sha, "-" if target is None else (encode(target) or "-"), rdev]


def check_fields(fields):
    """Return a text that names the defect of a record, or None."""
    if len(fields) < 9:
        return "fewer than nine fields"
    kind, path, mode, uid, gid, size, sha, target, rdev = fields[:9]
    if kind not in TYPES or len(kind) != 1:
        return "unknown type"
    try:
        if not decode(path).startswith(b"/"):
            return "path is not absolute"
        if target != "-":
            decode(target)
    except ValueError as error:
        return str(error)
    if len(mode) != 4 or any(d not in "01234567" for d in mode):
        # A reference record may leave the attributes that the sets do not
        # state as "-".
        if mode != "-":
            return "bad mode"
    for number in (uid, gid):
        if number != "-" and not number.isdigit():
            return "bad owner or group"
    if kind == "f":
        if not size.isdigit() or len(sha) != 64 or any(
                d not in "0123456789abcdef" for d in sha):
            return "file without size or checksum"
    return None


def parse_line(line):
    """Return the fields of one line, or raise ValueError."""
    fields = line.rstrip("\n").split(" ")
    problem = check_fields(fields)
    if problem:
        raise ValueError(problem)
    return fields


def sha256_of_lines(lines):
    """SHA-256 of lines, each ended by a newline, as the guest computes it."""
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode("ascii") + b"\n")
    return digest.hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(1 << 20)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def read_records(path):
    """Read a file of records. Returns a dict from the encoded path to the
    list of fields. A path that occurs twice is an error."""
    found = {}
    with open(path, encoding="ascii") as f:
        for number, line in enumerate(f, 1):
            try:
                fields = parse_line(line)
            except ValueError as error:
                raise SystemExit(f"error: {path}, line {number}: {error}")
            if fields[1] in found:
                raise SystemExit(f"error: {path}, line {number}: path occurs twice")
            found[fields[1]] = fields
    return found


def fail(message):
    sys.exit("error: " + message)


def check_place():
    if not os.path.isfile("validation/vt-027/records.py"):
        fail("run from the top directory of the repository")


HERE = "validation/vt-027"
EVID = HERE + "/evidence"
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
LOCAL = WORK + "/mirror/pub/OpenBSD/8.0"
SERVED = WORK + "/served"
RELEASE_SRC = WORK + "/release/src"


def write_text(path, lines):
    """Write a text file completely or not at all."""
    with open(path + ".new", "w", encoding="utf-8") as out:
        out.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print("written:", path)
