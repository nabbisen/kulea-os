#!/usr/bin/env python3
"""VT-033: one assembly of the test image, or one refusal of it.

usage: python3 -I -B validation/vt-033/30-run.py CASE [CASE...]
       python3 -I -B validation/vt-033/30-run.py list

Each case is a fresh start (H-006-02, section 5, WP-5): new run disks, whose
guest disk is an overlay on the recorded state of vt033-asm and whose disk of
the inputs is an overlay on the disk of 20-disks.py. A case runs

    prepare   the prototype verifies the inputs and makes the list of the
              project content (job-prepare.sh, in vt033-asm)
    sign      the list is signed with the test media key (job-sign.sh, in
              vt033-b)
    assemble  the prototype makes and checks the image (job-assemble.sh, in
              vt033-asm); the host takes the image from its disk

as far as it gets. The results of a case go to results/CASE of the work area:
the files that the jobs wrote, and "outcome" with the status of each stage. A
case that has results is skipped, so that the command can be given again.
The run disks of a case are removed when its results are stored.

The case "k5-keys" (row K-5) is one job that reads the public keys on the
image of the case "good", outside the prototype (job-keys.sh).
The cases "check-..." (rows K and O-1) are one job each: a copy of the image of
the case "good", changed or not, and the action "check" of the prototype on it
(job-check.sh). The cases "closure" (row A-6) and "snapshot" (row R-6, first
part) are runs of one job each. A finished image stays as images/CASE.img.
"""

import hashlib
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

ASM, BUILD = "vt033-asm", "vt033-b"
guest7 = common.guest7
GUESTS = os.path.join(rig.WORK, "guests")
INPUTS = os.path.join(common.WORK, "disks", "inputs.qcow2")
RESULTS = os.path.join(common.WORK, "results")
IMAGES = os.path.join(common.WORK, "images")
RUNDISKS = os.path.join(common.WORK, "run-disks")
SNAPSHOT = os.path.join(common.WORK, "snapshot")
CONTENT = ("install.site", "release", "release-notes", "notice")

# A byte of the file $1 at the offset $2 gets another value.
FLIP = '''I=$1
byte() {
	dd if="$1" bs=1 skip="$2" count=1 2>/dev/null | od -An -tu1 | tr -d ' ' |
	    sed 's/^0*\\(.\\)/\\1/'
}
flip() {
	_b=$(byte "$1" "$2")
	[ -n "$_b" ] || return 1
	_n=$(((_b + 1) % 256))
	printf "\\\\$(printf '%03o' $_n)" |
	    dd of="$1" bs=1 seek="$2" conv=notrunc 2>/dev/null
	[ "$(byte "$1" "$2")" = "$_n" ] || return 1
	echo "one byte of $(basename "$1") at offset $2: was $_b, is $_n (decimal)"
}
'''

# what a case stores of a replaced kernel: its size and checksum after the change
AFTER = ('echo "release/bsd.rd after the change: $(stat -f %z "$I/release/bsd.rd") bytes,'
         ' SHA-256 $(sha256 -q "$I/release/bsd.rd")"')

