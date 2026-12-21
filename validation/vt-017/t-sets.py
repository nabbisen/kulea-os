"""VT-017, row S-1: the sets of unveil(2) and pledge(2), found by trial.

Runs as the session user, inside the session of vt017-g. usage:

    python3 t-sets.py OUTDIR PROGRAM RENDERER PLACE [ONLY [PROMISES [PATHS]]]

ONLY is both (the default), pledge, or unveil: the search then changes only
the promises or only the paths, and the other call is not made (VT017_ONLY).
PROMISES (one argument, separated by spaces) is the start of the search.

OUTDIR holds the log sets.log; the files of ktrace and the directories of the
tries are in /tmp/vt017-sets (removed at the start)

PROGRAM is the build with the feature trial (the sets and the place are given by
the environment). RENDERER is "default" (what GTK selects) or "cairo"
(GSK_RENDERER=cairo). PLACE is start, init, before, or after.

The search starts from the smallest sets: the promise "stdio" and no path (the
data directory is added by the program). Each try starts the program under
ktrace(1), operates every control through AT-SPI (t-vt017.py, mode operate, as
far as the controls offer actions), and ends when the operation passes. After a
try that does not pass:

* a refusal by pledge(2) ends the program with SIGABRT; ktrace(1) records the
  refusal (the call and the promise that was missing, the line PLDG of
  kdump(1)): that promise is added, with the call that was refused;
* a refusal by unveil(2) is an error ENOENT or EACCES of a call with a path that
  exists: every such path of the try is added with the permissions that its call
  needs (r for open for reading, stat, access, and readlink; w for open for
  writing; c for open with create, mkdir, and unlink; x for execve; rw for the
  connect of a socket). When more than GROUP paths of one try lie in one
  directory, the directory is added instead, and the line says so.

Every addition is a line "ADD" with the operation that failed. The search ends at
the first try that passes, or when a try that does not pass has nothing to add
(then the line "STUCK" says what it saw), or after MAX tries.
"""

import importlib.util
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("t17", os.path.join(HERE, "t-vt017.py"))
t17 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t17)

MAX = 25
GROUP = 6
WORK = "/tmp/vt017-sets"
PROBES = {"access", "faccessat", "stat", "lstat", "fstatat", "readlink", "readlinkat", "statfs", "pathconf"}
LINE = re.compile(r"^\s*(\d+)(?:/\d+)?\s+\S+\s+(CALL|NAMI|RET|PSIG|PLDG)\s+(.*)$")
PATH_CALLS = {"open", "openat", "stat", "lstat", "fstatat", "access", "faccessat", "readlink",
              "readlinkat", "execve", "connect", "mkdir", "mkdirat", "unlink", "unlinkat", "rename",
              "renameat", "statfs", "pathconf", "truncate", "chdir", "utimensat", "fchmodat",
              "symlink", "chmod", "link", "getdents"}


def log(message):
    t17.log(message)


def permissions(call, args):
    """The unveil permissions that a call with a path needs."""
    name = call
    if name in ("open", "openat"):
        perm = "r"
        if "O_WRONLY" in args or "O_RDWR" in args:
            perm = "rw" if "O_RDWR" in args else "w"
        if "O_CREAT" in args:
            perm += "c"
        return perm
    if name == "execve":
        return "x"
    if name == "connect":
        return "rw"
    if name in ("mkdir", "mkdirat", "unlink", "unlinkat", "rename", "renameat", "symlink", "link"):
        return "c"
    if name in ("truncate", "utimensat", "fchmodat", "chmod"):
        return "w"
    return "r"


def parse(kfile):
    """The failed calls with a path, the last call before an abort, and the
    refusals by pledge(2) that ktrace recorded (lines PLDG)."""
    text = subprocess.run(["kdump", "-f", kfile], capture_output=True, text=True).stdout
    text = re.sub(r'\\\n\s*', "", text)
    pending = {}
    last = {}
    failures = []
    aborted = None
    refused = []
    for line in text.splitlines():
        m = LINE.match(line)
        if not m:
            continue
        pid, kind, rest = m.group(1), m.group(2), m.group(3)
        if kind == "CALL":
            name = rest.split("(", 1)[0]
            pending[pid] = [name, rest, []]
            last[pid] = rest
        elif kind == "NAMI":
            if pid in pending:
                pending[pid][2].append(rest.strip().strip('"'))
        elif kind == "RET":
            call = pending.pop(pid, None)
            err = re.search(r"errno (\d+)", rest)
            if call and err and call[0] in PATH_CALLS and call[2]:
                failures.append((call[0], call[1], call[2][-1], int(err.group(1))))
        elif kind == "PSIG" and "SIGABRT" in rest:
            aborted = last.get(pid)
        elif kind == "PLDG":
            # ktrace records the refusal by pledge(2): the call, the promise
            refused.append(rest.strip())
    return failures, aborted, refused


