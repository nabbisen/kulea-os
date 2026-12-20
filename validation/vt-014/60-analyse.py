#!/usr/bin/env python3
"""VT-014, WP-3 rows W-1 to W-5 and K-1: the peaks of the readings of the runs.

usage: python3 -I -B validation/vt-014/60-analyse.py LABEL [LABEL ...]

For each LABEL of a run of the workload it reads evidence/LABEL-readings.txt (one line
for each moment) and evidence/LABEL-procs.txt (one line for each process and moment), as
`readings.sh` wrote them, and prints:
  - the peaks of the run: the highest data size, stack size, resident size, and number of
    open files of one process (with the program that holds it and the moment), the highest
    number of processes and threads of the account, the peaks of kern.nfiles, kern.nprocs,
    and kern.nthreads, of the memory in use, of the swap in use, and of /tmp;
  - for each program the highest data size and open files of one process of it;
  - when more than one LABEL is given, the lowest and highest value of each peak over the
    runs (the range, RFC 003, section 5.7).
Nothing is written to a file: the output goes to evidence/ through a redirect.
"""

import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
EVIDENCE = os.path.join(HERE, "evidence")


def read_procs(label):
    """-> list of (epoch, pid, program, data kB, stack kB, rss kB, open files, highest descriptor number)"""
    rows = []
    with open(os.path.join(EVIDENCE, f"{label}-procs.txt"), encoding="utf-8") as f:
        for line in f:
            p = line.split()
            if len(p) in (7, 8) and p[0].isdigit():
                rows.append((int(p[0]), int(p[1]), p[2], int(p[3]), int(p[4]), int(p[5]), int(p[6]),
                             int(p[7]) if len(p) == 8 else -1))
    return rows


def read_summary(label):
    """-> list of dict, one for each moment"""
    out = []
    with open(os.path.join(EVIDENCE, f"{label}-readings.txt"), encoding="utf-8") as f:
        for line in f:
            if not re.match(r"^\d{4}-\d\d-\d\dT", line):
                continue
            fields = line.split()
            d = {"iso": fields[0], "epoch": int(fields[1])}
            for item in fields[2:]:
                if "=" in item:
                    k, v = item.split("=", 1)
                    d[k] = v
            m = re.match(r"Real:_(\d+)M/(\d+)M_act/tot_Free:_(\d+)M", d.get("memory", ""))
            if m:
                d["real_act"], d["real_tot"], d["free"] = (int(x) for x in m.groups())
            s = re.search(r"Swap:_(\d+)K/(\d+)M", d.get("memory", ""))
            if s:
                d["swap_used_kB"] = int(s.group(1))
            out.append(d)
    return out


def peaks(label):
    procs = read_procs(label)
    summary = read_summary(label)
    result = {"moments": len(summary), "process lines": len(procs)}

    def best(index, name):
        row = max(procs, key=lambda r: r[index])
        result[name] = (row[index], row[2], row[0])

    best(3, "data size of one process (kB)")
    best(4, "stack size of one process (kB)")
    best(5, "resident size of one process (kB)")
    best(6, "open files of one process")
    best(7, "highest descriptor number of one process")
    # the account's total open files and the number of processes at each moment
    by_moment = {}
    for r in procs:
        by_moment.setdefault(r[0], []).append(r)
    total_files = max(((sum(x[6] for x in rows), t) for t, rows in by_moment.items()))
    result["open files of the account (sum over its processes)"] = (total_files[0], "", total_files[1])
    for key, name in (("procs", "processes of the account"), ("threads", "threads of the account"),
                      ("kern.nfiles", "kern.nfiles"), ("kern.nprocs", "kern.nprocs"),
                      ("kern.nthreads", "kern.nthreads"), ("tmp_kB", "/tmp in use (kB)")):
        values = [(int(d[key]), d["epoch"]) for d in summary if key in d]
        if values:
            v = max(values)
            result[name] = (v[0], "", v[1])
    for key, name in (("real_act", "memory active (MB)"), ("real_tot", "memory total in use (MB)"),
                      ("swap_used_kB", "swap in use (kB)")):
        values = [(d[key], d["epoch"]) for d in summary if key in d]
        if values:
            v = max(values)
            result[name] = (v[0], "", v[1])
    free = [(d["free"], d["epoch"]) for d in summary if "free" in d]
    if free:
        v = min(free)
        result["lowest free memory (MB), a minimum"] = (v[0], "", v[1])
    programs = {}
    for r in procs:
        p = programs.setdefault(r[2], [0, 0, 0, 0])
        p[0] = max(p[0], r[3])
        p[1] = max(p[1], r[6])
        p[2] = max(p[2], r[5])
        p[3] = max(p[3], r[7])
    result["_programs"] = programs
    return result


def main():
    labels = sys.argv[1:]
    if not labels:
        print(__doc__.split("\n")[2])
        return 1
    all_results = []
    for label in labels:
        r = peaks(label)
        all_results.append(r)
        print(f"== {label}: {r['moments']} moments of the readings, {r['process lines']} lines of processes")
        for k, v in r.items():
            if k.startswith("_") or k in ("moments", "process lines"):
                continue
            where = f" ({v[1]}, epoch {v[2]})" if v[1] else f" (epoch {v[2]})"
            print(f"  {k}: {v[0]}{where}")
        print("  highest values of one process, by program (the programs with a data size of 50,000 kB or more or 50 open files or more):")
        for name, (d, f, rss, fd) in sorted(r["_programs"].items(), key=lambda x: -x[1][0]):
            if d >= 50000 or f >= 50:
                print(f"    {name}: data {d} kB, open files {f}, highest descriptor {fd}, resident {rss} kB")
    if len(labels) > 1:
        print(f"== range over the {len(labels)} runs ({', '.join(labels)})")
        for k in all_results[0]:
            if k.startswith("_") or k in ("moments", "process lines"):
                continue
            values = [r[k][0] for r in all_results if k in r]
            print(f"  {k}: lowest {min(values)}, highest {max(values)} ({len(values)} runs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
