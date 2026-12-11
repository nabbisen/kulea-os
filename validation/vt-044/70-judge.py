#!/usr/bin/env python3
"""VT-044: one result for every object of a measurement.

usage: python3 -I validation/vt-044/70-judge.py [options] STATE REFERENCE MEASUREMENT

  STATE        name of the judgment (letters, digits, hyphens): the name of
               the files in the work area
  REFERENCE    reference list of VT-027 (work area)
  MEASUREMENT  a measurement accepted by 55-extract.py of VT-027

  --other FILE           measurement of another start of the same state, for
                         the comparison of VT-027 (relinked files)
  --patches FILE...      measurements of the members of the installed patches
                         (VT-027, measurements/vt027-b1-P-*.txt), oldest first
  --makedev FILE         what MAKEDEV made in an empty directory of the same
                         guest (label ...-dev of 50-session.py)
  --answers FILE         answers of guest-answers.sh (55-answers.py)
  --answers-measurement FILE
                         the measurement of the session of the answers. An
                         answer is used for an object only when the object
                         has the same record there as in MEASUREMENT.
  --rules FILE           default validation/vt-044/rules.txt
  --areas FILE           default validation/vt-044/areas.txt
  --deviations FILE      default validation/vt-044/deviations.txt
  --response FILE        default validation/vt-032/install.conf
  --reference-etc DIR    as in 70-compare.py of VT-027
  --evidence NAME        also write validation/vt-044/evidence/NAME.txt

The one command of the task (H-002-01, design rule 1):

  1. Paths of the reference: the comparison of VT-027,
     validation/vt-027/70-compare.py, runs unchanged as a program of its own.
     It receives the entries of the deviation list whose path the reference
     holds.
  2. Every object of the measurement that the reference does not hold gets
     exactly one result:
       mechanism       a rule of this task accepted it;
       patch member    it equals the member of the newest installed patch
                       that holds its path (state B);
       deviation       an entry of the deviation list accepted it;
       not explained   none of these.
     An object that MAKEDEV made and that the measurement lacks is a result
     as well (not explained).
  3. With patch measurements (WP-6): every member of an installed patch that
     the reference does not hold has to be installed and equal, or be one
     that syspatch(8) does not install (the relinking directory of the
     kernel that does not run, usr.sbin/syspatch/syspatch.sh:48-53).

The order for one object: the list of areas must cover its directory; an
installed patch that holds the path decides alone; then the rules that name
the path or whose pattern produces it, in the order of the file; then the
deviation list.

A rule names one path or one pattern. A pattern is a function below that
returns the paths that its mechanism writes, and names the directories in
which they lie; a produced path outside them is a defect of the program. The
program refuses a rule for a path of the reference, a pattern that can reach
into a closed area, a source line that release/src does not have, and an
attribute that is neither a value nor a named check. Exit status 1 when the
comparison of VT-027 fails, when a result is "not explained", when an entry
of the deviation list matches nothing, or when WP-6 finds a member that is
not installed without a reason.

No output names a checksum of an object that no set and no patch holds
(H-002-01, section 6): the lists show type, mode, owner, group, size, link
target, and device numbers. The full results go to the work area.
"""

import argparse
import collections
import fnmatch
import hashlib
import importlib.util
import os
import re
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

HERE = "validation/vt-044"
EVIDENCE = HERE + "/evidence"
JUDGE_WORK = os.path.join(records.WORK, "vt044-judge")
MIRROR = os.path.join(records.LOCAL, "amd64")
PID_MAX = 99999                  # sys/sys/proc.h:503


