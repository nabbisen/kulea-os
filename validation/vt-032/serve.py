#!/usr/bin/env python3
"""Answer one HTTP request of a guest with a file. VT-032.

QEMU starts this program for every connection of the guest to the address of
the rig (30-guest.sh) and connects the guest to its standard input and output.
The program listens on no socket of the host.

usage: serve.py ROOT LOG

Only GET and HEAD are answered, only for regular files below ROOT. A request
for a directory that ends with "/" is answered with the file index.html of
that directory, when it has one (the listing of the package directory that
22-packages.sh writes for pkg_add). Every request is written to LOG with the
status of the answer. A connection that
sends no complete request within 30 seconds is ended.
"""

import os
import signal
import sys
import time

TIMEOUT = 30


def locate(root, request):
    """Return the method and the file of a request, or the status of the
    refusal."""
    parts = request.split()
    if len(parts) != 3 or parts[0] not in ("GET", "HEAD"):
        return None, 400
    path = parts[1].split("?", 1)[0]
    if "\x00" in path:
        return None, 400
    target = os.path.realpath(os.path.join(root, path.lstrip("/")))
    if path.endswith("/") and os.path.isdir(target):
        # The file is resolved again, so that a link named index.html that
        # leads out of ROOT is refused like every other such link.
        target = os.path.realpath(os.path.join(target, "index.html"))
    if target.startswith(root + os.sep) and os.path.isfile(target):
        return parts[0], target
    return None, 404


def main() -> int:
    root = os.path.realpath(sys.argv[1])
    log = sys.argv[2]
    inp = sys.stdin.buffer
    out = sys.stdout.buffer

    signal.alarm(TIMEOUT)            # ends the program when the guest stalls
    request = inp.readline(8192).decode("latin-1").strip()
    while True:                      # read and ignore the header lines
        line = inp.readline(8192)
        if line in (b"", b"\n", b"\r\n"):
            break
    signal.alarm(0)

    method, found = locate(root, request)
    status = 200 if method else found
    reason = {200: "OK", 400: "Bad Request", 404: "Not Found"}[status]
    head = [f"HTTP/1.0 {status} {reason}", "Connection: close"]
    if method:
        head.append(f"Content-Length: {os.path.getsize(found)}")
        head.append("Content-Type: application/octet-stream")
    else:
        head.append("Content-Length: 0")

    # The request is logged before the answer is sent, so that a guest that
    # closes the connection early is recorded too. Control characters of the
    # request do not reach the log.
    shown = "".join(c if c.isprintable() else "?" for c in request)[:200]
    with open(log, "a", encoding="utf-8") as f:
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        f.write(f"{stamp} {status} {shown}\n")

    out.write(("\r\n".join(head) + "\r\n\r\n").encode("latin-1"))
    if method == "GET":
        with open(found, "rb") as f:
            while True:
                block = f.read(1 << 16)
                if not block:
                    break
                out.write(block)
    out.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
