"""Operation of one guest through the QEMU Machine Protocol. VT-032.

This module is the part of the procedure files that starts a guest
(30-guest.sh), sends key events to it, captures its display, and waits for
the events that QEMU reports. It uses the Python standard library only.

It is a procedure file of a validation task. It is not a component of
kulea OS and not the start of one (RFC 001, section 5.1, rule 6).
"""

import functools
import hashlib
import json
import os
import re
import signal
import socket
import subprocess
import sys
import time

HERE = "validation/vt-032"
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")

os.umask(0o077)          # files of a run are readable by their owner only

# Characters of a US keyboard layout and the keys that produce them.
_PLAIN = {
    " ": "spc", "\n": "ret", "\t": "tab", "-": "minus", "=": "equal",
    ".": "dot", ",": "comma", "/": "slash", ";": "semicolon",
    "'": "apostrophe", "\\": "backslash", "`": "grave_accent",
    "[": "bracket_left", "]": "bracket_right",
}
_SHIFTED = {
    ":": "semicolon", "_": "minus", "+": "equal", ">": "dot", "<": "comma",
    "?": "slash", '"': "apostrophe", "|": "backslash", "~": "grave_accent",
    "{": "bracket_left", "}": "bracket_right", "!": "1", "@": "2", "#": "3",
    "$": "4", "%": "5", "^": "6", "&": "7", "*": "8", "(": "9", ")": "0",
}


# -- time of the rig (review of H-001-04, section 10.1) ----------------------
#
# The heat guard (validation/vt-027/guard.py) stops the process group of a run
# with SIGSTOP and continues it with SIGCONT. The group holds the rig and
# QEMU, so a guest that was stopped did not run either: the time of the
# pause is not time of the guest. Every deadline and every interval of the
# rig is measured with this clock, which does not count a pause. The times
# in rig.log stay the real time since the start of QEMU.
#
# A pause has two signs, and either is enough: the rig receives SIGCONT
# (exact, also for a short pause), or two polls of a wait are more than
# PAUSE_GAP seconds apart (also a stop without a signal, for example a
# suspended host). A wait polls at least once a second. The length of a
# pause is taken as the whole time since the poll before it. Waits nest (a
# wait for the display sends commands, which wait for an answer): the time
# of the last poll is set again only when the outermost wait begins, so that
# work of a procedure between two waits is not taken for a pause.

PAUSE_GAP = 5.0
POLL = 1.0


class Clock:
    """Time of the rig: the monotonic time of the host without the pauses."""

    def __init__(self):
        self.paused = 0.0          # seconds not counted
        self.pauses = 0            # pauses detected
        self.continued = False     # SIGCONT received since the last poll
        self.last = time.monotonic()
        self.depth = 0             # waits in progress

    def now(self):
        return time.monotonic() - self.paused

    def poll(self, guest):
        """Call once for each poll of a wait. Return True when a pause was
        detected since the poll before."""
        now = time.monotonic()
        gap, self.last = now - self.last, now
        signalled, self.continued = self.continued, False
        if not signalled and gap <= PAUSE_GAP:
            return False
        self.paused += gap
        self.pauses += 1
        guest.log(f"pause detected ({'SIGCONT' if signalled else 'gap between polls'}): "
                  f"{gap:.1f} s since the poll before, not counted")
        return True


CLOCK = Clock()


def waits(function):
    """Mark a function that waits and polls with CLOCK.poll."""
    @functools.wraps(function)
    def wrapper(*arguments, **keywords):
        if CLOCK.depth == 0:
            CLOCK.last = time.monotonic()
        CLOCK.depth += 1
        try:
            return function(*arguments, **keywords)
        finally:
            CLOCK.depth -= 1
    return wrapper


def _continued(signum, frame):
    CLOCK.continued = True


signal.signal(signal.SIGCONT, _continued)


def keys_for(char):
    """Return the list of keys that are pressed together for one character."""
    if char.isascii() and (char.islower() or char.isdigit()):
        return [char]
    if char.isascii() and char.isupper():
        return ["shift", char.lower()]
    if char in _PLAIN:
        return [_PLAIN[char]]
    if char in _SHIFTED:
        return ["shift", _SHIFTED[char]]
    raise ValueError(f"no key for character {char!r}")


class RigError(Exception):
    """A step of the procedure did not happen as specified."""


