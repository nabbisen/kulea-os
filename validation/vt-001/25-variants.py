#!/usr/bin/env python3
"""VT-001: changed copies of the source of the sets (job-variant.sh).

usage: python3 -I -B validation/vt-001/25-variants.py VARIANT

VARIANT is set-byte, sig-byte, sig-absent, site-fail, or site-slow. The environment guest
changes an overlay on the source of the sets; the overlay stays in the work
area as disks/source-VARIANT.qcow2, and a run names it with "source=VARIANT".
The source of the sets itself is compared with its state before.
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

VARIANTS = ("set-byte", "sig-byte", "sig-absent", "site-fail", "site-slow")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in VARIANTS:
        rig.fail("usage: 25-variants.py " + "|".join(VARIANTS))
    variant = sys.argv[1]
    image = os.path.join(common.DISKS, f"source-{variant}.qcow2")
    if os.path.exists(image):
        rig.fail(f"{variant} exists already")
    env = common.disks(f"variant-{variant}")
    result = common.run_job(f"variant-{variant}", "variant", env, limit=1800,
                            extra=[("param", f"VARIANT={variant}\n".encode("ascii"))])
    directory = os.path.dirname(env)
    if result is None or result.status != 0 or result.problems:
        print(f"the builder did not end well; its disks stay in {directory}")
        return 1
    os.replace(os.path.join(directory, "env-third.qcow2"), image)
    # the second file that the job returned is its log
    print(common.read(os.path.join(result.run, "result-2")).decode("utf-8", "replace"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