# name: what the case changes. "mutate" is a shell fragment that is run on the
# inputs of the run ($I); "spec" maps keywords to new values; "sets" replaces
# the set files; "during" runs beside the assembly; with "again" a second
# "assemble" follows it in the same work directory; "work" is the size of the
# disk of the work; "between" is run on the inputs between the two
# invocations; "second-spec" maps keywords to new values for the second
# invocation alone; with "console", both invocations are typed at the console
# (H-005-01, design item 4).
CASES = {
    "good": {},
    "good-2": {},
    "good-console": {"console": True},
    "r1": {"mutate": 'flip "$I/release/base80.tgz" 1000000'},
    "r2-byte": {"mutate": 'flip "$I/release/SHA256.sig" 500'},
    "r2-absent": {"mutate": 'rm "$I/release/SHA256.sig" && echo "SHA256.sig removed"'},
    "r3-byte": {"mutate": 'flip "$I"/packages/atril-[0-9]*.tgz 100000'},
    "r3-official-name": {"mutate":
        'rm "$I"/packages/xfce4-xkb-[0-9]*.tgz && cp "$I/variants/official-name/"*.tgz "$I/packages/"'
        ' && ls "$I"/packages/xfce4-xkb-*'},
    "r3-other-key": {"mutate":
        'cp "$I/variants/other-key/"*.tgz "$I/kulea/" && echo "kulea-test-same replaced"'},
    "r3-unsigned": {"mutate":
        'cp "$I/variants/unsigned/"*.tgz "$I/kulea/" && echo "kulea-test-daemon replaced"'},
    "r4-byte": {"mutate": 'flip "$I"/firmware/vmm-firmware-*.tgz 100000'},
    "r4-absent": {"mutate": 'rm "$I/firmware/SHA256.sig" && echo "firmware SHA256.sig removed"'},
    "r5-name": {"mutate": 'rm "$I"/packages/atril-[0-9]*.tgz && echo "atril removed"'},
    "r5-dependency": {"mutate": 'rm "$I"/packages/libffi-[0-9]*.tgz && echo "libffi removed"'},
    "r6-release-list": {"snapshot": "bsd.rd",
        "mutate": 'cp "$(dirname "$0")/snapshot-bsd.rd" "$I/release/bsd.rd" &&'
        ' echo "bsd.rd replaced" && ' + AFTER},
    "r6-snapshot-list": {"snapshot": "both", "sets": ["SHA256.sig", "bsd.rd"],
        "mutate": 'cp "$(dirname "$0")/snapshot-bsd.rd" "$I/release/bsd.rd" &&'
        ' cp "$(dirname "$0")/snapshot-SHA256.sig" "$I/release/SHA256.sig" &&'
        ' echo "bsd.rd and SHA256.sig replaced" && ' + AFTER},
    "r7-request": {"during":
        'n=0\nuntil mount | grep -q "$1/mnt/content " || [ $n -ge 1800 ]; do sleep 1; n=$((n+1)); done\n'
        'sleep 2\necho "the assembly is asked to end (TERM)"\npkill -TERM -f "assemble.sh assemble"',
        "again": True},
    "r7-partition": {"spec": {"content-MiB": "1024"}},
    "r7-work-disk": {"work": "2G"},
    "between-invocations-package": {"between": 'flip "$I"/packages/atril-[0-9]*.tgz 100000'},
    "between-invocations-spec": {"second-spec": {"content-MiB": "3072"}},
    "check7-release-version": {"mutate":
        "sed 's/^version=.*/version=0.2.0/' \"$I/content/release\" >/tmp/release &&"
        ' cp /tmp/release "$I/content/release" && grep "^version=" "$I/content/release"'},
    "size-limit": {"spec": {"content-MiB": "7000"}},
}

# name: the change of the copy of the finished image; $1 is its environment
# filesystem, $2 its content filesystem. "grow" lengthens the copy.
CHECKS = {
    "check-unchanged": {"console": True},
    "check-set-byte": {"change": 'flip "$2/8.0/amd64/base80.tgz" 1000000'},
    "check-set-removed": {"change":
        'rm "$2/8.0/amd64/man80.tgz" && echo "8.0/amd64/man80.tgz removed"'},
    "check-package-byte": {"change": 'flip "$2"/8.0/packages/amd64/atril-[0-9]*.tgz 100000'},
    "check-package-removed": {"change":
        'rm "$2"/8.0/packages/amd64/atril-[0-9]*.tgz && echo "the package atril removed"'},
    "check-firmware-byte": {"change": 'flip "$2"/firmware/8.0/vmm-firmware-*.tgz 100000'},
    "check-environment-byte": {"change": 'flip "$1/bsd.rd" 100000'},
    "check-key": {"change":
        'S="$2/8.0/amd64/site80.tgz"\n'
        'mkdir /tmp/site && (cd /tmp/site && tar -xzf "$S") &&\n'
        'cp /etc/signify/kuleatest-81-pkg.pub /tmp/site/etc/signify/kuleatest-80-pkg.pub &&\n'
        '(cd /tmp/site && tar -czf "$S" install.site etc/signify/*.pub) &&\n'
        'echo "site set packed anew: etc/signify/kuleatest-80-pkg.pub holds the key kuleatest-81-pkg"'},
    "check-file-added": {"change":
        'echo "TEST" >"$2/kulea/added" && echo "the file kulea/added written"'},
    "check-size": {"grow": True},
}


