#!/usr/bin/env python3
"""VT-017: one run of the session guest vt017-g for a row.

usage: python3 -I -B validation/vt-017/60-rows.py vt017-g RUN [LABEL]

A run starts the guest with "snapshot" from its recorded disk state, signs in
as the test account (the sign-in screen is typed by the rig, as in VT-015), and
runs one test of the session (t-vt017.py) as the session user. The disk state is
compared before and after: it must not change. The run is NAME-LABEL-N in the
work area (runs/). RUNS says what each run does.
"""

import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-032"))
sys.path.insert(0, os.path.join(TOP, "vt-015"))
import flows  # noqa: E402  (procedure file of VT-015, imported unchanged)
import rig  # noqa: E402  (procedure file of the rig, imported unchanged)

TRIAL = os.path.join(rig.WORK, "vt017-proto-trial")      # made by 25-dev.py trial


def load_guest_module():
    spec = importlib.util.spec_from_file_location("guest17", os.path.join(HERE, "10-guest.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(path):
    with open(path, "rb") as f:
        return f.read()


def flow_session(c):
    """The sign-in screen is captured, the account signs in, and the test goes
    on inside the session."""
    g = c.guest
    c.wait("login-shown", 600)
    g.wait_still(10, 300, "login window of xenodm")
    c.sign_in()
    c.ack("login-shown")
    c.signal("signed-in tester", 300)


def flow_nosign(c):
    """Row B-6: no sign-in. The guest stays at the sign-in screen; the job runs
    the test as tester with su(1)."""
    c.guest.wait_still(10, 300, "login window of xenodm")


# run: (mode of the test, program, environment of the program, limit of the test)
RUNS = {
    "explore": ("explore", "trial", "VT017_ONLY=none", 600),
    # exploratory runs of the tests with the program unconfined (no row)
    "tree-x": ("tree", "trial", "VT017_ONLY=none", 600),
    "operate-x": ("operate", "trial", "VT017_ONLY=none", 600),
    # R-1: PENV carries the renderer
    "rest-default": ("rest", "trial", "VT017_ONLY=none G_MESSAGES_DEBUG=all GSK_DEBUG=renderer", 1500),
    "rest-cairo": ("rest", "trial", "VT017_ONLY=none G_MESSAGES_DEBUG=all GSK_DEBUG=renderer GSK_RENDERER=cairo", 1500),
    # B-6: Xvfb and the buses, with no sign-in (job-b6.sh)
    "b6": ("b6", "trial", "VT017_ONLY=none", 600),
    # S-5: the probes, with the package (PROGRAM package, and trial for the variants)
    "probes": ("probes", "trial", "VT017_ONLY=none", 900),
    # the rows with the final package (/usr/local/bin/vt017-proto)
    "tree-p": ("tree", "package", "", 600),
    "operate-p": ("operate", "package", "", 600),
    "rest-cairo-p": ("rest", "package", "G_MESSAGES_DEBUG=all GSK_DEBUG=renderer", 1500),
    "probes-p": ("probes", "package", "", 900),
    "b6-p": ("b6", "package", "", 600),
    "b6-p-env": ("b6", "package", "B6_ENV", 600),
    # A-2 to A-4 and S-2: Orca (exploratory form first)
    "orca-x": ("orca", "trial", "VT017_ONLY=none GSK_RENDERER=cairo", 900),
    # I-1, I-2 and S-3, S-4: the input methods (exploratory form first)
    "im-ibus-x": ("im", "trial", "VT017_ONLY=none GSK_RENDERER=cairo VT017_IM=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config", 900),
    "im-ibus-trace": ("im", "trial", "VT017_ONLY=none GSK_RENDERER=cairo VT017_IM=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_TRACE=1", 900),
    "im-fcitx-x": ("im", "trial", "VT017_ONLY=none GSK_RENDERER=cairo VT017_IM=fcitx GTK_IM_MODULE=fcitx XMODIFIERS=@im=fcitx XDG_CONFIG_HOME=/home/tester/.config", 900),
    "imdiag": ("imdiag", "trial", "VT017_ONLY=none", 300),
    "orcadiag": ("orcadiag", "trial", "VT017_ONLY=none", 300),
    "diag": ("diag", "trial", "VT017_ONLY=none", 300),
    # S-1: the search for the sets; env = renderer and place
    "sets-default": ("sets", "trial", "default start", 3000),
    "sets-cairo": ("sets", "trial", "cairo start", 3000),
    # the promises alone, from the promises found so far (unveil is not called)
    "pledge-default": ("sets", "trial", "default start pledge stdio rpath wpath cpath inet unix prot_exec", 1200),
    "pledge-cairo": ("sets", "trial", "cairo start pledge stdio rpath wpath cpath inet unix prot_exec", 1200),
    # the paths alone (pledge is not called)
    # the paths alone, from the paths that the Cairo renderer needs
    "unveil-default-seeded": ("sets", "trial", "default start unveil stdio @ /tmp/.X11-unix/X0:rw,/etc/fonts/fonts.conf:r,/etc/fonts/conf.d:r,/etc/fonts/conf.avail:r,/home/tester/.Xauthority:r,/tmp/run/user/1000/at-spi/bus_0:rw,/usr/X11R6/lib:r,/usr/local/share/themes/Greybird:r", 3000),
    "unveil-default": ("sets", "trial", "default start unveil", 3000),
    "unveil-cairo": ("sets", "trial", "cairo start unveil", 3000),
}


KEYS = {"tab": ["tab"], "shifttab": ["shift", "tab"], "spc": ["spc"], "ret": ["ret"],
        "ctrlspc": ["ctrl", "spc"], "esc": ["esc"], "down": ["down"], "up": ["up"]}


def send_keys(context):
    """The signal key-COMBO-N of the test: the host presses the keys of COMBO
    together (the USB keyboard of the guest)."""
    combo = context.current.split("-")[1]
    if combo not in KEYS:
        rig.fail(f"no keys for {combo}")
    context.guest.log(f"keys of the host: {combo}")
    context.guest.command("send-key", keys=[{"type": "qcode", "data": k} for k in KEYS[combo]], **{"hold-time": 40})


def type_text(context):
    """The signal text-WORDS-N: the host types WORDS (letters only)."""
    words = context.current.split("-")[1]
    context.guest.type(words)


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[1] != "vt017-g" or sys.argv[2] not in RUNS:
        rig.fail("usage: 60-rows.py vt017-g " + "|".join(RUNS) + " [LABEL]")
    name, run = sys.argv[1], sys.argv[2]
    label = sys.argv[3] if len(sys.argv) == 4 else run
    mode, program, env, limit = RUNS[run]
    state = load_guest_module()
    before = state.check_state(name)
    params = f'MODE={mode}\nPROGRAM={program}\nPENV="{env}"\n'
    if mode == "sets":
        words = env.split()
        params += f'SETS_RENDERER={words[0]}\nSETS_PLACE={words[1]}\nOUTSIDE={limit}\n'
        if len(words) > 2:
            params += f'SETS_ONLY={words[2]}\n'
        if "@" in words:
            at = words.index("@")
            params += f'SETS_PATHS="{words[at + 1]}"\n'
            words = words[:at]
        if len(words) > 3:
            params += 'SETS_PROMISES="' + " ".join(words[3:]) + '"\n'
    job = "job-b6.sh" if mode == "b6" else "job-run.sh"
    files = [("job.sh", read(os.path.join(HERE, job))),
             ("t-b6.sh", read(os.path.join(HERE, "t-b6.sh"))),
             ("job-lib.sh", read(os.path.join(TOP, "vt-015", "job-lib.sh"))),
             ("t-params.sh", params.encode()),
             ("t-run.sh", read(os.path.join(HERE, "t-run.sh"))),
             ("t-vt017.py", read(os.path.join(HERE, "t-vt017.py"))),
             ("t-sets.py", read(os.path.join(HERE, "t-sets.py"))),
             ("limit", f"{limit}\n".encode())]
    if program == "trial" or mode == "probes":
        files.append(("t-proto-trial", read(TRIAL)))
    result = flows.run_job(name, label, files, mode="agent", flow=flow_nosign if mode == "b6" else flow_session,
                           actions={"key-*": send_keys, "text-*": type_text},
                           limit=limit + 900, options=["snapshot"])
    after = state.check_state(name)
    if after != before:
        rig.fail("the disk state changed during the run")
    if result is None:
        return 1
    print(f"{os.path.basename(result.run)}: the job ended with status {result.status};"
          f" problems: {result.problems or 'none'}")
    return 0 if result.status == 0 and not result.problems else 1


if __name__ == "__main__":
    sys.exit(main())
