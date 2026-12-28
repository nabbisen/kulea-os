#!/usr/bin/env python3
"""VT-010, rows I-1 to I-6 (H-005-04).

usage: python3 -I -B validation/vt-010/50-rows.py CASE...

Each case is one run of job-row.sh in vt010-s from its recorded state, with a
medium of 40-media.py as the second disk and with "snapshot": nothing of a run
stays. A case that has a good result is skipped (--again runs it again); the
results are in results.txt of the state of the task.

The cases that install the working set need the file framework.txt of the
state of the task: "ibus", "fcitx", or "both" (the input method of the working
set).
"""

import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

guest7 = common.load("guest007", os.path.join(common.TOP, "vt-007", "20-guest.py"))
closure = common.load("closure010", os.path.join(HERE, "30-closure.py"))

GUEST = "vt010-s"
MEDIUM = "/mnt/medium"                  # where job-row.sh mounts the medium
OFFICIAL = f"{MEDIUM}/official/"
BOTH = f"{OFFICIAL}:{MEDIUM}/kulea/"
ADD = "pkg_add -I -x"
UPDATE = "pkg_add -u -I -x"
SERVICE_URL = "http://10.0.2.100/pub/OpenBSD"
CHANGED_URL = "http://10.0.2.100/vt-010/changed-official"
CHANGED = os.path.join(rig.WORK, "served", "vt-010", "changed-official")
CHANGED_FILES = {"quirks-7.228.tgz": "packages-stable", "updatedb-0p0.tgz": "packages",
                 "xz-5.8.5.tgz": "packages-stable"}
# the unchanged file of the package that the medium "official" holds changed
REFERENCE = os.path.join(rig.WORK, "served/pub/OpenBSD/8.0/packages-stable/amd64/xz-5.8.5.tgz")
TESTS = "kulea-test-daemon kulea-test-same kulea-test-config"


def working_set():
    """The names that the installation of the working set asks for."""
    path = os.path.join(common.WORK, "framework.txt")
    if not os.path.isfile(path):
        rig.fail("framework.txt: the input method of the working set is not set")
    chosen = common.read(path).decode("ascii").strip()
    sets, _ = closure.read_names()
    names = sets["P"]
    for kind in ("ibus", "fcitx"):
        if chosen in (kind, "both"):
            names = names + sets[f"I-{kind}"]
    names = names + sets["A"] + sets["L"]
    return " ".join(closure.split(n)[0] for n in names) + " " + TESTS


def add(path, names):
    return f"PKG_PATH={path} {ADD} {names}"


def install(how="request"):
    return f"{how} install '{add(BOTH, working_set())}'\n"


def single(name, names, path=BOTH, how="request"):
    return f"{how} {name} '{add(path, names)}'\n"


def direct(name, file, path=None, how="request"):
    before = f"PKG_PATH={path} " if path else ""
    return f"{how} {name} '{before}{ADD} {MEDIUM}/kulea/{file}'\n"


def http_changed():
    """The control of i3-official: the same three files, with the same byte of
    xz changed, from the service of the rig."""
    return ("link up || end_run 1\n"
            "sleep 10\n"
            f"request add '{add(f'{CHANGED_URL}/', 'xz')}'\n")


def update(how="net_inv"):
    """Row I-6: after the installation, with the service reachable. The
    measurements around the installation are left out of the archive: with
    them it exceeds the size that the rig takes; row I-1 holds them."""
    return (install() + 'rm -f "$O/install-a.measure" "$O/install-b.measure"\n'
            "link up || end_run 1\n"
            f"echo {SERVICE_URL} >/etc/installurl\n"
            "sleep 10\n"
            "off\n"                    # the medium is not needed for the update
            "measure update-a\n"
            f"{how} update '{UPDATE}'\n"
            "measure update-b\n"
            "installed update-after\n"
            "on\n")


def roomy():
    """Row I-6 with space for an update: the /usr/local of the automatic
    layout is full after the installation, so that in this run, which keeps
    nothing, the partition of /home takes its place."""
    return ("room=$(df /home | awk 'NR == 2 {print $1}')\n"
            "opts=$(awk '$2 == \"/usr/local\" {print $4}' /etc/fstab)\n"
            'cp -Rp /usr/local/. /home/ && umount /home && umount /usr/local &&\n'
            '    mount -o "$opts" "$room" /usr/local || end_run 1\n'
            '{ mount | grep " on /usr/local "; df -k /usr/local; } >"$O/room.txt"\n'
            + update())


