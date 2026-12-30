"""VT-008: what the procedure files of the task share on the host. Imported,
not run.

A run of a row is a job of root in a guest, carried out by
validation/vt-015/flows.py, unchanged. The job is job-NAME.sh of this
directory; with it go job-lib.sh of VT-015, job-lib.sh of VT-007 (lib7.sh: the
conditions of an invocation, H-005-01, design item 4), net.pl of VT-007, and
measure.pl of VT-027. The job packs its files into one archive, which the host
reads as data and stores below the directory of the run, in o/.
"""

import importlib.util
import io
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
PASSPHRASE = "rig-disk-passphrase"      # test data, stated in the record
WORK = os.path.join(rig.WORK, "vt-008")             # state of the task
SERVED = os.path.join(rig.WORK, "served", "vt-008")  # offered to the guests only


def load(name, path):
    """A procedure file of an earlier task as a module, unchanged."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common7 = load("common007", os.path.join(TOP, "vt-007", "common.py"))


def ask_passphrase_at_start():
    """The boot loader of an encrypted guest (vt008-e...) asks for the
    passphrase before it loads the kernel. After this call, every start of
    such a guest by the rig types it once, when the display has not changed for
    15 s. Not for 60-boot.py, which does so itself."""
    plain = rig.Guest.start

    def start(guest):
        plain(guest)
        if os.path.basename(guest.disk).startswith("vt008-e"):
            guest.wait_still(15, 180, "passphrase prompt")
            guest.capture("passphrase.png")
            guest.type(PASSPHRASE + "\n", show="(passphrase of the disk)")

    rig.Guest.start = start


def read(path):
    with open(path, "rb") as f:
        return f.read()


def archive(top, only=None):
    """A tar archive of the files below TOP (with ONLY: below these entries of
    it), owned by root, with their modes."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for directory, subdirs, names in os.walk(top):
            if only and directory == top:
                subdirs[:] = [d for d in subdirs if d in only]
                names = [n for n in names if n in only]
            subdirs.sort()
            for name in subdirs + sorted(names):
                path = os.path.join(directory, name)
                info = tarfile.TarInfo(os.path.relpath(path, top))
                info.uname = info.gname = "root"
                info.mode = os.stat(path).st_mode & 0o755
                if os.path.isdir(path):
                    info.type = tarfile.DIRTYPE
                    tar.addfile(info)
                else:
                    data = read(path)
                    info.size = len(data)
                    tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def job_files(job, extra=()):
    files = [("job.sh", read(os.path.join(HERE, f"job-{job}.sh"))),
             ("job-lib.sh", read(os.path.join(TOP, "vt-015", "job-lib.sh"))),
             ("lib7.sh", read(os.path.join(TOP, "vt-007", "job-lib.sh"))),
             ("net.pl", read(os.path.join(TOP, "vt-007", "net.pl"))),
             ("measure.pl", read(os.path.join(TOP, "vt-027", "measure.pl")))]
    files.extend(extra)             # further files of the job, as (name, content)
    return files


def run_job(name, label, job, actions=None, limit=3600, options=("snapshot",), extra=(),
            disk=None):
    """One run of job-JOB.sh in the guest NAME. Return the Run, or None when
    the rig failed. The limit is in seconds of the clock of the rig."""
    result = flows.run_job(name, label, job_files(job, extra), mode="agent", actions=actions or {},
                           limit=limit, options=list(options), start_limit=1800, disk=disk)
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
