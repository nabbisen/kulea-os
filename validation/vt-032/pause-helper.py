#!/usr/bin/env python3
"""VT-032: stop a process group for a test, as the heat guard does, without
ending a pause of the guard.

usage: python3 -I validation/vt-032/pause-helper.py GROUP DELAY PAUSE [LOG]

After DELAY seconds the helper stops the process group GROUP with SIGSTOP,
and after PAUSE seconds it continues it with SIGCONT. It runs in a session
of its own, outside the group, which holds the procedure and QEMU.

The heat guard (validation/vt-027/guard.py) stops the same group when the
host is too warm and continues it below its resume limit. A pause of the
guard can begin while the helper holds the group stopped, and the SIGCONT
of the helper would then end the pause of the guard early. That happened
once (record, O-44). So the helper sends SIGCONT only when the
host is below the resume limit of the guard, which is the condition under
which the guard itself continues: the stop of the helper can be longer
than PAUSE, never a pause of the guard shorter. It reads the temperature
with the function of the guard and prints no reading. Since then the guard
also stops the group again at every reading of its pause (record, O-45), so
that such a SIGCONT would last one reading at most; the helper keeps its check.

With LOG, one line is appended to that file: the planned and the actual
length of the stop, and whether the helper waited for the resume limit.
"""

import importlib.util
import os
import signal
import sys
import time

sys.dont_write_bytecode = True

GUARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vt-027", "guard.py")


def load_guard():
    spec = importlib.util.spec_from_file_location("guard", GUARD)
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    return guard


def main():
    if len(sys.argv) not in (4, 5):
        sys.exit("usage: pause-helper.py GROUP DELAY PAUSE [LOG]")
    group, delay, pause = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
    log = sys.argv[4] if len(sys.argv) == 5 else None
    guard = load_guard()
    time.sleep(delay)
    os.killpg(group, signal.SIGSTOP)
    stopped = time.monotonic()
    time.sleep(pause)
    waited = False
    while True:
        temp = guard.hottest()
        if temp is None or temp < guard.RESUME_BELOW:
            break
        waited = True
        time.sleep(1.0)
    os.killpg(group, signal.SIGCONT)
    length = time.monotonic() - stopped
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"helper: stop planned {pause:.0f} s, held {length:.1f} s; "
                    f"waited for the resume limit of the guard: {'yes' if waited else 'no'}\n")


if __name__ == "__main__":
    main()
