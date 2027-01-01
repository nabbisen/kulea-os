#!/usr/bin/env python3
"""VT-001: the runs of the rows.

usage: python3 -I -B validation/vt-001/30-run.py tree
       python3 -I -B validation/vt-001/30-run.py standin
       python3 -I -B validation/vt-001/30-run.py run LABEL CIPHER PART [SECONDS] [standin]
           [source=VARIANT] [target=LABEL] [further=LABEL]
           [stop=STEP] [assemble=yes] [anyway=yes] [response=NAME]
       python3 -I -B validation/vt-001/30-run.py volume LABEL
       python3 -I -B validation/vt-001/30-run.py search LABEL
       python3 -I -B validation/vt-001/30-run.py start LABEL [sr0]
       python3 -I -B validation/vt-001/30-run.py inspect LABEL [installed]
       python3 -I -B validation/vt-001/30-run.py left LABEL

tree    rows T-1 to T-3: the prototype prepares the changed root; the
        installation script is not started.
standin rows A-1 and A-2: the prototype prepares the changed root with the
        stand-in under the name sbin/mknod, which is then called from inside
        (job-standin.sh); the installation script is not started.
run     one run of the installation (job-run.sh) on a blank target disk.
        LABEL names the run and its disks, CIPHER is plain or encrypt, PART is
        daemon, console, or control. With control the script is not started
        and the job waits SECONDS. With the word "standin" the prototype
        replaces the one name sbin/mknod of the file tree; without it the
        tree is unchanged.
        source=VARIANT takes a changed copy of the source of the sets
        (25-variants.py). target=LABEL starts from a copy of the target disk as
        the run LABEL left it, in place of a blank one, and further=LABEL does
        the same for the further disk; further=LABEL/target takes the target
        disk of that run as the further disk. stop=STEP makes the
        prototype send itself the request to stop (SIGTERM) when it has named
        the step STEP. For row E-4, with target= a disk that holds a volume:
        assemble=yes attaches that volume before the run, assemble=further the
        volume on the further disk, and anyway=yes has the prototype start the
        script although it is assembled.
        response=NAME takes response/NAME.conf in place of the response file
        of CIPHER (row N-5: a keyboard layout other than the default).

volume  row E-5: a softraid volume with a key disk is made (job-volume.sh), on
        the target disk and on the further disk of the directory LABEL, for a
        run with target=LABEL and further=LABEL.

After a run, the source of the sets and the further disk are compared as whole
disks with their state before it, and the target disk with a blank disk. The
firmware variables of the environment guest are searched, before and after, for
the path of the boot loader that installboot(8) writes into a boot entry.

search  row S-1: the target disk of the run LABEL as a whole, and the source of
        the sets and the further disk, searched for the marker values and for
        the hash of the account password.
start   row N-8 and row E-3: a copy of the target disk of the run LABEL starts
        alone, with an unused set of firmware variables. When the run selected
        encryption, the passphrase prompt of the boot loader is awaited;
        nothing is typed for 120 s, then a wrong passphrase, then the right
        one. The login prompt is awaited; then the account that the run created
        signs in at the console, and the machine is switched off with the
        power button. With the word "sr0" the passphrase prompt is not
        expected by itself: after the 120 s "boot sr0a:/bsd" is typed at the
        prompt of the boot loader.
inspect a copy of the disk that "start" left is mounted read-only in the
        environment guest, and job-inspect.sh reads the installed system. With
        the word "installed" it is the disk as the installation left it, before
        its first start.
left    rows V-1 and F-1 to F-5: a copy of the target disk as the run LABEL
        left it is read in the environment guest (job-left.sh).
"""

import os
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

PROTOTYPE = os.path.join(HERE, "prototype", "backend.sh")
STANDIN = os.path.join(HERE, "prototype", "mknod-standin.sh")
FW_VARS = os.environ.get("KULEA_FW_VARS", "/usr/share/edk2/x64/OVMF_VARS.4m.fd")
USER = "vt001user"                              # the account of the response files
PASSWORD = "vt001-password-marker-Zw4"          # its password, a marker value


def unchanged(env, source=None, further=None, names=("source", "further")):
    """Lines that say whether the source and the further disk of the run of
    ENV are bit for bit what they were before it. SOURCE and FURTHER: the
    image that the run took for that disk, when it is not the unchanged one."""
    directory = os.path.dirname(env)
    place = {"source": "env-third.qcow2", "further": "env-fourth.qcow2"}
    lines = []
    for name in names:
        before = os.path.join(common.DISKS, name + ".qcow2")
        if name == "source" and source:
            before = source
        if name == "further" and further:
            before = further
        lines.append((name, common.same(before, os.path.join(directory, place[name]))))
    return lines


