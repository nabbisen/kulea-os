#!/usr/bin/env python3
"""VT-017, Parts 3 to 5: the evidence files of the rows of the session, from the stored runs.

usage: python3 -I -B validation/vt-017/70-evidence.py NAME RUN [RUN ...]

NAME is one of: a1 a2 a34 a5 s7 s5-error s7-package s7-error i1 i2 t1 r1 r1-look s1 s5 b6
v1 v2 v3 m1. The runs are the names of the directories in the
work area (runs/RUN), in the order in which they are to appear. For each run the
evidence holds the files of its results that the test wrote (the log of the test and
the text that the runner printed), without the status files. Nothing of the host is
in them: the guard writes its own file, which stays in the work area.
"""

import os
import re
import sys

sys.dont_write_bytecode = True
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
HERE = "validation/vt-017"
TITLES = {
    "a1": "Row A-1: the accessibility tree of the program, as AT-SPI presents it (the final package)",
    "t1": "Row T-1: the test through AT-SPI, five runs with the final package, each from the recorded state",
    "r1": "Row R-1: start and rest of the program on the display without acceleration",
    "s1": "Row S-1: the search for the sets of unveil(2) and pledge(2)",
    "s5": "Row S-5: the probes of the fixed design",
    "a5": "Row A-5 (trial program): each means of the message of Save with the focus unmoved; confined with the sets of the package, and the last run without confinement",
    "s7": "Row S-7 (trial program, the sets of the package and variants): a service that starts, or starts again, after the second call of pledge(2)",
    "s5-error": "Row S-5, one more variant (trial program): the probe network with the promise error in the set",
    "a2": "Row A-2: the focus through every control by the keyboard with Orca running (the final package)",
    "a34": "Rows A-4 and A-3: the message of Save and the message of the announce call after Clear (the final package)",
    "s7-package": "Row S-7 with the final package: Orca, IBus, and fcitx5 started, or started again, after the second call of pledge(2)",
    "s7-error": "Row S-7, one more variant (trial program): IBus restarted with the promise error in the second set (H-003-05, section 14.5); the first run ended at a fault of the test (it asked xwininfo for the window 0x0)",
    "r1-look": "Row R-1: what the window shows on the display with each renderer, 30 s after the start and after input from the keyboard",
    "v1": "Row V-1: a text size of 200 %, by the font of the interface and by the resolution, while the program runs and before its start (the final package; level 2 with the build of the feature inspect)",
    "v2": "Row V-2: the high contrast theme, while the program runs and before its start (the final package; level 2 with the build of the feature inspect)",
    "v3": "Row V-3: animations switched off, while the program runs and before its start (the final package; level 2 with the build of the feature inspect)",
    "m1": "Row M-1: resident memory, three runs with the final package (Cairo renderer) and three with the trial program and the renderer that GTK chooses",
    "i1": "Row I-1: hiragana and kanji with IBus and anthy (the final package)",
    "i2": "Row I-2: hiragana and kanji with fcitx5 and anthy (the final package)",
    "b6": "Row B-6: the program on Xvfb with a session bus and the accessibility bus that the test starts",
}
# lines that are not kept: the messages of the theme parser, which every run has
DROP = re.compile(r"Theme parser error")


def results(run):
    base = os.path.join(WORK, "runs", run)
    names = sorted((n for n in os.listdir(base) if n.startswith("result-")), key=lambda n: int(n.split("-")[1]))
    out = []
    for n in names:
        with open(os.path.join(base, n), errors="replace") as f:
            text = f.read()
        if text.strip() in ("0", "1", ""):
            continue            # the status file of the job
        if "\0" in text:
            continue            # a binary file (a ktrace record) stays in the work area
        out.append((n, text))
    return out


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in TITLES:
        print(__doc__, file=sys.stderr)
        return 2
    name, runs = sys.argv[1], sys.argv[2:]
    lines = [TITLES[name], ""]
    for run in runs:
        lines.append(f"=== {run}")
        for n, text in results(run):
            lines.append(f"--- {n}")
            for line in text.splitlines():
                if DROP.search(line) or not line.strip():
                    continue
                lines.append("  | " + line.rstrip()[:400])
        lines.append("")
    path = os.path.join(HERE, "evidence", f"row-{name}.txt")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"written: {path} ({len(lines)} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
