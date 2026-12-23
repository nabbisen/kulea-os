#!/usr/bin/env python3
"""VT-012: copies the evidence of the runs of the rows from the work area.

usage: python3 -I -B validation/vt-012/60-evidence.py RUN [RUN ...]

For each RUN (a name of 20-rows.py) the last stored run vt012-s-RUN-N gives the
files that validation/vt-015/40-evidence.py writes, under validation/vt-012/
evidence/ (what the job printed, the log of the host, each file that the job
returned, and the requests to the service of the rig). That file is used
unchanged. No capture of the display is copied unless it is named in CAPTURES:
the captures of the sign-in window show artwork of OpenBSD (KOS-OPS-06,
section 8), and every capture is looked at before it is named.
"""

import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-032"))

# captures that are copied, by their file name in the run
# R-2: the screen after the sign-out of the account signed in automatically;
# R-3: the sign-in window after each of the two abnormal ends (looked at: the
# sign-in window of the profile and the desktop show no artwork of OpenBSD);
# R-4: what the display shows after the end of xenodm(1);
# K-1: the unlock dialog of the locked session, with the wallpaper of Xfce
CAPTURES = ("window-after-second.png", "window-after-first.png", "window-after-xserver.png",
            "window-restarted.png", "window-after-logout.png", "window-again.png",
            "sleep-k1-locked.png", "hib-k1-locked.png")


class Only:
    """SKIP_CAPTURES of the copier: every capture but those of CAPTURES."""

    def __contains__(self, name):
        return name not in CAPTURES


# lines that the rig writes about a pause of the run: not copied; one neutral
# note stands in their place (H-003-06, section 10, item 6)
PAUSE = ("pause detected", "the interval of an unchanged display starts again")
NOTE = "(lines of this log on a pause of the run are not copied)"


def without_pauses(clean):
    def cleaned(data):
        lines, noted = [], False
        for line in clean(data).split("\n"):
            if any(words in line for words in PAUSE):
                if not noted:
                    lines.append(NOTE)
                noted = True
            else:
                lines.append(line)
        return "\n".join(lines)
    return cleaned


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: 60-evidence.py RUN [RUN ...]")
    spec = importlib.util.spec_from_file_location("evidence15", os.path.join(TOP, "vt-015", "40-evidence.py"))
    copier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(copier)
    copier.EVIDENCE = os.path.join(HERE, "evidence")
    copier.SKIP_CAPTURES = Only()
    copier.clean = without_pauses(copier.clean)
    for run in sys.argv[1:]:
        guest = "vt012-k" if run.startswith("k1-") else "vt012-s"
        copier.copy_run(copier.runs_of(guest, run)[-1], run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