def boot_paths(path):
    """How often the firmware variables in the file PATH hold the path of the
    boot loader of OpenBSD, as a boot entry writes it. Copies of variables that
    the firmware marked as deleted are counted too."""
    return common.read(path).count("\\EFI\\OPENBSD\\BOOTX64.EFI".encode("utf-16-le"))


def tree():
    env = common.disks("tree")
    result = common.run_job("tree", "tree", env, limit=1800,
                            extra=[("backend.sh", common.read(PROTOTYPE))])
    if result is None:
        return 1
    for name, same in unchanged(env):
        print(f"{name}: {'unchanged' if same else 'CHANGED'} (whole disk, qemu-img compare)")
    return 0 if result.status == 0 and not result.problems else 1


def standin():
    env = common.disks("standin")
    result = common.run_job("standin", "standin", env, limit=1800,
                            extra=[("backend.sh", common.read(PROTOTYPE)),
                                   ("mknod-standin.sh", common.read(STANDIN))])
    if result is None:
        return 1
    for name, same in unchanged(env):
        print(f"{name}: {'unchanged' if same else 'CHANGED'} (whole disk, qemu-img compare)")
    return 0 if result.status == 0 and not result.problems else 1


def volume(label):
    env = common.disks(label)
    result = common.run_job(label, "volume", env, limit=1800,
                            extra=[("lib7.sh", common.read(os.path.join(common.TOP, "vt-007",
                                                                        "job-lib.sh")))])
    return 0 if result is not None and result.status == 0 and not result.problems else 1


def run(label, cipher, part, *words):
    named = dict(w.split("=", 1) for w in words if "=" in w)
    words = [w for w in words if "=" not in w]
    if set(named) - {"source", "target", "further", "stop", "assemble", "anyway", "response"}:
        rig.fail("usage: 30-run.py run: source=, target=, further=, stop=, assemble=,"
                 " anyway=, and response= only")
    assemble = named.get("assemble", "")
    anyway = named.get("anyway", "")
    source = target = further = None
    if "source" in named:
        source = os.path.join(common.DISKS, f"source-{named['source']}.qcow2")
    if "target" in named:
        target = os.path.join(common.RUNS, named["target"], "env-second.qcow2")
    if "further" in named:
        label_of, _, which = named["further"].partition("/")
        further = os.path.join(common.RUNS, label_of,
                               "env-second.qcow2" if which == "target" else "env-fourth.qcow2")
    for path in (source, target, further):
        if path and not os.path.exists(path):
            rig.fail(f"no such image: {path}")
    stop = named.get("stop", "")
    tree_kind = "standin" if words[-1:] == ["standin"] else ""
    if tree_kind:
        words.pop()
    seconds = words[0] if words else "0"
    if len(words) > 1:
        rig.fail("usage: 30-run.py run LABEL CIPHER PART [SECONDS] [standin]")
    if cipher not in ("plain", "encrypt") or part not in ("daemon", "console", "control") \
            or not seconds.isdigit():
        rig.fail("usage: 30-run.py run LABEL plain|encrypt daemon|console|control [SECONDS]"
                 " [standin]")
    env = common.disks(label, source=source, further=further, target=target)
    os.makedirs(common.WORK, mode=0o700, exist_ok=True)
    param = os.path.join(common.WORK, f"param-{label}")
    with open(param, "w", encoding="ascii") as f:
        f.write(f"CIPHER={cipher}\nPART={part}\nCONTROL={seconds}\nSTANDIN={tree_kind}\nSTOPAT={stop}\n"
                f"ASSEMBLE={assemble}\nANYWAY={anyway}\n")
    files = [("param", common.read(param)),
             ("backend.sh", common.read(PROTOTYPE)),
             ("response.conf", common.read(os.path.join(HERE, "response",
                                                      named.get("response", cipher) + ".conf"))),
             ("template", common.read(os.path.join(HERE, "response", "template"))),
             ("trace.pl", common.read(os.path.join(HERE, "trace.pl"))),
             ("lib7.sh", common.read(os.path.join(common.TOP, "vt-007", "job-lib.sh")))]
    if tree_kind:
        files.append(("mknod-standin.sh", common.read(STANDIN)))
    actions = {}
    if part == "console":
        actions["console-*"] = common.common7.console("root", common.ROOT_PASSWORD, None)
    result = common.run_job(label, "run", env, actions=actions, limit=7200, extra=files)
    if result is None:
        return 1
    directory = os.path.dirname(env)
    lines = [f"{name}: {'unchanged' if same else 'CHANGED'} (whole disk, qemu-img compare)"
             for name, same in unchanged(env, source, further)]
    after = os.path.join(directory, "env-second.qcow2")
    if target:
        same = common.same(target, after)
        lines.append(f"target: {'unchanged' if same else 'written'}, compared with the disk that it"
                     " is a copy of (whole disk, qemu-img compare)")
    else:
        blank = os.path.join(directory, "blank.qcow2")
        common.blank(blank, common.TARGET_SIZE)
        same = common.same(blank, after)
        os.unlink(blank)
        lines.append(f"target: {'still blank' if same else 'written'} (whole disk, qemu-img compare)")
    lines.append("firmware variables of the environment guest, path of a boot entry of OpenBSD:"
                 f" {boot_paths(os.path.join(common.GUESTS, common.ENV + '.vars.fd'))} before,"
                 f" {boot_paths(os.path.join(directory, 'env.vars.fd'))} after")
    with open(os.path.join(result.run, "disks.txt"), "w", encoding="ascii") as f:
        f.write("".join(line + "\n" for line in lines))
    print("\n".join(lines))
    return 0 if result.status == 0 and not result.problems else 1