def finished(name):
    """The checksum of the finished image of the case NAME, from its outcome."""
    for line in common.read(os.path.join(RESULTS, name, "outcome")).decode().splitlines():
        if line.startswith("image sha256 on the host"):
            return line.split()[-1]
    rig.fail(f"the case {name} has no finished image")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def specification(case):
    """The media specification of the case, as text."""
    lines = common.read(os.path.join(HERE, "media.spec")).decode("ascii").splitlines()
    out, sets_written = [], False
    for line in lines:
        words = line.split()
        if words and words[0] in case.get("spec", {}):
            line = f"{words[0]} {case['spec'][words[0]]}"
        if words[:1] == ["set-file"] and "sets" in case:
            if not sets_written:
                out += [f"set-file {n}" for n in case["sets"]]
                sets_written = True
            continue
        out.append(line)
    return "".join(line + "\n" for line in out)


def image_bytes(text):
    value = {w[0]: w[1] for w in (line.split() for line in text.splitlines())
             if len(w) == 2 and not w[0].startswith("#")}
    sectors = 64 + int(value["esp-sectors"]) + \
        (int(value["environment-MiB"]) + int(value["content-MiB"])) * 2048
    return sectors * 512


def run_disks(name, work="12G", size=None, second=INPUTS, second_format="qcow2"):
    guest7.check(ASM)
    directory = os.path.join(RUNDISKS, name)
    if os.path.exists(directory):
        rig.fail(f"the run disks {name} exist already")
    os.makedirs(directory, mode=0o700)
    env = os.path.join(directory, "env.qcow2")
    common.overlay(os.path.join(GUESTS, ASM + ".qcow2"), env)
    shutil.copyfile(os.path.join(GUESTS, ASM + ".vars.fd"), os.path.join(directory, "env.vars.fd"))
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", second_format,
                    "-b", os.path.abspath(second), os.path.join(directory, "env-second.qcow2")],
                   check=True)
    if size:
        common.blank(os.path.join(directory, "env-third.qcow2"), work)
        common.blank(os.path.join(directory, "env-fourth.qcow2"), size)
    return directory, env


class Results:
    def __init__(self, name):
        self.final = os.path.join(RESULTS, name)
        self.directory = self.final + ".part"
        shutil.rmtree(self.directory, ignore_errors=True)
        os.makedirs(self.directory, mode=0o700)
        self.lines = []

    def take(self, stage, result):
        """Keep the files of a run. Return its status, or stop."""
        if result is None or result.problems:
            rig.fail(f"the run of the stage {stage} did not end well")
        source = os.path.join(result.run, "o")
        for n in sorted(os.listdir(source)):
            shutil.copyfile(os.path.join(source, n), os.path.join(self.directory, n))
        shutil.copyfile(os.path.join(result.run, "serial.log"),
                        os.path.join(self.directory, f"{stage}.serial"))
        self.note(f"{stage} {result.status}")
        return result.status

    def note(self, line):
        self.lines.append(line)
        with open(os.path.join(self.directory, "outcome"), "w", encoding="ascii") as f:
            f.write("".join(x + "\n" for x in self.lines))
        print(line)

    def close(self):
        os.rename(self.directory, self.final)


