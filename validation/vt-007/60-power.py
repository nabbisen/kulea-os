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
         and the tool had not gone on to what the row names as "passed". Else
         it is run again, at most ATTEMPTS times in all for the row. A
         repetition is also discarded for a cause of the rig.
v1       the row V-1 for one of its two packages, "vlc" or "firefox".
make xk6 the state from which XK-6 starts, made once from vt007-du and kept.
xr3      the row XR-3: the start of a repetition of XK-2 that did not end
         without an input, with the three steps of the Handoff at its prompt.
xr2      the row XR-2: "base" on the state that XR-3 leaves, "xk6" on the state
         of XK-6 after its start.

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
RIG_ATTEMPTS = 30    # the same with those discarded for a cause of the rig
# what a verdict begins with when the point itself was not hit
MISSED = ("not hit: the tool had gone on", "not hit: the event was not seen")

# TOOL: the guest, the command, the further options of the guest, and whether
# there is a second means of repair (H-005-02, section 5, design item 6)
TOOLS = {
    "syspatch": dict(guest="vt007-s", cmd="syspatch", options=[], second=True),
    "pkg-add": dict(guest="vt007-d", cmd="pkg_add -u -I -x", options=[], second=True),
    # vlc: the package of vt007-du with the most entries in its list (466)
    # that no other package needs (job-xprobe.sh)
    "pkg-delete": dict(guest="vt007-du", cmd="pkg_delete -I -v vlc", options=[], second=True),
    # the update with every file system that it writes to mounted "sync" (/tmp
    # beside them, where a tool can put temporary files)
    "pkg-add-sync": dict(guest="vt007-d", cmd="pkg_add -u -I -x", options=[], second=True,
                         kind="pkg_add", mount="/ /var /usr/local /tmp"),
    # the reinstallation of XK-6, from the state that "make xk6" leaves
    "pkg-add-x": dict(guest="vt007-du", cmd="pkg_add -I -x vlc", options=[], second=True,
                      kind="pkg_add", made="xk6"),
    # the second means of repair as the command that XR-1 interrupts
    "pkg-check": dict(guest="vt007-d", cmd="pkg_check -f -I", options=[], second=True,
                      kind="pkg_add", made="xr-base"),
    "fw-update": dict(guest="vt007-s", cmd=f"fw_update -p {FWURL}", options=["nested"],
                      second=False),
}

# the package of XK-6 and nine packages that no other package needs, as
# pkg_delete(1) confirms when it removes them
XK6_NAMES = ("vlc libdvbpsi libebml libidn libmatroska libnfs libsmb2 libsoxr "
             "libupnp lua-5.2.4p3")

XK6_OTHERS = (r"/(libdvbpsi|libebml|libidn|libmatroska|libnfs|libsmb2|libsoxr|libupnp|lua)"
              r"-[^/]*\.tgz$")