def marker_values():
    """The values that are searched for, with the names that the output gives
    them: the two passwords of the response files and the hash."""
    response = common.read(os.path.join(HERE, "response", "encrypt.conf"))
    def answer(question):
        for line in response.split(b"\n"):
            key, _, value = line.partition(b" = ")
            if key == question:
                return value
        rig.fail(f"the response file has no line {question!r}")
    return [("account password", PASSWORD.encode("ascii")),
            ("disk passphrase", answer(b"New passphrase")),
            ("hash of the account password", answer(b"Password for user vt001user"))]


def occurrences(image, values):
    """How often each value of VALUES is on the disk of the image IMAGE. The
    disk is written out as a sparse file, and the parts that hold data are
    read."""
    raw = image + ".raw"
    subprocess.run(["qemu-img", "convert", "-f", "qcow2", "-O", "raw", image, raw], check=True)
    counts = [0] * len(values)
    overlap = max(len(v) for _, v in values) - 1
    try:
        with open(raw, "rb") as f:
            size = os.fstat(f.fileno()).st_size
            position = 0
            while position < size:
                try:
                    start = os.lseek(f.fileno(), position, os.SEEK_DATA)
                except OSError:
                    break                       # nothing but holes to the end
                end = os.lseek(f.fileno(), start, os.SEEK_HOLE)
                os.lseek(f.fileno(), start, os.SEEK_SET)
                tail = b""
                left = end - start
                while left:
                    block = os.read(f.fileno(), min(left, 1 << 22))
                    if not block:
                        rig.fail(f"{raw}: short read")
                    left -= len(block)
                    data = tail + block
                    for i, (_, value) in enumerate(values):
                        # what lies wholly in the tail was counted before
                        counts[i] += data.count(value) - tail.count(value)
                    tail = data[-overlap:]
                position = end
    finally:
        os.unlink(raw)
    return counts


def search(label):
    values = marker_values()
    images = [("target", os.path.join(common.RUNS, label, "env-second.qcow2")),
              ("source of the sets", os.path.join(common.DISKS, "source.qcow2")),
              ("further disk", os.path.join(common.DISKS, "further.qcow2"))]
    lines = []
    for name, image in images:
        for (value_name, _), count in zip(values, occurrences(image, values)):
            lines.append(f"{name}: {value_name}: {count}")
    with open(os.path.join(common.RUNS, label, "markers.txt"), "w", encoding="ascii") as f:
        f.write("".join(line + "\n" for line in lines))
    print("\n".join(lines))
    return 0


def cipher_of(label):
    """The cipher of the run LABEL, from the parameters that it was given."""
    path = os.path.join(common.WORK, f"param-{label}")
    for line in common.read(path).decode("ascii").splitlines():
        if line.startswith("CIPHER="):
            return line.partition("=")[2]
    rig.fail(f"{label}: no parameters of the run")


def stay(guest, seconds):
    """Wait SECONDS of the clock of the rig and type nothing."""
    end = rig.CLOCK.now() + seconds
    while rig.CLOCK.now() < end:
        rig.CLOCK.poll(guest)
        guest.check_running()
        time.sleep(1)


