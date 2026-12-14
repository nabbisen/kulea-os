#!/usr/bin/env python3
"""VT-015 (H-003-02): the guest of the Xfce profile and its stages on the
text console.

usage: python3 -I -B validation/vt-015/10-guest.py --make NAME
       python3 -I -B validation/vt-015/10-guest.py NAME STAGE
       python3 -I -B validation/vt-015/10-guest.py --evidence NAME STAGE

  NAME   the guest of this task (guests/NAME.qcow2)
  STAGE  packages   WP-1: pkg_add of the browser, the players, and the packages
                    that the profile names (job-packages.sh), in rounds; the
                    host adds the package files that the guest asked for
         docs       print what the installed packages hold (job-docs.sh)
         install    WP-2 and WP-3: install the prototype of the profile and
                    the changes of the guest (job-install.sh)

--make makes the guest: an image on the session guest of VT-032
(guests/vt032-g.qcow2) as its base, a copy of its variable store, and the
record of both states. The base is never written to: its checksum is
compared with the recorded one before and after every run, and the run is
refused if it differs.

A stage that changes the guest ("packages", "install") starts from a copy of
the recorded state, which is put back when the stage fails, and records the
new state when it ends. Every other stage starts from the recorded state with
"snapshot". The runs of the rows (20-rows.py) start from the recorded state
in the same way.

Each stage is a job of root (flows.py): the host writes it with its files to
the second disk, the guest prints their SHA-256 and the rig compares them,
and the agent runs the job. Until the stage "install" has run, the guest has
the agent of VT-032, which runs the job only after the test user has signed
in and the session has started (mode "classic", argument --old-agent). The
stage "install" replaces it with agent.sh of this task, which runs the job at
once (mode "agent", the default). The base guest has xenodm enabled, so the
text console is not used. The output is on the serial port,
in runs/NAME-STAGE-N/serial.log.
"""

import hashlib
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import flows  # noqa: E402  (beside this file)
import rig  # noqa: E402  (procedure file of the rig, imported unchanged)

ROOT_PASSWORD = "rig-root-password"     # test account of the guest, as in install.conf
GUESTS = os.path.join(rig.WORK, "guests")
BASE = "vt032-g"                        # the session guest of VT-032
PERSIST = ("packages", "install", "services")
# stage: file run in the guest, limit of one round in seconds (time of the rig,
# which does not count a pause of the guard). The limits are stated before the
# runs. A round that passes its limit is stopped by the rig and put back.
STAGES = {
    # stage: (file run as job.sh in the guest, the limit of the run in seconds
    # of the rig clock, which does not count a pause of the guard). The limits
    # are stated before the runs: a run that passes its limit is stopped by
    # the rig, and the recorded state is put back.
    "packages": ("job-packages.sh", 9000),
    "docs": ("job-docs.sh", 600),
    "install": ("job-install.sh", 900), "tools": ("job-tools.sh", 600),
    # the addition of the review of 2026-12-14: messagebus and apmd on (rcctl)
    "services": ("job-services.sh", 600),
}
EVIDENCE = os.path.join(HERE, "evidence")
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def state_files(name):
    return [name + ".qcow2", name + ".vars.fd"]


def state_path(name):
    return os.path.join(GUESTS, name + ".state")


