"""VT-009: what the procedure files of the task share on the host. Imported,
not run.

A run of a row is a job of root in a guest, carried out by
validation/vt-015/flows.py, unchanged. The job is job-NAME.sh of this
directory; with it go job-lib.sh of VT-015, job-lib.sh of VT-007 (lib7.sh:
the conditions of an invocation, H-005-01, design item 4), job-lib.sh of this
directory (lib9.sh), net.pl of VT-007, and measure.pl of VT-027. The job
packs its files into one archive, which the host reads as data and stores
below the directory of the run, in o/. The host never unpacks a package.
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
WORK = os.path.join(rig.WORK, "vt-009")             # state of the task
SERVED = os.path.join(rig.WORK, "served", "vt-009")  # offered to the guests only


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


def ports_archive():
    """A tar archive of the test ports as committed, ports/kulea/, which the
    job unpacks into the project ports directory of the guest."""
    top = os.path.join(HERE, "ports")
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for directory, subdirs, names in os.walk(top):
            subdirs.sort()
            for name in subdirs + sorted(names):
                path = os.path.join(directory, name)
                info = tarfile.TarInfo(os.path.relpath(path, top))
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
    files = [("job.sh", read(os.path.join(HERE, f"job-{job}.sh"))),
             ("job-lib.sh", read(os.path.join(TOP, "vt-015", "job-lib.sh"))),
             ("lib7.sh", read(os.path.join(TOP, "vt-007", "job-lib.sh"))),
             ("lib9.sh", read(os.path.join(HERE, "job-lib.sh"))),
             ("net.pl", read(os.path.join(TOP, "vt-007", "net.pl"))),
             ("measure.pl", read(os.path.join(TOP, "vt-027", "measure.pl")))]
    files.extend(extra)             # further files of the job, as (name, content)
    return files


def missing(context):
    """A package file of the release, or an updated one, that the guest asked
    for and the local copy lacked: it is added from the verified copy
    (22-packages.sh of the rig, 10-inputs.sh of VT-007, both unchanged). The
    answer is "none" when nothing was added."""
    added = False
    for tool in (("vt-032", "22-packages.sh"), ("vt-007", "10-inputs.sh")):
        done = subprocess.run(["sh", os.path.join(TOP, *tool), "missing", context.result.run],
                              capture_output=True, text=True)
        print(done.stdout, end="", flush=True)
        if done.returncode != 0:
            print(done.stderr, end="", file=sys.stderr)
        else:
            added = added or "added: " in done.stdout
    return "added" if added else "none"


def run_job(name, label, job, actions=None, limit=3600, options=("snapshot",), extra=()):
    """One run of job-JOB.sh in the guest NAME. Return the Run, or None when
    the rig failed. The limit is in seconds of the clock of the rig."""
    actions = dict(actions or {})
    actions.setdefault("missing-*", missing)
    result = flows.run_job(name, label, job_files(job, extra), mode="agent", actions=actions,
                           limit=limit, options=list(options), start_limit=1800)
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