class Guest:
    """One run of the guest of 30-guest.sh."""

    def __init__(self, run, disk, options=()):
        self.run = run
        self.disk = disk
        self.options = list(options)
        self.process = None
        self.sock = None
        self.buffer = b""
        self.events = []
        self.started = None
        self.ended = False
        os.makedirs(run, mode=0o700, exist_ok=True)
        self.logfile = open(os.path.join(run, "rig.log"), "a", encoding="utf-8")

    # -- log -------------------------------------------------------------

    def elapsed(self):
        return 0.0 if self.started is None else time.monotonic() - self.started

    def log(self, message):
        line = f"{self.elapsed():8.1f}s  {message}"
        print(line, flush=True)
        self.logfile.write(line + "\n")
        self.logfile.flush()

    # -- start and stop --------------------------------------------------

    @waits
    def start(self):
        command = ["sh", f"{HERE}/30-guest.sh", self.run, self.disk, *self.options]
        out = open(os.path.join(self.run, "qemu.log"), "ab")
        self.process = subprocess.Popen(command, stdout=out, stderr=out,
                                        stdin=subprocess.DEVNULL)
        self.started = time.monotonic()
        self.log("QEMU started: " + " ".join(["30-guest.sh", "RUNDIR", "DISK",
                                              *self.options]))
        path = os.path.join(self.run, "qmp.sock")
        deadline = CLOCK.now() + 30
        while True:
            CLOCK.poll(self)
            self.check_running()
            try:
                self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                self.sock.connect(path)
                break
            except OSError:
                self.sock.close()
                if CLOCK.now() > deadline:
                    raise RigError("no control socket after 30 s") from None
                time.sleep(0.2)
        self._read_message(10)                       # greeting of QEMU
        self.command("qmp_capabilities")

    def check_running(self):
        if self.process.poll() is not None:
            raise RigError(f"QEMU ended with status {self.process.returncode}; "
                           "see qemu.log")

    def power_down(self, timeout=180):
        """Press the power button and wait until the guest has shut down."""
        self.command("system_powerdown")
        self.wait_event("SHUTDOWN", timeout)
        self.quit()

    def quit(self):
        """End QEMU. For the guest this is a removal of power."""
        if self.process is None or self.ended:
            return
        self.ended = True
        if self.process.poll() is None:
            try:
                self.command("quit")
            except (RigError, OSError):
                pass
            try:
                self.process.wait(20)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.log("QEMU ended")
        if self.sock is not None:
            self.sock.close()

    # -- protocol --------------------------------------------------------

    @waits
    def _read_message(self, timeout):
        """Return the next message of QEMU, or None after the timeout (time
        of the rig)."""
        deadline = CLOCK.now() + timeout
        while b"\n" not in self.buffer:
            CLOCK.poll(self)
            remaining = deadline - CLOCK.now()
            if remaining <= 0:
                return None
            self.sock.settimeout(min(remaining, POLL))
            try:
                data = self.sock.recv(65536)
            except socket.timeout:
                continue        # poll again until the deadline
            if not data:
                raise RigError("QEMU closed the control socket")
            self.buffer += data
        line, self.buffer = self.buffer.split(b"\n", 1)
        return json.loads(line)

    def command(self, name, **arguments):
        request = {"execute": name}
        if arguments:
            request["arguments"] = arguments
        try:
            self.sock.sendall(json.dumps(request).encode() + b"\n")
        except OSError as error:
            raise RigError(f"{name}: control socket: {error}") from None
        while True:
            message = self._read_message(60)
            if message is None:
                raise RigError(f"no answer to {name} after 60 s")
            if "event" in message:
                self._note_event(message)
            elif "error" in message:
                raise RigError(f"{name}: {message['error'].get('desc')}")
            else:
                return message.get("return")

    def _note_event(self, message):
        self.events.append(message)
        self.log(f"event {message['event']} {json.dumps(message.get('data', {}))}")

    @waits
    def next_event(self, name, timeout):
        """Return an event that has not been consumed yet, or None after the
        timeout."""
        deadline = CLOCK.now() + timeout
        while True:
            CLOCK.poll(self)
            for index, event in enumerate(self.events):
                if event["event"] == name:
                    del self.events[:index + 1]
                    return event
            remaining = deadline - CLOCK.now()
            if remaining <= 0:
                return None
            self.check_running()
            message = self._read_message(min(remaining, POLL))
            if message is not None and "event" in message:
                self._note_event(message)

    def wait_event(self, name, timeout):
        """Wait for an event. It is an error when it does not arrive."""
        event = self.next_event(name, timeout)
        if event is None:
            raise RigError(f"no event {name} after {timeout} s")
        return event

    def forget_events(self):
        del self.events[:]

    # -- input -----------------------------------------------------------

    def type(self, text, show=None):
        """Send text to the guest as key events of its USB keyboard."""
        self.log(f"keys: {show if show is not None else text!r}")
        for char in text:
            keys = [{"type": "qcode", "data": key} for key in keys_for(char)]
            self.command("send-key", keys=keys, **{"hold-time": 40})
            time.sleep(0.08)

    # -- display ---------------------------------------------------------

    def capture(self, name):
        """Store the display as PNG in the directory of the run."""
        path = os.path.abspath(os.path.join(self.run, name))
        self.command("screendump", filename=path, format="png")
        self.log(f"display captured: {name}")
        return path

    def display_hash(self):
        path = os.path.abspath(os.path.join(self.run, "display.ppm"))
        self.command("screendump", filename=path)
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    @waits
    def wait_still(self, still, timeout, what):
        """Wait until the display has not changed for `still` seconds.

        The guest reports nothing to the rig, so a display that stays the
        same is the sign that the guest waits for input. Returns the time of
        the last change, in seconds since the start of QEMU.

        Both intervals are time of the rig. After a pause the interval
        starts again, whatever the length of the pause: the display after
        the pause is the new reference.
        """
        deadline = CLOCK.now() + timeout
        seen = CLOCK.pauses
        last = self.display_hash()
        changed, since = self.elapsed(), CLOCK.now()
        while CLOCK.now() - since < still:
            if CLOCK.now() > deadline:
                raise RigError(f"display still changing after {timeout} s: {what}")
            self.check_running()
            time.sleep(POLL)
            now = self.display_hash()
            CLOCK.poll(self)
            if CLOCK.pauses != seen:
                seen = CLOCK.pauses
                last, changed, since = now, self.elapsed(), CLOCK.now()
                self.log(f"the interval of an unchanged display starts again: {what}")
            elif now != last:
                last, changed, since = now, self.elapsed(), CLOCK.now()
        self.log(f"display unchanged since {changed:.1f}s: {what}")
        return changed