ONLY = "both"
RESULTS = None


def attempt(n, promises, paths, renderer, place, outdir, program):
    kfile = os.path.join(outdir, f"k{n}.out")
    if os.path.exists(kfile):
        os.unlink(kfile)
    t17.PREFIX = ["ktrace", "-di", "-f", kfile]
    env = {"VT017_PLACE": place, "VT017_PROMISES": promises,
           "VT017_PATHS": ",".join(f"{p}:{m}" for p, m in paths)}
    if ONLY != "both":
        env["VT017_ONLY"] = ONLY
    if renderer == "cairo":
        env["GSK_RENDERER"] = "cairo"
    log(f"=== try {n}: promises {promises!r}, {len(paths)} paths, renderer {renderer}, place {place}")
    outcome = "passed"
    try:
        status = t17.operate(os.path.join(outdir, f"try{n}"), program, env)
        if status != 0:
            outcome = f"status {status}"
    except Exception as error:
        outcome = f"{type(error).__name__}: {error}"
    finally:
        t17.stop()
    time.sleep(1)
    returncode = t17.process.returncode if t17.process else None
    return outcome, returncode, kfile


def minimise(n, promises, paths, renderer, place, work, program):
    """Take each addition away once; keep it when the operation then fails."""
    if ONLY != "unveil":
        for promise in [p for p in promises if p != "stdio"]:
            n += 1
            rest = [p for p in promises if p != promise]
            outcome, code, kfile = attempt(n, " ".join(rest), paths, renderer, place, work, program)
            if outcome == "passed":
                promises = rest
                log(f"DROP promise {promise}: the run passes without it (try {n})")
            else:
                failures, aborted, refused = parse(kfile)
                log(f"KEEP promise {promise}: without it the run fails: {outcome}; refused by pledge: {refused}; last call: {aborted}")
    if ONLY != "pledge":
        for item in list(paths):
            n += 1
            rest = [x for x in paths if x != item]
            outcome, code, kfile = attempt(n, " ".join(promises), rest, renderer, place, work, program)
            if outcome == "passed":
                paths = rest
                log(f"DROP path {item[0]} {item[1]}: the run passes without it (try {n})")
            else:
                log(f"KEEP path {item[0]} {item[1]}: without it the run fails: {outcome}")
    return promises, paths, n


