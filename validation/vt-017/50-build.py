#!/usr/bin/env python3
"""VT-017, B-2 to B-4: one build of the port of the prototype in the build host.

usage: python3 -I -B validation/vt-017/50-build.py vt017-b MODE
       python3 -I -B validation/vt-017/50-build.py --evidence vt017-b MODE

  vt017-b  the build host; it is started with "snapshot" from its recorded
           disk state, which must be unchanged before and after the run
  MODE     build   the targets fetch, checksum, extract, build, test, fake,
                   package of the port, then the checks of the framework
                   (B-2, B-4)
           unsafe  extract, a line of unsafe code added to the source, build (B-3)
           staff   without privilege separation: make build of the port as
                   tester in the login class staff; the output is kept, whether
                   it passes or fails

What the service of the rig offers for the run (40-port.py): the distribution
file vt-017/distfiles/vt017-proto-0.1.0.tar.gz and the crates below
vt-017/crates-io/NAME/VERSION/download. The port directory is delivered as a tar
archive. The rig signs in as root, delivers the mode and the port, and runs
guest-port.sh. While it waits for the end, it notes each line "RIGSTEP NAME
SECONDS" with the time of the rig, in which a pause of the process group by the
guard is not counted (rig.CLOCK), and writes the durations to steps.txt of the
run. The package and the notes of the guest come back on the second disk, read
as data (transfer.py). The run is NAME-port-MODE-N.

The wait for the end of guest-port.sh is 6600 s of the clock of the rig.

With --evidence, evidence/port-MODE.txt is written from the last stored run of
that mode, without a guest.
"""

import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import time

sys.dont_write_bytecode = True      # no cache files beside the procedure files
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "vt-032"))
import rig  # noqa: E402  (procedure files of the rig, imported unchanged)
import transfer  # noqa: E402

ROOT_PASSWORD = "rig-root-password"     # test account, as in install.conf
MODES = ("build", "unsafe", "staff")
PORT = os.path.join(HERE, "port", "vt017-proto")
ESCAPE = re.compile(r"\x1b\[[0-9;=?]*[A-Za-z]")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
STEP = re.compile(rb"RIGSTEP ([a-z-]{1,40}) ([0-9]{1,12})")
END = re.compile(rb"=== guest-port end ([0-9]{1,3})")
LIMIT = 6600


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check_state(name):
    """The disk image, the variable store, and the bases must be the recorded
    ones (guests/NAME.state)."""
    guests = os.path.join(rig.WORK, "guests")
    with open(os.path.join(guests, name + ".state"), encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    for line in recorded:
        kind, image, digest = line.split()
        if sha256(os.path.join(guests, image)) != digest:
            rig.fail(f"{image} ({kind}) is not the recorded one")
    return recorded


def port_archive(path):
    """A tar archive of the port directory as vt017-proto/."""
    files = {}
    for top, _, names in os.walk(PORT):
        for n in names:
            full = os.path.join(top, n)
            with open(full, "rb") as f:
                files[os.path.relpath(full, PORT)] = f.read()
    with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT) as tar:
        for d in ("", "pkg"):
            info = tarfile.TarInfo("vt017-proto" + (f"/{d}" if d else ""))
            info.type, info.mode, info.mtime = tarfile.DIRTYPE, 0o755, 0
            tar.addfile(info)
        for rel in sorted(files):
            info = tarfile.TarInfo(f"vt017-proto/{rel}")
            info.size, info.mode, info.mtime = len(files[rel]), 0o644, 0
            tar.addfile(info, io.BytesIO(files[rel]))
    return path


@rig.waits
def follow(guest, offset, timeout):
    """Wait for the end line; note each step line with the time of the rig."""
    path = os.path.join(guest.run, "serial.log")
    deadline = rig.CLOCK.now() + timeout
    pos, rest, seen = offset, b"", []
    while True:
        rig.CLOCK.poll(guest)
        if rig.CLOCK.now() >= deadline:
            raise rig.RigError(f"guest-port.sh did not end within {timeout} s")
        guest.check_running()
        with open(path, "rb") as f:
            f.seek(pos)
            data = f.read()
        pos += len(data)
        *lines, rest = (rest + data.replace(b"\r", b"")).split(b"\n")
        for line in lines:
            step = STEP.fullmatch(line)
            if step:
                seen.append((step.group(1).decode(), int(step.group(2)), rig.CLOCK.now(), rig.CLOCK.pauses))
                guest.log(f"step {seen[-1][0]}")
            end = END.fullmatch(line)
            if end:
                return int(end.group(1)), seen
        time.sleep(rig.POLL)


