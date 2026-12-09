#!/usr/bin/env python3
"""VT-032, WP-7: which audio device of QEMU gives the guest an audio(4) device.

Starts the installed guest once for each audio device below, with writes
that do not reach the disk image, and lets the guest report the driver that
attached and the answer of audioctl(8). The first entry is the device of the
guest definition (30-guest.sh).

usage: python3 validation/vt-032/55-audio.py NAME

  NAME   name of the installation run whose disk image is used

The result is evidence/audio-variants.txt. The files of each run are in
runs/NAME-audio-LABEL in the work area.
"""

import os
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, stated in the record
DONE = "RIG-AUDIO-RECORDED"
TITLE = "audio device"
COMMAND = ("grep -E '^(azalia|auich|ac97|eap|uaudio|audio)' /var/run/dmesg.boot;"
           " audioctl")

# Each entry: label, QEMU options. "audio" is the audio back end of
# 30-guest.sh, which produces and records no sound.
VARIANTS = [
    ("hda", "-device intel-hda -device hda-duplex,audiodev=audio"),
    ("hda-ich9", "-device ich9-intel-hda -device hda-duplex,audiodev=audio"),
    ("hda-no-msi", "-device intel-hda,msi=off -device hda-duplex,audiodev=audio"),
    ("ac97", "-device AC97,audiodev=audio"),
    ("es1370", "-device ES1370,audiodev=audio"),
    ("usb-audio", "-device usb-audio,bus=usb.0,audiodev=audio"),
]


def observe(name, label, options):
    """Return what the guest reports with this audio device, or None when the
    run failed."""
    run = os.path.join(rig.WORK, "runs", f"{name}-audio-{label}")
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if os.path.exists(run):
        rig.fail(f"run {name}-audio-{label} exists already")
    os.environ["KULEA_RIG_AUDIO"] = options
    guest = rig.Guest(run, disk, ["snapshot"])
    found = []

    def steps(guest):
        guest.wait_still(20, 600, "login prompt")
        rig.sign_in(guest, "root", ROOT_PASSWORD)
        rig.to_serial(guest, TITLE, COMMAND)
        guest.type(f"echo {DONE} >{rig.SERIAL}\n")
        rig.wait_for_serial(guest, DONE, 120)
        found.extend(rig.serial_section(guest, TITLE))
        guest.power_down()

    return found if rig.operate(guest, steps) else None


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 55-audio.py NAME")
    name = sys.argv[1]
    report = ["Audio devices of QEMU on the installed guest: what the guest reports",
              "",
              f"Command in the guest: {COMMAND}"]
    failed = False
    for label, options in VARIANTS:
        report += ["", f"--- {label}: {options}"]
        lines = observe(name, label, options)
        if lines is None:
            failed = True
            lines = [f"THE RUN FAILED: see runs/{name}-audio-{label}/rig.log"]
        report += lines
    rig.write_evidence("audio-variants.txt", report)
    if failed:
        rig.fail("a run failed")


if __name__ == "__main__":
    main()
