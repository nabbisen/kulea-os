"""VT-015 (H-003-02): one run of the guest through the agent of the rig.

Imported by 10-guest.py and 20-rows.py. It uses the modules of the rig
(validation/vt-032: rig.py, transfer.py) unchanged.

A run:

1. The host writes an archive of the job to the second disk (transfer.img):
   job.sh, run by root in the guest, and the files that it names. The file
   rig/go of the service of the rig is removed.
2. The agent in the guest signals the end of the start (start-complete),
   reads the archive, and prints the SHA-256 of each file (RIGFILE in). The
   host compares them all with the files that it wrote.
3. Mode "classic": the agent of VT-032 (session/agent.sh), which waits for a
   session of the test user before it runs the job. The host waits until the
   login window has stayed unchanged and signs in as tester with key events;
   the session starts (signed-in tester, session-ready), and the host offers
   rig/go with the SHA-256 of job.sh.
   Mode "agent": the agent of this task (agent.sh), which runs the job as
   soon as the host offers rig/go. The host offers it at once; the job and
   the host talk through signals and acknowledgements (job-lib.sh), and the
   flow function of the row signs in when its row needs it.
4. The job prints "RIGSIGNAL test WHAT" lines; the host calls the action for
   WHAT, and then offers rig/ack-WHAT. A signal that no action names gets an
   acknowledgement at once.
5. The job prints the SHA-256 of each result file and writes their archive to
   the second disk. The host presses the power button, reads the archive as
   data (design rule 2 of the rig), and compares the checksums.

Every wait has an end that is the limit of the stage, in time of the rig
(rig.CLOCK), which does not count a pause of the guard.
"""

import hashlib
import os
import re
import sys
import time

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
import rig  # noqa: E402  (procedure files of the rig, imported unchanged)
import transfer  # noqa: E402

USER, USER_PASSWORD = "tester", "rig-user-password"   # as in install.conf
GO = os.path.join(rig.OFFER_DIR, "go")
SIGNAL = re.compile(rb"^RIGSIGNAL test ([a-z0-9-]+)$", re.M)
RIGFILE = re.compile(rb"^RIGFILE (in|out) ([0-9a-f]{64}) ([a-z0-9][a-z0-9._-]{0,63})$", re.M)
JOB_END = re.compile(rb"^=== job end ([0-9]+)$", re.M)


class Run:
    """The files and results of one run."""

    def __init__(self, run):
        self.run = run
        self.status = None          # exit status of the job
        self.results = []           # (name in the archive, name on the host, bytes)
        self.problems = []
        self.signals = []           # (seconds since the start, what)

    def serial(self):
        with open(os.path.join(self.run, "serial.log"), "rb") as f:
            return f.read().replace(b"\r", b"")

    def result(self, name):
        for member, _, data in self.results:
            if member == name:
                return data
        return None


def new_run(name, label):
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-{label}-{number}")
        if not os.path.exists(run):
            return run
    rig.fail("too many runs")


class Context:
    """What a flow function and an action get: the guest, and the helpers to
    wait for a signal of the job and to answer it."""

    def __init__(self, result, guest, expected):
        self.result = result
        self.guest = guest
        self.job_sha = expected["job.sh"]
        self.handled = set()
        self.mark = 0               # offset of the serial log after the last signal
        self.current = ""           # the signal of the job that is answered now

    def signal(self, pattern, timeout, what=None):
        """Wait for a line RIGSIGNAL PATTERN of the agent (not of the job)."""
        found = rig.wait_serial_match(self.guest, 0, rf"^RIGSIGNAL ({pattern})$", timeout)
        label = what or found.group(1).decode()
        self.result.signals.append((round(self.guest.elapsed(), 1), label))
        self.guest.log(f"signal of the guest: {label}")
        return found

    def go(self):
        rig.offer_text("go", self.job_sha + "\n")

    def wait(self, what, timeout):
        """Wait for the signal WHAT of the job (not yet handled), without
        answering it."""
        pattern = re.compile(rb"^RIGSIGNAL test " + re.escape(what.encode()) + rb"$", re.M)
        deadline = rig.CLOCK.now() + timeout
        while True:
            rig.CLOCK.poll(self.guest)
            if rig.CLOCK.now() >= deadline:
                raise rig.RigError(f"no signal {what!r} of the job within {timeout} s")
            self.guest.check_running()
            if what not in self.handled and pattern.search(self.result.serial()):
                self.handled.add(what)
                self.result.signals.append((round(self.guest.elapsed(), 1), f"test {what}"))
                self.guest.log(f"signal of the job: {what}")
                return
            time.sleep(rig.POLL)

    def ack(self, what, text="1"):
        rig.offer_text(f"ack-{what}", text + "\n")
        self.guest.log(f"answer to the job: {what}")

    def end(self, timeout):
        """Wait for the end of the job. Return its status."""
        deadline = rig.CLOCK.now() + timeout
        while True:
            rig.CLOCK.poll(self.guest)
            if rig.CLOCK.now() >= deadline:
                raise rig.RigError(f"the job did not end within {timeout} s")
            self.guest.check_running()
            found = JOB_END.search(self.result.serial())
            if found:
                self.result.status = int(found.group(1))
                return self.result.status
            time.sleep(rig.POLL)

    def sign_in(self, user=USER, password=USER_PASSWORD):
        rig.sign_in(self.guest, user, password)