def start(label, device=""):
    if device not in ("", "sr0"):
        rig.fail("usage: 30-run.py start LABEL [sr0]")
    encrypted = cipher_of(label) == "encrypt"
    passphrase = marker_values()[1][1].decode("ascii")
    directory = os.path.join(common.RUNS, label)
    installed = os.path.join(directory, "env-second.qcow2")
    disk = os.path.join(directory, "started.qcow2")
    if not os.path.exists(installed) or os.path.exists(disk):
        rig.fail(f"{label}: no installed disk, or it was started already")
    subprocess.run(["cp", "--sparse=always", installed, disk], check=True)
    shutil.copyfile(FW_VARS, os.path.join(directory, "started.vars.fd"))
    run_directory = common.flows.new_run(common.ENV, f"start-{label}")

    def steps(guest):
        if encrypted:
            guest.wait_still(15, 300, "first prompt of the boot loader")
            guest.capture("1-first-prompt.png")
            stay(guest, 120)
            guest.capture("2-after-120-s-without-input.png")
            if device:
                guest.type("boot sr0a:/bsd\n")
                guest.wait_still(15, 180, "passphrase prompt of the volume")
                guest.capture("2a-after-boot-sr0a.png")
            guest.type("vt001-wrong-passphrase\n", show="(a wrong passphrase)")
            guest.wait_still(15, 180, "answer to a wrong passphrase")
            guest.capture("3-after-a-wrong-passphrase.png")
            guest.type(passphrase + "\n", show="(passphrase of the disk)")
        ready = guest.wait_still(60, 1200, "login prompt of the installed system")
        guest.log(f"from the start of QEMU to the login prompt: {ready:.0f} s")
        guest.capture("4-login-prompt.png")
        rig.sign_in(guest, USER, PASSWORD)
        # the last command is for row C-4: the interfaces that the kernel of
        # the installed system attaches at its first start
        guest.type("id; uname -r; ls /etc/hostname.* /etc/myname; mount;"
                   " ifconfig -a | grep flags=\n")
        guest.wait_still(10, 120, "output at the console")
        guest.capture("5-signed-in.png")
        guest.power_down(600)

    ended = rig.operate(rig.Guest(run_directory, disk, []), steps)
    print(f"{os.path.basename(run_directory)}: {'ended' if ended else 'FAILED'}")
    return 0 if ended else 1


def inspect(label, which=""):
    if which not in ("", "installed"):
        rig.fail("usage: 30-run.py inspect LABEL [installed]")
    disk = os.path.join(common.RUNS, label, "env-second.qcow2" if which else "started.qcow2")
    if not os.path.exists(disk):
        rig.fail(f"{label}: no such disk")
    name = f"inspect-{label}" + ("-installed" if which else "")
    env = common.disks(name, target=disk)
    values = marker_values()
    param = (f"CIPHER={cipher_of(label)}\nPASSPHRASE={values[1][1].decode('ascii')}\n"
             f"HASH='{values[2][1].decode('ascii')}'\n")
    result = common.run_job(name, "inspect", env, limit=1800,
                            extra=[("param", param.encode("ascii"))])
    return 0 if result is not None and result.status == 0 and not result.problems else 1


def left(label):
    disk = os.path.join(common.RUNS, label, "env-second.qcow2")
    if not os.path.exists(disk):
        rig.fail(f"{label}: no such disk")
    name = f"left-{label}"
    env = common.disks(name, target=disk)
    param = (f"CIPHER={cipher_of(label)}\n"
             f"PASSPHRASE={marker_values()[1][1].decode('ascii')}\n")
    result = common.run_job(name, "left", env, limit=1800,
                            extra=[("param", param.encode("ascii"))])
    return 0 if result is not None and result.status == 0 and not result.problems else 1


def main():
    if sys.argv[1:2] == ["start"] and len(sys.argv) == 4:
        return start(sys.argv[2], sys.argv[3])
    if sys.argv[1:2] == ["inspect"] and len(sys.argv) == 4:
        return inspect(sys.argv[2], sys.argv[3])
    if sys.argv[1:2] in (["start"], ["inspect"], ["search"], ["volume"], ["left"]) \
            and len(sys.argv) == 3:
        actions = {"start": start, "inspect": inspect, "search": search, "volume": volume,
                   "left": left}
        return actions[sys.argv[1]](sys.argv[2])
    if sys.argv[1:] == ["tree"]:
        return tree()
    if sys.argv[1:] == ["standin"]:
        return standin()
    if sys.argv[1:2] == ["run"] and len(sys.argv) >= 5:
        return run(*sys.argv[2:])
    rig.fail("usage: 30-run.py tree | standin | run LABEL CIPHER PART [SECONDS] [standin]"
             " | volume LABEL | search LABEL | start LABEL [sr0] | inspect LABEL [installed] | left LABEL")


if __name__ == "__main__":
    sys.exit(main())
