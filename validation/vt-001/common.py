"""VT-001: what the procedure files of the task share on the host. Imported,
not run.

A run is a job of root in the environment guest, carried out by
validation/vt-015/flows.py, unchanged, with the disks of the run (design
item 2 of H-006-01). Every disk of a run is an image of its own in the
directory of the run disks:

    env.qcow2         overlay on the recorded state of vt001-env (sd0)
    env-second.qcow2  the target disk (sd1)
    env-third.qcow2   overlay on the source of the sets (sd2)
    env-fourth.qcow2  overlay on the further disk that no answer names (sd3)

No image of a run is opened with "snapshot": what a run wrote stays in the
overlay until the run disks are removed, so that the host can compare each
disk as a whole with its state before the run (qemu-img compare). The disk
of the transfer of the rig comes after them (sd4).
"""

import importlib.util
import os
import shutil
import subprocess
import sys
import tarfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-015"))
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import flows  # noqa: E402  (procedure files of VT-015 and of the rig, unchanged)
import rig  # noqa: E402

ROOT_PASSWORD = "rig-root-password"     # test account of the guest, as in install.conf
ENV = "vt001-env"
WORK = os.path.join(rig.WORK, "vt-001")             # state of the task
DISKS = os.path.join(WORK, "disks")                 # the source and the further disk
RUNS = os.path.join(WORK, "run-disks")              # the disks of each run
GUESTS = os.path.join(rig.WORK, "guests")
TARGET_SIZE = "40G"                                  # the size of the earlier guests


def load(name, path):
    """A procedure file of an earlier task as a module, unchanged."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common7 = load("common007", os.path.join(TOP, "vt-007", "common.py"))
guest7 = load("guest007", os.path.join(TOP, "vt-007", "20-guest.py"))


def read(path):
    with open(path, "rb") as f:
        return f.read()


def overlay(backing, path):
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", "qcow2",
                    "-b", os.path.abspath(backing), path], check=True)


def blank(path, size):
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", path, size], check=True)


def same(first, second):
    """True when the two images hold the same disk, bit for bit."""
    done = subprocess.run(["qemu-img", "compare", "-f", "qcow2", "-F", "qcow2", first, second],
                          capture_output=True, text=True)
    if done.returncode not in (0, 1):
        rig.fail(f"qemu-img compare failed: {done.stderr.strip()}")
    return done.returncode == 0


def disks(label, source=None, further=None, target=None):
    """The disks of one run, new, in the directory LABEL. Return the path of
    the disk of the environment guest, which names the others. TARGET: an
    image to copy as the target disk; without it, the target is blank."""
    guest7.check(ENV)                    # the run starts from the recorded state
    directory = os.path.join(RUNS, label)
    if os.path.exists(directory):
        rig.fail(f"the run disks {label} exist already")
    os.makedirs(directory, mode=0o700)
    env = os.path.join(directory, "env.qcow2")
    overlay(os.path.join(GUESTS, ENV + ".qcow2"), env)
    shutil.copyfile(os.path.join(GUESTS, ENV + ".vars.fd"), os.path.join(directory, "env.vars.fd"))
    second = os.path.join(directory, "env-second.qcow2")
    if target:
        subprocess.run(["cp", "--sparse=always", target, second], check=True)
    else:
        blank(second, TARGET_SIZE)
    overlay(source or os.path.join(DISKS, "source.qcow2"),
            os.path.join(directory, "env-third.qcow2"))
    overlay(further or os.path.join(DISKS, "further.qcow2"),
            os.path.join(directory, "env-fourth.qcow2"))
    return env


def job_files(job, extra=()):
    files = [("job.sh", read(os.path.join(HERE, f"job-{job}.sh"))),
             ("job-lib.sh", read(os.path.join(TOP, "vt-015", "job-lib.sh"))),
             ("measure.pl", read(os.path.join(TOP, "vt-027", "measure.pl")))]
    files.extend(extra)             # further files of the job, as (name, content)
    return files


def run_job(label, job, env, actions=None, limit=3600, extra=()):
    """One run of job-JOB.sh in the environment guest with the disks of ENV.
    Return the Run, or None when the rig failed. The limit is in seconds of
    the clock of the rig."""
    result = flows.run_job(ENV, label, job_files(job, extra), mode="agent", actions=actions or {},
                           limit=limit, options=["second-disk", "further-disks"],
                           start_limit=900, disk=env)
    if result is None:
        return None
    try:
        names = common7.unpack(result)
    except (tarfile.TarError, rig.RigError) as error:
        result.problems.append(f"archive of the run: {error}")
        names = []
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" {len(names)} files; problems: {result.problems or 'none'}")
    return result
