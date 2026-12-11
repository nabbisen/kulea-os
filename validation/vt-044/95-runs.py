#!/usr/bin/env python3
"""VT-044, E-5: the runs and measurements of this task.

usage: python3 -I validation/vt-044/95-runs.py [--evidence NAME]

For each run vt044-* of the work area: the guest, the commit of the rig
(runs/RUN/vt044.txt), and the notes of the session. For each measurement of
such a run that 55-extract.py of VT-027 accepted: label, line count, number
of records, time, and the result of the check against the line count and
SHA-256 that the guest reported. The checksum itself stays in the work
area: a measurement is a file that no set holds. For each measurement of a
system (label ...-1): the result of the comparison of VT-027 (70-compare.py,
unchanged) against the reference. For each file of answers: the number of
answers, not the answers.
"""

import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

HERE = "validation/vt-044"
EVIDENCE = HERE + "/evidence"
M = os.path.join(records.WORK, "measurements")
RUNS = os.path.join(records.WORK, "runs")
REFERENCE = os.path.join(records.WORK, "reference", "vt027-a.txt")
OTHER = {
    # measurement: (other start for the relinked files, patch measurements?)
    "vt044-a1-A3-1": ("vt044-a2-A4-1", False),
    "vt044-a2-A4-1": ("vt044-a1-A3-1", False),
    "vt044-b1-B3-1": ("vt027-b2-B2-1", True),
    "vt044-d2-D2-1": ("vt044-a2-A4-1", False),
    "vt044-a4-A5-1": ("vt044-a2-A4-1", False),
    "vt044-b2-B4-1": ("vt044-b1-B3-1", True),
}


def info(path):
    values = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            name, _, value = line.rstrip("\n").partition("\t")
            values[name] = value
    return values


def compare(stem):
    other, patched = OTHER[stem]
    command = [sys.executable, "-I", "validation/vt-027/70-compare.py", f"vt044-runs-{stem}",
               REFERENCE, os.path.join(M, stem + ".txt"), "--other", os.path.join(M, other + ".txt")]
    if patched:
        command += ["--patches"] + sorted(os.path.join(M, f) for f in os.listdir(M)
                                          if f.startswith("vt027-b1-P-") and f.endswith(".txt"))
    done = subprocess.run(command, capture_output=True, text=True)
    summary = [l for l in done.stdout.split("\n") if l.startswith(("Differences:", "Result:"))]
    return f"exit {done.returncode}; " + "; ".join(summary)


def main():
    args = sys.argv[1:]
    evidence = args[1] if args[:1] == ["--evidence"] and len(args) == 2 else None
    records.check_place()
    lines = ["Runs and measurements of VT-044 (E-5)", ""]
    first_of = {}  # SHA-256 reported by the guest -> first label with it
    for run in sorted(d for d in os.listdir(RUNS) if d.startswith("vt044-")):
        meta = {}
        path = os.path.join(RUNS, run, "vt044.txt")
        if os.path.exists(path):
            meta = info(path)
        notes = []
        session = os.path.join(RUNS, run, "session.txt")
        if os.path.exists(session):
            with open(session, encoding="ascii", errors="replace") as f:
                notes = [l.rstrip("\n") for l in f if "\t" in l]
        lines += [f"Run {run}: guest {meta.get('guest', '?')}, rig {meta.get('rig commit', '?')}"]
        lines += [f"  session: {n}" for n in notes]
        accepted = set()
        for name in sorted(os.listdir(M)):
            if not name.startswith(run + "-"):
                continue
            if name.endswith(".info"):
                stem = name[:-len(".info")]
                v = info(os.path.join(M, name))
                accepted.add(v["label"])
                same = first_of.setdefault(v["sha256"], f"{run} {v['label']}")
                lines.append(f"  measurement {v['label']}: {v['lines']} lines, {v['records']} records, "
                             f"{v['notes']} notes, {v['seconds']}; check of 55-extract.py: the line count and "
                             f"the SHA-256 that the guest reported agree with the received lines"
                             + ("" if same == f"{run} {v['label']}" else
                                f"; the same lines as {same}"))
                if re.fullmatch(r".*-[A-Z][0-9]+-1", stem) and stem in OTHER:
                    lines.append(f"    comparison of VT-027: {compare(stem)}")
            elif name.endswith("-answers.txt"):
                stem = name[:-len(".txt")]
                with open(os.path.join(M, name), encoding="ascii") as f:
                    count = sum(1 for _ in f)
                lines.append(f"  answers {stem.rsplit('-', 2)[1]}: {count} answers "
                             f"(stored by 55-answers.py in the work area only)")
        for note in notes:
            label = note.split("\t")[0]
            if re.fullmatch(r"[A-Z][0-9]+-(1|dev)", label) and label not in accepted:
                lines.append(f"  measurement {label}: the session noted it, but 55-extract.py "
                             f"accepted no measurement {label}; the record, section 5, says why")
        lines.append("")
    print("\n".join(lines))
    if evidence:
        records.write_text(f"{EVIDENCE}/{evidence}.txt", lines)


if __name__ == "__main__":
    main()
