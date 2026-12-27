"""VT-010: what the procedure files of the task share on the host. Imported,
not run.

A run is a job of root in a guest, carried out by validation/vt-015/flows.py,
unchanged. The job is job-NAME.sh of this directory; with it go job-lib.sh of
VT-015, job-lib.sh of VT-007 (lib7.sh: the conditions of an invocation,
H-005-01, design item 4), job-lib.sh of this directory (lib10.sh), net.pl of
VT-007, and measure.pl of VT-027. The job packs its files into one archive,
which the host reads as data and stores below the directory of the run, in o/.
The host never unpacks a package.
"""

import importlib.util
import os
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
WORK = os.path.join(rig.WORK, "vt-010")             # state of the task
SERVED = os.path.join(rig.WORK, "served", "vt-010")  # offered to the guests only
GUESTS = os.path.join(rig.WORK, "guests")
INDEX = os.path.join(rig.WORK, "mirror/pub/OpenBSD/8.0/packages/amd64/index.txt")


def load(name, path):
    """A procedure file of an earlier task as a module, unchanged."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common7 = load("common007", os.path.join(TOP, "vt-007", "common.py"))
console = common7.console       # a command at a text console (H-005-01, item 4)


def read(path):
    with open(path, "rb") as f:
        return f.read()


def job_files(job, extra=()):
    path = job if os.path.sep in job else os.path.join(HERE, f"job-{job}.sh")
    files = [("job.sh", read(path)),
             ("job-lib.sh", read(os.path.join(TOP, "vt-015", "job-lib.sh"))),
             ("lib7.sh", read(os.path.join(TOP, "vt-007", "job-lib.sh"))),
             ("lib10.sh", read(os.path.join(HERE, "job-lib.sh"))),
             ("net.pl", read(os.path.join(TOP, "vt-007", "net.pl"))),
             ("measure.pl", read(os.path.join(TOP, "vt-027", "measure.pl")))]
    files.extend(extra)             # further files of the job, as (name, content)
    return files


def run_job(name, label, job, actions=None, limit=3600, options=("snapshot",), extra=(),
            flow=None, disk=None):
    """One run of job-JOB.sh in the guest NAME. Return the Run, or None when
    the rig failed. The limit is in seconds of the clock of the rig."""
    result = flows.run_job(name, label, job_files(job, extra), mode="agent", flow=flow,
                           actions=dict(actions or {}), limit=limit, options=list(options),
                           start_limit=1800, disk=disk)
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
