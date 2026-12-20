#!/usr/bin/env python3
"""VT-014 (H-003-04), row W-6 (section 14.1 of the Handoff): the pages of the workload
from several sites.

usage: python3 -I -B validation/vt-014/56-sites.py NAME LABEL TABS   (a run; TABS is 8 or 16)
       python3 -I -B validation/vt-014/56-sites.py --analyse LABEL [LABEL ...]

A run is the job job-sites.sh (root) and the table of actions below. In the guest,
httpd(8) of the base system serves the web files of the workload on the loopback
address under one name for each tab (site01.test to site16.test), and the browser alone
opens one tab for each name with the class kulea-open (classes/kulea-open). The host
signs in, shows the tab of the video and clicks into the page (as in 50-workload.py), and
keeps the screen awake by a key every 30 s; there is no cycle of activity. The readings of
readings.sh run for 600 s of the guest clock after the video is started.

--analyse prints, for each LABEL (evidence/LABEL-readings.txt, LABEL-procs.txt, and
LABEL-workload-record.txt, copied by 40-evidence.py), for the 600 s of the window that the
record names: at each moment the number of processes of the browser, the sum of their data
sizes, the highest data size of one, and the highest descriptor number; then the highest
and the lowest value of each over the window; beside them the same values of the runs of
the workload with local files (the readings of w3-1, w3-2, w3-3 from the moment their
programs were open to their end), computed in the same way.
"""

import datetime
import importlib.util
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.join(os.path.dirname(HERE), "vt-015")
EVIDENCE = os.path.join(HERE, "evidence")
LIMIT_RUN = 3600        # s: the end of a run (the job has its own ends inside)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(directory, name):
    with open(os.path.join(directory, name), "rb") as f:
        return f.read()


# ---- the run

def run_main(wl, name, label, tabs):
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vt-032"))
    import flows  # noqa: E402
    import rig  # noqa: E402
    klass = "kulea-open"

    def sites_open(c):
        """The host shows the tab of the video, clicks into the page (the page reacts to a
        click of the user), and returns to the first tab."""
        g = c.guest
        # the browser is the only program and the window in front: a click on its button in
        # the window list would minimize it, so the host clicks the empty margin of the page
        # (which gives it the focus) and uses the keys
        g.capture("open-before.png")
        wl.click_at(g, 1335, 420)
        wl.press(g, "alt", "7")
        time.sleep(2)
        wl.click_at(g, *wl.buttons()["video-page"])
        time.sleep(3)
        wl.press(g, "alt", "1")
        time.sleep(2)
        g.capture("open.png")

    def sites_end(c):
        c.guest.capture("end.png")

    actions = {"login-shown*": wl.login_shown, "tick*": wl.tick, "signin-tester": wl.type_account,
               "sites-open": sites_open, "sites-end": sites_end}
    state = load(os.path.join(V15, "10-guest.py"), "guest10")
    before = state.check_state(name)
    files = [("job.sh", read(HERE, "job-sites.sh")), ("job-lib.sh", read(V15, "job-lib.sh")),
             ("class", (klass + "\n").encode()), ("tabs", (str(tabs) + "\n").encode()),
             ("limits.sh", read(HERE, "limits.sh")), ("readings.sh", read(HERE, "readings.sh")),
             ("firefox-user.js", read(HERE, "firefox-user.js")),
             ("classfile", read(os.path.join(HERE, "classes"), klass))]
    result = flows.run_job(name, label, files, mode="agent", flow=None, actions=actions, limit=LIMIT_RUN)
    after = state.check_state(name)
    if after != before:
        rig.fail("the disk state changed during the run")
    if result is None:
        return 1
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" problems: {result.problems or 'none'}")
    return 0 if result.status == 0 and not result.problems else 1


# ---- the analysis

def moments(label):
    """-> {epoch: [(pid, program, data kB, highest descriptor)]} of the processes of the account"""
    by = {}
    with open(os.path.join(EVIDENCE, f"{label}-procs.txt"), encoding="utf-8") as f:
        for line in f:
            p = line.split()
            if len(p) in (7, 8) and p[0].isdigit():
                by.setdefault(int(p[0]), []).append((int(p[1]), p[2], int(p[3]), int(p[7]) if len(p) == 8 else -1))
    return by


def window(label):
    """(start, end) epoch of the ten minutes from the record, or of the activity of a run of
    the workload (from the line "the programs after the opening" to "the activity ended")."""
    text = open(os.path.join(EVIDENCE, f"{label}-workload-record.txt"), encoding="utf-8").read()
    s = re.search(r"window start (\d+)", text)
    e = re.search(r"window end (\d+)", text)
    if s and e:
        return int(s.group(1)), int(e.group(1))
    return None


def readings_range(label):
    epochs = []
    with open(os.path.join(EVIDENCE, f"{label}-readings.txt"), encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^\d{4}-\d\d-\d\dT\S+ (\d+) ", line)
            if m:
                epochs.append(int(m.group(1)))
    return epochs


def table(label, start, end, show):
    by = moments(label)
    rows = []
    for t in sorted(by):
        if t < start or t > end:
            continue
        ff = [x for x in by[t] if x[1] == "firefox-esr"]
        rows.append((t, len(ff), sum(x[2] for x in ff), max((x[2] for x in ff), default=0),
                     max((x[3] for x in ff), default=-1), len(by[t])))
    if show:
        for t, n, total, high, fd, allp in rows:
            clock = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%H:%M:%S")
            print(f"  {clock} browser processes {n:3d}  sum of data sizes {total:8d} kB  highest data size {high:7d} kB"
                  f"  highest descriptor {fd:4d}  processes of the account {allp:3d}")
    return rows


def summary(label, rows):
    cols = (("processes of the browser", 1), ("sum of the data sizes of the browser (kB)", 2),
            ("highest data size of one process (kB)", 3), ("highest descriptor number of one process", 4),
            ("processes of the account", 5))
    print(f"  {len(rows)} moments; lowest and highest over them:")
    for name, i in cols:
        values = [r[i] for r in rows]
        print(f"    {name}: {min(values)} to {max(values)}")


def analyse(labels):
    for label in labels:
        w = window(label)
        if w is None:
            print(f"{label}: the record has no window")
            continue
        print(f"== {label}: the window of 600 s from epoch {w[0]} to {w[1]}")
        rows = table(label, w[0], w[1], True)
        summary(label, rows)
    print("== beside them: the runs of the workload with local files (kulea-open), the moments from 150 s after the "
          "first reading with a browser process (the tabs had loaded) to the last reading, in the same way")
    for label in ("w3-1", "w3-2", "w3-3"):
        epochs = readings_range(label)
        by = moments(label)
        with_ff = [t for t in sorted(by) if any(x[1] == "firefox-esr" for x in by[t])]
        # from the moment 150 s after the first reading with a browser process (the tabs had loaded)
        start = with_ff[0] + 150
        end = epochs[-1]
        print(f"== {label}: from epoch {start} to {end}")
        rows = table(label, start, end, False)
        summary(label, rows)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--analyse":
        analyse(sys.argv[2:])
        return 0
    if len(sys.argv) != 4 or sys.argv[3] not in ("8", "16"):
        print(__doc__.split("\n")[2])
        return 1
    wl = load(os.path.join(HERE, "50-workload.py"), "workload50")
    return run_main(wl, sys.argv[1], sys.argv[2], int(sys.argv[3]))


if __name__ == "__main__":
    sys.exit(main())
