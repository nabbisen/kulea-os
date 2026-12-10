#!/usr/bin/env python3
"""VT-032: test of the heat guard that holds its own pause (review of
H-001-04, section 11.2, items 4 and 6).

usage: python3 -I validation/vt-032/91-guard-test.py [--guard PATH] [--evidence NAME]

The test loads the guard (validation/vt-027/guard.py, or PATH) and replaces
its reading function in memory with a scripted one: the host is "cool"
until the guard has started its command, "hot" from then on, and "cool"
again HOT seconds after the first hot reading. No limit of the guard is
changed, and the real temperature is not read. The guard then runs its own
main loop on a child command, as for a heavy run. Its log line goes to
guards.log in KULEA_WORK/guard-test, not to the log of the real runs.

The child command is a small program in a process group of its own. It
waits as the rig does (rig.waits, rig.CLOCK.poll once a second) and writes
the lines of rig.log to a file. A thread of the test reads the state of the
child (/proc/PID/stat) every SAMPLE seconds.

Two cases, each a run of the guard:

  outside   STOP_FOR seconds after the first hot reading, another process
            sends SIGCONT to the group, as the helper of O-44 did. The case
            passes when the child ran after that SIGCONT, was stopped again
            no later than one reading interval (POLL of the guard) after
            it, and stayed stopped until the guard continued it.
  guard     no other process. The case passes when the child was stopped
            from the first hot reading until the guard continued it, and
            the rig clock of the child detected exactly one pause: the
            repeated SIGSTOP of the guard is one pause for the rig, and
            rig.log has one line for it, not one for each reading.

The test fails (status 1) when a case fails. With --evidence NAME, the
result is written to validation/vt-032/evidence/NAME.txt. The evidence
names the guard by its SHA-256 and holds no reading of the host.
"""

import hashlib
import importlib.util
import os
import subprocess
import sys
import threading
import time

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
GUARD = os.path.join(HERE, "..", "vt-027", "guard.py")

HOT = 8.0          # seconds of hot readings after the first one
STOP_FOR = 2.5     # outside SIGCONT this long after the first hot reading
SAMPLE = 0.05      # seconds between two samples of the state of the child
SETTLE = 0.2       # time a signal may take to act, seconds
CHILD_TIME = 15.0  # rig time the child runs, seconds (pauses not counted)

COOL_VALUE, HOT_VALUE = 40.0, 95.0      # scripted values, not readings

CHILD = r"""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import rig
out = sys.argv[2]

class Guest:
    def log(self, message):
        with open(out, "a") as f:
            f.write(f"{time.monotonic():.3f}\t{message}\n")

guest = Guest()
with open(out + ".pid", "w") as f:
    f.write(str(os.getpid()))

@rig.waits
def run(seconds):
    end = rig.CLOCK.now() + seconds
    while rig.CLOCK.now() < end:
        rig.CLOCK.poll(guest)
        time.sleep(rig.POLL)

run(float(sys.argv[3]))
"""


def load_guard(path):
    spec = importlib.util.spec_from_file_location("guard_under_test", path)
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    return guard


