#!/usr/bin/env python3
"""VT-001: the environment guest and its recorded state.

usage: python3 -I -B validation/vt-001/10-guest.py record
       python3 -I -B validation/vt-001/10-guest.py setup
       python3 -I -B validation/vt-001/10-guest.py check

The guest is installed first, as the rig installs every guest:

    python3 -I -B validation/vt-032/40-install.py vt001-env

record  records the disk state of the installed guest.
setup   setup-guest.sh on its text console: the agent of this task. The new
        state is recorded when it ends well.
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

guest7 = common.guest7


def setup():
    name = common.ENV

    def run():
        directory = common.flows.new_run(name, "setup")
        rig.offer(os.path.join(HERE, "agent.sh"), "vt001-agent.sh")

        def steps(guest):
            guest.wait_still(20, 900, "login prompt")
            rig.sign_in(guest, "root", common.ROOT_PASSWORD)
            status = rig.run_file(guest, os.path.join(HERE, "setup-guest.sh"), 600)
            if status != 0:
                raise rig.RigError(f"setup-guest.sh ended with status {status}")
            guest.power_down(600)

        return rig.operate(rig.Guest(directory, guest7.image(name)), steps)

    return guest7.persist(name, run)


def main():
    a = sys.argv[1:]
    if a == ["record"]:
        if os.path.exists(guest7.state_path(common.ENV)):
            rig.fail(f"{common.ENV} has a recorded state already")
        print("\n".join(guest7.record(common.ENV)))
        return 0
    if a == ["setup"]:
        return setup()
    if a == ["check"]:
        guest7.check(common.ENV)
        print(f"{common.ENV}: as recorded")
        return 0
    rig.fail("usage: 10-guest.py record | setup | check")


if __name__ == "__main__":
    sys.exit(main())
