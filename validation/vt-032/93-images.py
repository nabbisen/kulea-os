#!/usr/bin/env python3
"""VT-032, step 2, WP-8: what the overlay images of the power runs hold
after the end of the QEMU process (review of H-001-04, section 12.3).

usage: python3 -I validation/vt-032/93-images.py [NAME]

  NAME   the guest of the power runs, vt032-t by default

For each run NAME-power-WAY-N in the work area that kept its overlay image
(disk.qcow2), the program asks qemu-img check (with -U, so that no lock is
taken; the images are not changed) for the offset of the end of the image,
that is the end of the last cluster to which the tables of the image
refer, and compares it with the size of the file. Clusters after that end
were written by QEMU, but nothing in the image refers to them: the tables
that would place them were still in the memory of QEMU when it ended. The
program also reports the leaks and corruptions that the check finds.
Writes evidence/power-images.txt. Nothing of the guest is read on the host
but the metadata of the image (design rule 3).
"""

import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)


def check(path):
    done = subprocess.run(["qemu-img", "check", "-U", "--output=json", path],
                          capture_output=True, text=True)
    # qemu-img check ends with status 3 when it finds leaked clusters
    if done.returncode not in (0, 2, 3):
        return None
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError:
        return None


def cluster_size(path):
    done = subprocess.run(["qemu-img", "info", "-U", "--output=json", path],
                          capture_output=True, text=True, check=True)
    return json.loads(done.stdout)["cluster-size"]


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "vt032-t"
    pattern = re.compile(rf"{re.escape(name)}-power-([a-z-]+?)-([0-9]+)")
    runs = []
    for run in os.listdir(os.path.join(rig.WORK, "runs")):
        found = pattern.fullmatch(run)
        image = os.path.join(rig.WORK, "runs", run, "disk.qcow2")
        if found and os.path.isfile(image):
            runs.append((found.group(1), int(found.group(2)), run, image))
    runs.sort()
    lines = ["Overlay images of the power runs after the end of QEMU (VT-032, step 2, WP-8)", "",
             "qemu-img check -U of each overlay image that a run kept, and the size of its file.",
             "Beyond the end: clusters in the file after the end of the last cluster to which",
             "the tables of the image refer. A kill run wrote its image in the first start",
             "and in the restart; a reset run and the control wrote it in one start.", "",
             "run\tfile size\timage end offset\tbeyond the end (clusters)\tleaks\tcorruptions"]
    for way, number, run, image in runs:
        result = check(image)
        size = os.path.getsize(image)
        if result is None or "image-end-offset" not in result:
            lines.append(f"{run}\t{size}\tqemu-img check gave no result")
            continue
        end = result["image-end-offset"]
        cluster = cluster_size(image)
        beyond = (size - end) / cluster
        lines.append(f"{run}\t{size}\t{end}\t{beyond:g}\t{result.get('leaks', 0)}"
                     f"\t{result.get('corruptions', 0)}")
    rig.write_evidence("power-images.txt", lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
