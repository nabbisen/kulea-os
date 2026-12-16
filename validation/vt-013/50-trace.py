#!/usr/bin/env python3
"""VT-013: lists the calls that name the order, from the trace of apmd(8).

usage: python3 -I -B validation/vt-013/50-trace.py RESULT_FILE [OUTPUT_FILE]

RESULT_FILE is the file apmd.kt that a job of the groups L, Z, and H sends to
the host (in the work area: .git-exclude/work/phase1/runs/GUEST-RUN-N/result-1
for the runs "k-"). The listing is made on the host because kdump(1) lists the
50 looks of the hook for the state file with the calls around them, and a
listing of the guest is cut before the resume (review of Part 3, section 3.2,
question 1).

The format of a record is that of sys/ktrace.h of the release: a header of 64
bytes (type, process, thread, a time of two 64-bit numbers, the command name of
24 bytes, the length) and the data. Kept are the names that are looked up
(KTR_NAMEI), the calls of fork, kill, ioctl, sync, and exit, and the signals
that are processed, except SIGCHLD. The loop of the hook (a look for the state
file, a sleep, and the end of the sleep) is shown as the first look, the
number of looks, and the last look; the calls of the sleep and the loader of a new program are left out.
Times are of the clock of the guest.
"""

import struct
import sys

sys.dont_write_bytecode = True

HEAD = struct.Struct("<Iii4xqq24sQ")  # type, pid, tid, (pad), sec, nsec, comm, len

KTR_SYSCALL, KTR_SYSRET, KTR_NAMEI, KTR_PSIG = 1, 2, 3, 5
SYSCALLS = {1: "exit", 2: "fork", 36: "sync", 54: "ioctl", 66: "vfork", 122: "kill"}
SIGNALS = {1: "SIGHUP", 2: "SIGINT", 15: "SIGTERM", 17: "SIGSTOP", 20: "SIGCHLD",
           30: "SIGUSR1", 31: "SIGUSR2"}


def records(data):
    pos = 0
    while pos + HEAD.size <= len(data):
        kind, pid, tid, sec, nsec, comm, length = HEAD.unpack_from(data, pos)
        body = data[pos + HEAD.size:pos + HEAD.size + length]
        pos += HEAD.size + length
        yield kind, pid, sec + nsec / 1e9, comm.split(b"\0")[0].decode(), body


def events(data):
    for kind, pid, when, comm, body in records(data):
        if kind == KTR_NAMEI:
            yield when, pid, comm, "NAMI " + body.decode(errors="replace").rstrip("\0")
        elif kind == KTR_SYSCALL:
            code, size = struct.unpack_from("<ii", body)
            name = SYSCALLS.get(code)
            if name is None:
                continue
            args = struct.unpack_from("<%dq" % (size // 8), body, 8)
            if name == "ioctl":
                cmd = args[1] & 0xffffffff
                group, number = chr((cmd >> 8) & 0xff), cmd & 0xff
                text = "ioctl(%d,_IO('%s',%d))" % (args[0], group, number) if group == "A" \
                    else "ioctl(%d,0x%x)" % (args[0], cmd)
            elif name == "kill":
                text = "kill(%d,%s)" % (args[0], SIGNALS.get(args[1], args[1]))
            else:
                text = name + "()"
            yield when, pid, comm, "CALL " + text
        elif kind == KTR_PSIG:
            signo = struct.unpack_from("<i", body)[0]
            if signo != 20:
                yield when, pid, comm, "PSIG " + SIGNALS.get(signo, str(signo))


def listing(data):
    out = []
    looks = []           # the looks of the hook for the state file, in a row
    for when, pid, comm, text in events(data):
        if text.startswith("NAMI") and text.endswith("/bin/sleep"):
            continue
        if text == "CALL fork()" and comm == "sh":
            continue
        if comm == "sleep":
            continue
        if text.startswith("NAMI") and (text.endswith("ld.so") or text.endswith("ld.so.hints")
                                        or text.startswith("NAMI /usr/lib/lib")):
            continue    # the loader of a new program
        if text.startswith("NAMI") and "kulea-lock-state" in text:
            looks.append((when, pid, comm, text))
            continue
        if looks:
            out.extend(summary(looks))
            looks = []
        out.append("%d %s %.6f %s" % (pid, comm, when, text))
    if looks:
        out.extend(summary(looks))
    return out


def summary(looks):
    first, last = looks[0], looks[-1]
    lines = ["%d %s %.6f %s" % (first[1], first[2], first[0], first[3])]
    if len(looks) > 1:
        lines.append("%d %s %.6f %s (the last of %d looks)" % (last[1], last[2], last[0], last[3], len(looks)))
    return lines


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    with open(sys.argv[1], "rb") as handle:
        data = handle.read()
    text = "\n".join(listing(data)) + "\n"
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
