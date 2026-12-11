#!/usr/bin/env python3
"""VT-044, WP-8: demonstration that the procedure fails.

usage: python3 -I validation/vt-044/80-demonstrate.py [--evidence NAME]

Uses the measurements of the work area: vt044-a2-A4-1 (state A, judged
without a failure), vt044-b1-B3-1 (state B), and vt044-d2-D2-1 (state A
after the five additions of RFC 002, section 5.5, made in the guest by
guest-additions.sh). Each case is judged by 70-judge.py, the one command of
the task, and must end with exit status 1 and exactly the expected results:

  D2         the measurement of run D2 itself: the five additions (six
             objects) are not explained;
  copy 1-5   a copy of A4-1 with one addition of D2, taken over from the
             measurement of D2: each alone fails;
  pattern    a copy of A4-1 or B3-1 with an object in the directory of a
             pattern rule that its mechanism does not write;
  deviation  D2 with a deviation list that registers /etc/vt044-added.conf:
             that object is a deviation, the others still fail; and A4-1 with
             a deviation list whose entry matches no object.

The copies and the deviation lists are made here, in the work area
(vt044-copies/), with a .info file that names them copies. Every copied line
comes from a measurement or is written by this program; no copy leaves the
work area. The evidence names no checksum.
"""

import hashlib
import os
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

HERE = "validation/vt-044"
EVIDENCE = HERE + "/evidence"
M = os.path.join(records.WORK, "measurements")
COPIES = os.path.join(records.WORK, "vt044-copies")
JUDGE_WORK = os.path.join(records.WORK, "vt044-judge")
REFERENCE = os.path.join(records.WORK, "reference", "vt027-a.txt")

A = "vt044-a2-A4-1"
B = "vt044-b1-B3-1"
D = "vt044-d2-D2-1"
SETUP = {
    # base: the options of 70-judge.py for a measurement of the same session
    A: ["--makedev", f"{M}/vt044-a2-A4-dev.txt", "--answers", f"{M}/vt044-a2-A4-answers.txt",
        "--answers-measurement", f"{M}/{A}.txt", "--other", f"{M}/vt044-a1-A3-1.txt"],
    D: ["--makedev", f"{M}/vt044-d2-D2-dev.txt", "--answers", f"{M}/vt044-d2-D2-answers.txt",
        "--answers-measurement", f"{M}/{D}.txt", "--other", f"{M}/vt044-a2-A4-1.txt"],
    B: ["--makedev", f"{M}/vt044-b1-B3-dev.txt", "--answers", f"{M}/vt044-b1-B3-answers.txt",
        "--answers-measurement", f"{M}/{B}.txt", "--other", f"{M}/vt027-b2-B2-1.txt",
        "--patches"] + sorted(os.path.join(M, f) for f in os.listdir(M)
                              if f.startswith("vt027-b1-P-") and f.endswith(".txt")),
}
ADDITIONS = ["/usr/bin/vt044-setuid", "/etc/vt044-added.conf", "/dev/sd0a", "/dev/vt044-disk",
             "/usr/local/bin/vt044-tool", "/etc/ssh/ssh_host_ed25519_key"]
# With the private key readable by others, ssh-keygen -y refuses it
# (usr.bin/ssh/authfile.c:81-102): the guest derives no public key, and the
# public key file fails as well.
KEY_PAIR = ["/etc/ssh/ssh_host_ed25519_key.pub"]
# Run D2 only: the rig delivered guest-additions.sh as /tmp/rig.sh before the
# measurement (validation/vt-032/rig.py, run_file); no program of the
# release writes it.
RIG_FILE = ["/tmp/rig.sh"]


def lines_of(name):
    with open(os.path.join(M, name + ".txt"), encoding="ascii") as f:
        return f.read().split("\n")[:-1]


def record_line(lines, path):
    encoded = records.encode(path.encode())
    found = [line for line in lines if line.split(" ")[1:2] == [encoded]
             and not line.startswith(("# ", "x ", "v "))]
    if len(found) != 1:
        records.fail(f"the measurement has no single record of {path}")
    return found[0]


def made(kind, path, mode, uid, gid, content=None, rdev="-"):
    """A record written by this program; a file gets a content of its own."""
    if content is None:
        fields = records.record(kind, path.encode(), int(mode, 8), uid, gid, rdev=rdev)
    else:
        fields = records.record(kind, path.encode(), int(mode, 8), uid, gid, len(content),
                                hashlib.sha256(content).hexdigest(), rdev=rdev)
    if records.check_fields(fields):
        records.fail(f"the record of {path} is not valid: {records.check_fields(fields)}")
    return " ".join(fields)