def record(name):
    lines = [f"recorded {n} {sha256(os.path.join(GUESTS, n))}" for n in state_files(name)]
    lines.append(f"base {BASE}.qcow2 {sha256(os.path.join(GUESTS, BASE + '.qcow2'))}")
    with open(state_path(name), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def check_state(name):
    """The disk state of the guest and its base are the recorded ones."""
    with open(state_path(name), encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    found = [f"recorded {n} {sha256(os.path.join(GUESTS, n))}" for n in state_files(name)]
    found.append(f"base {BASE}.qcow2 {sha256(os.path.join(GUESTS, BASE + '.qcow2'))}")
    if found != recorded:
        rig.fail(f"the disk state of {name}, or its base, is not the recorded one")
    return found


def backup_dir(name):
    return os.path.join(GUESTS, name + ".backup")


def save_state(name):
    shutil.rmtree(backup_dir(name), ignore_errors=True)
    os.makedirs(backup_dir(name), mode=0o700)
    for n in state_files(name):
        subprocess.run(["cp", "--sparse=always", os.path.join(GUESTS, n), os.path.join(backup_dir(name), n)],
                       check=True)


def restore_state(name):
    for n in state_files(name):
        subprocess.run(["cp", "--sparse=always", os.path.join(backup_dir(name), n),
                        os.path.join(GUESTS, n)], check=True)
    shutil.rmtree(backup_dir(name))
    return check_state(name)


def make(name):
    target = os.path.join(GUESTS, name + ".qcow2")
    if os.path.exists(target) or os.path.exists(state_path(name)):
        rig.fail(f"{name} exists already")
    base = os.path.join(GUESTS, BASE + ".qcow2")
    if not os.path.isfile(base):
        rig.fail("the session guest of VT-032 does not exist")
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-b", BASE + ".qcow2", "-F", "qcow2", target],
                   check=True)
    shutil.copyfile(os.path.join(GUESTS, BASE + ".vars.fd"), os.path.join(GUESTS, name + ".vars.fd"))
    print("\n".join(record(name)))
    return 0


def copy_guest(source, name):
    """A new guest from the recorded state of SOURCE (the addition of the
    review of 2026-12-14): the image and the variable store are copied, the
    base stays the one of both (the image refers to it by its name in the
    same directory), and the state of the new guest is recorded."""
    target = os.path.join(GUESTS, name + ".qcow2")
    if os.path.exists(target) or os.path.exists(state_path(name)):
        rig.fail(f"{name} exists already")
    check_state(source)
    for n in state_files(source):
        subprocess.run(["cp", "--sparse=always", os.path.join(GUESTS, n),
                        os.path.join(GUESTS, name + n[len(source):])], check=True)
    print("\n".join(record(name)))
    return 0


def new_run(name, stage):
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-{stage}-{number}")
        if not os.path.exists(run):
            return run
    rig.fail("too many runs")


def runs_of(name, stage):
    prefix = f"{name}-{stage}-"
    found = [r for r in os.listdir(os.path.join(rig.WORK, "runs"))
             if r.startswith(prefix) and r[len(prefix):].isdigit()]
    return sorted(found, key=lambda r: int(r[len(prefix):]))


def make_archive():
    """The prototype, as one archive that the stage delivers: the paths below
    / that the profile owns, and nothing else (no parent directory)."""
    out = os.path.join(rig.WORK, "runs", "vt015-profile.tar")
    paths = sorted(p for p in ("etc/kulea", "usr/local/libexec/kulea", "usr/local/share/kulea",
                               "usr/local/bin", "usr/local/share/applications")
                   if os.path.exists(os.path.join(HERE, "profile", p)))
    subprocess.run(["tar", "-cf", out, "--owner=0", "--group=0", "--numeric-owner",
                    "--sort=name", "-C", os.path.join(HERE, "profile"), *paths], check=True)
    with open(out, "rb") as f:
        return f.read()


def read(name):
    with open(os.path.join(HERE, name), "rb") as f:
        return f.read()


def run_stage(name, stage, mode="agent"):
    source, limit = STAGES[stage]
    persist = stage in PERSIST
    disk = os.path.join(GUESTS, name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    check_state(name)
    if persist:
        save_state(name)
    files = [("job.sh", read(source)), ("job-lib.sh", read("job-lib.sh"))]
    if stage == "install":
        files += [("profile.tar", make_archive()), ("agent.sh", read("agent.sh")),
                  ("install.sh", read("profile/install.sh"))]
    actions = {}
    if stage == "packages":
        def need(context):
            # the name of the signal tells the round; the answer is "none"
            # when the guest asked for no package file that the copy lacks
            added = subprocess.run(["sh", os.path.join(os.path.dirname(HERE), "vt-032", "22-packages.sh"),
                                    "missing", context.result.run], capture_output=True, text=True)
            print(added.stdout, end="", flush=True)
            if added.returncode != 0:
                print(added.stderr, end="", file=sys.stderr)
                return "none"
            return "none" if "no missing package file" in added.stdout else "added"
        actions = {f"need-packages-{n}": need for n in range(1, 13)}
    result = None
    try:
        result = flows.run_job(name, stage, files, mode=mode, actions=actions, limit=limit,
                               options=[] if persist else ["snapshot"])
    finally:
        ended = result is not None and result.status == 0 and not result.problems
        if persist:
            if ended:
                shutil.rmtree(backup_dir(name))
                print("\n".join(record(name)))
            else:
                print("the stage did not end well: the recorded state is put back")
                restore_state(name)
        else:
            check_state(name)
    if result is not None:
        print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
              f" problems: {result.problems or 'none'}")
    return 0 if ended else 1


def evidence(name, stage):
    """The output of the last runs of a stage, without the control characters
    of the terminal. A package round holds the list of added files."""
    runs = runs_of(name, stage)
    if not runs:
        rig.fail(f"no run of {name} in stage {stage}")
    source = STAGES[stage][0]
    marker = f"=== guest-{stage} begin"
    lines = [f"Stage {stage} of the guest {name} (VT-015, H-003-02)", ""]
    for run in runs[-1:]:
        with open(os.path.join(rig.WORK, "runs", run, "serial.log"), encoding="utf-8", errors="replace") as f:
            text = CONTROL.sub("", ESCAPE.sub("", f.read().replace("\r", "")))
        if marker not in text:
            lines += [f"=== {run}: no output of {source}", ""]
            continue
        part = text[text.rindex(marker):].split("\n")
        lines.append(f"=== {run}")
        lines += ["  | " + l for l in part if l.strip()]
        lines.append("")
    path = os.path.join(EVIDENCE, f"guest-{stage}.txt")
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print("written:", path)
    return 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--make":
        return make(sys.argv[2])
    if len(sys.argv) == 4 and sys.argv[1] == "--copy":
        return copy_guest(sys.argv[2], sys.argv[3])
    if len(sys.argv) == 4 and sys.argv[1] == "--evidence":
        return evidence(sys.argv[2], sys.argv[3])
    mode = "agent"
    if len(sys.argv) == 4 and sys.argv[3] == "--old-agent":
        # the guest has the agent of VT-032, which waits for the session
        mode = "classic"
        sys.argv = sys.argv[:3]
    if len(sys.argv) != 3 or sys.argv[2] not in STAGES:
        rig.fail("usage: 10-guest.py --make NAME | NAME " + "|".join(STAGES)
                 + " [--old-agent] | --evidence NAME STAGE")
    return run_stage(sys.argv[1], sys.argv[2], mode)


if __name__ == "__main__":
    sys.exit(main())
