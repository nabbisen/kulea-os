#!/usr/bin/env python3
"""VT-032, step 2, WP-2, WP-3, and WP-6: observations in the graphical
session, the capture of the desktop, and pointer events.

usage: python3 validation/vt-032/81-observe.py NAME [LABEL] [--gop MODE]
       python3 validation/vt-032/81-observe.py --run RUN LABEL

  NAME   the guest of the session (guests/NAME.qcow2), started with
         "snapshot" and "transfer" (desk.py)
  LABEL  the evidence is written to session-observations-LABEL.txt instead
  RUN    write the evidence of a stored run of the work area again, without
         a guest (runs/RUN)
  MODE   a graphics mode of the firmware: the rig holds the boot loader at
         its prompt with spaces, types "machine gop MODE" and "boot", and
         captures the prompt before and after (boot-prompt.png, gop.png).
         No file of the guest changes. For the trial of virtio-vga (review
         of H-001-04, 12.3, item 2), with KULEA_RIG_DISPLAY set.

The job (session/job.sh) prints the size that the kernel reported for
efifb(4) and the X server log location; the test (session/observe.sh) runs as
tester inside the session and records the groups of the user, the device
nodes that GiveConsole names, the size of the display, the X server driver,
glxinfo -B, and the state of the accessibility bus. On its signal "capture"
the host captures the desktop (desktop.png in the run). On its signal
"pointer-ready" the host sends pointer events once with input-send-event:
a move of the tablet to the middle of the display, and a press and release
of the left button. The test records what the X server delivered.

Writes evidence/session-observations.txt. The capture stays in the work area
until a person has looked at it.
"""

import os
import re
import struct
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk  # noqa: E402  (procedure files beside this one)
import rig  # noqa: E402

SESSION = os.path.join(rig.HERE, "session")
POINTER = [
    {"type": "abs", "data": {"axis": "x", "value": 16384}},
    {"type": "abs", "data": {"axis": "y", "value": 16384}},
]


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--run":
        result = desk.Run.load(os.path.join(rig.WORK, "runs", sys.argv[2]))
        write(result, "(stored run)", [], sys.argv[3])
        return
    usage = "usage: 81-observe.py NAME [LABEL] [--gop MODE]"
    gop, arguments = desk.gop_option(sys.argv[1:], usage)
    if len(arguments) not in (1, 2):
        rig.fail(usage)
    name = arguments[0]
    label = arguments[1] if len(arguments) == 2 else ""
    files = []
    for member, source in (("job.sh", "job.sh"), ("test.sh", "observe.sh")):
        with open(os.path.join(SESSION, source), "rb") as f:
            files.append((member, f.read()))
    sent = []

    def capture(g):
        g.capture("desktop.png")

    def pointer(g):
        g.command("input-send-event", events=POINTER)
        sent.append("abs x 16384, abs y 16384 (the middle of the tablet range 0 to 32767)")
        g.command("input-send-event", events=[
            {"type": "btn", "data": {"down": True, "button": "left"}}])
        g.command("input-send-event", events=[
            {"type": "btn", "data": {"down": False, "button": "left"}}])
        sent.append("button left pressed, then released")
        g.log("pointer events sent: " + "; ".join(sent))

    result = desk.session_run(name, "observe", files,
                              {"capture": capture, "pointer-ready": pointer},
                              before=desk.gop_prompt(gop) if gop else None)
    if result is None:
        sys.exit(1)
    write(result, name, sent, label)
    if result.problems or result.status != 0:
        sys.exit(1)


FREQUENCY = re.compile(r"[0-9]+(\.[0-9]+)? ?MHz")


def processor_lines(text):
    """The lines that the kernel prints about cpu0 hold the clock rate of the
    processor of the host, measured by the guest, and a description that
    follows the host in part. Only the first line is kept, without the rate:
    it names the processor model of the guest. Nothing of the host is
    committed (H-001-04, section 10)."""
    out, first = [], True
    for line in text.split("\n"):
        if "cpu0: " in line:
            if first:
                out.append(FREQUENCY.sub("[frequency removed] MHz", line))
                out.append("(the other lines of cpu0 are left out)")
                first = False
            continue
        out.append(line)
    return "\n".join(out)


def write(result, name, sent, label):
    serial = result.serial().decode("utf-8", "replace")
    efifb = [line for line in serial.split("\n")
             if line.startswith(("efifb", "wsdisplay", "viogpu"))
             or "GPU" in line or "no matching child" in line]
    lines = ["Observations in the graphical session (VT-032, step 2, WP-2, WP-3, WP-6)", "",
             f"Run: {os.path.basename(result.run)}, guest of the session with \"snapshot\" and \"transfer\".",
             f"Exit status of the job: {result.status}", "",
             "Signals of the guest, seconds after the start of QEMU:"]
    lines += [f"  {seconds}\t{what}" for seconds, what in result.signals]
    display = [line.split("display device: ", 1)[1]
               for line in open(os.path.join(result.run, "rig.log"), encoding="utf-8")
               if "display device: " in line]
    if display:
        lines += ["", f"Display device: {display[0]}"]
    lines += ["", "Kernel, display devices, from the message buffer of the start:"]
    lines += ["  " + line for line in efifb] or ["  (no line)"]
    capture_path = os.path.join(result.run, "desktop.png")
    if os.path.exists(capture_path):
        lines += ["", "Size of the capture of the desktop: %d x %d" % png_size(capture_path)]
    for member in ("session-environment", "observations.txt", "pointer-recorder.txt",
                   "pointer-devices.txt", "pointer.txt"):
        data = result.result(member)
        lines += ["", f"--- {member} (result file of the guest)"]
        if data is None:
            lines.append("  (missing)")
            continue
        text = processor_lines(data.decode("utf-8", "replace").rstrip("\n"))
        lines += ["  | " + line for line in text.split("\n")]
    sent_log = [line.split("pointer events sent: ", 1)[1]
                for line in open(os.path.join(result.run, "rig.log"), encoding="utf-8")
                if "pointer events sent: " in line]
    lines += ["", "Pointer events sent by the host: " + ("; ".join(sent_log) or "none")]
    lines += ["", "Checks: " + ("; ".join(result.problems) or
                                "all result files agree with the checksums that the guest printed")]
    rig.write_evidence(f"session-observations-{label}.txt" if label
                       else "session-observations.txt", lines)


if __name__ == "__main__":
    main()