def copy(name, base, take=(), add=(), note=""):
    """A copy of the measurement BASE: records of D2 for the paths TAKE
    (added or replacing the record of the same path), and the records ADD."""
    lines = lines_of(base)
    d2 = lines_of(D) if take else []
    for path in take:
        new = record_line(d2, path)
        encoded = records.encode(path.encode())
        lines = [l for l in lines if l.startswith(("# ", "x ", "v ")) or
                 l.split(" ")[1] != encoded]
        lines.append(new)
    lines += list(add)
    os.makedirs(COPIES, mode=0o700, exist_ok=True)
    target = os.path.join(COPIES, name + ".txt")
    with open(target, "w", encoding="ascii") as out:
        out.write("\n".join(lines) + "\n")
    with open(target[:-4] + ".info", "w", encoding="ascii") as out:
        out.write(f"copy\tof {base}, made by validation/vt-044/80-demonstrate.py\n"
                  f"change\t{note}\n")
    return target


def deviations(name, entries):
    os.makedirs(COPIES, mode=0o700, exist_ok=True)
    target = os.path.join(COPIES, name + ".txt")
    with open(target, "w", encoding="utf-8") as out:
        out.write("# copy of a deviation list for WP-8 of VT-044\n")
        out.write("".join("\t".join(e) + "\n" for e in entries))
    return target


def values_of(line):
    """The values of a deviation entry: every attribute of the object."""
    f = line.split(" ")
    names = ["type", "mode", "uid", "gid"] + {"f": ["size", "sha256"], "l": ["target"],
                                              "c": ["rdev"], "b": ["rdev"]}.get(f[0], [])
    index = {"type": 0, "mode": 2, "uid": 3, "gid": 4, "size": 5, "sha256": 6, "target": 7,
             "rdev": 8}
    return ",".join(f"{n}={f[index[n]]}" for n in names)


def judge(case, measurement, base, extra=()):
    command = [sys.executable, "-I", HERE + "/70-judge.py", case, REFERENCE, measurement] \
        + SETUP[base] + list(extra)
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode not in (0, 1):
        sys.stderr.write(done.stdout + done.stderr)
        records.fail(f"70-judge.py did not run for {case}")
    results = {}
    with open(os.path.join(JUDGE_WORK, f"{case}-results.txt"), encoding="utf-8") as f:
        for line in f:
            path, _, result, rule, reason = line.rstrip("\n").split("\t", 4)
            results[path] = (result, rule, reason)
    unused = "entries of the deviation list that match no object" in done.stdout
    return done.returncode, results, unused


