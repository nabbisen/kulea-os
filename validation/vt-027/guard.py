#!/usr/bin/env python3
"""VT-027: runs a heavy command under the resource rules of the team.

usage: python3 -I validation/vt-027/guard.py LABEL -- COMMAND [ARGUMENT...]

Before the start, the guard waits until the load average of one minute is not
above half the number of processors (a rule of the project owner), and until
the temperature of the host is below the stop limit. It starts the command at
the lowest scheduling priority (nice -n 19, ionice -c 3), so that it takes only
what others leave. While the command runs, it reads the temperature
every second. At 85 degrees Celsius it stops the whole process group of
the command, and it continues the group when the temperature is below 70.
The guard holds its own pause: while it waits for the resume limit, it stops
the group again at every reading, so that a SIGCONT from another program
lasts one reading at most (review of H-001-04, section 11).
A stopped group also stops the clocks of the command: the command must not
depend on a time limit that a pause can use up. The procedure files of
VT-027 use limits of several hours for this reason.

The temperature is the highest value that the host reports for any sensor.
No sensor name is read or printed. The guard writes a line for each run to
guards.log in the work area, which is not versioned: label, load average
before the start, duration, pauses, and highest temperature. The readings
are not part of the repository (RFC 001, section 5.1, rule 5; H-001-03,
section 10, item 4).

Exit status: that of the command, or 125 when the guard could not guard
(no temperature source), 124 when the load did not fall.
"""

import glob
import os
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True

WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
STOP_AT = 85.0          # degrees Celsius
RESUME_BELOW = 70.0
POLL = 1.0              # seconds between two readings
LOAD_WAIT = 1800        # longest wait for the load to fall, seconds


def hottest():
    """Highest temperature of the host in degrees, or None when unknown."""
    values = []
    for path in glob.glob("/sys/class/hwmon/hwmon*/temp*_input"):
        try:
            with open(path) as f:
                values.append(int(f.read().strip()) / 1000.0)
        except (OSError, ValueError):
            continue
    return max(values) if values else None


def wait_cool(child=None):
    """Wait until the temperature is below the resume limit, or until the
    command has ended (it can be killed from outside while it is stopped).
    With a command, its process group is stopped again at every reading."""
    paused = 0.0
    while True:
        if child is not None:
            if child.poll() is not None:
                return paused
            os.killpg(child.pid, signal.SIGSTOP)
        temp = hottest()
        if temp is not None and temp < RESUME_BELOW:
            return paused
        time.sleep(POLL)
        paused += POLL


def main():
    if len(sys.argv) < 4 or sys.argv[2] != "--":
        sys.exit("usage: guard.py LABEL -- COMMAND [ARGUMENT...]")
    label, command = sys.argv[1], sys.argv[3:]
    if hottest() is None:
        print("guard: the host reports no temperature: cannot guard", file=sys.stderr)
        return 125

    limit = (os.cpu_count() or 1) / 2
    waited = 0
    while os.getloadavg()[0] > limit:
        if waited >= LOAD_WAIT:
            print(f"guard: load average above {limit:g} for {LOAD_WAIT} s", file=sys.stderr)
            return 124
        time.sleep(30)
        waited += 30
    load = os.getloadavg()[0]
    if hottest() >= STOP_AT:
        wait_cool()

    started = time.monotonic()
    prefix = ["nice", "-n", "19", "ionice", "-c", "3"]
    child = subprocess.Popen(prefix + command, start_new_session=True)

    def forward(number, _frame):
        try:
            os.killpg(child.pid, number)
        except ProcessLookupError:
            pass
    for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(number, forward)

    peak = hottest()
    pauses, paused_for = 0, 0.0
    while child.poll() is None:
        try:
            child.wait(POLL)
        except subprocess.TimeoutExpired:
            pass
        temp = hottest()
        if temp is not None:
            peak = max(peak, temp)
            if temp >= STOP_AT and child.poll() is None:
                pauses += 1
                try:
                    os.killpg(child.pid, signal.SIGSTOP)
                    paused_for += wait_cool(child)
                    os.killpg(child.pid, signal.SIGCONT)
                except ProcessLookupError:
                    pass
    duration = time.monotonic() - started

    line = (f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{label}\t"
            f"load before the start {load:.2f}\tduration {duration:.0f} s\t"
            f"pauses {pauses} ({paused_for:.0f} s)\tpeak {peak:.0f} C\t"
            f"status {child.returncode}")
    os.makedirs(WORK, exist_ok=True)
    with open(os.path.join(WORK, "guards.log"), "a") as log:
        log.write(line + "\n")
    print("guard: " + line.split("\t", 1)[1].replace("\t", ", "))
    return child.returncode


if __name__ == "__main__":
    sys.exit(main())
