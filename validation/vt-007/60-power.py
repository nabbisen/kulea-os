#!/usr/bin/env python3
"""VT-007, second part (H-005-02): a loss of power during a routine update, and
the repair.

usage: python3 -I -B validation/vt-007/60-power.py probe GUEST [JOB]
       python3 -I -B validation/vt-007/60-power.py before TOOL N
       python3 -I -B validation/vt-007/60-power.py control TOOL N
       python3 -I -B validation/vt-007/60-power.py point ROW [REPETITIONS]

Each run of a guest goes through the heat guard:
    python3 -I -B validation/vt-027/guard.py LABEL -- python3 -I -B validation/vt-007/60-power.py ...

No recorded state is written. Every run is made on a raw copy of the disk image
(raw_copy of 86-power.py of VT-032; the record of VT-032 states why it is raw),
and the copy is deleted when its use has ended. The recorded state is compared
with its record at the start and at the end of each command.

before   one start of the recorded state, without any run of the tool: the
         reference "before".
control  the tool runs to its end, and the state is taken in the same start:
         the reference "after an uninterrupted run", and the times from which
         the points are placed (timeline.tsv, times.txt).
point    the repetitions of one row. One repetition:
         1. the tool runs; at the event of the row, after its delay, the QEMU
            process is ended;
         2. the guest is started again on the same copy: the state after the
            removal of power;
         3. a copy of that disk; the first means of repair on the one, the
            second on the other, each in a start of its own.
         A repetition counts only when the point was hit: the event was seen,
         no pause of the heat guard fell between the event and the removal,
         and the tool had not gone on to what the row names as "passed". Else
         it is run again, at most ATTEMPTS times in all for the row.

A repetition that is done is noted in the work area (vt-007/power.txt), so that
the same command continues a series after a stop.

The limits of the waits, in seconds of the clock of the rig, which does not
count a pause of the guard: START to the start of a guest after a removal,
LIMIT for each job.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TOP, "vt-015"))
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import common  # noqa: E402
import flows  # noqa: E402  (procedure files of VT-015 and of the rig, unchanged)
import rig  # noqa: E402


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


guests = module("guest007", os.path.join(HERE, "20-guest.py"))
power = module("power032", os.path.join(TOP, "vt-032", "86-power.py"))

STATE = os.path.join(rig.WORK, "vt-007", "power.txt")
FWURL = "http://10.0.2.100/firmware/8.0"
START = 300          # start of a guest after a removal of power; about 30 s
                     # in the runs without one
LIMIT = 1800         # one job
ATTEMPTS = 12        # starts of the tool for one row, hit or not

# TOOL: the guest, the command, the further options of the guest, and whether
# there is a second means of repair (H-005-02, section 5, design item 6)
TOOLS = {
    "syspatch": dict(guest="vt007-s", cmd="syspatch", options=[], second=True),
    "pkg-add": dict(guest="vt007-d", cmd="pkg_add -u -I -x", options=[], second=True),
    # vlc: the package of vt007-du with the most entries in its list (466)
    # that no other package needs (job-xprobe.sh)
    "pkg-delete": dict(guest="vt007-du", cmd="pkg_delete -I vlc", options=[], second=True),
    "fw-update": dict(guest="vt007-s", cmd=f"fw_update -p {FWURL}", options=["nested"],
                      second=False),
}

# ROW: the tool, the event, the delay after it in seconds, and what shows that
# the tool had gone past the point ("passed": the next thing that the tool
# does that the rig observes). An event is ("request", pattern of the path that
# the service of the rig received, number of the occurrence), ("output",
# pattern of what the tool has written), or ("end", None): the tool has ended.
# The delays were placed from the times of the control runs, and are fixed here
# before the first repetition of a row.
ROWS = {
    # the middle package: firefox-esr, the 27th of the 73 that are replaced in
    # the control runs, the largest; the tool asks for its file a second time
    # when it installs it, and for the next one 2.1 s later
    "XK-2": dict(tool="pkg-add", delay=1.2,
                 event=("request", r"/firefox-esr-153\.9\.0\.tgz$", 2),
                 passed=("request", r"/garcon-")),
    # within 1 s after the command ended; nothing that the tool does can show
    # that it had gone further
    "XK-5": dict(tool="pkg-add", delay=0.0, event=("end", None),
                 passed=("output", r"(?!)")),
    # the files of the firmware package were written 1.01 to 1.03 s after the
    # line in both control runs
    "XF-2": dict(tool="fw-update", delay=1.02,
                 event=("output", r" add vmm"),
                 passed=("output", r"; update")),
}


class Removed(Exception):
    """The rig has removed the power: the run of the job ends here."""

    def __init__(self, verdict):
        super().__init__(verdict)
        self.verdict = verdict


class Watch:
    """What the tool wrote and what the service received, as they arrive."""

    def __init__(self, run):
        self.serial = os.path.join(run, "serial.log")
        self.http = os.path.join(run, "http.log")
        self.at = {self.serial: 0, self.http: 0}
        self.written = ""           # what the tool wrote, both outputs
        self.requests = []          # paths, without those of the rig
        self.began = self.ended = None
        self.timeline = []          # (clock of the host, kind, guest time, text)

    def lines(self, path):
        try:
            with open(path, "rb") as f:
                f.seek(self.at[path])
                data = f.read()
        except FileNotFoundError:
            return []
        cut = data.rfind(b"\n") + 1
        self.at[path] += cut
        return data[:cut].decode("ascii", "replace").replace("\r", "").split("\n")[:-1]

    def poll(self):
        now = time.monotonic()
        for line in self.lines(self.serial):
            found = re.fullmatch(r"RIGOUT ([oe]) ([0-9]+\.[0-9]+) (.*)", line)
            if found:
                text = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), found.group(3))
                self.written += text
                self.timeline.append((now, found.group(1), found.group(2), found.group(3)))
            elif line == "RIGTOOL start":
                self.began = now
                self.timeline.append((now, "start", "", ""))
            elif re.fullmatch(r"RIGTOOL end [0-9]+", line):
                self.ended = now
                self.timeline.append((now, "end", "", line.split()[-1]))
        for line in self.lines(self.http):
            found = re.fullmatch(r"\S+ [0-9]{3} (?:GET|HEAD) (\S+) \S+", line)
            if found and not found.group(1).startswith(("/rig/", "/vt-007-mark/")):
                self.requests.append(found.group(1))
                self.timeline.append((now, "request", "", found.group(1)))

    def seen(self, event):
        kind, pattern = event[:2]
        if kind == "end":
            return self.ended is not None
        if kind == "request":
            number = event[2] if len(event) > 2 else 1
            return sum(1 for path in self.requests if re.search(pattern, path)) >= number
        return re.search(pattern, self.written) is not None

    def save(self, run):
        with open(os.path.join(run, "timeline.tsv"), "w", encoding="ascii", errors="replace") as f:
            base = self.began or 0
            for when, kind, guest, text in self.timeline:
                f.write(f"{when - base:.3f}\t{kind}\t{guest}\t{text}\n")


def wait_for(context, watch, condition, limit):
    g = context.guest
    deadline = rig.CLOCK.now() + limit
    while not condition():
        rig.CLOCK.poll(g)
        if rig.CLOCK.now() >= deadline:
            raise rig.RigError(f"not seen within {limit} s")
        g.check_running()
        time.sleep(0.002)
        watch.poll()


def whole_run(holder):
    """The flow of a control run: watch until the tool has ended."""
    def flow(context):
        holder["run"] = context.result.run
        rig.CLOCK.last = time.monotonic()
        watch = Watch(context.result.run)
        wait_for(context, watch, lambda: watch.ended is not None, LIMIT)
        watch.save(context.result.run)
    return flow


def cut_run(holder, row):
    """The flow of a repetition: remove the power at the point of the row."""
    def flow(context):
        g = context.guest
        holder["run"] = context.result.run
        rig.CLOCK.last = time.monotonic()
        watch = holder["watch"] = Watch(context.result.run)
        wait_for(context, watch, lambda: watch.began is not None, 120)
        wait_for(context, watch, lambda: watch.seen(row["event"]) or watch.ended is not None,
                 LIMIT)
        if not watch.seen(row["event"]):
            holder["verdict"] = "not hit: the event was not seen"
            return                  # the job ends as usual
        rig.CLOCK.poll(g)
        pauses = rig.CLOCK.pauses
        end = time.monotonic() + row["delay"]
        while time.monotonic() < end:
            time.sleep(max(0.0, min(0.002, end - time.monotonic())))
            watch.poll()
        rig.CLOCK.poll(g)
        g.process.kill()
        g.process.wait()
        g.ended = True
        g.log(f"power removed, QEMU ended with SIGKILL, {row['delay']} s after the event")
        raise Removed("a pause" if rig.CLOCK.pauses != pauses else "")
    return flow


def disk_copy(guest, label):
    """A raw copy of the recorded disk image, in a directory of its own."""
    for number in range(1, 1000):
        directory = os.path.join(rig.WORK, "runs", f"{guest}-disk-{label}-{number}")
        if not os.path.exists(directory):
            return power.raw_copy(guest, directory)
    rig.fail("too many copies")


def second_copy(disk, guest, label):
    """A copy of a raw copy, with its variable store."""
    for number in range(1, 1000):
        directory = os.path.join(rig.WORK, "runs", f"{guest}-disk-{label}-{number}")
        if not os.path.exists(directory):
            break
    os.makedirs(directory, mode=0o700)
    target = os.path.join(directory, "disk.raw")
    for suffix in ("", ".vars.fd"):
        subprocess.run(["cp", "--sparse=always", disk + suffix, target + suffix], check=True)
    return target


def delete(*disks):
    for disk in disks:
        if disk:
            for path in (disk, disk + ".vars.fd"):
                if os.path.exists(path):
                    os.unlink(path)


def files_of(job, param, extra=()):
    text = "".join(f"{k}='{v}'\n" for k, v in param.items()).encode("ascii")
    more = [("xlib.sh", common.read(os.path.join(HERE, "job-xlib.sh"))),
            ("follow.pl", common.read(os.path.join(HERE, "follow.pl"))),
            ("times.pl", common.read(os.path.join(HERE, "times.pl"))),
            ("param", text)]
    return common.job_files(job, more + list(extra))


def run(guest, label, job, disk, param, options=(), flow=None, start_limit=START):
    """One start of the copy with one job. Return the Run when the job ended
    with status 0 and its archive is good, else None."""
    result = flows.run_job(guest, label, files_of(job, param), flow=flow, limit=LIMIT,
                           options=["raw", *options], disk=disk, start_limit=start_limit)
    if result is None:
        return None
    try:
        common.unpack(result)
    except (common.tarfile.TarError, rig.RigError) as error:
        result.problems.append(f"archive of the run: {error}")
    if result.status != 0 or result.problems:
        print(f"{os.path.basename(result.run)}: status {result.status}, problems {result.problems}")
        return None
    return result


def state_run(tool, label, disk, means, patch=""):
    spec = TOOLS[tool]
    param = {"TOOL": tool.replace("-", "_"), "MEANS": means, "CMD": spec["cmd"], "PATCH": patch}
    return run(spec["guest"], label, "xstate", disk, param, spec["options"])


def note(*fields):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "a", encoding="utf-8") as f:
        f.write("\t".join(str(x) for x in fields) + "\n")


def noted():
    if not os.path.isfile(STATE):
        return []
    with open(STATE, encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f]


def reference(kind, tool, number):
    spec = TOOLS[tool]
    key = f"{kind} {tool} {number}"
    if any(x[0] == key and x[-1] == "good" for x in noted()):
        print(f"{key}: done already")
        return 0
    disk = disk_copy(spec["guest"], kind)
    try:
        if kind == "before":
            result = state_run(tool, f"x-before-{tool}", disk, 0)
        else:
            param = {"TOOL": tool.replace("-", "_"), "CMD": spec["cmd"], "CONTROL": "yes"}
            holder = {}
            result = run(spec["guest"], f"x-control-{tool}", "xrun", disk, param,
                         spec["options"], whole_run(holder))
    finally:
        delete(disk)
    note(key, os.path.basename(result.run) if result else "-", "good" if result else "not good")
    print(f"{key}: {'good' if result else 'NOT GOOD'}")
    return 0 if result else 1


def one_try(name, row):
    """One start of the tool with the removal of power. Return the disk, the
    directory of the run, and the verdict ("hit" or why not)."""
    spec = TOOLS[row["tool"]]
    disk = disk_copy(spec["guest"], name)
    param = {"TOOL": row["tool"].replace("-", "_"), "CMD": spec["cmd"], "CONTROL": "no"}
    holder = {}
    try:
        run(spec["guest"], f"x-{name}", "xrun", disk, param, spec["options"],
            cut_run(holder, row))
        verdict = holder.get("verdict", "not hit: the run ended without a removal")
    except Removed as removed:
        time.sleep(1)               # the last request reaches the log
        watch = holder["watch"]
        watch.poll()
        watch.save(holder["run"])
        if removed.verdict:
            verdict = "not hit: " + removed.verdict
        elif watch.seen(row["passed"]):
            verdict = "not hit: the tool had gone on"
        else:
            verdict = "hit"
        with open(os.path.join(holder["run"], "point.txt"), "w", encoding="utf-8") as f:
            f.write(f"event: {row['event']}\ndelay: {row['delay']} s\n"
                    f"last request: {watch.requests[-1] if watch.requests else 'none'}\n"
                    f"the output of the tool ends with:\n{watch.written[-600:]}\n")
    return disk, os.path.basename(holder.get("run", "-")), verdict


def repetition(name, row):
    """Carry out one repetition. Return True when the point was hit and the
    states were taken; None when the point was not hit."""
    tool, spec = row["tool"], TOOLS[row["tool"]]
    disk, cut, verdict = one_try(name, row)
    other = None
    try:
        note(name, "try", cut, verdict)
        print(f"{name}: {cut}: {verdict}")
        if verdict != "hit":
            return None
        after = state_run(tool, f"x-{name}-state", disk, 0)
        if after is None:
            # clause a: the guest does not start, or the state cannot be taken;
            # the run is kept and looked at
            note(name, "rep", cut, "-", "-", "-", "no state after the start")
            return True
        if spec["second"]:
            other = second_copy(disk, spec["guest"], name)
        first = state_run(tool, f"x-{name}-means1", disk, 1, row.get("patch", ""))
        second = state_run(tool, f"x-{name}-means2", other, 2, row.get("patch", "")) if other else None
        note(name, "rep", cut, os.path.basename(after.run),
             os.path.basename(first.run) if first else "-",
             os.path.basename(second.run) if second else "-",
             "good" if first and (second or not spec["second"]) else "a means without a state")
        return True
    finally:
        delete(disk, other)


def point(name, repetitions):
    """The repetitions of a row. A name "trial-ROW" is the same point, tried
    for WP-1: its repetitions are not those of the row."""
    row = ROWS[name.removeprefix("trial-")]
    done = [x for x in noted() if x[0] == name and x[1] == "rep"]
    tries = len([x for x in noted() if x[0] == name and x[1] == "try"])
    while len(done) < repetitions:
        if tries >= ATTEMPTS:
            print(f"{name}: {tries} starts, {len(done)} repetitions: not hit often enough")
            return 1
        repetition(name, row)
        tries += 1
        done = [x for x in noted() if x[0] == name and x[1] == "rep"]
    print(f"{name}: {len(done)} repetitions")
    return 0


def probe(guest, job="xprobe"):
    disk = disk_copy(guest, "probe")
    try:
        holder = {}
        result = run(guest, f"x-{job}", job, disk, {"TOOL": "none"},
                     flow=None if job == "xprobe" else whole_run(holder))
    finally:
        delete(disk)
    print(f"probe {guest}: {os.path.basename(result.run) if result else 'NOT GOOD'}")
    return 0 if result else 1


def main():
    a = sys.argv[1:]
    if len(a) in (2, 3) and a[0] == "probe":
        guest, work = a[1], lambda: probe(*a[1:])
    elif len(a) == 3 and a[0] in ("before", "control") and a[1] in TOOLS:
        guest, work = TOOLS[a[1]]["guest"], lambda: reference(a[0], a[1], int(a[2]))
    elif len(a) in (2, 3) and a[0] == "point" and a[1].removeprefix("trial-") in ROWS:
        guest = TOOLS[ROWS[a[1].removeprefix("trial-")]["tool"]]["guest"]
        work = lambda: point(a[1], int(a[2]) if len(a) == 3 else 3)
    else:
        rig.fail("usage: 60-power.py probe GUEST [JOB] | before TOOL N | control TOOL N | point ROW [N]")
    guests.check(guest)
    try:
        return work()
    finally:
        guests.check(guest)


if __name__ == "__main__":
    sys.exit(main())