# -- operation of an installed system ---------------------------------------

SERIAL = "/dev/cua00"        # first serial port, as the guest names it


def sign_in(guest, user, password):
    """Sign in on the graphical console of the guest with key events."""
    guest.type(user + "\n")
    time.sleep(2)
    guest.type(password + "\n", show=f"(password of {user})")
    time.sleep(5)


def to_serial(guest, title, command):
    """Let the guest write the output of a command to its serial port.

    The rig stores everything that arrives there as text in serial.log. The
    output of each command stands between two marker lines.
    """
    guest.type(f"{{ echo '=== {title}'; {command}; echo '=== end'; }}"
               f" >{SERIAL} 2>&1\n")
    time.sleep(1)


@waits
def wait_for_serial(guest, text, timeout):
    """Wait until the guest has written the text to its serial port."""
    path = os.path.join(guest.run, "serial.log")
    deadline = CLOCK.now() + timeout
    while True:
        CLOCK.poll(guest)
        if CLOCK.now() >= deadline:
            break
        guest.check_running()
        with open(path, "rb") as f:
            if text.encode() in f.read():
                return
        time.sleep(POLL)
    raise RigError(f"guest did not write {text!r} to the serial port "
                   f"within {timeout} s")


def serial_offset(guest):
    """The size of serial.log now. Text after it is new."""
    return os.path.getsize(os.path.join(guest.run, "serial.log"))


@waits
def wait_serial_match(guest, offset, pattern, timeout):
    """Wait until a line after the offset matches the regular expression.
    Return the match. Every byte that the guest writes is untrusted: the
    pattern must say exactly what is accepted."""
    path = os.path.join(guest.run, "serial.log")
    regex = re.compile(pattern.encode(), re.M)
    deadline = CLOCK.now() + timeout
    while True:
        CLOCK.poll(guest)
        if CLOCK.now() >= deadline:
            break
        guest.check_running()
        with open(path, "rb") as f:
            f.seek(offset)
            found = regex.search(f.read().replace(b"\r", b""))
        if found:
            return found
        time.sleep(POLL)
    raise RigError(f"no line {pattern!r} on the serial port within {timeout} s")


# -- programs that the guest runs (H-001-04, design rule 1) ------------------
#
# Nothing with an effect is typed in full. A program reaches the guest as a
# file of the service of the rig. The rig types one short line that
# retrieves the file and prints its SHA-256 on the serial port, compares the
# checksum with the file that it offered, and only then types the short line
# that runs it. Each program writes its own output to the serial port,
# between "=== NAME begin" and "=== NAME end STATUS". A line that the guest
# did not receive as typed has no effect but a missing signal: the checksum
# does not arrive, or the program does not begin, and the rig stops.

OFFER_DIR = os.path.join(WORK, "served", "rig")
OFFER_URL = "http://10.0.2.100/rig/"
GUEST_FILE = "/tmp/rig.sh"


