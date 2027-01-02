#!/usr/bin/env python3
"""VT-033, row M-1: the assembly machine vt033-asm and its recorded states.

usage: python3 -I -B validation/vt-033/10-guest.py record
       python3 -I -B validation/vt-033/10-guest.py setup
       python3 -I -B validation/vt-033/10-guest.py keys
       python3 -I -B validation/vt-033/10-guest.py check

The guest is installed first, as the rig installs every guest:

    python3 -I -B validation/vt-032/40-install.py vt033-asm

record  records the disk state of the installed guest.
setup   setup-guest.sh on its text console: the agent.
keys    the public test keys that 15-build.py brought into the work area are
        placed in /etc/signify (job-keysin.sh). The new state is recorded.
check   compares the disk state with the record.

The recording and the check are those of validation/vt-007/20-guest.py,
unchanged.
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

NAME = "vt033-asm"
guest7 = common.guest7


def setup():
    def run():
        directory = common.flows.new_run(NAME, "setup")
        rig.offer(os.path.join(HERE, "agent.sh"), "vt033-agent.sh")

        def steps(guest):
            guest.wait_still(20, 900, "login prompt")
            rig.sign_in(guest, "root", common.ROOT_PASSWORD)
            status = rig.run_file(guest, os.path.join(HERE, "setup-guest.sh"), 600)
            if status != 0:
                raise rig.RigError(f"setup-guest.sh ended with status {status}")
            guest.power_down(600)

        return rig.operate(rig.Guest(directory, guest7.image(NAME)), steps)

    return guest7.persist(NAME, run)


def keys():
    files = common.job_files("keysin")
    for k in ("80-pkg", "80-media", "81-pkg", "81-media"):
        name = f"kuleatest-{k}.pub"
        files.append((name, common.read(os.path.join(common.WORK, "packages", "keys", name))))

    def run():
        result = common.run_job(NAME, "keys", files, options=[])
        return result is not None and result.status == 0 and not result.problems

    return guest7.persist(NAME, run)


def main():
    a = sys.argv[1:]
    if a == ["record"]:
        if os.path.exists(guest7.state_path(NAME)):
            rig.fail(f"{NAME} has a recorded state already")
        print("\n".join(guest7.record(NAME)))
        return 0
    if a == ["setup"]:
        return setup()
    if a == ["keys"]:
        return keys()
    if a == ["check"]:
        guest7.check(NAME)
        print(f"{NAME}: as recorded")
        return 0
    rig.fail("usage: 10-guest.py record | setup | keys | check")


if __name__ == "__main__":
    sys.exit(main())
