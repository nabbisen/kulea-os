# VT-012, row K-6: searches every regular file of the filesystems, and the
# devices named as arguments, for the words on standard input (one a line).
# It prints the path and the number of the word, never the word.
import os
import stat
import sys

words = [w.encode() for w in sys.stdin.read().split("\n") if w]
longest = max(len(w) for w in words)
own = os.getpid()


def search(path):
    found = set()
    with open(path, "rb", buffering=0) as f:
        tail = b""
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                return found
            data = tail + chunk
            found.update(i for i, w in enumerate(words, 1) if w in data)
            tail = data[-longest:]


files = octets = unreadable = 0
for top, directories, names in os.walk("/"):
    if top == "/":
        directories[:] = [d for d in directories if d != "dev"]
    for name in names:
        path = os.path.join(top, name)
        try:
            info = os.lstat(path)
            if not stat.S_ISREG(info.st_mode):
                continue
            found = search(path)
            files += 1
            octets += info.st_size
        except OSError:
            unreadable += 1
            continue
        for number in sorted(found):
            print(f"word {number} in {path}")
print(f"searched: {files} regular files below /, {octets} octets; not readable: {unreadable}")
for device in sys.argv[1:]:
    try:
        found = search(device)
    except OSError as cause:
        print(f"{device}: {cause}")
        continue
    print(f"searched: {device}: " + (" ".join(f"word {n} found" for n in sorted(found)) or "no word found"))