# ROW: the tool, the event, the delay after it in seconds, and what shows that
# the tool had gone past the point ("passed": the next thing that the tool
# does that the rig observes). An event is ("request", pattern of the path that
# the service of the rig received, number of the occurrence), ("output",
# pattern of what the tool has written), or ("end", None): the tool has ended.
# The delays were placed from the times of the control runs, and are fixed here
# before the first repetition of a row.
# never seen: for a point after the command has ended nothing that the tool
# does can show that it had gone further
NEVER = ("output", r"(?!)")
ROWS = {
    # the first package that is replaced is quirks; the tool asks for its file
    # a second time when it installs it, then for xz
    "XK-1": dict(tool="pkg-add", delay=0.0,
                 event=("request", r"/quirks-7\.228\.tgz$", 2),
                 passed=("request", r"/xz-")),
    # the middle package: firefox-esr, the 27th of the 73 that are replaced in
    # the control runs, the largest; the tool asks for its file a second time
    # when it installs it, and for the next one 2.1 s later
    "XK-2": dict(tool="pkg-add", delay=1.2,
                 event=("request", r"/firefox-esr-153\.9\.0\.tgz$", 2),
                 passed=("request", r"/garcon-")),
    # between the middle package and the next one: the request for the next
    "XK-3": dict(tool="pkg-add", delay=0.0,
                 event=("request", r"/garcon-"),
                 passed=("request", r"/libunbound-")),
    # after the last package, the tool works on the font cache
    "XK-4": dict(tool="pkg-add", delay=0.0,
                 event=("output", r"Updating font cache"),
                 passed=("output", r"font cache: ok")),
    # within 1 s after the command has ended
    "XK-5": dict(tool="pkg-add", delay=0.0, event=("end", None), passed=NEVER),
    # within 1 s after sync(8), run when the command has ended, has ended
    "XK-8": dict(tool="pkg-add", delay=0.0, event=("end", None), passed=NEVER,
                 after="sync"),
    # 60 s after the command has ended, with nothing run in between
    "XK-9": dict(tool="pkg-add", delay=60.0, event=("end", None), passed=NEVER,
                 hold=True),
    # the second package of the set: pkg_add installs the nine others first, in
    # an order that differs from run to run, asks for each archive when it
    # installs it, and writes its files 20 to 150 ms later. The event is the
    # second request for one of the nine, whichever it is; point.txt names it
    "XK-6": dict(tool="pkg-add-x", delay=0.03,
                 event=("request", XK6_OTHERS, 2), passed=("request", XK6_OTHERS, 3)),
    # the only line of pkg_delete -v comes before its files are removed; the
    # tool ends 0.3 to 0.4 s later in the control runs. In a trial with no
    # delay no file had been removed yet
    "XK-7": dict(tool="pkg-delete", delay=0.1,
                 event=("output", r"Deleting vlc-3\.0\.24"),
                 passed=("end", None)),
    # XR-1: the second means of repair, on the state of XR-3, with the power
    # removed about 6 s into a run that lasted 16 s in the control run; the
    # line of the event came 1.0 s after its start. The state and the means of
    # repair afterwards are those of the package update
    "XR-1": dict(tool="pkg-check", repair="pkg-add", delay=5.0,
                 event=("output", r"xfce4-settings-4\.20\.5 is missing dependencies"),
                 passed=("end", None)),
    # the request for the package of the firmware; its files are written 1 s
    # later, and the run ends
    "XF-1": dict(tool="fw-update", delay=0.0,
                 event=("request", r"/vmm-firmware-[^/]*\.tgz$"),
                 passed=("output", r"; update")),
    # within 1 s after the command has ended
    "XF-3": dict(tool="fw-update", delay=0.0, event=("end", None), passed=NEVER),
    # the files of the firmware package were written 1.01 to 1.03 s after the
    # line in both control runs
    "XF-2": dict(tool="fw-update", delay=1.02,
                 event=("output", r" add vmm"),
                 passed=("output", r"; update")),
}


# the points of XK-2 and XK-4 with the mount (H-005-02, rows XS-1 and XS-2)
ROWS["XS-1"] = dict(ROWS["XK-2"], tool="pkg-add-sync")
ROWS["XS-2"] = dict(ROWS["XK-4"], tool="pkg-add-sync")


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
        wait_for(context, watch, lambda: watch.began is not None, LIMIT)
        rig.CLOCK.poll(context.guest)
        since = rig.CLOCK.now()
        wait_for(context, watch, lambda: watch.ended is not None, LIMIT)
        rig.CLOCK.poll(context.guest)
        holder["duration"] = rig.CLOCK.now() - since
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
            # a long delay is slept in longer steps
            step = 0.002 if end - time.monotonic() < 2 else 1.0
            time.sleep(max(0.0, min(step, end - time.monotonic())))
            watch.poll()
            if step == 1.0:
                rig.CLOCK.poll(g)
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


def made(label):
    """The disk that "make LABEL" left."""
    found = [x for x in noted() if x[0] == "made" and x[1] == label]
    if label == "xr-base":          # left by the run of XR-3
        found = [["made", label, x[2]] for x in noted() if x[0] == "XR-3" and x[1] == "base"]
    if not found or not os.path.exists(found[-1][2]):
        rig.fail(f"{label}: not made")
    return found[-1][2]


def start_disk(spec, label):
    """A copy of the state from which the command of a tool starts."""
    if "made" in spec:
        return second_copy(made(spec["made"]), spec["guest"], label)
    return disk_copy(spec["guest"], label)


def kind_of(tool):
    """The name of the tool as the jobs know it."""
    return TOOLS[tool].get("kind", tool.replace("-", "_"))


def make_xk6():
    """The state of XK-6, made once from vt007-du and kept in the work area."""
    if any(x[0] == "made" and x[1] == "xk6" and os.path.exists(x[2]) for x in noted()):
        print("make xk6: done already")
        return 0
    disk = disk_copy("vt007-du", "made-xk6")
    result = run("vt007-du", "x-made-xk6", "xmake", disk, {"NAMES": XK6_NAMES})
    if result is None:
        delete(disk)
        print("make xk6: NOT GOOD")
        return 1
    note("made", "xk6", disk, os.path.basename(result.run))
    print("make xk6: good")
    return 0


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


