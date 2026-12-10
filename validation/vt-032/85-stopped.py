#!/usr/bin/env python3
"""VT-032, step 2, review W-2: AT-SPI and an application that does not answer.

usage: python3 validation/vt-032/85-stopped.py NAME

  NAME   the guest of the session (guests/NAME.qcow2), started with
         "snapshot" and "transfer" (desk.py)

One graphical run. The test (session/atspi-stop.sh, atspi-test.py stopped)
starts mousepad(1), finds its text area, stops mousepad with SIGSTOP, and
calls the interface. Writes evidence/atspi-stopped.txt: what each call
returned or raised, after how long, the status of the test program, and its
duration.
"""

import os
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk  # noqa: E402  (procedure files beside this one)
import rig  # noqa: E402

SESSION = os.path.join(rig.HERE, "session")


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 85-stopped.py NAME")
    files = []
    for member, source in (("job.sh", "job.sh"), ("test.sh", "atspi-stop.sh"),
                           ("atspi-test.py", "atspi-test.py")):
        with open(os.path.join(SESSION, source), "rb") as f:
            files.append((member, f.read()))
    result = desk.session_run(sys.argv[1], "stopped", files)
    if result is None:
        rig.fail("the rig failed; see rig.log of the run")

    def text(name):
        return (result.result(name) or f"(no {name})".encode()).decode("utf-8", "replace")

    lines = ["AT-SPI and an application that does not answer (VT-032, step 2, review W-2)", "",
             f"Run: {os.path.basename(result.run)}, guest {sys.argv[1]} with snapshot.",
             "Result files: " + ("; ".join(result.problems) or "agree with the guest"), "",
             "results.txt (test, status, seconds; then the processes of mousepad):",
             *("  | " + line for line in text("results.txt").rstrip("\n").split("\n")), "",
             "atspi.log of the test program:",
             *("  | " + line for line in text("atspi.log").rstrip("\n").split("\n"))]
    rig.write_evidence("atspi-stopped.txt", lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
