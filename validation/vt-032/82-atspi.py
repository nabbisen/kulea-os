#!/usr/bin/env python3
"""VT-032, step 2, WP-5: a test through the accessibility interface.

usage: python3 validation/vt-032/82-atspi.py NAME [RUNS] [--gop MODE]

  NAME   the guest of the session (guests/NAME.qcow2), started with
         "snapshot" and "transfer" for each run (desk.py), so that each run
         begins from the recorded disk state
  RUNS   number of runs, 1 by default
  MODE   a graphics mode of the firmware, typed at the prompt of the boot
         loader (desk.gop_prompt); the evidence is written to
         atspi-runs-gop.txt instead. For the trial of virtio-vga (review of
         H-001-04, 12.3, item 2), with KULEA_RIG_DISPLAY set.

The test program (session/atspi-test.py) runs as tester inside the session
(session/atspi.sh, started by the launcher of the session). It starts
mousepad(1) with an empty file, finds the window in the accessibility tree,
inserts a text through AT-SPI, and saves the file through the action of the
menu item "Save". No key event and no pointer event of the rig is sent after
the sign-in.

The effect is confirmed outside AT-SPI: root sends the saved file to the
host through the second disk, and the host compares its content with the
text. The host captures the display after the edit. A second test looks for
an element that does not exist and must end with status 1 in bounded time.

Every run is reported. Writes evidence/atspi-runs.txt with all runs of this
invocation, and appends them to atspi-runs.log in the work area.
"""

import os
import sys
import time

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk  # noqa: E402  (procedure files beside this one)
import rig  # noqa: E402

SESSION = os.path.join(rig.HERE, "session")
TEXT = b"Written through AT-SPI by the test of VT-032.\n"


def main():
    usage = "usage: 82-atspi.py NAME [RUNS] [--gop MODE]"
    gop, arguments = desk.gop_option(sys.argv[1:], usage)
    if len(arguments) not in (1, 2):
        rig.fail(usage)
    name = arguments[0]
    runs = int(arguments[1]) if len(arguments) == 2 else 1
    files = []
    for member, source in (("job.sh", "job.sh"), ("test.sh", "atspi.sh"),
                           ("atspi-test.py", "atspi-test.py")):
        with open(os.path.join(SESSION, source), "rb") as f:
            files.append((member, f.read()))
    if repr(TEXT.decode()).encode() not in dict(files)["atspi-test.py"].replace(
            b'"', b"'"):
        rig.fail("the text of the test program differs from the text of the host")

    rows = []
    details = []
    for number in range(1, runs + 1):
        result = desk.session_run(name, "atspi", files,
                                  {"capture": lambda g: g.capture("atspi.png")},
                                  before=desk.gop_prompt(gop) if gop else None)
        if result is None:
            rows.append((number, "-", "the rig failed; see rig.log", "", "", ""))
            continue
        edited = result.result("edited.txt")
        effect = ("the saved file holds the text" if edited == TEXT else
                  "the saved file does NOT hold the text" if edited is not None else
                  "no saved file")
        outcome = {}
        for line in (result.result("results.txt") or b"").decode("ascii", "replace").split("\n"):
            parts = line.split()
            if len(parts) == 3 and parts[0] in ("edit", "missing"):
                outcome[parts[0]] = (parts[1], parts[2])
        edit = outcome.get("edit", ("?", "?"))
        missing = outcome.get("missing", ("?", "?"))
        passed = (result.status == 0 and edited == TEXT and edit[0] == "0"
                  and missing[0] == "1" and not result.problems)
        rows.append((number, os.path.basename(result.run),
                     "passed" if passed else "FAILED",
                     f"edit: status {edit[0]} in {edit[1]} s; {effect}",
                     f"missing element: status {missing[0]} in {missing[1]} s",
                     "; ".join(result.problems) or "result files agree with the guest"))
        log = (result.result("atspi.log") or b"(no atspi.log)").decode("utf-8", "replace")
        details += ["", f"--- run {number}, {os.path.basename(result.run)}: atspi.log of the guest"]
        details += ["  | " + line for line in log.rstrip("\n").split("\n")]
        python = (result.result("python.txt") or b"").decode("utf-8", "replace").strip()
        details.append(f"  python of the guest: {python}")

    stamp = time.strftime("%Y-%m-%d", time.gmtime())
    lines = ["Tests through AT-SPI in the graphical session (VT-032, step 2, WP-5)", "",
             f"Date: {stamp}. Runs of this invocation: {runs}. Each run starts the guest from the",
             "recorded disk state (\"snapshot\"), signs in through xenodm, and runs the test",
             "inside the session. The saved file is read by root and compared by the host.", ""]
    if gop:
        lines += [f"Display device: {os.environ.get('KULEA_RIG_DISPLAY', '(of 30-guest.sh)')};"
                  f" \"machine gop {gop}\" typed at the prompt of the boot loader.", ""]
    lines += ["run\tdirectory\tresult\tedit\tmissing element\ttransfer"]
    lines += ["\t".join(str(part) for part in row) for row in rows]
    passed = sum(1 for row in rows if row[2] == "passed")
    lines += ["", f"Passed: {passed} of {len(rows)}. A small number of runs shows no failure rate."]
    lines += details
    rig.write_evidence("atspi-runs-gop.txt" if gop else "atspi-runs.txt", lines)
    with open(os.path.join(rig.WORK, "atspi-runs.log"), "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n\n")
    if passed != len(rows):
        sys.exit(1)


if __name__ == "__main__":
    main()