def state_run(tool, label, disk, means, patch="", mount=False):
    spec = TOOLS[tool]
    param = {"TOOL": kind_of(tool), "MEANS": means, "CMD": spec["cmd"], "PATCH": patch,
             # a means of repair runs with the mount of its tool; a state after a
             # removal of power is taken without it
             "MOUNT": spec.get("mount", "") if means or mount else ""}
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
    disk = start_disk(spec, kind)
    try:
        if kind == "before":
            result = state_run(tool, f"x-before-{tool}", disk, 0, mount=True)
        else:
            param = {"TOOL": kind_of(tool), "CMD": spec["cmd"], "CONTROL": "yes",
                     "MOUNT": spec.get("mount", "")}
            holder = {}
            result = run(spec["guest"], f"x-control-{tool}", "xrun", disk, param,
                         spec["options"], whole_run(holder))
            if result:                  # without the pauses of the heat guard
                note("duration", os.path.basename(result.run), f"{holder['duration']:.1f}")
    finally:
        delete(disk)
    note(key, os.path.basename(result.run) if result else "-", "good" if result else "not good")
    print(f"{key}: {'good' if result else 'NOT GOOD'}")
    return 0 if result else 1


def one_try(name, row):
    """One start of the tool with the removal of power. Return the disk, the
    directory of the run, and the verdict ("hit" or why not)."""
    spec = TOOLS[row["tool"]]
    disk = start_disk(spec, name)
    param = {"TOOL": kind_of(row["tool"]), "CMD": spec["cmd"], "CONTROL": "no",
             "AFTER": row.get("after", ""), "HOLD": "yes" if row.get("hold") else "no",
             "MOUNT": spec.get("mount", "")}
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
            command = spec["cmd"] + (", then sync" if row.get("after") == "sync" else "")
            f.write(f"command: {command}\nevent: {row['event']}\ndelay: {row['delay']} s\n"
                    f"last request: {watch.requests[-1] if watch.requests else 'none'}\n"
                    f"the output of the tool ends with:\n{watch.written[-600:]}\n")
    return disk, os.path.basename(holder.get("run", "-")), verdict


def repetition(name, row):
    """Carry out one repetition. Return True when the point was hit and the
    states were taken; None when the point was not hit."""
    tool = row.get("repair", row["tool"])
    spec = TOOLS[tool]
    disk, cut, verdict = one_try(name, row)
    other = None
    try:
        note(name, "try", cut, verdict)
        print(f"{name}: {cut}: {verdict}")
        if verdict != "hit":
            return None
        # for XR-3: the disk as the removal left it, until one repetition of
        # XK-2 has a start that does not end without an input
        kept = None
        if name == "XK-2" and not any(x[0] == "XR-3" for x in noted()):
            kept = second_copy(disk, spec["guest"], "xr3")
        after = state_run(tool, f"x-{name}-state", disk, 0)
        if after is None:
            # clause a: the guest does not start, or the state cannot be taken;
            # the run is kept and looked at
            if kept:
                note("XR-3", "disk", kept, cut)
            note(name, "rep", cut, "-", "-", "-", "no state after the start")
            return True
        delete(kept)
        if name == "XK-6" and not any(x[0] == "XR-2" and x[1] == "disk6" for x in noted()):
            note("XR-2", "disk6", second_copy(disk, spec["guest"], "xr2-xk6"), cut)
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
    while len(done) < repetitions:
        tries = [x[3] for x in noted() if x[0] == name and x[1] == "try"]
        missed = sum(1 for v in tries if v == "hit" or v.startswith(MISSED))
        if missed >= ATTEMPTS or len(tries) >= RIG_ATTEMPTS:
            print(f"{name}: {len(done)} repetitions: not hit often enough")
            return 1
        repetition(name, row)
        done = [x for x in noted() if x[0] == name and x[1] == "rep"]
    print(f"{name}: {len(done)} repetitions")
    return 0


def at_the_prompt(guest):
    """The three steps of XR-3 at the prompt of the failed check: a shell,
    fsck -y, and a restart. The output of fsck goes to the serial port, from
    where the rig reads it; nothing else is run."""
    guest.wait_still(60, 900, "the prompt of the failed check")
    guest.capture("xr3-prompt.png")
    guest.type("\n")
    guest.wait_still(5, 120, "the shell")
    guest.type("fsck -y >/dev/cua00 2>&1; echo XR3-fsck-status $? >/dev/cua00\n")
    rig.wait_serial_match(guest, 0, r"XR3-fsck-status [0-9]+", 900)
    guest.wait_still(5, 120, "the shell after fsck")
    guest.capture("xr3-after-fsck.png")
    guest.type("reboot\n")


