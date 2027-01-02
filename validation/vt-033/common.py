"""VT-033: what the procedure files of the task share on the host. Imported,
not run.

The work directory of the task holds the disks, the images, the test packages
and the snapshot files. None of them is committed.
"""

import importlib.util
import io
import os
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

ROOT_PASSWORD = "rig-root-password"     # test account of the guests, as in install.conf
WORK = os.path.join(rig.WORK, "vt-033")             # state of the task
SERVED = os.path.join(rig.WORK, "served", "vt-033")  # offered to the guests only
LOCAL = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD", "8.0")
KEY = os.path.join(rig.WORK, "keys", "openbsd-80-base.pub")
FIRMWARE_VARS = "/usr/share/edk2/x64/OVMF_VARS.4m.fd"   # as in 40-install.py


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


def verify(directory, *names):
    """The files NAMES of DIRECTORY against the SHA256.sig beside them, with
    the key of the release that 10-key.sh of the rig has verified."""
    done = subprocess.run(["signify", "-C", "-p", os.path.abspath(KEY), "-x", "SHA256.sig",
                           *names], cwd=directory, capture_output=True, text=True)
    if done.returncode != 0:
        rig.fail(f"verification failed: {done.stdout}{done.stderr}")
    return done.stdout


def overlay(backing, path):
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", "qcow2",
                    "-b", os.path.abspath(backing), path], check=True)


def blank(path, size):
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", path, str(size)], check=True)


def tree_archive(directory):
    """A tar archive of the files below DIRECTORY, owned by root."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for top, subdirs, names in os.walk(directory):
            subdirs.sort()
            for name in subdirs + sorted(names):
                path = os.path.join(top, name)
                info = tarfile.TarInfo(os.path.relpath(path, directory))
                info.uname = info.gname = "root"
                if os.path.isdir(path):
                    info.type, info.mode = tarfile.DIRTYPE, 0o755
                    tar.addfile(info)
                else:
                    data = read(path)
                    info.size, info.mode = len(data), 0o644
                    tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def job_files(job, extra=()):
    """The files of job-JOB.sh of this directory, with the job libraries of
    VT-015, VT-007 (the conditions of an invocation, H-005-01, item 4), and
    VT-009, and its build functions."""
    files = [("job.sh", read(os.path.join(HERE, f"job-{job}.sh"))),
             ("job-lib.sh", read(os.path.join(TOP, "vt-015", "job-lib.sh"))),
             ("lib7.sh", read(os.path.join(TOP, "vt-007", "job-lib.sh"))),
             ("lib9.sh", read(os.path.join(TOP, "vt-009", "job-lib.sh"))),
             ("lib9b.sh", read(os.path.join(TOP, "vt-009", "job-lib-build.sh")))]
    files.extend(extra)
    return files


def run_job(name, label, files, disk=None, options=("snapshot",), limit=3600, actions=None):
    """One run of a job in the guest NAME (or of the disk DISK). The results
    are stored below o/ in the directory of the run. Return the Run, or None
    when the rig failed. The limit is in seconds of the clock of the rig."""
    result = flows.run_job(name, label, files, mode="agent", limit=limit,
                           options=list(options), disk=disk, start_limit=1800, actions=actions)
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
