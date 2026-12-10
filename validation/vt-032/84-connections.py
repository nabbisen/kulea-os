#!/usr/bin/env python3
"""VT-032, step 2, review W-3: connections of a guest to the service.

usage: python3 validation/vt-032/84-connections.py NAME

  NAME   a guest with the text console (guests/NAME.qcow2), started with
         "snapshot"

QEMU starts serve.py for each connection of the guest (30-guest.sh). The
question is whether a second connection is answered while one is open, as
in round 5 of the package rounds, where ftp(1) reported "Connection
refused". The rig offers rig/probe.txt and runs guest-connections.sh in the
guest (design rule 1). Writes evidence/connections.txt.
"""

import hashlib
import os
import re
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
PROBE = "Probe of the service of the rig (VT-032, W-3).\n" * 2000
CASES = {"a": "alone", "b": "during an idle connection", "c1": "at the same time as c2",
         "c2": "at the same time as c1", "d": "alone, after the others"}


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 84-connections.py NAME")
    name = sys.argv[1]
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-connections-{number}")
        if not os.path.exists(run):
            break
    rig.offer_text("probe.txt", PROBE)
    expected = hashlib.sha256(PROBE.encode()).hexdigest()
    result = {}

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        result["status"] = rig.run_file(g, os.path.join(rig.HERE, "guest-connections.sh"), 300)
        g.power_down()

    ok = rig.operate(rig.Guest(run, disk, ["snapshot"]), steps)
    os.unlink(os.path.join(rig.OFFER_DIR, "probe.txt"))
    if not ok:
        sys.exit(1)

    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = f.read().replace("\r", "")
    section = text[text.rindex("=== guest-connections begin"):]
    section = section[:section.index("=== guest-connections end")]
    with open(os.path.join(run, "http.log"), encoding="utf-8") as f:
        requests = [line.rstrip("\n") for line in f]

    found = {m.group(1): (m.group(2), m.group(3))
             for m in re.finditer(r"^RIGCONN ([a-z0-9]+) ([0-9]+) (\S+)$", section, re.M)}
    lines = ["Connections of a guest to the service of the rig (VT-032, step 2, review W-3)", "",
             f"Run: {os.path.basename(run)}, guest {name} with snapshot.",
             f"Offered: rig/probe.txt, {len(PROBE)} bytes, SHA-256 {expected}", "",
             "Request, when, exit status of ftp, file received:"]
    for case, when in CASES.items():
        status, digest = found.get(case, ("-", "-"))
        got = ("the file" if digest == expected else "nothing" if digest == "none"
               else "another content" if digest != "-" else "no result line")
        lines.append(f"  {case:3} {when:28} status {status:2}  {got}")
    lines += ["", "Output of guest-connections.sh in the guest:",
              *("  | " + line for line in section.rstrip("\n").split("\n")),
              "", "All requests in the log of the service, in order (time removed: status, request).",
              "An empty request is a connection that sent no request line:",
              *("  " + " ".join(line.split()[1:]) for line in requests)]
    rig.write_evidence("connections.txt", lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
