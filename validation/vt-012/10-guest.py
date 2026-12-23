#!/usr/bin/env python3
"""VT-012, WP-2: the session guest.

usage: python3 -I -B validation/vt-012/10-guest.py --copy [NAME]
       python3 -I -B validation/vt-012/10-guest.py install [NAME]

NAME    vt012-s (the default; rows of the session), from vt015-d; or vt012-k
        (row K-1), from vt013-a.
--copy  makes the guest: a copy of the recorded state of its source, on the
        same base, with its own record (the copy of VT-015).
install the package, the accounts, and the profile entries (job-install.sh).
        The run starts from a copy of the recorded state, which is put back
        when the run fails, and records the new state when it ends well.

The functions for the disk state are those of validation/vt-015/10-guest.py,
and the job is carried out by validation/vt-015/flows.py; both files are used
unchanged. The packages come from the last build run of 50-build.py.
"""

import importlib.util
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
VT015 = os.path.join(TOP, "vt-015")
sys.path.insert(0, VT015)
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import flows  # noqa: E402  (procedure files of VT-015 and of the rig, unchanged)
import rig  # noqa: E402

GUEST = "vt012-s"
SOURCES = {GUEST: "vt015-d", "vt012-k": "vt013-a"}
LIMIT = 900                     # seconds of the rig clock, stated before the run


def state_module():
    spec = importlib.util.spec_from_file_location("guest10", os.path.join(VT015, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def package(name="vt012-helperd-0.1.0.tgz"):
    """The package of that name from the last build run that succeeded."""
    runs = os.path.join(rig.WORK, "runs")
    found = []
    for run in os.listdir(runs):
        number = re.fullmatch(r"vt012-port-build-(\d+)", run)
        if not number:
            continue
        status = os.path.join(runs, run, "result-status")
        if os.path.isfile(status):
            with open(status, encoding="ascii") as f:
                if f.read().strip() == "0":
                    found.append((int(number.group(1)), run))
    if not found:
        rig.fail("no build run that succeeded")
    run = max(found)[1]
    path = os.path.join(runs, run, "result-" + name)
    with open(path, "rb") as f:
        data = f.read()
    print(f"{name} of the run {run}: {len(data)} bytes, SHA-256 {flows.transfer.sha256(data)}")
    return data


def read(path):
    with open(path, "rb") as f:
        return f.read()


def install(name):
    state = state_module()
    state.check_state(name)
    files = [("job.sh", read(os.path.join(HERE, "job-install.sh"))),
             ("job-lib.sh", read(os.path.join(VT015, "job-lib.sh"))),
             ("job-accounts.sh", read(os.path.join(HERE, "job-accounts.sh"))),
             ("vt012-helperd-0.1.0.tgz", package())]
    state.save_state(name)
    result = None
    try:
        result = flows.run_job(name, "vt012-install", files, mode="agent", limit=LIMIT, options=[])
    finally:
        ended = result is not None and result.status == 0 and not result.problems
        if ended:
            shutil.rmtree(state.backup_dir(name))
            print("\n".join(state.record(name)))
        else:
            print("the run did not end well: the recorded state is put back")
            state.restore_state(name)
    return 0 if ended else 1


def main():
    arguments = sys.argv[1:]
    name = arguments[1] if len(arguments) == 2 else GUEST
    if len(arguments) in (1, 2) and name in SOURCES:
        if arguments[0] == "--copy":
            return state_module().copy_guest(SOURCES[name], name)
        if arguments[0] == "install":
            return install(name)
    rig.fail("usage: 10-guest.py --copy|install [vt012-s|vt012-k]")


if __name__ == "__main__":
    sys.exit(main())