def load_compare():
    """The comparison of VT-027 as a module, for its reader of measurements
    and of the response file. The file is read, not changed."""
    spec = importlib.util.spec_from_file_location(
        "vt027_compare", "validation/vt-027/70-compare.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C27 = load_compare()
Measurement = C27.Measurement
INDEX = C27.INDEX

MECHANISMS = ("installer", "start script", "running program", "sign-in",
              "kernel relinking", "library relinking", "MAKEDEV", "syspatch")
TREATMENTS = ("closed", "rules", "devices")
SCOPES = ("tree", "directory")


class CheckFailed(Exception):
    """A requirement of a rule does not hold. The text says why."""


def text(path):
    """An encoded path of a measurement as text."""
    return records.decode(path).decode("latin-1")


def key(path):
    return records.encode(path.encode("latin-1"))


def parent(path):
    if path == "/":
        return "/"
    return path.rsplit("/", 1)[0] or "/"


def components(path):
    return [c for c in path.split("/") if c]


# -- areas ---------------------------------------------------------------------

class Area:
    def __init__(self, fields, number):
        self.path, self.scope, self.treatment, self.reason = fields
        self.number = number


def load_areas(path):
    areas, seen = [], set()
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            where = f"{path}, line {number}"
            if len(fields) != 4:
                records.fail(f"{where}: {len(fields)} fields instead of 4")
            area = Area(fields, number)
            if not area.path.startswith("/") or (area.path != "/" and area.path.endswith("/")) \
                    or any(c in area.path for c in "*?[\\"):
                records.fail(f"{where}: not a literal absolute directory path")
            if area.scope not in SCOPES or area.treatment not in TREATMENTS:
                records.fail(f"{where}: unknown scope or treatment")
            if area.path == "/" and area.scope == "tree":
                records.fail(f"{where}: the scope tree of / would cover every directory")
            if not area.reason.strip():
                records.fail(f"{where}: no reason")
            if area.path in seen:
                records.fail(f"{where}: the directory occurs twice")
            seen.add(area.path)
            areas.append(area)
    return areas


def area_of_directory(areas, directory):
    """The entry for the directory itself, or else the deepest entry of
    scope tree above it."""
    best = None
    for area in areas:
        if area.path == directory:
            return area
        if area.scope == "tree" and directory.startswith(area.path + "/"):
            if best is None or len(area.path) > len(best.path):
                best = area
    return best


def area_of(areas, path):
    return area_of_directory(areas, parent(path))


def could_reach(directory_glob, area_path, scope):
    """True when a directory of a pattern (its components may hold *) can be
    the area (scope directory) or lie in it (scope tree)."""
    d, a = components(directory_glob), components(area_path)
    if scope == "directory":
        return len(d) == len(a) and all(fnmatch.fnmatchcase(x, y) for x, y in zip(a, d))
    return len(d) >= len(a) and all(fnmatch.fnmatchcase(x, y) for x, y in zip(a, d))


# -- patterns ------------------------------------------------------------------------
# A pattern returns the set of paths that its mechanism writes, computed from
# the rule of naming in the sources and from what the reference and the
# measurement show; it matches no more than the mechanism writes (H-002-01,
# design rule 4).

def pattern_makedev(ctx):
    """Every object that MAKEDEV made in the empty directory, below /dev."""
    if ctx.makedev is None:
        return set()
    return {"/dev" + text(p) for p in ctx.makedev.objects}


def pattern_rc_runfiles(ctx):
    """rc.subr writes /var/run/rc.d/NAME for the daemon of the script
    /etc/rc.d/NAME of the sets that rc(8) started."""
    found = set()
    for path, fields in ctx.reference.items():
        match = re.fullmatch(r"/etc/rc\.d/([A-Za-z0-9_]+)", text(path))
        if match and fields[0] == "f":
            found.add("/var/run/rc.d/" + match.group(1))
    return found


ACPI_TABLE = re.compile(r"/var/db/acpi/([A-Z0-9]{4})\.(0|[1-9][0-9]{0,2})")


def acpi_tables(ctx):
    """The files SIGNATURE.N of the measurement: {N: [path, ...]}."""
    tables = {}
    for path in ctx.measurement.objects:
        match = ACPI_TABLE.fullmatch(text(path))
        if match:
            tables.setdefault(int(match.group(2)), []).append(text(path))
    return tables


def pattern_acpi_tables(ctx):
    """acpidump -o /var/db/acpi/ writes SIGNATURE.N for each table, the four
    characters of the signature and N counting the tables from 0
    (usr.sbin/acpidump/acpidump.c:361-382). The tables are accepted only when
    their numbers are 0 to K-1, each once; otherwise none is. The check
    acpi-table binds them to the tables that the kernel names."""
    tables = acpi_tables(ctx)
    if sorted(tables) == list(range(len(tables))) and all(len(v) == 1 for v in tables.values()):
        return {v[0] for v in tables.values()}
    return set()


def pattern_smtpd_buckets(ctx):
    """The queue of smtpd(8) makes the bucket of a message, named by the
    high byte of the message identifier in two lowercase hexadecimal digits."""
    return {f"/var/spool/smtpd/queue/{n:02x}" for n in range(256)}


def pattern_smtpd_purge(ctx):
    """At its start the queue of smtpd(8) renames temporary/ and incoming/ to
    purge/N, N an unsigned 32-bit random number in decimal."""
    found = set()
    for path in ctx.measurement.objects:
        match = re.fullmatch(r"/var/spool/smtpd/purge/(0|[1-9][0-9]{0,9})", text(path))
        if match and int(match.group(1)) < 2 ** 32:
            found.add(text(path))
    return found


def pattern_xdg_rundir(ctx):
    """login_cap(3) makes /tmp/run/user/UID at a sign-in of the account UID
    of the measured /etc/master.passwd."""
    return {f"/tmp/run/user/{uid}" for uid, _ in ctx.accounts()}


def pattern_syspatch_dirs(ctx):
    """syspatch(8) makes /var/syspatch/REV-NNN_NAME for each patch."""
    return {f"/var/syspatch/{ctx.patch_directory(name)}" for name in ctx.patch_names()}


def pattern_syspatch_rollback(ctx):
    """syspatch(8) writes rollback.tgz into the directory of each patch."""
    return {f"/var/syspatch/{ctx.patch_directory(name)}/rollback.tgz"
            for name in ctx.patch_names()}


PATTERNS = {
    # name: (function, the directories in which its paths lie)
    "makedev": (pattern_makedev, ("/dev", "/dev/*")),
    "rc-runfiles": (pattern_rc_runfiles, ("/var/run/rc.d",)),
    "acpi-tables": (pattern_acpi_tables, ("/var/db/acpi",)),
    "smtpd-buckets": (pattern_smtpd_buckets, ("/var/spool/smtpd/queue",)),
    "smtpd-purge": (pattern_smtpd_purge, ("/var/spool/smtpd/purge",)),
    "xdg-rundir": (pattern_xdg_rundir, ("/tmp/run/user",)),
    "syspatch-dirs": (pattern_syspatch_dirs, ("/var/syspatch",)),
    "syspatch-rollback": (pattern_syspatch_rollback, ("/var/syspatch/*",)),
}


def run_pattern(ctx, name):
    function, directories = PATTERNS[name]
    paths = function(ctx)
    for path in paths:
        if not any(could_reach(d, parent(path), "directory") for d in directories):
            records.fail(f"pattern {name} produced {path} outside its directories")
    return paths


# -- context ------------------------------------------------------------------------------

class Context:
    def __init__(self, args, reference):
        self.reference = reference
        self.release_verified = False
        self.measurement = Measurement(args.measurement)
        self.patches = []
        for patch_file in args.patches:
            stem = os.path.basename(patch_file)[:-4]
            if "-P-" not in stem:
                records.fail(f"{patch_file}: not a measurement of patch members")
            self.patches.append((stem.split("-P-", 1)[1], Measurement(patch_file)))
        self.makedev = Measurement(args.makedev) if args.makedev else None
        self.answers = read_answers(args.answers) if args.answers else None
        self.answers_measurement = (Measurement(args.answers_measurement)
                                    if args.answers_measurement else None)
        self.response = C27.read_response(args.response)
        self.etc_dir = args.reference_etc or args.reference[:-4] + "-etc"

    def measured(self, path):
        return self.measurement.objects.get(key(path))

    def version(self):
        """Release and kernel configuration from the measured kern.version."""
        match = re.match(r"OpenBSD ([0-9]+)\.([0-9]+) \(([A-Z0-9.]+)\)",
                         self.measurement.values.get("kern.version", ""))
        if not match:
            records.fail("the measurement has no kern.version")
        return match.group(1) + match.group(2), match.group(3)

    def accounts(self):
        """(uid, gid) of the accounts of the measured /etc/master.passwd. Only
        these two fields are read."""
        try:
            data = self.measurement.content(key("/etc/master.passwd"))
        except C27.CheckFailed:
            return []
        found = []
        for line in data.decode("latin-1").split("\n"):
            fields = line.split(":")
            if len(fields) == 10 and fields[2].isdigit() and fields[3].isdigit():
                found.append((int(fields[2]), int(fields[3])))
        return found

    def patch_names(self):
        return [name for name, _ in self.patches]

    def patch_directory(self, name):
        """${_OSrev}-NNN_NAME (usr.sbin/syspatch/syspatch.sh:46, 291)."""
        return f"{self.version()[0]}-{name}"

    def newest_patch_member(self, path):
        found = None
        for name, patch in self.patches:
            fields = patch.objects.get(path)
            if fields is not None and fields[0] in ("f", "l"):
                found = (name, fields)
        return found

    def answer(self, name, *paths):
        """An answer of the guest, when every object that it concerns has the
        same record in the measurement of the answers as in the judged one."""
        if self.answers is None:
            raise CheckFailed("no answers of the guest")
        for path in paths:
            mine = self.measured(path)
            theirs = self.answers_measurement.objects.get(key(path))
            if mine is None or mine != theirs:
                raise CheckFailed(f"{path} is not the same object as in the session of the answers")
        if name not in self.answers:
            raise CheckFailed(f"the guest gave no answer {name}")
        return self.answers[name]

    def reference_content(self, path):
        name = records.encode(path.encode()).replace("/", "\\057")
        try:
            with open(os.path.join(self.etc_dir, name), "rb") as f:
                return f.read()
        except OSError:
            raise CheckFailed(f"no content of {path} from the archives of /etc") from None

    def installed_source(self, relative):
        """A file of release/src that the sets install unchanged at /RELATIVE:
        its content, after a check against the record of the reference."""
        with open(os.path.join(records.RELEASE_SRC, relative), "rb") as f:
            data = f.read()
        ref = self.reference.get(key("/" + relative))
        if ref is None or ref[6] != hashlib.sha256(data).hexdigest():
            raise CheckFailed(f"release/src/{relative} is not the installed /{relative}")
        return data

    def release_file(self, name):
        """SHA256.sig or BUILDINFO of the local copy of the release, after
        signify -C of BUILDINFO against SHA256.sig with the base key that the
        sets install (etc/signify/openbsd-80-base.pub, checked against the
        reference). signify verifies the signature of the list first."""
        if not self.release_verified:
            self.installed_source("etc/signify/openbsd-80-base.pub")
            key = os.path.abspath(os.path.join(records.RELEASE_SRC,
                                               "etc/signify/openbsd-80-base.pub"))
            done = subprocess.run(["signify", "-C", "-q", "-p", key, "-x", "SHA256.sig",
                                   "BUILDINFO"], cwd=MIRROR, capture_output=True, text=True)
            if done.returncode != 0:
                raise CheckFailed("signify -C of BUILDINFO against SHA256.sig of the local "
                                  "copy failed: " + (done.stdout + done.stderr).strip())
            self.release_verified = True
        with open(os.path.join(MIRROR, name), "rb") as f:
            return f.read()


def read_answers(path):
    answers = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            name, _, value = line.rstrip("\n").partition(" ")
            answers[name] = "" if value == "-" else value
    return answers


# -- texts that the host derives --------------------------------------------------------
# Each function (context, path) returns the bytes that the object must hold.

def text_hosts(ctx, path):
    return b"127.0.0.1\tlocalhost\n::1\t\tlocalhost\n"


def text_installurl(ctx, path):
    return b"https://cdn.openbsd.org/pub/OpenBSD\n"


def text_myname(ctx, path):
    return (ctx.response["System hostname"] + ".my.domain\n").encode()


def text_rc_conf_local(ctx, path):
    lines = b""
    if ctx.response.get("Start sshd(8) by default") == "no":
        lines += b"sshd_flags=NO\n"
    if ctx.response.get("Do you want the X Window System to be started by xenodm(1)") == "yes":
        lines += b"xenodm_flags=\n"
    return lines


def text_resolv_conf(ctx, path):
    return b"lookup file bind\n"


def text_hostname_if(ctx, path):
    return b"inet autoconf\ninet6 autoconf\n"


def text_root_forward(ctx, path):
    return (ctx.response["Setup a user"] + "\n").encode()


def text_kernel_sha256(ctx, path):
    kernel = ctx.measured("/bsd")
    if kernel is None or kernel[0] != "f":
        raise CheckFailed("the measurement has no file /bsd")
    return f"SHA256 (/bsd) = {kernel[6]}\n".encode()


def text_installed_sha256(ctx, path):
    """The list of the installation medium: the signed list of the release
    without the lines of the installation images."""
    body = ctx.release_file("SHA256.sig").split(b"\n", 2)[2]
    return b"".join(line + b"\n" for line in body.split(b"\n")
                    if line and b"(install80." not in line)


def text_installed_buildinfo(ctx, path):
    return ctx.release_file("BUILDINFO")


def text_fstab(ctx, path):
    """/etc/fstab of the automatic layout of the root disk, in the order and
    with the options that install.sub writes. The label identifier comes
    from a session whose measurement has the same /etc/fstab."""
    duid = ctx.answer("disk.sd0.duid", path)
    if not re.fullmatch(r"[0-9a-f]{16}", duid):
        raise CheckFailed("the guest gave no label identifier of sd0")
    layout = [("a", "/"), ("l", "/home"), ("d", "/tmp"), ("f", "/usr"),
              ("g", "/usr/X11R6"), ("h", "/usr/local"), ("k", "/usr/obj"),
              ("j", "/usr/src"), ("e", "/var")]
    suid = ("/sbin", "/usr", "/usr/bin", "/usr/sbin", "/usr/libexec", "/usr/local",
            "/usr/X11R6", "/usr/X11R6/bin")
    lines = [f"{duid}.b none swap sw"]
    for part, mount in layout:
        if mount == "/":
            lines.append(f"{duid}.{part} / ffs rw 1 1")
            continue
        options = "rw" + (",wxallowed" if mount == "/usr/local" else "") + ",nodev"
        if mount not in suid:
            options += ",nosuid"
        lines.append(f"{duid}.{part} {mount} ffs {options} 1 2")
    return ("\n".join(lines) + "\n").encode()


def text_pflog_header(ctx, path):
    """The pcap file header of pflogd(8): magic, version 2.4, zone 0,
    accuracy 0, snapshot length 160, link type DLT_PFLOG (117), in the byte
    order of amd64."""
    return struct.pack("<IHHiIII", 0xa1b2c3d4, 2, 4, 0, 0, 160, 117)


def text_dhcp_lease(ctx, path):
    """The lease of dhcpleased(8) in the network of the rig: the user
    network of QEMU gives the guest 10.0.2.15 and names 10.0.2.2 as the
    server; no file name, host name, or domain name."""
    return (b"version: 2\nip: 10.0.2.15\nnext-server: 10.0.2.2\nfilename: \n"
            b"host-name: \ndomain-name: \n")


def unquote(value):
    """A value of an assignment of a script: plain, or in double quotes
    without substitutions. A backslash before another character than
    $ ` " \\ stays in a value in double quotes."""
    if len(value) >= 2 and value[0] == value[-1] == '"':
        value = value[1:-1]
        if re.search(r'[$`"]|\\[$`"\\]', value):
            raise CheckFailed(f"the derivation does not cover the value {value!r}")
        return value
    if re.search(r"[\s$`'\"\\;&|<>()#]", value):
        raise CheckFailed(f"the derivation does not cover the value {value!r}")
    return value


def rc_conf_values(data):
    """The variables of rc.conf as _rc_parse_conf reads them
    (etc/rc.d/rc.subr:39-64): the value up to a #, without blanks around and
    without enclosing quotes."""
    values = {}
    for line in data.decode("latin-1").split("\n"):
        if not re.match(r"[^#=]+=", line):
            continue
        name, _, value = line.partition("=")
        value = value.split("#", 1)[0].strip(" \t")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[name.strip(" \t").lower()] = value
    return values


def text_rc_runfile(ctx, path):
    """What _rc_write_runfile (etc/rc.d/rc.subr:113-128) writes for a daemon
    that rc(8) started, from rc.subr (372-400), rc.conf, rc.conf.local, and
    the script. The derivation covers scripts that set only daemon before
    reading rc.subr and pexp or rc_reload after it, with empty flags; it
    refuses every other case."""
    name = path.rsplit("/", 1)[1]
    values = rc_conf_values(ctx.installed_source("etc/rc.conf"))
    values.update(rc_conf_values(text_rc_conf_local(ctx, "/etc/rc.conf.local")))
    flags = values.get(f"{name}_flags")
    if flags is None or flags == "NO":
        raise CheckFailed(f"rc.conf and rc.conf.local do not start {name}")
    script = ctx.installed_source(f"etc/rc.d/{name}").decode("latin-1").split("\n")
    ctx.installed_source("etc/rc.d/rc.subr")
    if ". /etc/rc.d/rc.subr" not in script:
        raise CheckFailed(f"/etc/rc.d/{name} does not read rc.subr")
    split = script.index(". /etc/rc.d/rc.subr")
    daemon, pexp, rc_reload = None, None, ""
    for number, line in enumerate(script):
        match = re.match(r"([A-Za-z_][A-Za-z0-9_]*)=(.*)$", line)
        if not match:
            continue
        variable, value = match.group(1), unquote(match.group(2))
        if number < split and variable == "daemon":
            daemon = value
        elif number > split and variable == "pexp":
            pexp = value
        elif number > split and variable == "rc_reload":
            rc_reload = value
        else:
            raise CheckFailed(f"the derivation does not cover {variable} in /etc/rc.d/{name}")
    if daemon is None:
        raise CheckFailed(f"/etc/rc.d/{name} sets no daemon")
    if flags != "":
        raise CheckFailed("the derivation does not cover flags")
    for suffix in ("execdir", "logger", "rtable", "timeout", "user"):
        if values.get(f"{name}_{suffix}"):
            raise CheckFailed(f"the derivation does not cover {name}_{suffix}")
    login_conf = ctx.reference_content("/etc/login.conf").decode("latin-1")
    if re.search(rf"(^|\|){re.escape(name)}[:|]", login_conf, re.M) or \
            key(f"/etc/login.conf.d/{name}") in ctx.reference:
        raise CheckFailed(f"the derivation does not cover a login class {name}")
    lines = ["daemon_class=daemon", "daemon_execdir=", "daemon_flags=", "daemon_logger=",
             "daemon_rtable=0", "daemon_timeout=30", "daemon_user=root",
             f"pexp={pexp if pexp is not None else daemon}", f"rc_reload={rc_reload}",
             "rc_reload_signal=HUP", "rc_stop_signal=TERM", "rc_usercheck="]
    return ("\n".join(lines) + "\n").encode("latin-1")


TEXTS = {
    "hosts": text_hosts,
    "installurl": text_installurl,
    "myname": text_myname,
    "rc-conf-local": text_rc_conf_local,
    "resolv-conf": text_resolv_conf,
    "hostname-if": text_hostname_if,
    "root-forward": text_root_forward,
    "kernel-sha256": text_kernel_sha256,
    "installed-sha256": text_installed_sha256,
    "installed-buildinfo": text_installed_buildinfo,
    "fstab": text_fstab,
    "pflog-header": text_pflog_header,
    "dhcp-lease": text_dhcp_lease,
    "rc-runfile": text_rc_runfile,
}


# -- checks of the content -------------------------------------------------------------
# Each check is a function (context, path, fields, argument) that raises
# CheckFailed; fields are those of the measured object.

def check_size(ctx, path, fields, arg):
    if fields[5] != arg:
        raise CheckFailed(f"size {fields[5]}, the rule requires {arg}")


def check_text(ctx, path, fields, arg):
    data = TEXTS[arg](ctx, path)
    if int(fields[5]) != len(data) or fields[6] != hashlib.sha256(data).hexdigest():
        raise CheckFailed(f"the content is not the text {arg} that the host derives")


def check_same_as_reference(ctx, path, fields, arg):
    ref = ctx.reference.get(key(arg))
    if ref is None or ref[0] != "f":
        raise CheckFailed(f"the reference has no file {arg}")
    if (fields[5], fields[6]) != (ref[5], ref[6]):
        raise CheckFailed(f"the content is not that of {arg} of the sets")


def check_same_as_measured(ctx, path, fields, arg):
    other = ctx.measured(arg)
    if other is None or other[0] != "f" or (fields[5], fields[6]) != (other[5], other[6]):
        raise CheckFailed(f"the content is not that of the measured {arg}")


def check_record_size(ctx, path, fields, arg):
    size, unit = int(fields[5]), int(arg)
    if size == 0 or size % unit:
        raise CheckFailed(f"the size {size} is not a multiple of the record size {unit}")


def check_pid_file(ctx, path, fields, arg):
    """A process number in decimal and a newline: 2 to 6 bytes."""
    if not 2 <= int(fields[5]) <= len(str(PID_MAX)) + 1:
        raise CheckFailed(f"size {fields[5]} is not that of a process number and a newline")


def no_public_key(derived):
    """The guest derives the public key with ssh-keygen -y or openssl; when
    the tool refuses the private key, for example ssh-keygen for a private
    key that others can read (usr.bin/ssh/authfile.c:81-102), the answer is
    the checksum of empty input."""
    if derived == hashlib.sha256(b"").hexdigest():
        raise CheckFailed("the guest derived no public key from the private key "
                          "(the tool refused it or gave no output)")


HOST_KEYS = {
    # type of ssh-keygen -A: (bits, type that ssh-keygen -l prints)
    "rsa": ("3072", "(RSA)"),
    "ecdsa": ("256", "(ECDSA)"),
    "ed25519": ("256", "(ED25519)"),
    "mldsa44_ed25519": ("512", "(MLDSA44-ED25519)"),
}


def check_ssh_host_key(ctx, path, fields, arg):
    """The private key and the public key file belong together, and the key
    has the type and size that ssh-keygen -A makes."""
    bits, kind = HOST_KEYS[arg]
    private = f"/etc/ssh/ssh_host_{arg}_key"
    public = private + ".pub"
    got = (ctx.answer(f"ssh.{arg}.bits", private, public),
           ctx.answer(f"ssh.{arg}.type", private, public))
    derived = ctx.answer(f"ssh.{arg}.derived-public-sha256", private, public)
    in_file = ctx.answer(f"ssh.{arg}.public-file-sha256", private, public)
    if got != (bits, kind):
        raise CheckFailed(f"the key is {got[1]} of {got[0]} bits, not {kind} of {bits}")
    no_public_key(derived)
    if not re.fullmatch(r"[0-9a-f]{64}", derived) or derived != in_file:
        raise CheckFailed("the public key file is not the public key of the private key")
    if ctx.measured(public)[6] != in_file:
        raise CheckFailed("the answer concerns another public key file than the measured one")


OPENSSL_KEYS = {
    # name: (private key, public key, answer of the size, required value)
    "isakmpd": ("/etc/isakmpd/private/local.key", "/etc/isakmpd/local.pub", "isakmpd.bits", "2048"),
    "iked": ("/etc/iked/private/local.key", "/etc/iked/local.pub", "iked.curve", "prime256v1"),
}


def check_openssl_key(ctx, path, fields, arg):
    private, public, size_name, size = OPENSSL_KEYS[arg]
    got = ctx.answer(size_name, private, public)
    derived = ctx.answer(f"{arg}.derived-public-sha256", private, public)
    in_file = ctx.answer(f"{arg}.public-file-sha256", private, public)
    if got != size:
        raise CheckFailed(f"{size_name} is {got}, not {size}")
    no_public_key(derived)
    if not re.fullmatch(r"[0-9a-f]{64}", derived) or derived != in_file:
        raise CheckFailed("the public key file is not the public key of the private key")
    if ctx.measured(public)[6] != in_file:
        raise CheckFailed("the answer concerns another public key file than the measured one")


def check_soii_key(ctx, path, fields, arg):
    lines = ctx.answer("soii.lines", path)
    digits = ctx.answer("soii.hex-digits", path)
    if (lines, digits, fields[5]) != ("1", "32", "33"):
        raise CheckFailed(f"{lines} lines, {digits} lowercase hexadecimal digits, "
                          f"{fields[5]} bytes; openssl rand -hex 16 writes 1, 32, 33")


def check_acpi_table(ctx, path, fields, arg):
    """A table that acpidump wrote: the signatures of all files SIGNATURE.N
    are those that the kernel of the session names in its line "acpi0:
    tables" (sys/dev/acpi/acpi.c:1246-1249), each as often, and one root
    table, XSDT or RSDT, which acpidump writes first, as number 0
    (acpidump.c:548-590, 638-660). The file begins with its signature and has
    the length that its header states, as aml_dump writes it (acpidump.c:70-80,
    361-382). The answers of the guest bind to the tables of their session."""
    if ctx.answers is None:
        raise CheckFailed("no answers of the guest")
    answered = ["/var/db/acpi/" + n[len("acpi.header."):] for n in ctx.answers
                if n.startswith("acpi.header.")]
    if not answered:
        raise CheckFailed("the guest gave no header of an ACPI table")
    if ctx.answer("acpi.kernel-table-lines", *answered) != "1":
        raise CheckFailed("the message buffer of the session of the answers has not exactly "
                          "one line of the ACPI tables")
    kernel = collections.Counter(ctx.answer("acpi.kernel-tables", *answered).split(","))
    measured = {number: ACPI_TABLE.fullmatch(paths[0]).group(1)
                for number, paths in acpi_tables(ctx).items()}
    roots = collections.Counter(measured.values()) - kernel
    if collections.Counter(measured.values()) - roots != kernel or \
            sum(roots.values()) != 1 or measured.get(0) not in ("XSDT", "RSDT") or \
            set(roots) != {measured[0]}:
        raise CheckFailed("the tables are not those that the kernel names, with one root "
                          "table XSDT or RSDT as number 0")
    header = ctx.answer("acpi.header." + path.rsplit("/", 1)[1], path)
    if not re.fullmatch(r"[0-9a-f]{16}", header):
        raise CheckFailed("the guest gave no header of 8 bytes")
    raw = bytes.fromhex(header)
    if raw[:4] != path.rsplit("/", 1)[1][:4].encode():
        raise CheckFailed("the file does not begin with the signature of its name")
    if str(struct.unpack("<I", raw[4:8])[0]) != fields[5]:
        raise CheckFailed(f"size {fields[5]}, the header states "
                          f"{struct.unpack('<I', raw[4:8])[0]}")


def check_makedev(ctx, path, fields, arg):
    """Link target and device numbers as MAKEDEV made them."""
    for name in ("target", "rdev"):
        attribute_makedev(ctx, path, fields, name)


def check_rootdisk(ctx, path, fields, arg):
    """rootdisk_nodes (etc/rc:310-331) makes the node with the major number
    of the root partition and its minor number for 64 partitions. The root
    partition is sd0a: the root disk of the response file, partition a of
    the automatic layout."""
    source = {"b": "/dev/sd0a", "c": "/dev/rsd0a"}[arg]
    measured = ctx.measured(source)
    if measured is None or measured[0] != arg:
        raise CheckFailed(f"the measurement has no node {source}")
    major, minor = measured[8].split(":")
    required = f"{major}:{int(minor) // 16 * 64}"
    if fields[8] != required:
        raise CheckFailed(f"device {fields[8]}, rootdisk_nodes makes {required}")


CONTENT_CHECKS = {
    "size": check_size,
    "text": check_text,
    "same-as-reference": check_same_as_reference,
    "same-as-measured": check_same_as_measured,
    "record-size": check_record_size,
    "pid-file": check_pid_file,
    "ssh-host-key": check_ssh_host_key,
    "openssl-key": check_openssl_key,
    "soii-key": check_soii_key,
    "makedev": check_makedev,
    "rootdisk": check_rootdisk,
    "acpi-table": check_acpi_table,
}

# A rule whose content clauses include SECRET is a key or a seed: the
# checks of these names must carry it, and no deviation entry may name its
# path, so that no checksum of such a file is written into a list.
SECRET = "secret"
SECRET_CHECKS = {"ssh-host-key", "openssl-key", "soii-key"}


# -- checks of the attributes -------------------------------------------------------------
# Each function (context, path, fields, attribute) raises CheckFailed;
# attribute is type, mode, uid, or gid.

def attribute_makedev(ctx, path, fields, name):
    made = ctx.makedev.objects.get(key(path[len("/dev"):])) if ctx.makedev else None
    if made is None:
        raise CheckFailed("MAKEDEV did not make the object")
    if fields[INDEX[name]] != made[INDEX[name]]:
        raise CheckFailed(f"{name} {fields[INDEX[name]]}, MAKEDEV made {made[INDEX[name]]}")


def attribute_uid_in_name(ctx, path, fields, name):
    if fields[INDEX[name]] != path.rsplit("/", 1)[1]:
        raise CheckFailed(f"{name} {fields[INDEX[name]]} is not the number in the name")


def attribute_gid_of_uid_in_name(ctx, path, fields, name):
    uid = int(path.rsplit("/", 1)[1])
    groups = {g for u, g in ctx.accounts() if u == uid}
    if groups != {int(fields[INDEX[name]])}:
        raise CheckFailed(f"{name} {fields[INDEX[name]]} is not the group of account {uid}")


def attribute_group_of_directory(ctx, path, fields, name):
    directory = ctx.measured(parent(path))
    if directory is None or fields[INDEX[name]] != directory[INDEX[name]]:
        raise CheckFailed(f"{name} {fields[INDEX[name]]} is not that of the directory")


def attribute_patch_directory(ctx, path, fields, name):
    """install -D gives the directory of a file the owner and group of the
    file (usr.bin/xinstall/xinstall.c:176-185, 596-617): those of the members
    that the newest patch with members in this directory installed."""
    newest = None
    for patch, members in ctx.patches:
        found = {m[INDEX[name]] for p, m in members.objects.items()
                 if m[0] in "fl" and parent(text(p)) == path}
        if found:
            newest = (patch, found)
    if newest is None:
        raise CheckFailed("no installed patch has a member in the directory")
    if newest[1] != {fields[INDEX[name]]}:
        raise CheckFailed(f"{name} {fields[INDEX[name]]}, the members of {newest[0]} "
                          f"have {', '.join(sorted(newest[1]))}")


ATTRIBUTE_CHECKS = {
    "makedev": attribute_makedev,
    "uid-in-name": attribute_uid_in_name,
    "gid-of-uid-in-name": attribute_gid_of_uid_in_name,
    "group-of-directory": attribute_group_of_directory,
    "patch-directory": attribute_patch_directory,
}


# -- rules ----------------------------------------------------------------------------------

class Rule:
    FIELDS = ("id", "mechanism", "path", "type", "mode", "owner", "group", "content",
              "source", "note")

    def __init__(self, fields, number):
        for name, value in zip(self.FIELDS, fields):
            setattr(self, name, value)
        self.number = number
        self.clauses = [c.strip() for c in self.content.split(";") if c.strip()]


def check_source(where, source):
    for part in source.split(", "):
        match = re.fullmatch(r"([A-Za-z0-9_./+-]+):([0-9]+)(?:-([0-9]+))?", part)
        if not match or ".." in match.group(1):
            records.fail(f"{where}: source {part!r} is not FILE:FIRST-LAST")
        first, last = int(match.group(2)), int(match.group(3) or match.group(2))
        try:
            with open(os.path.join(records.RELEASE_SRC, match.group(1)), "rb") as f:
                length = sum(1 for _ in f)
        except OSError:
            records.fail(f"{where}: no file {match.group(1)} in the release sources")
        if not 1 <= first <= last <= length:
            records.fail(f"{where}: lines {first}-{last} are not in {match.group(1)}")


def check_attribute_field(where, name, value):
    if name == "type" and value in records.TYPES and len(value) == 1:
        return
    if name == "mode" and re.fullmatch(r"[0-7]{4}", value):
        return
    if name in ("owner", "group") and value.isdigit():
        return
    if value in ATTRIBUTE_CHECKS:
        return
    records.fail(f"{where}: {name} {value!r} is neither a value nor a check")


def load_rules(path, reference, areas):
    rules, ids = [], set()
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != len(Rule.FIELDS):
                records.fail(f"{path}, line {number}: {len(fields)} fields instead of "
                             f"{len(Rule.FIELDS)}")
            rule = Rule(fields, number)
            where = f"{path}, line {number} ({rule.id})"
            if rule.id in ids:
                records.fail(f"{where}: the rule id occurs twice")
            ids.add(rule.id)
            if rule.mechanism not in MECHANISMS:
                records.fail(f"{where}: unknown mechanism {rule.mechanism!r}")
            if rule.path.startswith("pattern:"):
                name = rule.path[8:]
                if name not in PATTERNS:
                    records.fail(f"{where}: unknown pattern")
                for area in areas:
                    if area.treatment == "closed" and any(
                            could_reach(d, area.path, area.scope) for d in PATTERNS[name][1]):
                        records.fail(f"{where}: the pattern can reach into the closed area "
                                     f"{area.path} (areas, line {area.number})")
            else:
                if not rule.path.startswith("/") or any(c in rule.path for c in "*?[{\\"):
                    records.fail(f"{where}: the path is not one literal absolute path")
                if key(rule.path) in reference:
                    records.fail(f"{where}: the reference holds {rule.path}; VT-027 judges it")
            for name in ("type", "mode", "owner", "group"):
                check_attribute_field(where, name, getattr(rule, name))
            if rule.content == "not checked":
                if rule.type != "f" or "not checked" not in rule.note:
                    records.fail(f"{where}: 'not checked' needs a file and a note that says why")
            elif rule.content == "-":
                if rule.type not in "dsp":
                    records.fail(f"{where}: an object of type {rule.type} has a content to check")
            else:
                names = {c.partition(":")[0] for c in rule.clauses}
                if names & SECRET_CHECKS and SECRET not in names:
                    records.fail(f"{where}: a check of a key needs the clause {SECRET}")
                if SECRET in names and rule.path.startswith("pattern:"):
                    records.fail(f"{where}: {SECRET} is for a rule of one path")
                for clause in rule.clauses:
                    name, _, arg = clause.partition(":")
                    if name.startswith(("size=", "target=", "rdev=")) or clause == SECRET:
                        continue
                    if name not in CONTENT_CHECKS:
                        records.fail(f"{where}: unknown check {clause!r}")
                    if name == "text" and arg not in TEXTS:
                        records.fail(f"{where}: unknown text {arg!r}")
                    if (name == "ssh-host-key" and arg not in HOST_KEYS) or \
                            (name == "openssl-key" and arg not in OPENSSL_KEYS) or \
                            (name == "rootdisk" and arg not in ("b", "c")):
                        records.fail(f"{where}: unknown argument {arg!r}")
            check_source(where, rule.source)
            if not rule.note.strip():
                records.fail(f"{where}: no note")
            rules.append(rule)
    return rules


def apply_rule(ctx, rule, path, fields):
    for name, index, attribute in (("type", 0, "type"), ("mode", 2, "mode"),
                                   ("owner", 3, "uid"), ("group", 4, "gid")):
        required = getattr(rule, name)
        if required in ATTRIBUTE_CHECKS:
            ATTRIBUTE_CHECKS[required](ctx, path, fields, attribute)
        elif fields[index] != required:
            raise CheckFailed(f"{name} {fields[index]}, the rule requires {required}")
    if rule.content in ("-", "not checked"):
        return
    for clause in rule.clauses:
        if clause.startswith("size="):
            check_size(ctx, path, fields, clause[5:])
        elif clause.startswith("target="):
            if fields[7] != key(clause[7:]):
                raise CheckFailed("the link target is not the one of the rule")
        elif clause.startswith("rdev="):
            if fields[8] != clause[5:]:
                raise CheckFailed(f"device {fields[8]}, the rule requires {clause[5:]}")
        elif clause == SECRET:
            continue
        else:
            name, _, arg = clause.partition(":")
            CONTENT_CHECKS[name](ctx, path, fields, arg)


# -- deviations -------------------------------------------------------------------------------

DEVIATION_VALUES = ("type", "mode", "uid", "gid", "size", "sha256", "target", "rdev")


def split_deviations(path, reference, state):
    """Entries whose path the reference holds go to the comparison of VT-027
    (a file in the work area); the others are returned."""
    header, ours, theirs = [], [], []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if line.startswith("#") or not line.strip():
                header.append(line.rstrip("\n"))
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 4:
                records.fail(f"{path}, line {number}: {len(fields)} fields instead of 4")
            if key(fields[0]) in reference:
                theirs.append(line.rstrip("\n"))
                continue
            values = {}
            for item in fields[1].split(","):
                name, _, value = item.partition("=")
                if name not in DEVIATION_VALUES or not value or name in values:
                    records.fail(f"{path}, line {number}: bad value {item!r}")
                values[name] = value
            ours.append({"path": key(fields[0]), "values": values, "line": number,
                         "used": False})
    os.makedirs(JUDGE_WORK, mode=0o700, exist_ok=True)
    target = os.path.join(JUDGE_WORK, f"{state}-deviations-of-the-sets.txt")
    with open(target, "w", encoding="utf-8") as out:
        out.write("".join(line + "\n" for line in header + theirs))
    return ours, target


def deviation_matches(entry, path, fields):
    """An entry for an added object names every attribute of it."""
    if entry["path"] != path:
        return False
    names = {"type", "mode", "uid", "gid"} | {
        "f": {"size", "sha256"}, "l": {"target"}, "c": {"rdev"}, "b": {"rdev"}}.get(fields[0], set())
    if set(entry["values"]) != names:
        return False
    return all(fields[INDEX[n]] == v for n, v in entry["values"].items())


# -- the comparison of VT-027 ------------------------------------------------------------------

def compare_vt027(args, deviations):
    command = [sys.executable, "-I", "validation/vt-027/70-compare.py",
               f"vt044-{args.state}", args.reference, args.measurement,
               "--deviations", deviations, "--response", args.response]
    if args.other:
        command += ["--other", args.other]
    if args.patches:
        command += ["--patches"] + args.patches
    if args.reference_etc:
        command += ["--reference-etc", args.reference_etc]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode not in (0, 1) or "\nResult: " not in done.stdout:
        sys.stderr.write(done.stdout + done.stderr)
        records.fail("the comparison of VT-027 did not run")
    out = done.stdout.split("\n")
    summary = [line for line in out
               if line.startswith(("Differences:", "Objects that no set", "Result:",
                                   "Rules that accepted no difference"))]
    unexplained = [line.split("\t")[1] for line in out if line.startswith("not explained\t")]
    return done.returncode, summary, unexplained


# -- the judgment ------------------------------------------------------------------------------

def judge(ctx, areas, rules, deviations):
    by_path = collections.defaultdict(list)
    for rule in rules:
        if rule.path.startswith("pattern:"):
            for path in run_pattern(ctx, rule.path[8:]):
                by_path[path].append(rule)
        else:
            by_path[rule.path].append(rule)
    results = []
    for path, fields in ctx.measurement.objects.items():
        if path in ctx.reference:
            continue
        name = text(path)
        area = area_of(areas, name)
        results.append((name, fields, area)
                       + judge_object(ctx, area, by_path.get(name, []), name, path, fields,
                                      deviations))
    if ctx.makedev is not None:
        for made in ctx.makedev.objects:
            name = "/dev" + text(made)
            if key(name) not in ctx.measurement.objects:
                results.append((name, None, area_of(areas, name), "not explained", "-",
                                "MAKEDEV makes it; the measurement does not hold it"))
    return results


def judge_object(ctx, area, rules, name, path, fields, deviations):
    """Return (result, rule or patch or entry, reason)."""
    if area is None:
        return "not explained", "-", "no entry of the list of areas covers the directory"
    found = ctx.newest_patch_member(path) if ctx.patches else None
    if found is not None:
        patch, member = found
        for attribute in ("type", "mode", "uid", "gid", "size", "sha256", "target"):
            if fields[INDEX[attribute]] != member[INDEX[attribute]]:
                return ("not explained", "-", f"{attribute} differs from the member of the "
                        f"newest installed patch that holds the path ({patch})")
        return "patch member", patch, ""
    reasons = []
    for rule in rules:
        if area.treatment == "closed" and rule.path.startswith("pattern:"):
            reasons.append(f"{rule.id}: no pattern reaches into a closed area")
            continue
        try:
            apply_rule(ctx, rule, name, fields)
        except CheckFailed as failure:
            reasons.append(f"{rule.id}: {failure}")
            continue
        return "mechanism", rule.id, ""
    for entry in deviations:
        if deviation_matches(entry, path, fields):
            entry["used"] = True
            return "deviation", f"line {entry['line']}", ""
    return "not explained", "-", "; ".join(reasons) or "no rule names the path"


def patch_members(ctx):
    """WP-6: every member of an installed patch that the reference does not
    hold. Returns (lines, failed)."""
    if not ctx.patches:
        return [], False
    _, running = ctx.version()
    other = {"GENERIC.MP": "GENERIC", "GENERIC": "GENERIC.MP"}.get(running)
    newest = {}
    for name, patch in ctx.patches:
        for path, fields in patch.objects.items():
            if fields[0] in "fl":
                newest[path] = (name, fields)
    counts = collections.Counter()
    problems = []
    for path, (patch, member) in sorted(newest.items()):
        name = text(path)
        if path in ctx.reference:
            counts["held by the reference: judged by the comparison of VT-027"] += 1
        elif other and name.startswith(f"/usr/share/relink/kernel/{other}/"):
            if path in ctx.measurement.objects:
                problems.append(f"{name}: syspatch does not install it, but it is there")
            else:
                counts[f"not installed: relinking directory of {other}, the kernel that "
                       f"does not run (usr.sbin/syspatch/syspatch.sh:48-53)"] += 1
        elif path not in ctx.measurement.objects:
            problems.append(f"{name} ({patch}): not installed")
        else:
            counts["not held by the reference: judged in section 2"] += 1
    lines = [f"  running kernel {running}; paths of members (files and links), newest "
             f"patch for each path: {len(newest)}"]
    lines += [f"  {n}\t{what}" for what, n in sorted(counts.items())]
    lines += [f"  PROBLEM: {p}" for p in problems]
    return lines, bool(problems)


def describe(fields, size=True):
    """The object in one line, without its checksum. The evidence shows no
    size of a file whose content the procedure does not check: the size
    proves nothing there, and some such files describe the machine
    (dmesg.boot, the mail of the first start)."""
    if fields is None:
        return "absent"
    parts = [fields[0], fields[2], fields[3], fields[4]]
    if fields[0] == "f":
        parts.append(f"size {fields[5]}" if size else "size not shown")
    if fields[0] == "l":
        parts.append("-> " + (text(fields[7]) if fields[7] != "-" else "-"))
    if fields[0] in "cb":
        parts.append(fields[8])
    return " ".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("state")
    parser.add_argument("reference")
    parser.add_argument("measurement")
    parser.add_argument("--other")
    parser.add_argument("--patches", nargs="*", default=[])
    parser.add_argument("--makedev")
    parser.add_argument("--answers")
    parser.add_argument("--answers-measurement")
    parser.add_argument("--rules", default=HERE + "/rules.txt")
    parser.add_argument("--areas", default=HERE + "/areas.txt")
    parser.add_argument("--deviations", default=HERE + "/deviations.txt")
    parser.add_argument("--response", default="validation/vt-032/install.conf")
    parser.add_argument("--reference-etc")
    parser.add_argument("--evidence")
    args = parser.parse_args()
    records.check_place()
    if bool(args.answers) != bool(args.answers_measurement):
        records.fail("--answers and --answers-measurement go together")
    if not re.fullmatch(r"[A-Za-z0-9-]+", args.state):
        records.fail("the state has letters, digits, and hyphens only")

    reference = records.read_records(args.reference)
    ctx = Context(args, reference)
    areas = load_areas(args.areas)
    rules = load_rules(args.rules, reference, areas)
    deviations, deviations_of_the_sets = split_deviations(args.deviations, reference, args.state)
    secret = {key(r.path): r.id for r in rules if SECRET in r.clauses}
    for entry in deviations:
        if entry["path"] in secret:
            records.fail(f"{args.deviations}, line {entry['line']}: {text(entry['path'])} is a key "
                         f"or a seed (rule {secret[entry['path']]}); a deviation entry would "
                         f"write its checksum into the list, and is refused")

    status27, summary27, unexplained27 = compare_vt027(args, deviations_of_the_sets)
    results = judge(ctx, areas, rules, deviations)
    results.sort(key=lambda r: r[0].encode("latin-1"))
    wp6, wp6_failed = patch_members(ctx)

    counts = collections.Counter(r[3] for r in results)
    by_mechanism = collections.Counter()
    by_rule = collections.Counter()
    mechanism_of = {r.id: r.mechanism for r in rules}
    unchecked = {r.id for r in rules if r.content == "not checked"}
    for name, fields, area, result, rule, reason in results:
        if result == "mechanism":
            by_mechanism[mechanism_of[rule]] += 1
            by_rule[rule] += 1
        elif result == "patch member":
            by_mechanism["syspatch (patch member)"] += 1
    unused = [e for e in deviations if not e["used"]]
    failed = status27 != 0 or counts["not explained"] or unused or wp6_failed

    lines = [f"Judgment {args.state} (VT-044)", "",
             f"Measurement: {os.path.basename(args.measurement)}, "
             f"{len(ctx.measurement.objects)} objects; reference: {len(reference)} paths",
             f"MAKEDEV: {os.path.basename(args.makedev) if args.makedev else 'none'}; "
             f"answers: {os.path.basename(args.answers) if args.answers else 'none'}; "
             f"patch measurements: {len(ctx.patches)}; other start: "
             f"{os.path.basename(args.other) if args.other else 'none'}",
             f"Rules: {len(rules)}; areas: {len(areas)}; deviation entries for objects "
             f"outside the sets: {len(deviations)}",
             "", "1. Paths of the reference: comparison of VT-027 (70-compare.py, unchanged)"]
    lines += ["  " + line for line in summary27]
    lines += [f"  not explained: {p}" for p in unexplained27]
    lines += ["", "2. Objects that the reference does not hold, by result"]
    lines += [f"  {n}\t{result}" for result, n in sorted(counts.items())]
    lines += [f"  {len(results)}\ttotal", "", "  by mechanism:"]
    lines += [f"  {n}\t{m}" for m, n in sorted(by_mechanism.items())]
    lines += ["", "  by rule:"]
    lines += [f"  {by_rule[r.id]}\t{r.id}\t{r.mechanism}\t{r.path}" for r in rules]
    if unused:
        lines += ["", "  entries of the deviation list that match no object:"]
        lines += [f"  line {e['line']}: {text(e['path'])}" for e in unused]
    if wp6:
        lines += ["", "3. Members of the installed patches (WP-6)"] + wp6

    devices = [r for r in results if r[2] is not None and r[2].treatment == "devices"]
    kinds = collections.Counter(((r[1][0] if r[1] else "absent"), r[3], r[4]) for r in devices)
    lines += ["", "4. Objects below /dev (E-4): count by type, result, and rule"]
    if ctx.makedev is not None:
        below = [k for k in ctx.makedev.objects if text(k)]
        same = sum(1 for r in devices if r[3] == "mechanism" and mechanism_of.get(r[4]) == "MAKEDEV")
        lacking = sum(1 for r in devices if r[1] is None)
        other = [r for r in devices if r[1] is not None
                 and not (r[3] == "mechanism" and mechanism_of.get(r[4]) == "MAKEDEV")]
        changed = sum(1 for r in other if key(r[0][len("/dev"):]) in ctx.makedev.objects)
        lines += [f"  MAKEDEV made {len(below)} objects below the empty directory; "
                  f"{same} objects of /dev are as it made them; "
                  f"{lacking} that it made are not in /dev; "
                  f"{len(other)} objects of /dev are not as it made them (listed below): "
                  f"{changed} that it made with other attributes, "
                  f"{len(other) - changed} that it does not make"]
    lines += [f"  {n}\t{kind}\t{result}\t{rule}" for (kind, result, rule), n in sorted(kinds.items())]
    lines += ["", "  every object below /dev that is not as MAKEDEV made it:",
              "  path\tobject\tresult\trule\treason"]
    lines += [f"  {name}\t{describe(fields, rule not in unchecked)}\t{result}\t{rule}\t{reason}"
              for name, fields, area, result, rule, reason in devices
              if not (result == "mechanism" and mechanism_of.get(rule) == "MAKEDEV")]
    others = [r for r in results if r not in devices]
    lines += ["", "5. Every other object (E-3); no checksums (H-002-01, section 6)",
              "  path\tobject\tarea\tresult\trule\treason"]
    lines += [f"  {name}\t{describe(fields, rule not in unchecked)}\t{area.path if area else '-'}\t{result}\t{rule}\t{reason}"
              for name, fields, area, result, rule, reason in others]
    lines += ["", "Result: " + ("FAILED" if failed else
                                "every object has a result; none is not explained")]
    print("\n".join(lines))

    os.makedirs(JUDGE_WORK, mode=0o700, exist_ok=True)
    with open(os.path.join(JUDGE_WORK, f"{args.state}-results.txt"), "w", encoding="utf-8") as out:
        out.write("".join(f"{name}\t{describe(fields)}\t{result}\t{rule}\t{reason}\n"
                          for name, fields, area, result, rule, reason in results))
    if args.evidence:
        records.write_text(f"{EVIDENCE}/{args.evidence}.txt", lines)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
