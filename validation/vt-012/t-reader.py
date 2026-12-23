# VT-012, row K-3: reads one file again and again until the file STOP exists,
# and reports every content that it saw, with its inode, and every error.
# usage: t-reader.py FILE STOP OUTPUT
import hashlib
import os
import sys

path, stop, output = sys.argv[1:4]
seen = {}
inodes = []
reads = errors = 0
while not os.path.exists(stop):
    for _ in range(200):
        try:
            with open(path, "rb") as f:
                inode = os.fstat(f.fileno()).st_ino
                data = f.read()
        except OSError as cause:
            errors += 1
            seen.setdefault(f"error: {cause}", [0, b""])[0] += 1
            continue
        reads += 1
        if not inodes or inodes[-1] != inode:
            inodes.append(inode)
        entry = seen.setdefault(hashlib.sha256(data).hexdigest(), [0, data])
        entry[0] += 1
with open(output, "w") as out:
    print(f"reads: {reads}, errors: {errors}, changes of the inode seen: {len(inodes) - 1}", file=out)
    print(f"different contents seen: {len(seen)}", file=out)
    for key, (count, data) in seen.items():
        lines = data.decode(errors="replace").splitlines()
        last = lines[-1] if lines else ""
        print(f"  {count} reads of {len(data)} octets, {len(lines)} lines, last line: {last!r}", file=out)
