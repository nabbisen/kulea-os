"""VT-032, step 2, WP-4: files on the second disk of the guest.

The host has no administrator rights and cannot mount a filesystem. The
second disk is therefore a raw image that holds one tar archive from its
first byte, and the guest reads and writes it on its raw device with tar(1).

Into the guest: write_archive() builds the archive on the host from files
that the host chose.

Out of the guest: read_archive() reads the archive as data (design rule 2).
Nothing of it is extracted with the names of its members. A member is
accepted only when it is a regular file, its name consists of the characters
of NAME and has no directory part, its size is at most MAX_FILE, and its
name did not occur before. The archive may hold at most MAX_FILES members,
of at most MAX_TOTAL bytes together: that is the most that the reader holds
in memory. The content of an accepted member is returned in memory; the
caller stores it under a name that the host chooses. One member that breaks
a rule rejects the whole archive, and so does every error of the reading:
the caller gets Rejected, never another exception of tarfile.

Used with "python3 -I" from the procedure files of this directory.
"""

import hashlib
import io
import os
import re
import tarfile

IMAGE_SIZE = 64 * 1024 * 1024
MAX_FILE = 16 * 1024 * 1024
MAX_FILES = 32
MAX_TOTAL = 32 * 1024 * 1024
NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")


class Rejected(Exception):
    """The archive of the guest breaks design rule 2."""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def write_archive(image, files):
    """Write a new raw image of IMAGE_SIZE bytes that starts with a tar
    archive of the files. files: list of (name, bytes). Every byte after the
    archive is zero."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name, data in files:
            if not NAME.fullmatch(name):
                raise ValueError(f"name not allowed: {name!r}")
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o644
            info.mtime = 0
            info.uname = info.gname = "root"
            archive.addfile(info, io.BytesIO(data))
    content = buffer.getvalue()
    if len(content) > IMAGE_SIZE:
        raise ValueError("the archive does not fit into the image")
    with open(image + ".new", "wb") as f:
        f.write(content)
        f.truncate(IMAGE_SIZE)
    os.chmod(image + ".new", 0o600)
    os.replace(image + ".new", image)


def read_archive(image):
    """Read the tar archive at the start of a raw image as data. Return a
    list of (name, bytes) in the order of the archive. Raise Rejected when
    a member breaks a rule."""
    accepted = []
    seen = set()
    total = 0
    with open(image, "rb") as f:
        try:
            # Stream mode: members are read one after the other, and the
            # reading stops at the end mark of the archive.
            archive = tarfile.open(fileobj=f, mode="r|")
        except Exception as error:
            raise Rejected(f"no tar archive: {type(error).__name__}: {error}") from None
        try:
            for member in archive:
                name = member.name
                if not (member.type in (tarfile.REGTYPE, tarfile.AREGTYPE)):
                    raise Rejected(f"member {name!r} is not a regular file")
                if not NAME.fullmatch(name):
                    raise Rejected(f"member name {name!r} is not allowed")
                if name in seen:
                    raise Rejected(f"member name {name!r} occurs twice")
                if member.size > MAX_FILE:
                    raise Rejected(f"member {name!r} is larger than {MAX_FILE} bytes")
                if len(accepted) == MAX_FILES:
                    raise Rejected(f"more than {MAX_FILES} members")
                total += member.size
                if total > MAX_TOTAL:
                    raise Rejected(f"members larger than {MAX_TOTAL} bytes together")
                stream = archive.extractfile(member)
                data = stream.read(MAX_FILE + 1)
                if len(data) != member.size:
                    raise Rejected(f"member {name!r} is shorter than its header says")
                seen.add(name)
                accepted.append((name, data))
        except Rejected:
            raise
        except Exception as error:
            # A damaged header can make tarfile raise other errors than
            # TarError, for example ValueError.
            raise Rejected(f"damaged archive: {type(error).__name__}: {error}") from None
    return accepted
