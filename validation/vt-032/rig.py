"""Operation of one guest through the QEMU Machine Protocol. VT-032.

This module is the part of the procedure files that starts a guest
(30-guest.sh), sends key events to it, captures its display, and waits for
the events that QEMU reports. It uses the Python standard library only.

It is a procedure file of a validation task. It is not a component of
kulea OS and not the start of one (RFC 001, section 5.1, rule 6).
"""

import hashlib
import json
import os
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

    def start(self):
        command = ["sh", f"{HERE}/30-guest.sh", self.run, self.disk, *self.options]
        out = open(os.path.join(self.run, "qemu.log"), "ab")
        self.process = subprocess.Popen(command, stdout=out, stderr=out,
                                        stdin=subprocess.DEVNULL)
        self.started = time.monotonic()
        self.log("QEMU started: " + " ".join(["30-guest.sh", "RUNDIR", "DISK",
                                              *self.options]))
        path = os.path.join(self.run, "qmp.sock")
        deadline = time.monotonic() + 30
        while True:
            self.check_running()
            try:
                self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                self.sock.connect(path)
                break
            except OSError:
                self.sock.close()
                if time.monotonic() > deadline:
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

    def _read_message(self, timeout):
        """Return the next message of QEMU, or None after the timeout."""
        deadline = time.monotonic() + timeout
        while b"\n" not in self.buffer:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            self.sock.settimeout(remaining)
            try:
                data = self.sock.recv(65536)
            except socket.timeout:
                return None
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

    def next_event(self, name, timeout):
        """Return an event that has not been consumed yet, or None after the
        timeout."""
        deadline = time.monotonic() + timeout
        while True:
            for index, event in enumerate(self.events):
                if event["event"] == name:
                    del self.events[:index + 1]
                    return event
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            self.check_running()
            message = self._read_message(min(remaining, 5))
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

    def wait_still(self, still, timeout, what):
        """Wait until the display has not changed for `still` seconds.

        The guest reports nothing to the rig, so a display that stays the
        same is the sign that the guest waits for input. Returns the time of
        the last change, in seconds since the start of QEMU.
        """
        deadline = time.monotonic() + timeout
        last = self.display_hash()
        changed = self.elapsed()
        while self.elapsed() - changed < still:
            if time.monotonic() > deadline:
                raise RigError(f"display still changing after {timeout} s: {what}")
            self.check_running()
            time.sleep(1.0)
            now = self.display_hash()
            if now != last:
                last, changed = now, self.elapsed()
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


def wait_for_serial(guest, text, timeout):
    """Wait until the guest has written the text to its serial port."""
    path = os.path.join(guest.run, "serial.log")
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        guest.check_running()
        with open(path, "rb") as f:
            if text.encode() in f.read():
                return
        time.sleep(1.0)
    raise RigError(f"guest did not write {text!r} to the serial port "
                   f"within {timeout} s")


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
    by a complete one."""
    path = os.path.join(HERE, "evidence", name)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.chmod(path + ".new", 0o644)
    os.replace(path + ".new", path)
    print(f"written: {path}")


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)
