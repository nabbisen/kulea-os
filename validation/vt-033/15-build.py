#!/usr/bin/env python3
"""VT-033, design items 7 and 8: the build guest, its test keys, and the test
packages.

usage: python3 -I -B validation/vt-033/15-build.py make
       python3 -I -B validation/vt-033/15-build.py setup
       python3 -I -B validation/vt-033/15-build.py keys
       python3 -I -B validation/vt-033/15-build.py build

make   vt033-b, a copy of the recorded state of the build host of VT-032.
setup  setup-b.sh of VT-009 on its text console: the agent of the rig, the
       service as /etc/installurl, the configuration of the ports framework.
keys   job-keys.sh of VT-009 in the guest: the test keys, which stay in it.
       Its new state is recorded.
build  job-build.sh in a snapshot of that state: the signed test packages and
       the public keys, to the work area of the task, and from there to the
       files that the rig offers to guests.
"""

import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

NAME = "vt033-b"
guest7 = common.guest7
VT009 = os.path.join(common.TOP, "vt-009")
PACKAGES = os.path.join(common.WORK, "packages")


def setup():
    def run():
        directory = common.flows.new_run(NAME, "setup")
        rig.offer(os.path.join(common.TOP, "vt-015", "agent.sh"), "vt009-agent.sh")

        def steps(guest):
            guest.wait_still(20, 900, "login prompt")
            rig.sign_in(guest, "root", common.ROOT_PASSWORD)
            status = rig.run_file(guest, os.path.join(VT009, "setup-b.sh"), 600)
            if status != 0:
                raise rig.RigError(f"setup-b.sh ended with status {status}")
            guest.power_down(600)

        return rig.operate(rig.Guest(directory, guest7.image(NAME)), steps)

    return guest7.persist(NAME, run)


def keys():
    files = common.job_files("build")
    files[0] = ("job.sh", common.read(os.path.join(VT009, "job-keys.sh")))

    def run():
        result = common.run_job(NAME, "keys", files, options=[])
        return result is not None and result.status == 0 and not result.problems

    return guest7.persist(NAME, run)


def build():
    guest7.check(NAME)
    ports = common.tree_archive(os.path.join(VT009, "ports"))
    result = common.run_job(NAME, "build", common.job_files("build", [("ports.tar", ports)]))
    if result is None or result.status != 0 or result.problems:
        return 1
    source = os.path.join(result.run, "o")
    for name in sorted(os.listdir(source)):
        if name.endswith(".pub"):
            kind, package = "keys", name
        elif name.endswith(".tgz"):
            kind, package = name.split("--", 1)
        else:
            continue
        for top in (PACKAGES, os.path.join(common.SERVED, "packages")):
            target = os.path.join(top, kind, package)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(source, name), target)
        print(f"{kind}/{package}")
    return 0


def main():
    a = sys.argv[1:]
    if a == ["make"]:
        guest7.copy("vt032-build", NAME)
        return 0
    if a == ["setup"]:
        return setup()
    if a == ["keys"]:
        return keys()
    if a == ["build"]:
        return build()
    rig.fail("usage: 15-build.py make | setup | keys | build")


if __name__ == "__main__":
    sys.exit(main())
