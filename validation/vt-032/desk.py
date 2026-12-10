"""VT-032, step 2: one run in the graphical session of the guest.

Used by 81-observe.py and 82-atspi.py. The guest of the session starts with
"snapshot", so that each run begins from the recorded disk state, and with
"transfer", the second disk.

A run:

1. The host writes an archive of the job to the second disk: job.sh (run by
   root) and the files of the test user, among them test.sh. The file
   rig/go of the service of the rig is removed.
2. The agent of root in the guest signals the end of the start
   (start-complete), reads the archive, and prints the SHA-256 of each file.
   The host compares them all.
3. The host waits until the login window of xenodm(1) has stayed unchanged
   on the display (no signal of the guest shows that it accepts input), and
   signs in as tester with key events. The agent confirms the sign-in
   (signed-in tester) and the start of the session (session-ready).
4. The host offers rig/go with the SHA-256 of job.sh. The agent runs the
   job; the job lets the launcher in the session run test.sh as tester.
5. Signals of the test ("RIGSIGNAL test WHAT") call the action of the host
   for WHAT, for example a capture.
6. The job prints the SHA-256 of each result file and writes their archive to
   the second disk. The host presses the power button, reads the archive
   under design rule 2, and compares the checksums.
"""

import os
import re
import time

import rig
import transfer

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

    @classmethod
    def load(cls, run):
        """Rebuild the results of a stored run: the files result-N of the
        run are named by the checksums that the guest printed for them."""
        loaded = cls(run)
        text = loaded.serial()
        reported = {m.group(2).decode(): m.group(3).decode()
                     for m in RIGFILE.finditer(text) if m.group(1) == b"out"}
        end = JOB_END.search(text)
        loaded.status = int(end.group(1)) if end else None
        for match in re.finditer(rb"^ +([0-9.]+)s  signal of the (?:guest|test): (.+)$",
                                 open(os.path.join(run, "rig.log"), "rb").read(), re.M):
            what = match.group(2).decode()
            loaded.signals.append((float(match.group(1)),
                                   what if match.group(0).find(b"of the guest") > 0
                                   else f"test {what}"))
        index = 1
        while os.path.exists(os.path.join(run, f"result-{index}")):
            with open(os.path.join(run, f"result-{index}"), "rb") as f:
                data = f.read()
            member = reported.get(transfer.sha256(data))
            if member is None:
                loaded.problems.append(f"result-{index} has no checksum of the guest")
            else:
                loaded.results.append((member, f"result-{index}", data))
            index += 1
        return loaded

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


def gop_prompt(mode):
    """A function for session_run(before=...): hold the boot loader at its
    prompt with spaces, type "machine gop MODE" and "boot", and capture the
    prompt before and after (boot-prompt.png, gop.png). No file of the guest
    changes. For the trial of virtio-vga (review of H-001-04, 12.3, item 2)."""
    def before(g):
        g.log(f"display device: {os.environ.get('KULEA_RIG_DISPLAY', '(of 30-guest.sh)')}")
        for _ in range(24):
            g.type(" ", show="(space)")
            time.sleep(0.5)
        g.capture("boot-prompt.png")
        g.type(f"machine gop {mode}\n")
        time.sleep(3)
        g.capture("gop.png")
        g.type("boot\n")
    return before


def gop_option(arguments, usage):
    """Remove "--gop MODE" from the end of the arguments: (MODE or None, rest)."""
    if len(arguments) >= 2 and arguments[-2] == "--gop":
        if not arguments[-1].isdigit():
            rig.fail("--gop takes the number of a mode")
        return arguments[-1], arguments[:-2]
    if "--gop" in arguments:
        rig.fail(usage)
    return None, arguments


def session_run(name, label, files, actions=None, limit=1800, before=None):
    """Carry out one run. files: list of (name, bytes), job.sh among them.
    A job that lets the session user run a test needs test.sh too; a job of
    root alone does not. actions: WHAT -> function(guest) for the signals of
    the test. before: function(guest) called right after the start of QEMU,
    before the first signal is awaited (gop_prompt). Return a Run,
    or None when the rig failed."""
    actions = actions or {}
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    names = [n for n, _ in files]
    if "job.sh" not in names:
        rig.fail("a job needs job.sh")
    result = Run(new_run(name, label))
    guest = rig.Guest(result.run, disk, ["snapshot", "transfer"])
    image = os.path.join(result.run, "transfer.img")
    transfer.write_archive(image, files)
    if os.path.exists(GO):
        os.unlink(GO)
    expected = {n: transfer.sha256(data) for n, data in files}

    def signal(g, pattern, timeout):
        found = rig.wait_serial_match(g, 0, rf"^RIGSIGNAL ({pattern})$", timeout)
        what = found.group(1).decode()
        result.signals.append((round(g.elapsed(), 1), what))
        g.log(f"signal of the guest: {what}")

    def steps(g):
        if before:
            before(g)
        signal(g, "start-complete", 900)
        signal(g, "job-received", 120)
        found = {m.group(3).decode(): m.group(2).decode()
                 for m in RIGFILE.finditer(result.serial()) if m.group(1) == b"in"}
        if found != expected:
            raise rig.RigError(f"the files of the job in the guest differ: {found}")
        g.log("the checksums of all files of the job agree")
        # No signal shows that the login window accepts input.
        g.wait_still(10, 300, "login window of xenodm")
        g.capture("login-window.png")
        rig.sign_in(g, USER, USER_PASSWORD)
        signal(g, f"signed-in {USER}", 180)
        signal(g, "session-ready", 600)
        rig.offer_text("go", expected["job.sh"] + "\n")
        signal(g, "job-start", 120)
        done = set()
        follow(g, done)
        signal(g, r"job-end [0-9]+", 60)
        g.power_down()

    @rig.waits
    def follow(g, done):
        """Follow the signals of the test until the job ends; the limit is
        time of the rig (rig.CLOCK), which does not count a pause."""
        deadline = rig.CLOCK.now() + limit
        while True:
            rig.CLOCK.poll(g)
            if rig.CLOCK.now() >= deadline:
                raise rig.RigError(f"the job did not end within {limit} s")
            g.check_running()
            text = result.serial()
            for match in SIGNAL.finditer(text):
                what = match.group(1).decode()
                if what in done:
                    continue
                done.add(what)
                result.signals.append((round(g.elapsed(), 1), f"test {what}"))
                g.log(f"signal of the test: {what}")
                if what in actions:
                    actions[what](g)
            end = JOB_END.search(text)
            if end:
                result.status = int(end.group(1))
                return
            time.sleep(rig.POLL)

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