def content_files():
    return [(n, common.read(os.path.join(HERE, "content", n))) for n in CONTENT]


def snapshot_files(which):
    names = ["bsd.rd"] if which == "bsd.rd" else ["bsd.rd", "SHA256.sig"]
    return [(f"snapshot-{n.lower() if n != 'SHA256.sig' else 'sha256.sig'}",
             common.read(os.path.join(SNAPSHOT, n))) for n in names]


def assembly(name, case):
    results = Results(name)
    text = specification(case)
    directory, env = run_disks(name, case.get("work", "12G"), image_bytes(text))

    files = common.job_files("prepare")
    files += [("assemble.sh", common.read(os.path.join(HERE, "assemble.sh"))),
              ("media.spec", text.encode("ascii"))] + content_files()
    if "mutate" in case:
        script = FLIP + case["mutate"] + "\n"
        if "snapshot" in case:
            files += snapshot_files(case["snapshot"])
            script = script.replace("snapshot-SHA256.sig", "snapshot-sha256.sig")
        files.append(("mutate.sh", script.encode()))
    disks = ["second-disk", "further-disks"]
    actions, console = None, []
    if "console" in case:
        actions = {"console-*": common.common7.console("root", common.ROOT_PASSWORD, None)}
        console = [("at-console", b""),
                   ("console-lib.sh", common.read(os.path.join(HERE, "console-lib.sh")))]
        files += console
    run = common.run_job(ASM, f"{name}-prepare", files, disk=env, options=disks, limit=2400,
                         actions=actions)
    if run is not None and run.status == 9:
        rig.fail("the change of the inputs of the case was not made")
    status = results.take("prepare", run)
    if status == 0:
        listing = common.read(os.path.join(results.directory, "content.list"))
        signing = common.job_files("sign", [("content.list", listing)])
        status = results.take("sign", common.run_job(BUILD, f"{name}-sign", signing, limit=900))
    else:
        status = None
    if status == 0:
        files = common.job_files("assemble")
        files += [("content.list.sig",
                   common.read(os.path.join(results.directory, "content.list.sig"))),
                  ("lib-read.sh", common.read(os.path.join(HERE, "lib-read.sh")))]
        if "during" in case:
            files.append(("during.sh", (case["during"] + "\n").encode()))
        if "again" in case:
            files.append(("again", b""))
        if "second-spec" in case:
            files.append(("media.spec",
                          specification({"spec": case["second-spec"]}).encode("ascii")))
        if "between" in case:
            files.append(("mutate.sh", (FLIP + case["between"] + "\n").encode()))
        files += console
        run = common.run_job(ASM, f"{name}-assemble", files, disk=env, options=disks,
                             limit=3600, actions=actions)
        if run is not None and run.status == 9:
            rig.fail("the change of the inputs of the case was not made")
        status = results.take("assemble", run)
        if status == 0 and os.path.exists(os.path.join(results.directory, "image.sha256")):
            os.makedirs(IMAGES, mode=0o700, exist_ok=True)
            image = os.path.join(IMAGES, name + ".img")
            subprocess.run(["qemu-img", "convert", "-f", "qcow2", "-O", "raw",
                            os.path.join(directory, "env-fourth.qcow2"), image], check=True)
            guest = common.read(os.path.join(results.directory, "image.sha256")).decode().strip()
            host = sha256(image)
            results.note(f"image size {os.path.getsize(image)}")
            results.note(f"image sha256 in the guest {guest}")
            results.note(f"image sha256 on the host  {host}")
            if host != guest:
                rig.fail("the image of the host is not the image of the guest")
    shutil.rmtree(directory)
    results.close()


