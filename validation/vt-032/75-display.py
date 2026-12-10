#!/usr/bin/env python3
"""VT-032, step 2, WP-2: which display device gives a frame buffer of 1366 by
768 pixels.

usage: python3 validation/vt-032/75-display.py [--out FILE] NAME [VARIANT...]
       python3 validation/vt-032/75-display.py --modes NAME VARIANT

  NAME      name of the probe; the files of each variant are in
            runs/NAME-N of the work area
  VARIANT   QEMU options of a display device, one argument each, for
            example "-device VGA,xres=1366,yres=768". A variant that starts
            with "vars=FILE " uses FILE as the variable store of the firmware
            (74-varstore.py). Without a variant, the list below is tried.

For each variant the guest starts from the verified installation medium with
an empty scratch disk, so that no installed guest is used. When the prompt of
the installer has stayed on the display for 12 seconds, the display is
captured. The size of the capture is the size of the frame buffer that the
firmware set and that the kernel of the installer uses: efifb(4) takes the
mode that the firmware left. The guest is then ended. Nothing is typed.

The boot loader of OpenBSD sets the graphics mode with the largest number of
pixels that the firmware offers, unless "machine gop MODE" names one
(sys/arch/amd64/stand/efiboot/efiboot.c, lines 923 to 940). With --modes,
the probe types "machine gop" at the prompt "boot>" of the installation
medium, which lists the modes of the firmware and changes nothing, and
captures the list (modes.png). It types a space every half second during the
start first, so that the boot loader waits at its prompt.

Writes evidence/display-variants.txt, or evidence/FILE with --out (not with
--modes). The trials of other display devices in part 2 (review W-1) write
display-other.txt, so that the evidence of WP-2 stays.
"""

import os
import shutil
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402

FW_VARS = os.environ.get("KULEA_FW_VARS", "/usr/share/edk2/x64/OVMF_VARS.4m.fd")

VARSTORE = os.path.join(rig.WORK, "firmware", "OVMF_VARS-%s.fd")
VARIANTS = [
    "-device VGA",
    "-device VGA,xres=1366,yres=768",
    "-device VGA,edid=off,xres=1366,yres=768",
    "-device bochs-display,xres=1366,yres=768",
    "-device VGA,vgamem_mb=4",
    "-device VGA,vgamem_mb=8",
    "-device bochs-display,vgamem=4718592",
    "vars=%s -device VGA" % (VARSTORE % "1366x768"),
    "vars=%s -device VGA" % (VARSTORE % "1280x800"),
]


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise rig.RigError(f"{path} is not a PNG file")
    return struct.unpack(">II", head[16:24])


def split_variant(variant):
    """Return the variable store and the display options of a variant."""
    if variant.startswith("vars="):
        store, _, options = variant[5:].partition(" ")
        if not os.path.isfile(store):
            rig.fail(f"no variable store {store}: run 74-varstore.py first")
        return store, options
    return FW_VARS, variant


def probe(name, index, variant):
    run = os.path.join(rig.WORK, "runs", f"{name}-{index}")
    disk = os.path.join(rig.WORK, "guests", f"{name}-scratch.qcow2")
    variables = disk[:-len(".qcow2")] + ".vars.fd"
    if os.path.exists(run):
        rig.fail(f"run {run} exists already")
    for path in (disk, variables):
        if os.path.exists(path):
            os.unlink(path)
    store, options = split_variant(variant)
    shutil.copyfile(store, variables)
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", disk, "1G"], check=True)
    os.environ["KULEA_RIG_DISPLAY"] = options
    guest = rig.Guest(run, disk, ["install"])
    result = {}

    def steps(g):
        g.log(f"display device: {variant}")
        g.wait_still(12, 300, "prompt of the installer")
        result["size"] = png_size(g.capture("installer-prompt.png"))
        g.log("capture size: %dx%d" % result["size"])

    ok = rig.operate(guest, steps)
    os.unlink(disk)
    os.unlink(variables)
    if not ok or "size" not in result:
        return "no capture: the installer prompt was not reached (see rig.log)"
    return "%d x %d" % result["size"]


def modes(name, variant):
    run = os.path.join(rig.WORK, "runs", name)
    disk = os.path.join(rig.WORK, "guests", f"{name}-scratch.qcow2")
    variables = disk[:-len(".qcow2")] + ".vars.fd"
    if os.path.exists(run):
        rig.fail(f"run {run} exists already")
    shutil.copyfile(FW_VARS, variables)
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", disk, "1G"], check=True)
    os.environ["KULEA_RIG_DISPLAY"] = variant
    guest = rig.Guest(run, disk, ["install"])

    def steps(g):
        import time
        g.log(f"display device: {variant}")
        for _ in range(24):
            g.type(" ", show="(space)")
            time.sleep(0.5)
        g.capture("boot-prompt.png")
        g.type("machine gop\n")
        time.sleep(3)
        g.capture("modes.png")

    ok = rig.operate(guest, steps)
    os.unlink(disk)
    os.unlink(variables)
    if not ok:
        rig.fail("the probe failed; see rig.log")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--modes":
        modes(sys.argv[2], sys.argv[3])
        return
    arguments = sys.argv[1:]
    out = "display-variants.txt"
    if len(arguments) >= 2 and arguments[0] == "--out":
        out, arguments = arguments[1], arguments[2:]
    if not arguments or "/" in out:
        rig.fail("usage: 75-display.py [--out FILE] NAME [VARIANT...]")
    name = arguments[0]
    variants = arguments[1:] or VARIANTS
    lines = ["Display devices and the size of the frame buffer (VT-032, step 2, WP-2)", "",
             "Each variant: start from the verified installation medium with an empty scratch",
             "disk, wait until the prompt of the installer has stayed for 12 s, capture the",
             "display with screendump, read the size of the PNG file. Firmware: as in section 3",
             "of the record, with a new copy of the variable store for each variant: the empty",
             "store of the firmware package, or the store that a variant names (74-varstore.py).", "",
             "run\tdisplay device options\tsize of the capture"]
    for index, variant in enumerate(variants, 1):
        size = probe(name, index, variant)
        shown = variant.replace(rig.WORK + "/", "(work area)/")
        lines.append(f"{name}-{index}\t{shown}\t{size}")
        print(lines[-1], flush=True)
    rig.write_evidence(out, lines)


if __name__ == "__main__":
    main()
