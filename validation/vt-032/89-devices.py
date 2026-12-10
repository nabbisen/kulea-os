#!/usr/bin/env python3
"""VT-032, step 2, WP-10: the variant "unknown devices".

usage: python3 validation/vt-032/89-devices.py NAME

  NAME   a guest with the text console (guests/NAME.qcow2), started with
         "snapshot" and the devices of EXTRA (30-guest.sh, KULEA_RIG_EXTRA)

KOS-OPS-03, section 3.1, names four cases: a wireless network adapter for
which the release has no driver, one further device without a driver on the
PCI bus and one on the USB bus, and a network adapter whose firmware is not
on the installation media. QEMU 11.1.4 has no model of a wireless adapter
(qemu-system-x86_64 -device help). The other cases are tried with the
models of EXTRA. No device of the host is passed to the guest. The guest
reports with guest-devices.sh what the kernel, pcidump(8), and usbdevs(8)
report (design rule 1). Writes evidence/devices.txt.
"""

import os
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
EXTRA = [
    # (case, QEMU options)
    ("further device on the PCI bus", "-device edu"),
    ("further device on the USB bus", "-device usb-ccid,bus=usb.0"),
    # Intel 8255x adapters, for which fxp(4) loads microcode from
    # /etc/firmware for some revisions.
    ("network adapter with firmware (fxp, 82550)", "-device i82550"),
    ("network adapter with firmware (fxp, 82559 B)", "-device i82559b"),
]
WIRELESS = ("wlan", "wifi", "wireless", "80211", "802.11")


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 89-devices.py NAME")
    name = sys.argv[1]
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    models = subprocess.run(["qemu-system-x86_64", "-device", "help"], capture_output=True,
                            text=True, check=True).stdout
    wireless = [line for line in models.split("\n")
                if any(word in line.lower() for word in WIRELESS)]
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-devices-{number}")
        if not os.path.exists(run):
            break
    os.environ["KULEA_RIG_EXTRA"] = " ".join(options for _, options in EXTRA)
    result = {}

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        result["status"] = rig.run_file(g, os.path.join(rig.HERE, "guest-devices.sh"), 300)
        g.power_down()

    if not rig.operate(rig.Guest(run, disk, ["snapshot"]), steps):
        sys.exit(1)
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = f.read().replace("\r", "")
    section = text[text.rindex("=== guest-devices begin"):]
    section = section[:section.index("=== guest-devices end")]
    lines = ["Devices without a driver (VT-032, step 2, WP-10, variant \"unknown devices\")", "",
             f"Run: {os.path.basename(run)}, guest {name} with snapshot.", "",
             "Wireless adapter: device models of QEMU whose line of \"-device help\" names",
             f"one of {', '.join(WIRELESS)}: " + ("; ".join(wireless) or "none"), "",
             "Further devices of the run:",
             *(f"  {case}: {options}" for case, options in EXTRA), "",
             "Report of the guest:",
             *("  | " + line for line in section.split("\n")[1:])]
    rig.write_evidence("devices.txt", lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
