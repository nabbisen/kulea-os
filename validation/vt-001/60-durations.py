#!/usr/bin/env python3
"""VT-001: the durations of the steps (row N-2, RFC 006, section 5.7).

usage: python3 -I -B validation/vt-001/60-durations.py RUN...

RUN is a directory name of the runs in the work area (runs/RUN). The times are
those at which the service of the rig received the marks of the job: the begin
and the end of the invocation, and each step when the prototype had named it.
The job looks for a new step once a second, so a value is good to about two
seconds. A value that a pause of the heat guard touched is left out (H-005-01,
section 10). Printed are, for each step and for the whole invocation, the
number of values that are left and their range; nothing says which run a
value is from. Nothing is written.
"""

import calendar
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

e7 = common.load("evidence007", os.path.join(common.TOP, "vt-007", "50-evidence.py"))
MARK = re.compile(r"(\S+) \d+ GET /vt-007-mark/(?:vt001-step-(\S+)|install-(begin|end)) ")


def marks(directory):
    """The marks of one run, in their order: (name, time of the host)."""
    found = []
    log = common.read(os.path.join(directory, "http.log")).decode("ascii", "replace")
    for line in log.splitlines():
        m = MARK.match(line)
        if m:
            stamp = calendar.timegm(time.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ"))
            found.append((m.group(2) or f"invocation-{m.group(3)}", stamp))
    return found


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 60-durations.py RUN...")
    values, order = {}, []
    for run in sys.argv[1:]:
        directory = os.path.join(rig.WORK, "runs", run)
        stopped = e7.pauses(directory)
        found = marks(directory)
        when = dict(found)
        steps = [(n, t) for n, t in found if not n.startswith("invocation-")]
        # a run at a console has no marks of its invocation: its last step has
        # no end
        last = when.get("invocation-end")
        spans = [(name, begin, end) for (name, begin), (_, end)
                 in zip(steps, steps[1:] + [("", last)]) if end is not None]
        if last is not None:
            spans.append(("whole invocation", when["invocation-begin"], last))
        for name, begin, end in spans:
            if name not in values:
                values[name] = []
                order.append(name)
            # the stamps of the log have whole seconds
            if not any(a < end + 2 and b > begin - 1 for a, b in stopped):
                values[name].append(end - begin)
    for name in order:
        v = values[name]
        text = f"{min(v)} to {max(v)} s" if v else "not taken"
        print(f"{name}: {len(v)} values, {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