def write_steps(run, seen):
    lines = ["step\tguest seconds\trig seconds\tpauses of the guard during the step"]
    for i, (name, guest_time, rig_time, pauses) in enumerate(seen[:-1]):
        nxt = seen[i + 1]
        lines.append(f"{name}\t{nxt[1] - guest_time}\t{nxt[2] - rig_time:.0f}\t{nxt[3] - pauses}")
    with open(os.path.join(run, "steps.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def runs_of(name, mode):
    prefix = f"{name}-port-{mode}-"
    found = [r for r in os.listdir(os.path.join(rig.WORK, "runs"))
             if r.startswith(prefix) and r[len(prefix):].isdigit()]
    return sorted(found, key=lambda r: int(r[len(prefix):]))


def evidence(name, mode):
    runs = runs_of(name, mode)
    if not runs:
        rig.fail(f"no run of {name} in mode {mode}")
    run = os.path.join(rig.WORK, "runs", runs[-1])
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = CONTROL.sub("", ESCAPE.sub("", f.read().replace("\r", "")))
    if "=== guest-port begin" not in text:
        rig.fail(f"no output of guest-port.sh in {run}")
    part = text[text.rindex("=== guest-port begin"):].split("\n")
    for i, line in enumerate(part):
        if line.startswith("=== guest-port end"):
            part = part[:i + 1]
            break
    with open(os.path.join(run, "http.log"), encoding="utf-8") as f:
        requests = [line.split(" ", 1)[1] for line in f.read().split("\n") if line]
    with open(os.path.join(run, "offer.txt"), encoding="ascii") as f:
        offer = f.read().split("\n")[:-1]
    lines = [f"A build of the port of the prototype, mode {mode} (VT-017)", "",
             f"Run {runs[-1]}: guest {name}, started with snapshot from its recorded disk state.",
             "What the run checked:"] + ["  " + l for l in offer]
    steps = os.path.join(run, "steps.txt")
    if os.path.exists(steps):
        with open(steps, encoding="ascii") as f:
            lines += ["", "Durations of the steps in seconds: from the line RIGSTEP of the step to the",
                      "line of the next one. Guest: the clock of the guest. Rig: the time of the rig,",
                      "noted when the rig read the line (every second), without the pauses of the guard."]
            # The fourth column, the pauses of the guard, stays in the work area.
            lines += ["  " + "\t".join(l.split("\t")[:3]) for l in f.read().split("\n") if l]
    kinds = {}
    for r in requests:
        status, _, path = r.partition(" ")
        key = path.split(" ")[1] if " " in path else path
        top = "/".join(key.split("/")[:3])
        kinds[(status, top)] = kinds.get((status, top), 0) + 1
    lines += ["", "Requests of the guest to the service of the rig, counted by status and place:"]
    lines += [f"  {n} x {s} {p}" for (s, p), n in sorted(kinds.items())]
    lines += ["", "Output of guest-port.sh:"] + ["  | " + l for l in part if l.strip()]
    path = os.path.join(HERE, "evidence", f"port-{mode}.txt")
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print("written:", path)
    return 0


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--evidence" and sys.argv[2] == "vt017-b":
        return evidence(sys.argv[2], sys.argv[3])
    if len(sys.argv) != 3 or sys.argv[2] not in MODES or sys.argv[1] != "vt017-b":
        rig.fail("usage: 50-build.py vt017-b " + "|".join(MODES))
    name, mode = sys.argv[1], sys.argv[2]
    state = check_state(name)
    done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "40-port.py")],
                          capture_output=True, text=True)
    if done.returncode != 0:
        sys.stderr.write(done.stdout + done.stderr)
        rig.fail("40-port.py failed; nothing is offered")
    number = len(runs_of(name, mode)) + 1
    run = os.path.join(rig.WORK, "runs", f"{name}-port-{mode}-{number}")
    os.makedirs(run, mode=0o700)
    offer = [f"disk state before the run: {l}" for l in state]
    offer += done.stdout.strip().split("\n")
    port_archive(os.path.join(run, "port.tar"))
    with open(os.path.join(run, "mode"), "w", encoding="ascii") as f:
        f.write(mode + "\n")
    image = os.path.join(run, "transfer.img")
    transfer.write_archive(image, [("none.txt", b"nothing for the guest\n")])
    result = {}

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        rig.deliver(g, os.path.join(run, "mode"), "port-mode", "/tmp/rig-mode")
        rig.deliver(g, os.path.join(run, "port.tar"), "port.tar", "/tmp/rig-port.tar")
        stem = rig.deliver(g, os.path.join(HERE, "guest-port.sh"))
        offset = rig.start_delivered(g, stem)
        status, seen = follow(g, offset, LIMIT)
        g.log(f"guest-port.sh ended with status {status}")
        result["status"] = status
        for line in write_steps(run, seen):
            g.log(line.replace("\t", "  "))
        g.power_down(600)

    ok = rig.operate(rig.Guest(run, os.path.join(rig.WORK, "guests", name + ".qcow2"),
                               ["snapshot", "transfer"]), steps)
    offer += [f"disk state after the run: {l}" for l in check_state(name)]
    if ok:
        try:
            members = transfer.read_archive(image)
        except transfer.Rejected as error:
            offer.append(f"archive of the guest rejected: {error}")
            members = []
        for member, data in members:
            with open(os.path.join(run, "result-" + member), "wb") as f:
                f.write(data)
            offer.append(f"file from the guest: {member}, {len(data)} bytes, SHA-256 {transfer.sha256(data)}")
    with open(os.path.join(run, "offer.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(offer) + "\n")
    print("\n".join(offer))
    return 0 if ok and result.get("status") == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