def main():
    args = sys.argv[1:]
    evidence = args[1] if args[:1] == ["--evidence"] and len(args) == 2 else None
    records.check_place()
    d2 = lines_of(D)
    cases = []

    # The unchanged bases: what they hold that is not explained is expected in
    # every copy of them.
    base_failures = {}
    for base, label in ((A, "base-A4"), (B, "base-B3")):
        _, results, _ = judge(label, f"{M}/{base}.txt", base)
        base_failures[base] = {p for p, r in results.items() if r[0] == "not explained"}

    # The run D2 itself.
    cases.append(("D2", f"{M}/{D}.txt", D, [], "the five additions made in the guest",
                  set(ADDITIONS + KEY_PAIR + RIG_FILE), set(), False))

    # Each addition alone.
    single = [("copy-1-setuid", ["/usr/bin/vt044-setuid"], "1: set-user-ID program in /usr/bin", A),
              ("copy-2-etc", ["/etc/vt044-added.conf"], "2: file in /etc", A),
              ("copy-3a-mode", ["/dev/sd0a"], "3: device node with other access rights", A),
              ("copy-3b-disk", ["/dev/vt044-disk"], "3: added node with the numbers of a disk", A),
              ("copy-4-local", ["/usr/local/bin/vt044-tool"], "4: file in /usr/local/bin", A),
              ("copy-5-key", ["/etc/ssh/ssh_host_ed25519_key"], "5: key file with wider access rights", D)]
    for name, take, note, answers in single:
        target = copy(name, A, take=take, note=note)
        # The answers of D2 for the key of D2; else those of A4.
        expected = set(take) | (set(KEY_PAIR) if take == ADDITIONS[5:] else set())
        cases.append((name, target, answers, [], note, expected | base_failures[A], set(), False))

    # A path in the directory of each pattern rule that the mechanism does not write.
    text = b"VT-044 copy\n"
    patterns = [
        ("pattern-D-1", A, made("c", "/dev/vt044-node", "0600", "0", "0", rdev="2:12"),
         "/dev/vt044-node", "D-1 makedev: a node that MAKEDEV does not make"),
        ("pattern-R-16", A, made("f", "/var/db/acpi/vt044", "0644", "0", "0", text),
         "/var/db/acpi/vt044", "R-16 acpi-tables: not the name of a table"),
        ("pattern-R-16b", A, made("f", "/var/db/acpi/XXXX.12", "0644", "0", "0", text),
         "/var/db/acpi/XXXX.12", "R-16 acpi-tables: a table number after a gap; then no "
         "table is accepted"),
        ("pattern-R-23", A, made("f", "/var/run/rc.d/vt044", "0644", "0", "0", text),
         "/var/run/rc.d/vt044", "R-23 rc-runfiles: no script /etc/rc.d/vt044"),
        ("pattern-R-23b", A, made("f", "/var/run/rc.d/sshd", "0644", "0", "0", text),
         "/var/run/rc.d/sshd", "R-23 rc-runfiles: sshd, which rc.conf.local does not start"),
        ("pattern-S-1", A, made("d", "/tmp/run/user/4242", "0700", "4242", "4242"),
         "/tmp/run/user/4242", "S-1 xdg-rundir: no account 4242"),
        ("pattern-P-9", A, made("d", "/var/spool/smtpd/queue/xy", "0700", "103", "0"),
         "/var/spool/smtpd/queue/xy", "P-9 smtpd-buckets: not two hexadecimal digits"),
        ("pattern-P-10", A, made("d", "/var/spool/smtpd/purge/4294967296", "0700", "103", "0"),
         "/var/spool/smtpd/purge/4294967296", "P-10 smtpd-purge: above 32 bits"),
        ("pattern-Y-1", B, made("d", "/var/syspatch/80-036_vt044", "0755", "0", "7"),
         "/var/syspatch/80-036_vt044", "Y-1 syspatch-dirs: no installed patch 036_vt044"),
        ("pattern-Y-2", B, made("f", "/var/syspatch/80-001_ppp/vt044.tgz", "0644", "0", "0", text),
         "/var/syspatch/80-001_ppp/vt044.tgz", "Y-2 syspatch-rollback: not rollback.tgz"),
    ]
    tables = {l.split(" ")[1] for l in lines_of(A)
              if l.startswith("f /var/db/acpi/") and not l.startswith("f /var/db/acpi/headers ")}
    for name, base, line, path, note in patterns:
        target = copy(name, base, add=[line], note=note)
        expected = {path} | base_failures[base] | (tables if name == "pattern-R-16b" else set())
        cases.append((name, target, base, [], note, expected, set(), False))

    # The deviation list.
    added = record_line(d2, "/etc/vt044-added.conf")
    dev1 = deviations("deviations-etc", [("/etc/vt044-added.conf", values_of(added),
                                          "WP-8: an added file, registered",
                                          "accepted for the demonstration")])
    cases.append(("deviation-etc", f"{M}/{D}.txt", D, ["--deviations", dev1],
                  "D2 with an entry for /etc/vt044-added.conf",
                  set(ADDITIONS + KEY_PAIR + RIG_FILE) - {"/etc/vt044-added.conf"},
                  {"/etc/vt044-added.conf"}, False))
    dev2 = deviations("deviations-unused", [("/etc/vt044-absent.conf", values_of(added),
                                             "WP-8: an entry without an object",
                                             "accepted for the demonstration")])
    cases.append(("deviation-unused", f"{M}/{A}.txt", A, ["--deviations", dev2],
                  "A4-1 with an entry that matches no object", base_failures[A], set(), True))

    lines = ["Demonstration that the procedure fails (VT-044, WP-8)", "",
             f"Base measurements: {A} (state A), {B} (state B); run D2: {D}.",
             "Copies: vt044-copies/ in the work area, made by this program.",
             "Not explained in the unchanged bases, and so expected in their copies: "
             f"A4-1: {', '.join(sorted(base_failures[A])) or 'none'}; "
             f"B3-1: {', '.join(sorted(base_failures[B])) or 'none'}.", "",
             "case\tchange\texit\tnot explained\tdeviation\tentry without object\tas expected"]
    failed = False
    for name, measurement, base, extra, note, expected, expected_dev, expected_unused in cases:
        status, results, unused = judge(name, measurement, base, extra)
        not_explained = {p for p, r in results.items() if r[0] == "not explained"}
        deviation = {p for p, r in results.items() if r[0] == "deviation"}
        ok = (status == 1 and not_explained == expected and deviation == expected_dev
              and unused == expected_unused)
        failed |= not ok
        lines.append(f"{name}\t{note}\t{status}\t{', '.join(sorted(not_explained)) or '-'}\t"
                     f"{', '.join(sorted(deviation)) or '-'}\t{'yes' if unused else 'no'}\t"
                     f"{'yes' if ok else 'NO'}")
        for path in sorted(not_explained):
            lines.append(f"  {path}: {results[path][2]}")
    lines += ["", "Result: " + ("a case did NOT end as expected" if failed else
                                "every case ends with exit status 1 and exactly the expected results")]
    print("\n".join(lines))
    if evidence:
        records.write_text(f"{EVIDENCE}/{evidence}.txt", lines)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
