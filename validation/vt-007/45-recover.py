#!/usr/bin/env python3
"""VT-007: take the archive of a run whose job ended with status 0 and whose
side on the host failed afterwards, so that the rig did not read it.

    python3 -I -B validation/vt-007/45-recover.py ROW RUN

RUN is the name of the directory of the run in the work area. The archive is
read from the disk of the transfer by the reader of the rig, and every member
has to agree with the checksum that the guest printed for it; then the files
are stored as after a good run, and the row is noted as "recovered", not as
"good". The record names every row so treated (section 7).
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "vt-032"))
sys.path.insert(0, HERE)
import common  # noqa: E402
import desk  # noqa: E402
import rig  # noqa: E402
import transfer  # noqa: E402


def main():
    if len(sys.argv) != 3:
        rig.fail("usage: 45-recover.py ROW RUN")
    row, name = sys.argv[1:]
    run = desk.Run(os.path.join(rig.WORK, "runs", name))
    text = run.serial()
    end = desk.JOB_END.search(text)
    if not end or int(end.group(1)) != 0:
        rig.fail(f"{name}: the job did not end with status 0")
    reported = {m.group(3).decode(): m.group(2).decode()
                for m in desk.RIGFILE.finditer(text) if m.group(1) == b"out"}
    members = transfer.read_archive(os.path.join(run.run, "transfer.img"))
    if sorted(reported) != sorted(m for m, _ in members):
        rig.fail(f"{name}: the archive holds other files than the guest reported")
    for index, (member, data) in enumerate(members, 1):
        if reported[member] != transfer.sha256(data):
            rig.fail(f"{name}: checksum of {member} differs")
        with open(os.path.join(run.run, f"result-{index}"), "wb") as f:
            f.write(data)
        run.results.append((member, f"result-{index}", data))
    names = common.unpack(run)
    with open(os.path.join(rig.WORK, "vt-007", "results.txt"), "a", encoding="utf-8") as f:
        f.write(f"{row}\t{name}\trecovered\n")
    print(f"{row}: {len(names)} files of {name}, checksums agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
