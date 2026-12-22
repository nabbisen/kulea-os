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
INSPECT = os.path.join(rig.WORK, "vt017-proto-inspect")  # made by 25-dev.py inspect (the rows V)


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
    # Part 4b, with the final package
    "a2-p": ("a2", "package", "", 900),
    "a34-p": ("a34", "package", "", 900),
    # a comparison for A-3 and A-4 (no row): the program without confinement
    "a34-x": ("a34", "trial", "VT017_ONLY=none GSK_RENDERER=cairo", 900),
    "i1-p": ("imrow", "package", "VT017_IM=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config", 900),
    "i2-p": ("imrow", "package", "VT017_IM=fcitx GTK_IM_MODULE=fcitx XMODIFIERS=@im=fcitx XDG_CONFIG_HOME=/home/tester/.config", 900),
    # S-5: the probes started by an autostart entry of the session, without a terminal
    "s5-entry": ("s5", "package", "", 600),
    "b6-p": ("b6", "package", "", 600),
    "b6-p-env": ("b6", "package", "B6_ENV", 600),
    # A-2 to A-4 and S-2: Orca (exploratory form first)
    "orca-x": ("orca", "trial", "VT017_ONLY=none GSK_RENDERER=cairo", 900),
    # I-1, I-2 and S-3, S-4: the input methods (exploratory form first)
    "im-ibus-x": ("im", "trial", "VT017_ONLY=none GSK_RENDERER=cairo VT017_IM=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config", 900),
    "im-ibus-conf": ("im", "trial", "VT017_ONLY=both VT017_PLACE=start VT017_PROMISES=stdio,rpath,wpath,cpath,unix,prot_exec,flock,proc VT017_PATHS=/tmp/.X11-unix/X0:rw,/etc/fonts/fonts.conf:r,/etc/fonts/conf.d:r,/etc/fonts/conf.avail:r,/home/tester/.Xauthority:r,/tmp/run/user/1000/at-spi:rw,/usr/X11R6/lib:r,/usr/local/share/themes/Greybird:r,/dev/urandom:r,/tmp/dbus-mZne13KA10:rw,/usr/X11R6/share/X11/locale/locale.alias:r,/usr/X11R6/share/X11/locale/locale.dir:r,/usr/local/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache:r,/usr/local/lib/gio/modules:r,/usr/local/lib/gtk-4.0/4.0.0/immodules:r,/usr/share/locale/UTF-8/LC_CTYPE:r,/var/cache/fontconfig:rw,/usr/lib:r,/usr/local/lib/gvfs:r,/usr/local/share/gtk-4.0/settings.ini:r,/tmp:rc,/dev/dri:r,/usr/local/lib/libibus-1.0.so.4.5:r,/etc/machine-id:r,/home/tester/.config/ibus/bus:rc,/home/tester/.config/ibus:r GSK_RENDERER=cairo VT017_IM=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_TRACE=1", 900),
    "im-ibus-trace": ("im", "trial", "VT017_ONLY=none GSK_RENDERER=cairo VT017_IM=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_TRACE=1", 900),
    "im-fcitx-x": ("im", "trial", "VT017_ONLY=none GSK_RENDERER=cairo VT017_IM=fcitx GTK_IM_MODULE=fcitx XMODIFIERS=@im=fcitx XDG_CONFIG_HOME=/home/tester/.config", 900),
    "themediag": ("themediag", "trial", "VT017_ONLY=none", 300),
    "imdiag": ("imdiag", "trial", "VT017_ONLY=none", 300),
    "orcadiag": ("orcadiag", "trial", "VT017_ONLY=none", 300),
    # S-2 to S-4: the sets of S-1 as the start, with Orca or an input method; S-6: the second call
    "scene-orca": ("sets", "trial", "cairo start both stdio rpath wpath cpath unix prot_exec flock @ /tmp/.X11-unix/X0:rw,/etc/fonts/fonts.conf:r,/etc/fonts/conf.d:r,/etc/fonts/conf.avail:r,/home/tester/.Xauthority:r,/tmp/run/user/1000/at-spi:rw,/usr/X11R6/lib:r,/usr/local/share/themes/Greybird:r scene=orca", 3000),
    "scene-ibus": ("sets", "trial", "cairo start both stdio rpath wpath cpath unix prot_exec flock @ /tmp/.X11-unix/X0:rw,/etc/fonts/fonts.conf:r,/etc/fonts/conf.d:r,/etc/fonts/conf.avail:r,/home/tester/.Xauthority:r,/tmp/run/user/1000/at-spi:rw,/usr/X11R6/lib:r,/usr/local/share/themes/Greybird:r scene=ibus", 3000),
    "scene-fcitx": ("sets", "trial", "cairo start both stdio rpath wpath cpath unix prot_exec flock @ /tmp/.X11-unix/X0:rw,/etc/fonts/fonts.conf:r,/etc/fonts/conf.d:r,/etc/fonts/conf.avail:r,/home/tester/.Xauthority:r,/tmp/run/user/1000/at-spi:rw,/usr/X11R6/lib:r,/usr/local/share/themes/Greybird:r scene=fcitx", 3000),
    "later-none": ("sets", "trial", "cairo start later stdio rpath wpath cpath unix prot_exec flock proc", 3000),
    "later-orca": ("sets", "trial", "cairo start later stdio rpath wpath cpath unix prot_exec flock proc scene=orca", 3000),
    "later-ibus": ("sets", "trial", "cairo start later stdio rpath wpath cpath unix prot_exec flock proc scene=ibus", 3000),
    "later-fcitx": ("sets", "trial", "cairo start later stdio rpath wpath cpath unix prot_exec flock proc scene=fcitx", 3000),
    "cost-hc": ("sets", "trial", "cairo start cost stdio scene=hc variants=control=;themes=-/usr/local/share/themes", 1500),
    "cost-orca": ("sets", "trial", "cairo start cost stdio scene=orca variants=control=;themes=-/usr/local/share/themes;fonts=-/usr/local/share/fonts;icons=+/usr/local/share/icons", 1500),
    "cost-fonts": ("sets", "trial", "cairo start cost stdio scene=ibus variants=control=;fonts=-/usr/local/share/fonts;fontcache=-/usr/local/share/fonts,-/var/cache/fontconfig", 1500),
    "cost-ibus": ("sets", "trial", "cairo start cost stdio scene=ibus variants=control=;fonts=-/usr/local/share/fonts;themes=-/usr/local/share/themes;icons=+/usr/local/share/icons;locale=+/usr/local/share/locale,+/usr/share/locale;nosocket=-/etc/machine-id", 3000),
    "diag": ("diag", "trial", "VT017_ONLY=none", 300),
    # A-5 (trials): each means, confined with the sets of the package, and without
    "a5-conf": ("a5", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo", 1200),
    "a5-free": ("a5", "trial", "VT017_ONLY=none GSK_RENDERER=cairo", 1200),
    # S-7 (trials): the sets of the package; a service starts after the second call
    "s7-orca": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=orca", 900),
    "s7-ibus": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config", 900),
    "s7-fcitx": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=fcitx GTK_IM_MODULE=fcitx XMODIFIERS=@im=fcitx XDG_CONFIG_HOME=/home/tester/.config", 900),
    "s7-ibus-proc": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_PROMISES2=stdio,rpath,wpath,cpath,proc", 900),
    "s7-ibus-unix": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_PROMISES2=stdio,rpath,wpath,cpath,proc,unix", 900),
    "s7-ibus-tmp": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_PROMISES2=stdio,rpath,wpath,cpath,proc,unix VT017_PATHS=/tmp:rw", 900),
    "s7-ibus-dir": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_PROMISES2=stdio,rpath,wpath,cpath,proc,unix VT017_IBUS_DIR=/tmp/run/user/1000/ibus-fixed VT017_PATHS=/tmp/run/user/1000/ibus-fixed:rw", 900),
    # S-5, the promise "error" (trial)
    "probe-error": ("probeerror", "trial", "", 600),
    # Part 5b: S-7 with the final package, the rows V, and M-1
    "s7p-orca": ("s7", "package", "VT017_SERVICE=orca", 900),
    "s7p-ibus": ("s7", "package", "VT017_SERVICE=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config", 900),
    "s7p-fcitx": ("s7", "package", "VT017_SERVICE=fcitx GTK_IM_MODULE=fcitx XMODIFIERS=@im=fcitx XDG_CONFIG_HOME=/home/tester/.config", 900),
    "v1-p": ("v1", "package", "", 1200),
    "v2-p": ("v2", "package", "", 1200),
    "v3-p": ("v3", "package", "", 1200),
    "m1-cairo": ("m1", "package", "G_MESSAGES_DEBUG=all GSK_DEBUG=renderer", 600),
    "m1-default": ("m1", "trial", "VT017_ONLY=none G_MESSAGES_DEBUG=all GSK_DEBUG=renderer", 600),
    # S-7, one more variant (trial; H-003-05 14.5): the promise error in the
    # second call, so also in the first: a later call cannot add a promise
    "s7-ibus-error": ("s7", "trial", "VT017_FIXED=1 GSK_RENDERER=cairo VT017_SERVICE=ibus GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus XDG_CONFIG_HOME=/home/tester/.config VT017_PROMISES=stdio,rpath,wpath,cpath,unix,prot_exec,flock,proc,error VT017_PROMISES2=stdio,rpath,wpath,cpath,error", 900),
    # what each renderer shows on the display (R-1)
    "look-default": ("look", "trial", "VT017_ONLY=none G_MESSAGES_DEBUG=all GSK_DEBUG=renderer", 600),
    "look-cairo": ("look", "package", "G_MESSAGES_DEBUG=all GSK_DEBUG=renderer", 600),
    "meansdiag": ("meansdiag", "trial", "VT017_ONLY=none", 300),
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
        scene = [w[6:] for w in words if w.startswith("scene=")]
        words = [w for w in words if not w.startswith("scene=")]
        variants = [w[9:] for w in words if w.startswith("variants=")]
        words = [w for w in words if not w.startswith("variants=")]
        params += f'SETS_VARIANTS="{variants[0] if variants else ""}"\n'
        params += f'SETS_SCENE={scene[0] if scene else ""}\n'
        params += f'SETS_RENDERER={words[0]}\nSETS_PLACE={words[1]}\nOUTSIDE={limit}\n'
        if len(words) > 2:
            params += f'SETS_ONLY={words[2]}\n'
        if "@" in words:
            at = words.index("@")
            params += f'SETS_PATHS="{words[at + 1]}"\n'
            words = words[:at]
        if len(words) > 3:
            params += 'SETS_PROMISES="' + " ".join(words[3:]) + '"\n'
    job = {"b6": "job-b6.sh", "s5": "job-s5.sh"}.get(mode, "job-run.sh")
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
    if mode in ("v1", "v2", "v3"):
        files.append(("t-proto-inspect", read(INSPECT)))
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
