# VT-012, rows D-3, K-4, and R-1 to R-3: reads the output of kdump(1) of a trace
# with the points c, n, x, and X (and t, p) and prints, for each execution of a
# named program: the time, the path, the arguments, the environment, and, with
# --calls, the promises it took, violations, and the paths it looked up. For a
# program of the display manager it also says whether the program of the release
# that follows a program of this task got the same environment.
#
# usage: t-exec.py [--calls] [--no-environment] FILE NAME...
#
# kdump writes each argument and each environment entry on a line of its own
# that starts with a tab. It breaks a long value or path at 80 columns: the line
# ends with a backslash, and the value goes on after the tab of the next line.
import re
import sys

HEAD = re.compile(r"\s*(\d+) (\S+)\s+(?:(\d+\.\d+)\s+)?(CALL|NAMI|ARGS|ENV|RET|STRU|PLDG|PSIG|GIO)\b ?\s*(.*)")
ENTRY = re.compile(r"\t\[\d+\] = (.*)")
PAIRS = (("session-start", "GiveConsole"), ("session-reset", "TakeConsole"))


def join(first, line):
    """FIRST with the continuation line LINE, without the backslash of a break
    (an odd number of backslashes; vis(3) writes one of the text as two)."""
    if (len(first) - len(first.rstrip("\\"))) % 2:
        first = first[:-1]
    return first + line.lstrip("\t")


options = [a for a in sys.argv[1:] if a.startswith("--")]
arguments = [a for a in sys.argv[1:] if not a.startswith("--")]
path, wanted = arguments[0], arguments[1:]

records = []        # every line of the trace that has a head, with what follows
for line in open(path, errors="replace"):
    line = line.rstrip("\n")
    head = HEAD.match(line)
    if head:
        pid, comm, when, kind, rest = head.groups()
        records.append({"pid": pid, "when": when, "kind": kind, "rest": rest, "entries": []})
    elif records and line.startswith("\t"):
        current = records[-1]
        entry = ENTRY.match(line)
        if current["kind"] in ("ARGS", "ENV"):
            if entry:
                current["entries"].append(entry.group(1))
            elif current["entries"]:
                current["entries"][-1] = join(current["entries"][-1], line)
        else:
            current["rest"] = join(current["rest"], line)

pending, running, programs, executions = {}, {}, [], 0
for r in records:
    pid, kind, rest = r["pid"], r["kind"], r["rest"]
    if kind == "CALL" and rest.startswith("execve("):
        pending[pid] = {"pid": pid, "when": r["when"], "path": None, "args": [], "env": [],
                        "promises": [], "violations": [], "paths": []}
    elif pid in pending:
        program = pending[pid]
        if kind == "NAMI" and program["path"] is None:
            program["path"] = rest.strip('"')
        elif kind == "ARGS":
            program["args"] = [e.strip('"') for e in r["entries"]]
        elif kind == "ENV":
            program["env"] = [e.strip('"') for e in r["entries"]]
        elif kind == "RET" and rest.startswith("execve"):
            if "errno" not in rest:
                executions += 1
                running[pid] = program
                programs.append(program)
            del pending[pid]
    elif pid in running:
        program = running[pid]
        if kind == "STRU" and "promise=" in rest:
            program["promises"].append(rest)
        elif kind in ("PLDG", "PSIG"):
            program["violations"].append(f"{kind} {rest}")
        elif kind == "NAMI":
            program["paths"].append(rest.strip('"'))

shown, given = 0, {}
for program in programs:
    name = (program["path"] or "").rsplit("/", 1)[-1]
    if name not in wanted:
        continue
    shown += 1
    when = f"{program['when']} " if program["when"] else ""
    print(f"=== {when}process {program['pid']}: {program['path']}")
    print("arguments: " + " ".join(repr(a) for a in program["args"]))
    if "--no-environment" not in options:
        print("environment:")
        for entry in sorted(program["env"]):
            print("  " + entry)
    if "--calls" in options:
        for line in program["promises"]:
            print("  " + line)
        for line in program["violations"]:
            print("  " + line)
        print("  paths looked up: " + " ".join(dict.fromkeys(program["paths"])))
    environment = set(program["env"])
    given[name] = environment
    for ours, theirs in PAIRS:
        if name == theirs and ours in given:
            added, removed = sorted(environment - given[ours]), sorted(given[ours] - environment)
            print(f"environment of {theirs} against that of {ours}: added {added}, removed {removed}")
print(f"executions of the named programs: {shown}, of all programs: {executions}")
