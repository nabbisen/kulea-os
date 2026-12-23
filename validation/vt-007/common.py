"""VT-007: what the procedure files of the task share on the host. Imported,
not run.

A run of a row is a job of root in a guest, carried out by
validation/vt-015/flows.py, unchanged. The job is job-NAME.sh of this
directory; with it go job-lib.sh of VT-015, the functions of this task
(job-lib.sh of this directory, as lib7.sh), net.pl, and measure.pl of VT-027.
The job packs its files into one archive, which the host reads as data and
stores below the directory of the run, in o/.
"""

import io
import os
import re
import subprocess
import sys
import tarfile
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-015"))
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import flows  # noqa: E402  (procedure files of VT-015 and of the rig, unchanged)
import rig  # noqa: E402

ROOT_PASSWORD = "rig-root-password"     # test account of the guests, as in install.conf
NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
MEMBER_MAX = 32 * 1024 * 1024


def new_run(name, label):
    return flows.new_run(name, label)


def read(path):
    with open(path, "rb") as f:
        return f.read()


def job_files(job, extra=()):
    files = [("job.sh", read(os.path.join(HERE, f"job-{job}.sh"))),
             ("job-lib.sh", read(os.path.join(TOP, "vt-015", "job-lib.sh"))),
             ("lib7.sh", read(os.path.join(HERE, "job-lib.sh"))),
             ("net.pl", read(os.path.join(HERE, "net.pl"))),
             ("measure.pl", read(os.path.join(TOP, "vt-027", "measure.pl")))]
    for name in extra:
        files.append((name, read(os.path.join(HERE, name))))
    return files


def unpack(result):
    """Store the files of run.tgz below o/ in the directory of the run. The
    archive comes from the guest: a member is taken only as a regular file
    with a plain name."""
    data = result.result("run.tgz")
    if data is None:
        return []
    directory = os.path.join(result.run, "o")
    os.makedirs(directory, mode=0o700, exist_ok=True)
    names = []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for member in archive:
            if not member.isreg() or not NAME.fullmatch(member.name) or member.size > MEMBER_MAX:
                raise rig.RigError(f"member refused: {member.name!r}")
            with open(os.path.join(directory, member.name), "wb") as f:
                f.write(archive.extractfile(member).read())
            names.append(member.name)
    return names


def missing(context):
    """A package file that the guest asked for and the local copy lacked: it
    is added from the verified copies (10-inputs.sh, 22-packages.sh). The
    answer is "none" when nothing was missing."""
    added = False
    for command in (["sh", os.path.join(HERE, "10-inputs.sh"), "missing", context.result.run],
                    ["sh", os.path.join(TOP, "vt-032", "22-packages.sh"), "missing", context.result.run]):
        done = subprocess.run(command, capture_output=True, text=True)
        print(done.stdout, end="", flush=True)
        if done.returncode != 0:
            print(done.stderr, end="", file=sys.stderr)
            return "none"
        added = added or "added: " in done.stdout
    return "added" if added else "none"


def console(user, password, tty):
    """The action for a signal "console-NAME" of a job: USER signs in at a
    text console and runs /tmp/console-NAME.sh, which the job has written;
    then signs out. tty: the key of the console (f1 to f4), or None when the
    display shows the console already (a guest without a display manager)."""
    def action(context):
        g = context.guest
        name = context.current[len("console-"):]
        if tty:
            press(g, "ctrl", "alt", tty)
        g.wait_still(5, 300, "text console")
        g.type(user + "\n")
        time.sleep(3)
        g.type(password + "\n", show=f"(password of {user})")
        time.sleep(8)
        g.type(f"sh /tmp/console-{name}.sh\n")
        deadline = rig.CLOCK.now() + 1800
        pattern = re.compile(rb"^CONSOLE-DONE " + name.encode() + rb"$", re.M)
        while not pattern.search(context.result.serial()):
            rig.CLOCK.poll(g)
            if rig.CLOCK.now() >= deadline:
                raise rig.RigError("the run at the console did not end within 1800 s")
            g.check_running()
            time.sleep(rig.POLL)
        g.capture(f"console-{name}.png")
        g.type("exit\n")
        time.sleep(2)
        if tty:
            press(g, "ctrl", "alt", "f5")
            time.sleep(2)
    return action


def press(g, *keys):
    g.log("keys: " + "+".join(keys))
    g.command("send-key", keys=[{"type": "qcode", "data": k} for k in keys], **{"hold-time": 40})
    time.sleep(0.5)


def run_job(name, label, job, actions=None, limit=3600, options=("snapshot",), extra=()):
    """One run of job-JOB.sh in the guest NAME. Return the Run, or None when
    the rig failed."""
    result = flows.run_job(name, label, job_files(job, extra), mode="agent", actions=actions or {},
                           limit=limit, options=list(options), start_limit=1800)
    if result is None:
        return None
    try:
        names = unpack(result)
    except (tarfile.TarError, rig.RigError) as error:
        result.problems.append(f"archive of the run: {error}")
        names = []
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" {len(names)} files; problems: {result.problems or 'none'}")
    return result
