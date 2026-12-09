"""VT-039: extracts a source archive as data.

usage: python3 -I validation/vt-039/extract.py ARCHIVE TARGET

Only regular files and directories are extracted. Owner, group, mode, and
times of the archive are not applied. A member whose path is absolute or
leaves TARGET stops the extraction with an error. Links, devices, and other
special members are counted and not extracted.

Prints three numbers, separated by tabs: files, directories, and other
members.
"""

import os
import sys
import tarfile

sys.dont_write_bytecode = True


def main():
    archive, target = sys.argv[1], os.path.realpath(sys.argv[2])
    files = directories = others = 0
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar:
            path = os.path.realpath(os.path.join(target, member.name))
            if os.path.isabs(member.name) or not (path + os.sep).startswith(target + os.sep):
                sys.exit(f"error: member leaves the target directory: {member.name!r}")
            if member.isdir():
                os.makedirs(path, mode=0o700, exist_ok=True)
                directories += 1
            elif member.isreg():
                os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
                source = tar.extractfile(member)
                # O_EXCL: a member never replaces a file that exists, and
                # O_NOFOLLOW is not needed because no link is ever created.
                descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(descriptor, "wb") as out:
                    while True:
                        block = source.read(1 << 20)
                        if not block:
                            break
                        out.write(block)
                files += 1
            else:
                others += 1
    print(f"{files}\t{directories}\t{others}")


if __name__ == "__main__":
    main()