def main():
    global ONLY, RESULTS
    if len(sys.argv) not in (5, 6, 7, 8):
        print(__doc__, file=sys.stderr)
        return 2
    outdir, program, renderer, place = sys.argv[1:5]
    if len(sys.argv) > 5:
        ONLY = sys.argv[5]
    os.makedirs(outdir, exist_ok=True)
    RESULTS = outdir
    work = WORK
    subprocess.run(["rm", "-rf", work])
    os.makedirs(work, mode=0o700)
    t17.log_file = open(os.path.join(outdir, "sets.log"), "w")
    t17.SKIP_CHECK = True
    t17.PICTURE = True
    # the reference: the picture of the window of the program that is not confined
    log("=== the reference: the program without confinement")
    env = {"VT017_ONLY": "none"}
    if renderer == "cairo":
        env["GSK_RENDERER"] = "cairo"
    try:
        t17.operate(os.path.join(work, "reference"), program, env)
    finally:
        t17.stop()
    if t17.LAST_PICTURE is None:
        log("STUCK: no reference picture")
        return 1
    t17.REFERENCE = t17.LAST_PICTURE
    log(f"the reference picture: {t17.REFERENCE[0]} x {t17.REFERENCE[1]} pixels")
    promises = sys.argv[6].split() if len(sys.argv) >= 7 else ["stdio"]
    paths = []
    if len(sys.argv) == 8 and sys.argv[7]:
        paths = [tuple(item.rsplit(":", 1)) for item in sys.argv[7].split(",")]
        log(f"the search starts with {len(paths)} paths")
    additions = []
    for n in range(1, MAX + 1):
        outcome, code, kfile = attempt(n, " ".join(promises), paths, renderer, place, work, program)
        log(f"try {n}: {outcome}; exit status of the program {code}")
        if outcome == "passed":
            log(f"the search ended after {n} tries; now every addition is taken away once, and kept only when the run fails without it")
            promises, paths, n = minimise(n, promises, paths, renderer, place, work, program)
            log("FINAL promises: " + " ".join(promises))
            for p, m in paths:
                log(f"FINAL path: {p} {m}")
            log(f"FINAL tries: {n}")
            return 0
        failures, aborted, refused = parse(kfile)
        added = False
        for line in (refused if ONLY != "unveil" else []):
            m = re.search(r'"([a-z_ ]+)"', line)
            if m:
                for promise in m.group(1).split():
                    if promise not in promises:
                        promises.append(promise)
                        log(f"ADD promise {promise}: pledge refused ({line}); last call before the abort: {aborted}")
                        added = True
        # The paths: a call that failed with ENOENT or EACCES on a path that exists
        # was refused by unveil(2). A call that only asks (access, stat, readlink)
        # may be a probe that the program survives: such paths are added only when
        # no other path can be added in this try.
        def enough(path, perm):
            for c, cperm in paths:
                if (path == c or path.startswith(c.rstrip("/") + "/")) and set(perm) <= set(cperm):
                    return True
            return False

        wanted = {}
        for name, call, path, errno in (failures if ONLY != "pledge" else []):
            if errno not in (2, 13) or not path.startswith("/") or not os.path.exists(path):
                continue
            if path == WORK or path.startswith(WORK + "/"):
                continue        # the scratch directories of the test, not of the program
            if enough(path, permissions(name, call)) and os.path.realpath(path) != path:
                path = os.path.realpath(path)      # the path is covered, its link points elsewhere
            entry = wanted.setdefault(path, [set(), call, errno, True])
            entry[0].update(permissions(name, call))
            if name not in PROBES:
                entry[3] = False

        def ancestor(path):
            """The path is a directory above another failing path, or the root:
            an unveil of it would open more than the failing call needs."""
            return path == "/" or any(o != path and o.startswith(path.rstrip("/") + "/") for o in wanted)

        candidates = {p: e for p, e in wanted.items() if not enough(p, e[0]) and not ancestor(p)}
        real = {p: e for p, e in candidates.items() if not e[3]}
        chosen = real if real else candidates
        by_dir = {}
        for path in chosen:
            by_dir.setdefault(os.path.dirname(path), []).append(path)
        for directory, members in sorted(by_dir.items()):
            if len(members) > GROUP:
                perm = "".join(sorted(set("".join("".join(chosen[p][0]) for p in members)), key="rwcx".index))
                paths.append((directory, perm))
                log(f"ADD path {directory} {perm}: grouped, {len(members)} paths of one try, e.g. {chosen[members[0]][1]}")
                added = True
            else:
                for path in members:
                    perm = "".join(sorted(chosen[path][0], key="rwcx".index))
                    paths.append((path, perm))
                    log(f"ADD path {path} {perm}: {chosen[path][1]} -> errno {chosen[path][2]}"
                        f"{' (a probe: nothing else could be added)' if chosen[path][3] else ''}")
                    added = True
        if not added:
            log("STUCK: the try did not pass and nothing could be added")
            seen = []
            for name, call, path, errno in failures:
                if name in ("readlink",) or (name, path, errno) in seen:
                    continue
                seen.append((name, path, errno))
            log(f"failed calls with a path, each once, without readlink ({len(seen)}):")
            for name, path, errno in seen[:80]:
                log(f"  {name} {path} errno {errno}{'' if os.path.exists(path) else ' (the path does not exist)'}")
            log(f"last call before an abort: {aborted}")
            log(f"refusals by pledge(2) that ktrace recorded: {refused}")
            whole = subprocess.run(["kdump", "-f", kfile], capture_output=True, text=True).stdout
            whole = re.sub(r'\\\n\s*', "", whole).splitlines()
            wanted_lines = [" ".join(l.split())[:260] for l in whole
                            if re.search(r"connect|socket|at-spi|dbus|errno (?!2 )[0-9]+", l)]
            with open(os.path.join(RESULTS, "last-kdump-excerpt.txt"), "w") as f:
                f.write("\n".join(wanted_lines[:3000]) + "\n")
            tail = subprocess.run(["kdump", "-f", kfile], capture_output=True, text=True).stdout.splitlines()
            log("the last 40 lines of kdump(1) of the last try:")
            for line in tail[-40:]:
                log("  " + " ".join(line.split())[:200])
            return 1
    log("STOP: the maximum number of tries")
    return 1


if __name__ == "__main__":
    sys.exit(main())