DAEMON = "kulea-test-daemon-0.1.0.tgz"
SAME = "kulea-test-same-0.1.0.tgz"
# case: (medium, the steps, console: the key of a text console or None)
CASES = {
    "i1-mixture": ("mixture", install),
    "i1": ("base", install),
    "i1-console": ("base", lambda: install("at_console")),
    "i2-libffi": ("no-libffi", install),
    "i2-quirks": ("no-quirks", install),
    "i2-quirks-console": ("no-quirks", lambda: install("at_console")),
    "i2-updatedb": ("no-updatedb", lambda: single("add", "xz", OFFICIAL)),
    "i3-set-changed": ("changed", install),
    "i3-set-unsigned": ("unsigned", install),
    "i3-set-key00": ("key00", install),
    "i3-set-official": ("official", lambda: install() + "compare install\n"),
    "i3-changed": ("changed", lambda: single("add", "kulea-test-daemon")),
    "i3-unsigned": ("unsigned", lambda: single("add", "kulea-test-daemon")),
    "i3-key00": ("key00", lambda: single("add", "kulea-test-daemon")),
    "i3-official": ("official", lambda: single("add", "xz", OFFICIAL) + "compare add\n"),
    "i3-official-http": ("base", http_changed),
    "i4-same": ("base", lambda: direct("add", SAME)),
    "i4-same-console": ("base", lambda: direct("add", SAME, how="at_console")),
    "i4-daemon": ("base", lambda: direct("add", DAEMON)),
    "i4-daemon-path": ("base", lambda: direct("add", DAEMON, OFFICIAL)),
    "i4-daemon-path-console": ("base", lambda: direct("add", DAEMON, OFFICIAL, "at_console")),
    "i4-unsigned": ("unsigned", lambda: direct("add", DAEMON, OFFICIAL)),
    "i4-changed": ("changed", lambda: direct("add", DAEMON, OFFICIAL)),
    "i5-two": ("two-xz", lambda: single("add", "xz", OFFICIAL)),
    "i5-two-console": ("two-xz", lambda: single("add", "xz", OFFICIAL, "at_console")),
    "i5-release": ("release-xz", lambda: single("add", "xz", OFFICIAL)),
    "i5-release-console": ("release-xz", lambda: single("add", "xz", OFFICIAL, "at_console")),
    "i6": ("base", update),
    "i6-release": ("release", update),
    "i6-release-room": ("release", roomy),
    "i6-console": ("base", lambda: update("console_inv")),
}


def serve_changed():
    """Copies of three files of the local copy, one byte of xz changed as the
    operation "flip" of job-medium.sh changes it. The local copy is read."""
    os.makedirs(CHANGED, exist_ok=True)
    for name, where in CHANGED_FILES.items():
        data = bytearray(common.read(os.path.join(rig.WORK, "served/pub/OpenBSD/8.0", where,
                                                  "amd64", name)))
        if name.startswith("xz-"):
            data[len(data) // 2] ^= 1
        with open(os.path.join(CHANGED, name), "wb") as f:
            f.write(data)
    with open(os.path.join(CHANGED, "index.html"), "w", encoding="ascii") as f:
        f.write("<html><body><pre>\n"
                + "".join(f'<a href="{n}">{n}</a>\n' for n in CHANGED_FILES)
                + "</pre></body></html>\n")


def set_link(up):
    def action(context):
        # the monitor command of QEMU: rig.Guest.command takes no argument "name"
        line = f"set_link net {'on' if up else 'off'}"
        answer = context.guest.command("human-monitor-command", **{"command-line": line})
        if answer:
            raise rig.RigError(f"{line}: {answer.strip()}")
        context.guest.log(line)
    return action


def run(case):
    medium, steps = CASES[case]
    image = os.path.abspath(os.path.join(common.WORK, "media", medium + ".qcow2"))
    if not os.path.isfile(image):
        rig.fail(f"no medium {medium}: run 40-media.py {medium}")
    second = os.path.join(common.GUESTS, GUEST + "-second.qcow2")
    if os.path.lexists(second):
        os.unlink(second)
    os.symlink(image, second)
    actions = {"nonet": set_link(False), "netup": set_link(True)}
    actions["console-*"] = common.console("root", common.ROOT_PASSWORD, None)
    if case == "i3-official-http":
        serve_changed()
    extra = [("case.sh", steps().encode("ascii"))]
    if "compare " in steps():
        extra.append(("reference.tgz", common.read(REFERENCE)))
    guest7.check(GUEST)
    try:
        result = common.run_job(GUEST, case, "row", actions=actions, limit=5400,
                                options=["snapshot", "second-disk"],
                                extra=extra)
    finally:
        os.unlink(second)
    guest7.check(GUEST)
    good = result is not None and result.status == 0 and not result.problems
    if result is not None and b"/tmp/job." in result.serial():
        good = False                    # an error of the shell of the job
    os.makedirs(common.WORK, mode=0o700, exist_ok=True)
    with open(os.path.join(common.WORK, "results.txt"), "a", encoding="utf-8") as f:
        f.write(f"{case}\t{os.path.basename(result.run) if result else '-'}\t"
                f"{'good' if good else 'not good'}\n")
    print(f"{case}: {'good' if good else 'not good'}", flush=True)
    return good


def done(case):
    path = os.path.join(common.WORK, "results.txt")
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8") as f:
        return any(line.split("\t")[0] == case and line.rstrip("\n").endswith("\tgood")
                   for line in f)


def main():
    a = sys.argv[1:]
    again = "--again" in a
    a = [x for x in a if x != "--again"]
    if not a or any(x not in CASES for x in a):
        rig.fail("usage: 50-rows.py [--again] " + " ".join(CASES))
    for case in a:
        if done(case) and not again:
            print(f"{case}: has a result")
            continue
        if not run(case):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