def check(name):
    """The action "check" on a copy of the image of the case "good"."""
    case = CHECKS[name]
    image = os.path.join(IMAGES, "good.img")
    results = Results(name)
    directory, env = run_disks(name, "12G", "1M", second=image, second_format="raw")
    files = common.job_files("check")
    files += [("assemble.sh", common.read(os.path.join(HERE, "assemble.sh"))),
              ("media.spec", specification(CASES["good"]).encode("ascii")),
              ("finished.sha256", (finished("good") + "\n").encode())]
    if "change" in case:
        files.append(("change.sh", (FLIP + case["change"] + "\n").encode()))
    if "grow" in case:
        files.append(("grow", b""))
    actions = None
    if "console" in case:
        actions = {"console-*": common.common7.console("root", common.ROOT_PASSWORD, None)}
        files += [("at-console", b""),
                  ("console-lib.sh", common.read(os.path.join(HERE, "console-lib.sh")))]
    run = common.run_job(ASM, name, files, disk=env,
                         options=["second-disk", "further-disks"], limit=3600, actions=actions)
    if run is not None and run.status == 9:
        rig.fail("the change of the copy of the case was not made")
    results.take("check", run)
    shutil.rmtree(directory)
    results.close()


def keys(name):
    """Row K-5: the public keys elsewhere on the image of the case "good"."""
    image = os.path.join(IMAGES, "good.img")
    results = Results(name)
    directory, env = run_disks(name, second=image, second_format="raw")
    files = common.job_files("keys", [("finished.sha256", (finished("good") + "\n").encode())])
    results.take("keys", common.run_job(ASM, name, files, disk=env,
                                        options=["second-disk"], limit=3600))
    shutil.rmtree(directory)
    results.close()


def closure(name):
    """Row A-6, on the image of the case "good"."""
    image = os.path.join(IMAGES, "good.img")
    listing = common.read(os.path.join(RESULTS, "good", "a3-listing.txt")).decode()
    packages = [os.path.basename(x.split()[1])[:-4] for x in listing.splitlines()
                if x.split()[1].startswith("8.0/packages/amd64/")]
    wanted = [line.split()[1] for line in specification(CASES["good"]).splitlines()
              if line.split()[:1] == ["package"]]
    results = Results(name)
    directory, env = run_disks(name, second=image, second_format="raw")
    files = common.job_files("closure", [
        ("names.txt", "".join(n + "\n" for n in wanted).encode()),
        ("set.txt", "".join(n + "\n" for n in packages).encode())])
    results.take("closure", common.run_job(ASM, name, files, disk=env,
                                           options=["second-disk"], limit=3600))
    shutil.rmtree(directory)
    results.close()


def snapshot(name):
    """Row R-6, the readings of the two files."""
    results = Results(name)
    directory, env = run_disks(name)
    files = common.job_files("snapshot")
    files += snapshot_files("both")
    files += [("assemble.sh", common.read(os.path.join(HERE, "assemble.sh"))),
              ("media.spec", specification(CASES["good"]).encode("ascii"))]
    results.take("snapshot", common.run_job(ASM, name, files, disk=env,
                                            options=["second-disk"], limit=900))
    shutil.rmtree(directory)
    results.close()


def main():
    a = sys.argv[1:]
    special = {"closure": closure, "snapshot": snapshot, "k5-keys": keys}
    if a == ["list"]:
        print(" ".join([*CASES, *CHECKS, *special]))
        return 0
    if not a or any(n not in CASES and n not in CHECKS and n not in special for n in a):
        rig.fail("usage: 30-run.py CASE... | list")
    os.makedirs(RESULTS, mode=0o700, exist_ok=True)
    for name in a:
        if os.path.isdir(os.path.join(RESULTS, name)):
            print(f"{name}: has results, skipped")
            continue
        print(f"=== case {name}")
        if name in special:
            special[name](name)
        elif name in CHECKS:
            check(name)
        else:
            assembly(name, CASES[name])
    return 0


if __name__ == "__main__":
    sys.exit(main())
