#!/usr/bin/env python3
"""VT-017 (H-003-05): the two guests and their stages.

usage: python3 -I -B validation/vt-017/10-guest.py --make NAME
       python3 -I -B validation/vt-017/10-guest.py NAME STAGE
       python3 -I -B validation/vt-017/10-guest.py --evidence NAME STAGE

  NAME   vt017-b   the build host: an image on vt032-build (VT-032, step 3),
                   driven through the console as that task did
         vt017-g   the session guest: an image on vt015-d (VT-015), driven
                   through the agent and the jobs of VT-015 (flows.py)
  STAGE  packages  WP-1, item 3: pkg_add of the packages of the task, in
                   rounds; the host adds the package files that the guest
                   asked for and the local copy lacked (22-packages.sh missing)
         disk      print the disk layout and the free space (no change)

--make makes the guest: an image whose base is the image named above, a copy
of the variable store of the base, and the record of the states of the guest
and of its bases (guests/NAME.state). The bases are never written to: their
checksums are compared with the recorded ones before and after every run, and
a run is refused if one differs.

A stage that changes the guest ("packages") saves the recorded state first,
puts it back when the stage fails, and records the new state when it ends.
Every other stage starts from the recorded state with "snapshot".

Every wait of a stage has the end that STAGES states (time of the rig, which
does not count a pause of the heat guard); a round that passes it is stopped
and the recorded state is put back.
"""

import hashlib
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TOP, "vt-032"))
sys.path.insert(0, os.path.join(TOP, "vt-015"))
import flows  # noqa: E402  (procedure file of VT-015, imported unchanged)
import rig  # noqa: E402  (procedure file of the rig, imported unchanged)

ROOT_PASSWORD = "rig-root-password"     # test account of the guests, as in install.conf
GUESTS = os.path.join(rig.WORK, "guests")
# guest: (base image, the base of that base or None, how the host drives it)
KINDS = {
    "vt017-b": ("vt032-build", None, "console"),
    "vt017-g": ("vt015-d", "vt032-g", "agent"),
    # a scratch guest for the development builds of 25-dev.py: no row runs on it
    "vt017-d": ("vt017-b", "vt032-build", "console"),
}
PERSIST = ("packages", "noto-cjk", "prototype")
# stage: (file run in the guest, longest time of one round in seconds)
STAGES = {
    "packages": {"vt017-b": ("guest-packages-b.sh", 5400), "vt017-g": ("job-packages-g.sh", 5400)},
    "disk": {"vt017-b": ("guest-disk.sh", 600), "vt017-g": ("job-disk.sh", 600)},
    # the fonts for Japanese glyphs, before the rows I (review of Parts 1 and 2, answer 1)
    "noto-cjk": {"vt017-g": ("job-noto-cjk-g.sh", 5400)},
    # the package of the prototype, as the last build of the build host made it
    "prototype": {"vt017-g": ("job-prototype-g.sh", 900)},
}
PACKAGE = "vt017-proto-0.1.0.tgz"
MAX_ROUNDS = 12
EVIDENCE = os.path.join(HERE, "evidence")
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def bases(name):
    base, grand, _ = KINDS[name]
    return [base] + ([grand] if grand else [])


def state_files(name):
    return [name + ".qcow2", name + ".vars.fd"]


def state_path(name):
    return os.path.join(GUESTS, name + ".state")


def current(name):
    lines = [f"recorded {n} {sha256(os.path.join(GUESTS, n))}" for n in state_files(name)]
    lines += [f"base {b}.qcow2 {sha256(os.path.join(GUESTS, b + '.qcow2'))}" for b in bases(name)]
    return lines


def record(name):
    lines = current(name)
    with open(state_path(name), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def check_state(name):
    """The disk state of the guest and of its bases are the recorded ones."""
    with open(state_path(name), encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    found = current(name)
    if found != recorded:
        rig.fail(f"the disk state of {name}, or of its base, is not the recorded one")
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
    base = KINDS[name][0]
    target = os.path.join(GUESTS, name + ".qcow2")
    if os.path.exists(target) or os.path.exists(state_path(name)):
        rig.fail(f"{name} exists already")
    if not os.path.isfile(os.path.join(GUESTS, base + ".qcow2")):
        rig.fail(f"the base guest {base} does not exist")
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-b", base + ".qcow2", "-F", "qcow2", target],
                   check=True)
    shutil.copyfile(os.path.join(GUESTS, base + ".vars.fd"), os.path.join(GUESTS, name + ".vars.fd"))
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


def read(name):
    with open(os.path.join(HERE, name), "rb") as f:
        return f.read()


def add_missing(run):
    added = subprocess.run(["sh", os.path.join(TOP, "vt-032", "22-packages.sh"), "missing", run],
                           capture_output=True, text=True)
    print(added.stdout, end="", flush=True)
    if added.returncode != 0:
        print(added.stderr, end="", file=sys.stderr)
        return None
    return "none" if "no missing package file" in added.stdout else "added"


def one_round_console(name, stage, source, limit, persist):
    """One round of a stage in the build host, through the console."""
    run = new_run(name, stage)
    result = {}

    def steps(guest):
        guest.wait_still(20, 900, "login prompt")
        rig.sign_in(guest, "root", ROOT_PASSWORD)
        result["status"] = rig.run_file(guest, os.path.join(HERE, source), limit)
        guest.power_down()

    guest = rig.Guest(run, os.path.join(GUESTS, name + ".qcow2"), [] if persist else ["snapshot"])
    if not rig.operate(guest, steps):
        return run, None
    print(f"{os.path.basename(run)}: {source} ended with status {result['status']}", flush=True)
    return run, result["status"]


def one_round_agent(name, stage, source, limit, persist):
    """One round of a stage in the session guest, through the agent."""
    files = [("job.sh", read(source)), ("job-lib.sh", flows_lib())]
    if stage == "prototype":
        files.append((PACKAGE, build_package()))
    actions = {f"need-packages-{n}": (lambda context: add_missing(context.result.run))
               for n in range(1, MAX_ROUNDS + 1)}
    result = flows.run_job(name, stage, files, mode="agent", actions=actions, limit=limit,
                           options=[] if persist else ["snapshot"])
    if result is None:
        return None, None
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" problems: {result.problems or 'none'}", flush=True)
    return result.run, (result.status if not result.problems else 1)


