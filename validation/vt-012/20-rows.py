#!/usr/bin/env python3
"""VT-012: the runs of the rows in the session guest.

usage: python3 -I -B validation/vt-012/20-rows.py RUN

  RUN   one of the names in RUNS below. A run starts the guest vt012-s from its
        recorded disk state with "snapshot" and "transfer"; the state is
        compared before and after.

Each run is a job of root (job-RUN.sh, the part of the name before the first
"-") and, where the job asks, the host: it types the sign-in of the session user
and the keys of the text console, and captures the display. The job is carried
out by validation/vt-015/flows.py, unchanged; the functions for the disk state
are those of 10-guest.py. Every wait in the guest has its end in the job; the
limit of a run is stated in RUNS before it starts.
"""

import importlib.util
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def guest_module():
    spec = importlib.util.spec_from_file_location("guest012", os.path.join(HERE, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guest = guest_module()
flows, rig = guest.flows, guest.rig


def password(name):
    """A password of job-accounts.sh: its two parts, joined."""
    with open(os.path.join(HERE, "job-accounts.sh"), encoding="ascii") as f:
        found = re.search(rf"^{name}=(\w+); {name}=\${{{name}}}(\w+)$", f.read(), re.M)
    return found.group(1) + found.group(2)


def sign_in(account, variable):
    """The action for the signal of a job: the sign-in window is shown, and the
    account signs in. The capture stays in the work area."""
    def action(context):
        g = context.guest
        g.wait_still(10, 300, "sign-in window")
        g.capture(context.current + ".png")
        rig.sign_in(g, account, password(variable))
    return action


ACTIONS = {
    "login-tester*": sign_in("tester", "PW_TESTER"),
    "login-second*": sign_in("second", "PW_SECOND"),
}

# run: (additional packages of the job, limit in seconds of the rig clock)
RUNS = {
    "h2": (["vt012-helperd-0.1.0.tgz"], 600),
    "s1-search": ([], 900),
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in RUNS:
        rig.fail("usage: 20-rows.py " + "|".join(RUNS))
    run = sys.argv[1]
    packages, limit = RUNS[run]
    state = guest.state_module()
    before = state.check_state(guest.GUEST)
    files = [("job.sh", guest.read(os.path.join(HERE, f"job-{run.split('-')[0]}.sh"))),
             ("job-lib.sh", guest.read(os.path.join(guest.VT015, "job-lib.sh"))),
             ("job-accounts.sh", guest.read(os.path.join(HERE, "job-accounts.sh")))]
    files += [(name, guest.package(name)) for name in packages]
    result = flows.run_job(guest.GUEST, run, files, mode="agent", actions=ACTIONS, limit=limit)
    if state.check_state(guest.GUEST) != before:
        rig.fail("the disk state changed during the run")
    if result is None:
        return 1
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" problems: {result.problems or 'none'}")
    return 0 if result.status == 0 and not result.problems else 1


if __name__ == "__main__":
    sys.exit(main())