def clear_offers():
    """Answers of an earlier run must not reach this one."""
    for name in os.listdir(rig.OFFER_DIR) if os.path.isdir(rig.OFFER_DIR) else []:
        if name == "go" or name.startswith("ack-"):
            os.unlink(os.path.join(rig.OFFER_DIR, name))


def run_job(name, label, files, mode="agent", flow=None, actions=None, limit=1800,
            options=("snapshot",), disk=None, start_limit=900):
    """Carry out one run. files: list of (name, bytes), job.sh among them.
    flow: function(context) for the mode "agent"; it must call context.go()
    and end by returning, after which the run waits for the end of the job.
    actions: WHAT -> function(context) for the signals of the job; it may
    return the text of the answer. A signal that is not named is answered at
    once. Return a Run, or None when the rig
    failed. The caller decides on the disk state afterwards."""
    actions = actions or {}
    disk = disk or os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    if "job.sh" not in [n for n, _ in files]:
        rig.fail("a job needs job.sh")
    result = Run(new_run(name, label))
    guest = rig.Guest(result.run, disk, [*options, "transfer"])
    image = os.path.join(result.run, "transfer.img")
    transfer.write_archive(image, files)
    clear_offers()
    expected = {n: transfer.sha256(data) for n, data in files}

    @rig.waits
    def serve(context, until):
        """Answer the signals of the job with their actions until the job ends."""
        deadline = rig.CLOCK.now() + until
        while True:
            rig.CLOCK.poll(guest)
            if rig.CLOCK.now() >= deadline:
                raise rig.RigError(f"the job did not end within {until} s")
            guest.check_running()
            text = result.serial()
            for match in SIGNAL.finditer(text):
                what = match.group(1).decode()
                if what in context.handled:
                    continue
                context.handled.add(what)
                result.signals.append((round(guest.elapsed(), 1), f"test {what}"))
                guest.log(f"signal of the job: {what}")
                context.current = what
                action = actions.get(what) or next(
                    (f for k, f in actions.items() if k.endswith("*") and what.startswith(k[:-1])), None)
                if action:
                    answer = action(context)
                elif what.startswith("capture-"):
                    guest.capture(what[len("capture-"):] + ".png")
                    answer = None
                else:
                    answer = None
                context.ack(what, answer or "1")
            end = JOB_END.search(text)
            if end:
                result.status = int(end.group(1))
                return
            time.sleep(rig.POLL)

    def steps(g):
        context = Context(result, g, expected)
        context.signal("start-complete", start_limit)
        context.signal("job-received", 120)
        found = {m.group(3).decode(): m.group(2).decode()
                 for m in RIGFILE.finditer(result.serial()) if m.group(1) == b"in"}
        if found != expected:
            raise rig.RigError(f"the files of the job in the guest differ: {found}")
        g.log("the checksums of all files of the job agree")
        if mode == "classic":
            g.wait_still(10, 300, "login window of xenodm")
            g.capture("login-window.png")
            context.sign_in()
            context.signal(f"signed-in {USER}", 180)
            context.signal("session-ready", 600)
            context.go()
            context.signal("job-start", 120)
        else:
            context.go()
            context.signal("job-start", 120)
            if flow:
                flow(context)
        serve(context, limit)
        g.power_down()

    ok = rig.operate(guest, steps)
    if os.path.exists(GO):
        os.unlink(GO)
    if not ok:
        return None

    reported = {m.group(3).decode(): m.group(2).decode()
                for m in RIGFILE.finditer(result.serial()) if m.group(1) == b"out"}
    try:
        members = transfer.read_archive(image)
    except transfer.Rejected as error:
        result.problems.append(f"archive of the guest rejected: {error}")
        members = []
    for index, (member, data) in enumerate(members, 1):
        stored = f"result-{index}"
        with open(os.path.join(result.run, stored), "wb") as f:
            f.write(data)
        result.results.append((member, stored, data))
        if reported.get(member) != transfer.sha256(data):
            result.problems.append(f"checksum of {member} differs")
    if sorted(reported) != sorted(m for m, _ in members):
        result.problems.append("the archive holds other files than the guest reported")
    return result