def xr3():
    """XR-3, and the states that XR-1 and XR-2 take over."""
    if any(x[0] == "XR-3" and x[1] == "rep" for x in noted()):
        print("XR-3: done already")
        return 0
    kept = [x for x in noted() if x[0] == "XR-3" and x[1] == "disk"]
    if not kept:
        print("XR-3: no repetition of XK-2 has a start that did not end")
        return 1
    spec = TOOLS["pkg-add"]
    disk = second_copy(kept[-1][2], spec["guest"], "xr3-run")
    wait_for_signal = flows.Context.signal
    prompted = []

    def signal(context, what, timeout):
        if what == "start-complete" and not prompted:
            prompted.append(True)
            at_the_prompt(context.guest)
        return wait_for_signal(context, what, timeout)

    other = base = None
    flows.Context.signal = signal
    try:
        after = state_run("pkg-add", "x-XR-3-state", disk, 0)
    finally:
        flows.Context.signal = wait_for_signal
    try:
        if after is None:
            print("XR-3: no state after the restart: look at the run")
            return 1
        # the state of XR-3 after its start: kept for XR-1 and XR-2
        base = second_copy(disk, spec["guest"], "xr-base")
        other = second_copy(disk, spec["guest"], "xr3-means2")
        first = state_run("pkg-add", "x-XR-3-means1", disk, 1)
        second = state_run("pkg-add", "x-XR-3-means2", other, 2)
        note("XR-3", "base", base)
        note("XR-3", "rep", kept[-1][3], os.path.basename(after.run),
             os.path.basename(first.run) if first else "-",
             os.path.basename(second.run) if second else "-",
             "good" if first and second else "a means without a state")
        delete(kept[-1][2])
        print("XR-3: done")
        return 0
    finally:
        delete(disk, other)


def xr2(which):
    """XR-2 on the state that XR-3 leaves ("base", which XR-1 uses too), or on
    the state of XK-6 after its start ("xk6")."""
    if which == "base":
        base = [x[2] for x in noted() if x[0] == "XR-3" and x[1] == "base"]
        spec = TOOLS["pkg-add"]
    else:
        base = [x[2] for x in noted() if x[0] == "XR-2" and x[1] == "disk6"]
        spec = TOOLS["pkg-add-x"]
    if not base:
        print(f"XR-2: no state {which}")
        return 1
    disk = second_copy(base[-1], spec["guest"], "xr2")
    try:
        result = run(spec["guest"], "x-XR-2", "xr2", disk, {"TOOL": "pkg_add"})
    finally:
        delete(disk)
    note("XR-2", "rep", which, os.path.basename(result.run) if result else "-",
         "good" if result else "not good")
    print(f"XR-2 {which}: {'good' if result else 'NOT GOOD'}")
    return 0 if result else 1


# the package of each run of V-1, and the one that is removed for it first
V1 = {"vlc": dict(package="vlc", remove=""),
      "firefox": dict(package="firefox-esr", remove="firefox-esr")}


def v1(which):
    """V-1: the preview modes of pkg_add, on the state of XK-6 for vlc, and on
    a copy of vt007-du for the other package, of more than 50 MB."""
    spec = TOOLS["pkg-add-x" if which == "vlc" else "pkg-delete"]
    disk = start_disk(spec, "v1")
    param = {"TOOL": "pkg_add", "PKG": V1[which]["package"], "REMOVE": V1[which]["remove"]}
    try:
        result = run(spec["guest"], "x-V-1", "v1", disk, param)
    finally:
        delete(disk)
    note("V-1", "rep", which, os.path.basename(result.run) if result else "-",
         "good" if result else "not good")
    print(f"V-1 {which}: {'good' if result else 'NOT GOOD'}")
    return 0 if result else 1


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
    elif a == ["xr3"]:
        guest, work = TOOLS["pkg-add"]["guest"], xr3
    elif a in (["xr2", "base"], ["xr2", "xk6"]):
        guest = TOOLS["pkg-add" if a[1] == "base" else "pkg-add-x"]["guest"]
        work = lambda: xr2(a[1])
    elif a in (["v1", "vlc"], ["v1", "firefox"]):
        guest, work = "vt007-du", lambda: v1(a[1])
    elif a == ["make", "xk6"]:
        guest, work = TOOLS["pkg-add-x"]["guest"], make_xk6
    else:
        rig.fail("usage: 60-power.py probe GUEST [JOB] | before TOOL N | control TOOL N"
                 " | point ROW [N] | make xk6 | xr3 | xr2 base|xk6 | v1 vlc|firefox")
    guests.check(guest)
    try:
        return work()
    finally:
        guests.check(guest)


if __name__ == "__main__":
    sys.exit(main())
