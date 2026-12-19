#!/usr/bin/env python3
"""VT-014 (H-003-04), WP-1: the guest of the task and its stages.

usage: python3 -I -B validation/vt-014/20-guest.py --make
       python3 -I -B validation/vt-014/20-guest.py STAGE

  --make   copies the recorded state of vt015-d (the guest with the Xfce
           profile and the default service set) to vt014-g and records it.
           vt015-d is not written.
  STAGE    packages  pkg_add of the office suite with its dependencies, in
                     rounds: the host adds the package files that the guest
                     asked for (22-packages.sh missing of VT-032, as in
                     the stage "packages" of VT-015)
           content   unpacks the workload content (10-content.py) in the home
                     directory of the test account. The archive is offered by
                     the service of the rig, and the job compares its SHA-256
                     with the value of the manifest before it unpacks.

A stage changes the guest: it starts from a copy of the recorded state, which
is put back when the stage fails, and records the new state when it ends. The
checks of the states, and the run of a job, are those of 10-guest.py and
flows.py of VT-015 (imported unchanged). Every wait has an end: the limit of
the stage, in time of the rig, which does not count a pause of the guard.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
V15 = os.path.join(os.path.dirname(HERE), "vt-015")
sys.path.insert(0, V15)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import flows  # noqa: E402
import rig  # noqa: E402

SOURCE = "vt015-d"
NAME = "vt014-g"
CONTENT = os.path.join(TOP, ".git-exclude", "work", "phase1", "vt014-content", "content.tar")
MANIFEST = os.path.join(HERE, "evidence", "content-manifest.txt")
STAGES = {"packages": ("job-packages.sh", 7000), "content": ("job-content.sh", 1200)}


def guest15():
    spec = importlib.util.spec_from_file_location("guest10", os.path.join(V15, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(directory, name):
    with open(os.path.join(directory, name), "rb") as f:
        return f.read()


def archive_sha256():
    """The SHA-256 of content.tar as the committed manifest states it."""
    with open(MANIFEST, encoding="utf-8") as f:
        for line in f:
            fields = line.split()
            if len(fields) >= 3 and fields[2] == "content.tar":
                return fields[0]
    rig.fail("the manifest names no content.tar")


def run_stage(module, stage):
    source, limit = STAGES[stage]
    if os.path.isdir(module.backup_dir(NAME)):
        # a stage was cut off (a stop or a reboot of the host): the recorded state is put back
        print("a stage of this guest was cut off: the recorded state is put back first")
        module.restore_state(NAME)
    module.check_state(NAME)
    module.save_state(NAME)
    files = [("job.sh", read(HERE, source)), ("job-lib.sh", read(V15, "job-lib.sh"))]
    actions = {}
    if stage == "content":
        if not os.path.isfile(CONTENT):
            rig.fail("no content.tar: run 10-content.py first")
        digest = archive_sha256()
        with open(CONTENT, "rb") as f:
            found = flows.hashlib.sha256(f.read()).hexdigest()
        if found != digest:
            rig.fail("content.tar differs from the manifest")
        rig.offer(CONTENT, "content.tar")
        files.append(("content.sha256", (digest + "\n").encode()))
    if stage == "packages":
        def need(context):
            added = subprocess.run(["sh", os.path.join(os.path.dirname(HERE), "vt-032", "22-packages.sh"),
                                    "missing", context.result.run], capture_output=True, text=True)
            print(added.stdout, end="", flush=True)
            if added.returncode != 0:
                print(added.stderr, end="", file=sys.stderr)
                return "none"
            return "none" if "no missing package file" in added.stdout else "added"
        actions = {f"need-packages-{n}": need for n in range(1, 13)}
    result, ended = None, False
    try:
        result = flows.run_job(NAME, stage, files, mode="agent", actions=actions, limit=limit, options=[])
        ended = result is not None and result.status == 0 and not result.problems
    finally:
        if ended:
            shutil.rmtree(module.backup_dir(NAME))
            print("\n".join(module.record(NAME)))
        else:
            print("the stage did not end well: the recorded state is put back")
            module.restore_state(NAME)
    if result is not None:
        print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
              f" problems: {result.problems or 'none'}")
    return 0 if ended else 1


def main():
    module = guest15()
    if sys.argv[1:] == ["--make"]:
        return module.copy_guest(SOURCE, NAME)
    if len(sys.argv) == 2 and sys.argv[1] in STAGES:
        return run_stage(module, sys.argv[1])
    rig.fail("usage: 20-guest.py --make | " + " | ".join(STAGES))


if __name__ == "__main__":
    sys.exit(main())
