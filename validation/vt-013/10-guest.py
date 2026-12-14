#!/usr/bin/env python3
"""VT-013 (H-003-03): the guests of the two variants.

usage: python3 -I -B validation/vt-013/10-guest.py --make
       python3 -I -B validation/vt-013/10-guest.py NAME

  --make  copies the recorded state of vt015-d (the guest with the default
          service set of VT-015) to vt013-a and vt013-b and records both.
          vt015-d is not written.
  NAME    vt013-a or vt013-b: the stage "install", which puts the prototype of
          VT-013 on the guest and records its new state. A stage that fails
          puts the recorded state back.

The checks of the states are those of 10-guest.py of VT-015 (imported
unchanged); the run of a job is that of flows.py of VT-015.
"""

import importlib.util
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.join(os.path.dirname(HERE), "vt-015")
sys.path.insert(0, V15)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import flows  # noqa: E402
import rig  # noqa: E402

SOURCE = "vt015-d"
NAMES = {"vt013-a": "a", "vt013-b": "b"}


def guest15():
    spec = importlib.util.spec_from_file_location("guest10", os.path.join(V15, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(directory, name):
    with open(os.path.join(directory, name), "rb") as f:
        return f.read()


def archive(top, out):
    """The files below TOP as an archive for /, with no parent directory of
    the base system."""
    paths = sorted(os.path.relpath(os.path.join(d, n), top) for d, _, names in os.walk(top) for n in names)
    path = os.path.join(rig.WORK, "runs", out)
    subprocess.run(["tar", "-cf", path, "--owner=0", "--group=0", "--numeric-owner", "--sort=name",
                    "-C", top, *paths], check=True)
    with open(path, "rb") as f:
        return f.read()


def profile_files():
    """The files of the prototype: everything under profile/etc and
    profile/usr, and the overlay of variant B."""
    staged = os.path.join(rig.WORK, "runs", "vt013-profile")
    shutil.rmtree(staged, ignore_errors=True)
    for part in ("etc", "usr"):
        shutil.copytree(os.path.join(HERE, "profile", part), os.path.join(staged, part))
    return [("profile.tar", archive(staged, "vt013-profile.tar")),
            ("variant-b.tar", archive(os.path.join(HERE, "profile", "variant-b"), "vt013-variant-b.tar")),
            ("install.sh", read(os.path.join(HERE, "profile"), "install.sh"))]


def install(module, name):
    module.check_state(name)
    module.save_state(name)
    files = [("job.sh", read(HERE, "job-install.sh")), ("job-lib.sh", read(V15, "job-lib.sh")),
             ("variant", NAMES[name].encode() + b"\n"), *profile_files()]
    result, ended = None, False
    try:
        result = flows.run_job(name, "install", files, mode="agent", limit=900, options=[])
        ended = result is not None and result.status == 0 and not result.problems
    finally:
        if ended:
            shutil.rmtree(module.backup_dir(name))
            print("\n".join(module.record(name)))
        else:
            print("the stage did not end well: the recorded state is put back")
            module.restore_state(name)
    if result is not None:
        print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
              f" problems: {result.problems or 'none'}")
    return 0 if ended else 1


def main():
    module = guest15()
    if sys.argv[1:] == ["--make"]:
        for name in NAMES:
            module.copy_guest(SOURCE, name)
        return 0
    if len(sys.argv) == 2 and sys.argv[1] in NAMES:
        return install(module, sys.argv[1])
    rig.fail("usage: 10-guest.py --make | vt013-a | vt013-b")


if __name__ == "__main__":
    sys.exit(main())
