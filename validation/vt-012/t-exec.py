# VT-012, rows R-1 to R-3: from the output of "kdump -T" of a trace with the
# points c, n, x, and X: for each execution of a program of the display
# manager, the time, the arguments, and the environment; and whether the program
# of the release that follows a program of this task got the same environment.
# usage: t-exec.py FILE
import re
import sys

WANTED = ("session-start", "session-reset", "GiveConsole", "TakeConsole", "Xsetup_0", "Xstartup", "Xreset", "Xsession")
LINE = re.compile(r"\s*(\d+)\s+(\S+)\s+(\d+\.\d+)\s+(CALL|NAMI|ARGS|ENV |RET )\s*(.*)")

records = []
pending = {}
for line in open(sys.argv[1], errors="replace"):
    found = LINE.match(line.rstrip("\n"))
    if not found:
        continue
    pid, comm, when, kind, rest = found.groups()
    kind = kind.strip()
    if kind == "CALL" and rest.startswith("execve("):
        pending[pid] = {"pid": pid, "time": float(when), "path": None, "args": [], "env": []}
        records.append(pending[pid])
    elif pid in pending:
        current = pending[pid]
        if kind == "NAMI" and current["path"] is None:
            current["path"] = rest.strip('"')
        elif kind == "ARGS":
            current["args"].append(rest)
        elif kind == "ENV":
            current["env"].append(rest)
        elif kind == "RET" and rest.startswith("execve"):
            del pending[pid]

wanted = [r for r in records if r["path"] and r["path"].rsplit("/", 1)[-1] in WANTED]
given = {}
for r in wanted:
    name = r["path"].rsplit("/", 1)[-1]
    print(f"=== {r['time']:.3f} process {r['pid']}: {r['path']}")
    print("arguments: " + " ".join(r["args"]))
    print("environment:")
    for entry in sorted(r["env"]):
        print("  " + entry)
    given[name] = set(r["env"])
    for ours, theirs in (("session-start", "GiveConsole"), ("session-reset", "TakeConsole")):
        if name == theirs and ours in given:
            added = sorted(given[theirs] - given[ours])
            removed = sorted(given[ours] - given[theirs])
            print(f"environment of {theirs} against that of {ours}: added {added}, removed {removed}")
print(f"executions of these programs: {len(wanted)}, of all programs: {len(records)}")