def build_package():
    """The package of the last good run of 50-build.py in the mode build: the
    file that the run read from the second disk of the build host, checked
    against the SHA-256 that the run noted."""
    runs = sorted((r for r in os.listdir(os.path.join(rig.WORK, "runs"))
                   if re.fullmatch(r"vt017-b-port-build-[0-9]+", r)), key=lambda r: int(r.rsplit("-", 1)[1]))
    for run in reversed(runs):
        path = os.path.join(rig.WORK, "runs", run, "result-" + PACKAGE)
        notes = os.path.join(rig.WORK, "runs", run, "offer.txt")
        if os.path.isfile(path) and os.path.isfile(notes):
            with open(path, "rb") as f:
                data = f.read()
            with open(notes, encoding="ascii") as f:
                if f"SHA-256 {hashlib.sha256(data).hexdigest()}" in f.read():
                    print(f"package: {run}, {len(data)} bytes, SHA-256 {hashlib.sha256(data).hexdigest()}")
                    return data
    rig.fail("no run of 50-build.py with a package")


def flows_lib():
    with open(os.path.join(TOP, "vt-015", "job-lib.sh"), "rb") as f:     # the library of VT-015, unchanged
        return f.read()


def run_stage(name, stage):
    source, limit = STAGES[stage][name]
    kind = KINDS[name][2]
    persist = stage in PERSIST
    if not os.path.isfile(os.path.join(GUESTS, name + ".qcow2")):
        rig.fail(f"no guest {name}")
    check_state(name)
    if persist:
        save_state(name)
    ended = False
    try:
        # the job of the agent asks for missing packages itself, in rounds; the
        # console runs one round at a time and asks the host between rounds
        rounds = MAX_ROUNDS if (persist and kind == "console") else 1
        for number in range(1, rounds + 1):
            if kind == "console":
                run, status = one_round_console(name, stage, source, limit, persist)
            else:
                run, status = one_round_agent(name, stage, source, limit, persist)
            if status == 0:
                ended = True
                break
            if status is None or kind != "console" or not persist:
                break
            if add_missing(run) != "added":
                print("pkg_add failed, and the guest asked for no missing package file")
                break
    finally:
        if persist:
            if ended:
                shutil.rmtree(backup_dir(name))
                print("\n".join(record(name)))
            else:
                print("the stage did not end well: the recorded state is put back")
                restore_state(name)
        else:
            check_state(name)
    return 0 if ended else 1


def evidence(name, stage):
    """The output of the last run of a stage, without the control characters
    of the terminal."""
    runs = runs_of(name, stage)
    if not runs:
        rig.fail(f"no run of {name} in stage {stage}")
    source = STAGES[stage][name][0]
    marker = "=== " + os.path.splitext(source)[0] + " begin"
    lines = [f"Stage {stage} of the guest {name} (VT-017, H-003-05)", ""]
    run = runs[-1]
    with open(os.path.join(rig.WORK, "runs", run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = CONTROL.sub("", ESCAPE.sub("", f.read().replace("\r", "")))
    if marker not in text:
        lines += [f"=== {run}: no output of {source}", ""]
    else:
        part = text[text.rindex(marker):].split("\n")
        lines.append(f"=== {run}")
        lines += ["  | " + l for l in part if l.strip()]
        lines.append("")
    path = os.path.join(EVIDENCE, f"guest-{name}-{stage}.txt")
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print("written:", path)
    return 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--make" and sys.argv[2] in KINDS:
        return make(sys.argv[2])
    if len(sys.argv) == 4 and sys.argv[1] == "--evidence" and sys.argv[2] in KINDS and sys.argv[3] in STAGES:
        return evidence(sys.argv[2], sys.argv[3])
    if len(sys.argv) == 3 and sys.argv[1] in KINDS and sys.argv[2] in STAGES:
        return run_stage(sys.argv[1], sys.argv[2])
    rig.fail("usage: 10-guest.py --make NAME | NAME " + "|".join(STAGES) + " | --evidence NAME STAGE")


if __name__ == "__main__":
    sys.exit(main())