def offer(source, name=None):
    """Copy a procedure file to the files that the service of the rig offers.
    Return its name there and its SHA-256."""
    import shutil
    name = name or os.path.basename(source)
    os.makedirs(OFFER_DIR, mode=0o700, exist_ok=True)
    target = os.path.join(OFFER_DIR, name)
    shutil.copyfile(source, target + ".new")
    os.replace(target + ".new", target)
    with open(target, "rb") as f:
        return name, hashlib.sha256(f.read()).hexdigest()


def offer_text(name, text):
    """Offer a short text file, for example a signal of the host."""
    os.makedirs(OFFER_DIR, mode=0o700, exist_ok=True)
    target = os.path.join(OFFER_DIR, name)
    with open(target + ".new", "w", encoding="ascii") as f:
        f.write(text)
    os.replace(target + ".new", target)


def deliver(guest, source, name=None, target=GUEST_FILE):
    """Let the guest retrieve a program and compare the SHA-256 that it
    prints with the file that the rig offered. Return the stem of its name.
    The guest stores the file as target; a file that a later program
    installs goes to another target than the program that runs.

    The arrival of the checksum line also confirms that the sign-in typed
    before it reached a shell."""
    name, expected = offer(source, name)
    guest.log(f"program {name} offered, SHA-256 {expected}")
    offset = serial_offset(guest)
    if not re.fullmatch(r"/tmp/rig[a-z.-]*", target):
        raise RigError(f"target {target!r} is not a file /tmp/rig...")
    guest.type(f"ftp -Vo {target} {OFFER_URL}{name}&&"
               f"echo RIGSHA $(sha256 -q {target})>{SERIAL}\n")
    got = wait_serial_match(guest, offset, r"^RIGSHA ([0-9a-f]{64})$", 120).group(1).decode()
    if got != expected:
        raise RigError(f"the guest retrieved {name} with SHA-256 {got}; it is not run")
    guest.log(f"checksum of {name} in the guest agrees")
    return name.rsplit(".", 1)[0]


def start_delivered(guest, stem):
    """Type the line that runs the delivered program, and wait until it has
    begun. Return the offset of the serial log before the line."""
    offset = serial_offset(guest)
    guest.type(f"sh {GUEST_FILE}\n")
    wait_serial_match(guest, offset, rf"^=== {stem} begin$", 60)
    return offset


def wait_end(guest, stem, offset, timeout):
    """Wait for the end line of a delivered program. Return its status."""
    end = wait_serial_match(guest, offset, rf"^=== {stem} end ([0-9]+)$", timeout)
    status = int(end.group(1))
    guest.log(f"program {stem} ended with status {status}")
    return status


def run_file(guest, source, timeout, name=None):
    """Deliver a program, run it as the signed-in account, and wait for its
    end. Return its exit status."""
    stem = deliver(guest, source, name)
    offset = start_delivered(guest, stem)
    return wait_end(guest, stem, offset, timeout)


def operate(guest, steps):
    """Start the guest and carry out steps(guest). Return True on success.

    QEMU is ended in every case, also when the procedure is interrupted or
    stops with an error that it did not expect, so that no guest keeps
    running with the disk image open.
    """
    try:
        guest.start()
        steps(guest)
        return True
    except RigError as error:
        guest.log(f"FAILED: {error}")
        try:
            guest.capture("failed.png")
        except (RigError, OSError):
            pass
        return False
    finally:
        guest.quit()


def serial_section(guest, title):
    """Return the lines that the guest wrote between the markers of a title."""
    with open(os.path.join(guest.run, "serial.log"), encoding="utf-8",
              errors="replace") as f:
        lines = f.read().replace("\r", "").split("\n")
    try:
        start = lines.index(f"=== {title}")
        return lines[start + 1:lines.index("=== end", start)]
    except ValueError:
        raise RigError(f"no output of the guest for {title!r}") from None


def write_evidence(name, lines):
    """Write an evidence file of the record. An earlier file is replaced only
    by a complete one.

    With KULEA_EVIDENCE_STEP set (for example to "step2"), the name gets that
    word before its extension, so that a procedure of step 1 that runs again
    in a later step does not replace the evidence of step 1."""
    step = os.environ.get("KULEA_EVIDENCE_STEP", "")
    if step:
        if not step.isalnum():
            fail("KULEA_EVIDENCE_STEP must consist of letters and digits")
        stem, dot, extension = name.rpartition(".")
        name = f"{stem}-{step}.{extension}" if dot else f"{name}-{step}"
    path = os.path.join(HERE, "evidence", name)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.chmod(path + ".new", 0o644)
    os.replace(path + ".new", path)
    print(f"written: {path}")


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)
