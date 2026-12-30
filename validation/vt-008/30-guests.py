#!/usr/bin/env python3
"""VT-008: the guests of the task and their recorded states.

usage: python3 -I -B validation/vt-008/30-guests.py make-b
       python3 -I -B validation/vt-008/30-guests.py setup NAME
       python3 -I -B validation/vt-008/30-guests.py job NAME JOB LIMIT
       python3 -I -B validation/vt-008/30-guests.py stage NAME JOB LIMIT
       python3 -I -B validation/vt-008/30-guests.py copy SOURCE NAME
       python3 -I -B validation/vt-008/30-guests.py record NAME
       python3 -I -B validation/vt-008/30-guests.py check NAME...

make-b   vt008-b, the build guest of the task: a copy of the recorded state of
         the build host of VT-032 (vt032-build, OpenBSD 8.0); then setup-b.sh
         of VT-009, unchanged, on its text console (the agent of the rig,
         /etc/installurl of the service, the settings of the ports framework).
setup    setup-guest.sh on the text console of NAME: the agent of this task.
job      a job of root (job-JOB.sh of this directory) in a snapshot of NAME;
         the disk state of the guest does not change.
stage    the same on the guest itself: the new state is recorded when the job
         ends well, and the old one is put back otherwise.
copy     a new guest from the recorded state of SOURCE.
record   records the disk state of a guest that has none yet (after its
         installation by 10-install.py).
check    compares the disk state of each guest, and of its base, with the
         record.

LIMIT is the longest time of the job in seconds of the clock of the rig. The
copying, the recording, and the check are those of
validation/vt-007/20-guest.py, unchanged.
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

guest7 = common.load("guest007", os.path.join(TOP, "vt-007", "20-guest.py"))


def extras(job_name):
    """The further files that a job needs, as (name, content)."""
    if job_name == "p1":
        profile = os.path.join(TOP, "vt-015", "profile")
        return [("profile.tar", common.archive(profile, only=("etc", "usr")))]
    if job_name == "p2":
        key = "kuleatest-79-pkg.pub"       # public test key, from the work area
        return [(key, common.read(os.path.join(common.WORK, "keys", key)))]
    if job_name in ("u2h", "m2arm", "m45arm"):
        return [("job-u2.sh", common.read(os.path.join(HERE, "job-u2.sh")))]
    if job_name in ("mread", "mmade"):
        return [("job-m.sh", common.read(os.path.join(HERE, "job-m.sh")))]
    return []


LIST80 = os.path.join(rig.WORK, "served", "pub", "OpenBSD", "8.0", "amd64", "SHA256.sig")


def actions(job_name):
    """What the host does at a signal of a job."""
    if job_name in ("u7", "u11"):
        return {"sign-in": sign_in}
    if job_name != "u3":
        return None
    aside = LIST80 + ".aside"
    return {"hide-list": lambda context: os.rename(LIST80, aside),
            "show-list": lambda context: os.rename(aside, LIST80)}


def sign_in(context):
    """The test user signs in at the sign-in screen of the display manager."""
    context.guest.wait_still(10, 300, "sign-in screen")
    context.guest.capture("sign-in-screen.png")
    context.sign_in()


def make_b():
    name = "vt008-b"
    guest7.copy("vt032-build", name)

    def run():
        directory = common.flows.new_run(name, "setup")
        rig.offer(os.path.join(TOP, "vt-015", "agent.sh"), "vt009-agent.sh")

        def steps(guest):
            guest.wait_still(20, 900, "login prompt")
            rig.sign_in(guest, "root", common.ROOT_PASSWORD)
            status = rig.run_file(guest, os.path.join(TOP, "vt-009", "setup-b.sh"), 600)
            if status != 0:
                raise rig.RigError(f"setup-b.sh ended with status {status}")
            guest.power_down(600)

        return rig.operate(rig.Guest(directory, guest7.image(name)), steps)

    return guest7.persist(name, run)


def setup(name):
    def run():
        directory = common.flows.new_run(name, "setup")
        rig.offer(os.path.join(HERE, "agent.sh"), "vt008-agent.sh")

        def steps(guest):
            guest.wait_still(20, 900, "login prompt")
            rig.sign_in(guest, "root", common.ROOT_PASSWORD)
            status = rig.run_file(guest, os.path.join(HERE, "setup-guest.sh"), 600)
            if status != 0:
                raise rig.RigError(f"setup-guest.sh ended with status {status}")
            guest.power_down(600)

        return rig.operate(rig.Guest(directory, guest7.image(name)), steps)

    return guest7.persist(name, run)


def job(name, job_name, limit):
    try:
        result = common.run_job(name, job_name, job_name, limit=limit, extra=extras(job_name),
                                actions=actions(job_name))
    finally:
        # the list that a job had hidden is offered again, however the run ended
        if os.path.exists(LIST80 + ".aside"):
            os.replace(LIST80 + ".aside", LIST80)
    return 0 if result is not None and result.status == 0 and not result.problems else 1


def stage(name, job_name, limit):
    def run():
        result = common.run_job(name, f"stage-{job_name}", job_name, limit=limit, options=[],
                                extra=extras(job_name))
        return result is not None and result.status == 0 and not result.problems

    return guest7.persist(name, run)


def main():
    common.ask_passphrase_at_start()
    a = sys.argv[1:]
    if a == ["make-b"]:
        return make_b()
    if len(a) == 2 and a[0] == "setup":
        return setup(a[1])
    if len(a) == 4 and a[0] == "job":
        return job(a[1], a[2], int(a[3]))
    if len(a) == 4 and a[0] == "stage":
        return stage(a[1], a[2], int(a[3]))
    if len(a) == 3 and a[0] == "copy":
        guest7.copy(a[1], a[2])
        return 0
    if len(a) == 2 and a[0] == "record":
        if os.path.exists(guest7.state_path(a[1])):
            rig.fail(f"{a[1]} has a recorded state already")
        print("\n".join(guest7.record(a[1])))
        return 0
    if len(a) > 1 and a[0] == "check":
        for name in a[1:]:
            guest7.check(name)
            print(f"{name}: as recorded")
        return 0
    rig.fail("usage: 30-guests.py make-b | setup NAME | job NAME JOB LIMIT | stage NAME JOB LIMIT |"
             " copy SOURCE NAME | record NAME | check NAME...")


if __name__ == "__main__":
    sys.exit(main())