def state(pid):
    """State letter of a process (R, S, T, ...), or None when it is gone."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return None


class Case:
    def __init__(self, guard, name, outside, work):
        self.guard, self.name, self.outside = guard, name, outside
        self.out = os.path.join(work, f"{name}-rig.log")
        for path in (self.out, self.out + ".pid"):
            if os.path.exists(path):
                os.remove(path)
        self.pid = None
        self.first_hot = None     # time of the first hot reading
        self.readings = []        # (time, value) of every reading after the start
        self.samples = []         # (time, state) of the child
        self.continued_at = None  # time of the outside SIGCONT
        self.done = threading.Event()

    def reading(self):
        """The scripted reading function that replaces guard.hottest."""
        now = time.monotonic()
        if self.pid is None:
            return COOL_VALUE
        if self.first_hot is None:
            self.first_hot = now
        value = HOT_VALUE if now < self.first_hot + HOT else COOL_VALUE
        self.readings.append((now, value))
        return value

    def watch(self):
        while not self.done.is_set():
            if self.pid is None and os.path.exists(self.out + ".pid"):
                with open(self.out + ".pid") as f:
                    text = f.read().strip()
                if text:
                    self.pid = int(text)
            if self.pid is not None:
                now = time.monotonic()
                self.samples.append((now, state(self.pid)))
                if (self.outside and self.continued_at is None and self.first_hot
                        and now >= self.first_hot + STOP_FOR):
                    # another process, as the helper of O-44
                    subprocess.run([sys.executable, "-I", "-c",
                                    "import os, signal, sys; "
                                    "os.killpg(int(sys.argv[1]), signal.SIGCONT)",
                                    str(self.pid)], check=True)
                    self.continued_at = time.monotonic()
            time.sleep(SAMPLE)

    def run(self):
        self.guard.hottest = self.reading
        thread = threading.Thread(target=self.watch, daemon=True)
        thread.start()
        sys.argv = ["guard.py", f"guard-test-{self.name}", "--", sys.executable, "-I",
                    "-c", CHILD, HERE, self.out, str(CHILD_TIME)]
        status = self.guard.main()
        self.done.set()
        thread.join()
        return status

    def evaluate(self, status):
        """Lines of the result and whether the case passed."""
        lines, ok = [], True
        cool = [t for t, v in self.readings if t >= self.first_hot and v == COOL_VALUE] \
            if self.first_hot else []
        if status != 0 or not self.first_hot or not cool:
            return [f"  the run did not complete: status {status}"], False
        resumed = cool[0]          # the reading after which the guard continues
        hot = [t for t, v in self.readings if self.first_hot <= t < resumed]
        gaps = [b - a for a, b in zip(hot, hot[1:] + [resumed])]
        lines.append(f"  status of the command under the guard: {status}")
        lines.append(f"  hot readings: {len(hot)}; longest interval between two readings "
                     f"during the pause: {max(gaps):.2f} s (POLL of the guard: "
                     f"{self.guard.POLL:g} s)")

        def stopped_between(start, end):
            window = [s for t, s in self.samples if start <= t < end]
            return window, all(s == "T" for s in window)

        if self.outside:
            c = self.continued_at
            if c is None or c >= resumed:
                return lines + ["  no outside SIGCONT during the pause"], False
            ran = [t for t, s in self.samples if c <= t < resumed and s != "T"]
            lines.append(f"  outside SIGCONT at {c - self.first_hot:.2f} s after the "
                         f"first hot reading; the child ran after it: "
                         f"{'yes' if ran else 'no'}")
            ok &= bool(ran)
            after = [t for t, _ in self.readings if t > c]
            next_reading = after[0] if after else resumed
            window, held = stopped_between(next_reading + SETTLE, resumed)
            last_run = max(ran) if ran else c
            lines.append(f"  last sample in which the child ran: {last_run - c:.2f} s after "
                         f"the SIGCONT; first reading after the SIGCONT: "
                         f"{next_reading - c:.2f} s after it")
            lines.append(f"  stopped from that reading until the guard continued the group: "
                         f"{'yes' if held and window else 'no'} ({len(window)} samples)")
            ok &= held and bool(window) and next_reading - c <= self.guard.POLL + SETTLE
        else:
            window, held = stopped_between(self.first_hot + SETTLE, resumed)
            lines.append(f"  stopped from the first hot reading until the guard continued "
                         f"the group: {'yes' if held and window else 'no'} "
                         f"({len(window)} samples, {resumed - self.first_hot:.1f} s)")
            ok &= held and bool(window)
        after = [s for t, s in self.samples if t >= resumed + SETTLE]
        running = bool(after) and any(s not in ("T", None) for s in after)
        lines.append(f"  the child ran again after the guard continued it: "
                     f"{'yes' if running else 'no'}")
        ok &= running

        with open(self.out) as f:
            pauses = [line.split("\t", 1)[1].strip() for line in f
                      if "\tpause detected" in line]
        lines.append(f"  lines of rig.log for pauses: {len(pauses)}")
        lines += [f"    {p}" for p in pauses]
        if self.outside:
            # Two stops with a short run between them. The rig counts one
            # pause per SIGCONT when it polls between the two stops, and one
            # pause for both when the guard stops it again before its poll.
            lines.append("  (one or two are right: two when the child polled between the "
                         "outside SIGCONT and the next stop of the guard, one otherwise)")
            ok &= len(pauses) in (1, 2)
        else:
            ok &= len(pauses) == 1
        return lines, ok


def main():
    arguments = sys.argv[1:]
    guard_path, evidence = GUARD, None
    while arguments:
        if arguments[0] == "--guard" and len(arguments) > 1:
            guard_path, arguments = arguments[1], arguments[2:]
        elif arguments[0] == "--evidence" and len(arguments) > 1:
            evidence, arguments = arguments[1], arguments[2:]
        else:
            sys.exit(__doc__.split("\n\n")[1])
    with open(guard_path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    work = os.path.join(WORK, "guard-test")
    os.makedirs(work, exist_ok=True)

    out = ["# VT-032: the heat guard holds its own pause (review of H-001-04, section 11.2)",
           f"# guard: {os.path.relpath(guard_path)}",
           f"# SHA-256 of the guard: {digest}",
           "# The reading function of the guard is replaced in memory by scripted values;",
           "# no reading of the host is used or written. Times are seconds.",
           f"# Scripted pause: {HOT:g} s of hot readings; outside SIGCONT {STOP_FOR:g} s "
           f"after the first hot reading.", ""]
    passed = True
    for name, outside in (("outside", True), ("guard", False)):
        guard = load_guard(guard_path)
        guard.WORK = work            # its log line is not one of a real run
        case = Case(guard, name, outside, work)
        status = case.run()
        lines, ok = case.evaluate(status)
        out.append(f"case {name}: {'passed' if ok else 'FAILED'}")
        out += lines
        out.append("")
        passed &= ok
    out.append(f"Result: {'passed' if passed else 'FAILED'}")
    text = "\n".join(out) + "\n"
    print(text, end="")
    if evidence:
        path = os.path.join(HERE, "evidence", evidence + ".txt")
        with open(path, "w") as f:
            f.write(text)
        print(f"evidence written to {os.path.relpath(path)}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
