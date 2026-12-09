#!/usr/bin/env python3
"""VT-027, WP-4: the host compares a measurement with the reference and
classifies every difference.

usage: python3 -I validation/vt-027/70-compare.py [options] STATE REFERENCE MEASUREMENT

  STATE        name of the state (A, B, D): the name of the evidence file
  REFERENCE    reference list of 20-reference.py (work area)
  MEASUREMENT  an accepted measurement of 55-extract.py (work area)

  --other FILE         measurement of another start of the same state. A
                       relinked file must differ from it.
  --patches FILE...    measurements of the members of the installed patches
                       (WP-6), newest patch last
  --rules FILE         rules, default validation/vt-027/rules.txt
  --deviations FILE    deviation list, default validation/vt-027/deviations.txt
  --response FILE      response file of the installation, default
                       validation/vt-032/install.conf
  --reference-etc DIR  content of the members of the archives of /etc,
                       default REFERENCE minus ".txt" plus "-etc"
  --evidence NAME      write validation/vt-027/evidence/NAME.txt

Every difference gets exactly one class: "mechanism" (a rule accepted it after
its checks), "deviation" (an entry of the deviation list), or "not explained".
A rule names a path of the reference or a pattern of its mechanism; a rule for
another path is refused.

With patch measurements, a path of the reference that an installed patch
holds must also not have the attributes of the file sets when the newest
patch that holds it brings other ones: the system would report the patch as
installed and run the old file. Such a path is a difference too. Only a rule
of kernel or library relinking can explain it; otherwise it is "not
explained".
The guest measures and the host judges: nothing of the reference is given to a
guest. Objects that no set contains are counted by directory and written to
the work area; they are not classified.

Exit status 1 when a difference is not explained, when an entry of the
deviation list matches no difference, or when a file has a defect.
"""

import argparse
import collections
import hashlib
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records  # noqa: E402

NAMES = ("type", "path", "mode", "uid", "gid", "size", "sha256", "target", "rdev")
INDEX = {name: i for i, name in enumerate(NAMES)}
COMPARED = ("type", "mode", "uid", "gid", "size", "sha256", "target", "rdev")
UNSTATED_CHECKED = ("mode", "uid", "gid")        # a reference "-" differs from a value
MECHANISMS = ("kernel relinking", "library relinking", "installer", "start script",
              "running program", "syspatch", "sysmerge")
RELINKING = ("kernel relinking", "library relinking")
PATCHED = ("type", "mode", "uid", "gid", "size", "sha256", "target")
ATTRIBUTES = ("absent",) + COMPARED


class CheckFailed(Exception):
    """A check of a rule does not hold. The text says why."""


# -- reading ------------------------------------------------------------------

class Measurement:
    def __init__(self, path):
        self.path = path
        self.objects = {}        # encoded path -> fields
        self.files = {}          # encoded path -> bytes (carried files)
        self.values = {}         # name -> text
        self.notes = []
        with open(path, encoding="ascii") as f:
            for number, line in enumerate(f, 1):
                line = line.rstrip("\n")
                if line.startswith("# "):
                    self.notes.append(line[2:])
                elif line.startswith("x "):
                    _, name, content = line.split(" ")
                    self.files[name] = b"" if content == "-" else records.decode(content)
                elif line.startswith("v "):
                    _, name, value = line.split(" ")
                    self.values[name] = "" if value == "-" else records.decode(value).decode("latin-1")
                else:
                    fields = records.parse_line(line)
                    if fields[1] in self.objects:
                        records.fail(f"{path}, line {number}: path occurs twice")
                    self.objects[fields[1]] = fields

    def content(self, path):
        """Content of a carried file, bound to the record of the same file."""
        if path not in self.files:
            raise CheckFailed(f"the measurement does not carry {path}")
        data = self.files[path]
        fields = self.objects.get(path)
        if fields is None or fields[0] != "f":
            raise CheckFailed(f"{path} is not a file in the measurement")
        if hashlib.sha256(data).hexdigest() != fields[6] or len(data) != int(fields[5]):
            raise CheckFailed(f"the carried content of {path} does not agree with its record")
        return data


class Context:
    """What a check can see."""

    def __init__(self, reference, measurement, other, patches, response, etc_dir):
        self.reference = reference
        self.measurement = measurement
        self.other = other
        self.patches = patches          # list of (name, Measurement), oldest first
        self.response = response
        self.etc_dir = etc_dir

    def newest_patch_member(self, path):
        """The record of a path in the newest installed patch that holds it,
        as the guest measured it, and the name of the patch. Directories are
        not installed by syspatch and are not members in this sense."""
        key = records.encode(path.encode())
        found = None
        for name, patch in self.patches:
            fields = patch.objects.get(key)
            if fields is not None and fields[0] in ("f", "l"):
                found = (name, fields)
        return found

    def reference_content(self, path):
        name = records.encode(path.encode()).replace("/", "\\057")
        try:
            with open(os.path.join(self.etc_dir, name), "rb") as f:
                return f.read()
        except OSError:
            raise CheckFailed(f"no content of {path} from the archives of /etc") from None

    def reference_fields(self, path):
        return self.reference.get(records.encode(path.encode()))

    def measured_fields(self, path):
        return self.measurement.objects.get(records.encode(path.encode()))


def read_response(path):
    values = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if " = " in line:
                key, value = line.rstrip("\n").split(" = ", 1)
                values[key.strip()] = value
    return values


# -- the checks of the rules -----------------------------------------------------
# Each check is a function (context, path, args) that raises CheckFailed.

def check_kernel_sha256(ctx, path, arg):
    data = ctx.measurement.content("/var/db/kernel.SHA256")
    found = re.fullmatch(rb"SHA256 \(/bsd\) = ([0-9a-f]{64})\n", data)
    if not found:
        raise CheckFailed("/var/db/kernel.SHA256 does not hold one line for /bsd")
    measured = ctx.measured_fields("/bsd")[6]
    if found.group(1).decode() != measured:
        raise CheckFailed("the SHA-256 of /bsd is not the one in /var/db/kernel.SHA256")


def check_kernel_archive_removed(ctx, path, arg):
    match = re.search(r"\((\S+)\) #", ctx.measurement.values.get("kern.version", ""))
    if not match:
        raise CheckFailed("the measurement has no kernel version")
    directory = "/usr/share/relink/kernel/" + match.group(1)
    fields = ctx.measured_fields(directory)
    if fields is None or fields[0] != "d":
        raise CheckFailed(f"{directory} is not there: the archive was not unpacked")


def check_localtime(ctx, path, arg):
    zone = ctx.response.get("What timezone are you in")
    if not zone:
        raise CheckFailed("the response file names no time zone")
    expected = "/usr/share/zoneinfo/" + zone
    fields = ctx.measured_fields(path)
    if fields[0] != "l" or fields[7] != expected:
        raise CheckFailed(f"the link does not point to {expected}")


def account(ctx):
    name = ctx.response.get("Setup a user")
    full = ctx.response.get("Full name for user " + (name or ""))
    if not name or full is None:
        raise CheckFailed("the response file names no user")
    return name, full


def check_group(ctx, path, arg):
    user, _ = account(ctx)
    old = ctx.reference_content(path)
    wheel = b"wheel:*:0:root\n"
    if old.count(wheel) != 1:
        raise CheckFailed("the group file of the reference does not hold the line of wheel once")
    expected = old.replace(wheel, f"wheel:*:0:root,{user}\n".encode()) + f"{user}:*:1000:\n".encode()
    if ctx.measurement.content(path) != expected:
        raise CheckFailed("the content is not the reference with the group of the user added "
                          "and the user in the group wheel")


BCRYPT = rb"\$2[ab]\$[0-9]{2}\$[./A-Za-z0-9]{53}"


def check_master(ctx, path, arg):
    user, full = account(ctx)
    old = ctx.reference_content(path).split(b"\n")
    if old and old[-1] == b"":
        old.pop()
    roots = [i for i, line in enumerate(old) if line.startswith(b"root::")]
    if len(roots) != 1:
        raise CheckFailed("the reference does not hold one line of root without password")
    got = ctx.measurement.content(path).split(b"\n")
    if got and got[-1] == b"":
        got.pop()
    expected_count = len(old) + 1
    if len(got) != expected_count:
        raise CheckFailed(f"{len(got)} lines instead of {expected_count}")
    for i, line in enumerate(old):
        if i == roots[0]:
            if not re.fullmatch(b"root:" + BCRYPT + b":" + re.escape(line[len(b"root::"):]), got[i]):
                raise CheckFailed("the line of root is not the reference line with a hash of "
                                  "the form $2b$NN$ and 53 characters")
        elif got[i] != line:
            raise CheckFailed(f"line {i + 1} differs from the reference")
    shape = (re.escape(user.encode()) + b":" + BCRYPT +
             b":1000:1000:staff:0:0:" + re.escape(full.encode()) +
             b":/home/" + re.escape(user.encode()) + b":/bin/ksh")
    if not re.fullmatch(shape, got[-1]):
        raise CheckFailed("the last line is not the line of the user of the response file")


def check_pwd_mkdb(ctx, path, arg):
    value = ctx.measurement.values.get("pwd_mkdb." + arg)
    if value is None or not re.fullmatch("[0-9a-f]{64}", value):
        raise CheckFailed(f"the measurement has no checksum of what pwd_mkdb makes ({arg})")
    if ctx.measured_fields(path)[6] != value:
        raise CheckFailed(f"the file is not what pwd_mkdb makes from /etc/master.passwd ({arg})")
    # The input of pwd_mkdb is the file that master-installer has checked.
    check_master(ctx, "/etc/master.passwd", None)


def check_motd(ctx, path, arg):
    first = ctx.measurement.values.get("kern.version")
    if not first:
        raise CheckFailed("the measurement has no kernel version")
    old = ctx.reference_content(path)
    at = old.find(b"\n\n")
    if old.startswith(b"\n"):
        tail = old
    elif at >= 0:
        tail = old[at + 1:]
    else:
        raise CheckFailed("the reference motd has no empty line")
    expected = first.encode("latin-1") + b"\n" + tail
    if ctx.measurement.content(path) != expected:
        raise CheckFailed("the content is not the kernel version line plus the reference "
                          "from its first empty line")


def check_syslog(ctx, path, arg):
    destinations = set()
    for line in ctx.reference_content("/etc/syslog.conf").decode("latin-1").split("\n"):
        line = line.strip()
        if line and not line.startswith("#"):
            destinations.add(line.split()[-1])
    if path not in destinations:
        raise CheckFailed("the path is not a destination of /etc/syslog.conf")


def check_patch_member(ctx, path, arg):
    found = ctx.newest_patch_member(path)
    if found is None:
        raise CheckFailed("no installed patch holds the path")
    name, member = found
    mine = ctx.measured_fields(path)
    for attribute in ("type", "mode", "uid", "gid", "size", "sha256", "target"):
        i = INDEX[attribute]
        if mine[i] != member[i]:
            raise CheckFailed(f"{attribute} is {mine[i]}, in the newest patch that holds the "
                              f"path ({name}) it is {member[i]}")


def check_same_content_as(ctx, path, arg):
    mine = ctx.measured_fields(path)
    other = ctx.measured_fields(arg)
    if other is None or mine[6] != other[6]:
        raise CheckFailed(f"the content is not that of {arg}")


def check_record_size(ctx, path, arg):
    size = int(ctx.measured_fields(path)[5])
    unit = int(arg)
    if size == 0 or size % unit:
        raise CheckFailed(f"the size {size} is not a multiple of the record size {unit}")


def check_group_of_directory(ctx, path, arg):
    """A new file takes the group of its directory. The group of the file must
    be the measured group of its directory."""
    mine = ctx.measured_fields(path)
    parent = ctx.measured_fields(path.rsplit("/", 1)[0] or "/")
    if parent is None or parent[0] != "d":
        raise CheckFailed("the measurement has no directory of the file")
    if mine[4] != parent[4]:
        raise CheckFailed(f"the group is {mine[4]}, its directory has the group {parent[4]}")


def check_differs(ctx, path, arg):
    if ctx.other is None:
        raise CheckFailed("no measurement of another start to compare with")
    mine = ctx.measured_fields(path)
    theirs = ctx.other.objects.get(records.encode(path.encode()))
    if theirs is None:
        raise CheckFailed("the other start has no such file")
    if theirs[6] == mine[6]:
        raise CheckFailed("the content is the same in two starts: not relinked at every start")


CHECKS = {
    # name: (attributes that the check covers, function)
    "kernel-sha256": (("size", "sha256"), check_kernel_sha256),
    "kernel-archive-removed": (("absent",), check_kernel_archive_removed),
    "localtime-from-response": (("target",), check_localtime),
    "group-installer": (("size", "sha256"), check_group),
    "master-installer": (("size", "sha256"), check_master),
    "pwd-mkdb-output": (("size", "sha256"), check_pwd_mkdb),
    "motd-from-rc": (("size", "sha256"), check_motd),
    "syslog-destination": (("size", "sha256"), check_syslog),
    "record-size": (("size", "sha256"), check_record_size),
    "same-content-as": (("size", "sha256"), check_same_content_as),
    "patch-member": (("mode", "uid", "gid", "size", "sha256", "target"), check_patch_member),
    "differs-between-starts": (("size", "sha256"), check_differs),
    "group-of-directory": (("gid",), check_group_of_directory),
}


# -- patterns of mechanisms --------------------------------------------------------

def version_key(name):
    return tuple(int(part) for part in re.findall(r"[0-9]+", name))


def pattern_relink_libs(reference):
    """Paths of the libraries that reorder_libs relinks: the latest version
    of libc and libcrypto in the archives of the reference."""
    found = {}
    for path in map(lambda p: records.decode(p).decode("latin-1"), reference):
        match = re.fullmatch(r"/usr/share/relink/usr/lib/(lib(?:c|crypto))\.so\.([0-9.]+)\.a", path)
        if match:
            found.setdefault(match.group(1), []).append(match.group(2))
    paths = set()
    for library, versions in found.items():
        latest = max(versions, key=version_key)
        paths.add(f"/usr/lib/{library}.so.{latest}")
    return paths


def pattern_relink_binaries(reference):
    """Paths of the binaries that reorder_libs relinks: one for every
    directory that holds NAME.tar below /usr/share/relink."""
    paths = set()
    for path in map(lambda p: records.decode(p).decode("latin-1"), reference):
        match = re.fullmatch(r"/usr/share/relink/(.+)/([^/]+)/\2\.tar", path)
        if match:
            paths.add(f"/{match.group(1)}/{match.group(2)}")
    return paths


def pattern_patch_members(reference, patches):
    """Paths of the regular files and symbolic links that an installed patch
    holds and that the reference holds too."""
    paths = set()
    for _, patch in patches:
        for path, fields in patch.objects.items():
            if fields[0] in ("f", "l") and path in reference:
                paths.add(path)
    return {records.decode(p).decode("latin-1") for p in paths}


PATTERNS = {
    "relink-libs": pattern_relink_libs,
    "relink-binaries": pattern_relink_binaries,
    "patch-members": None,          # needs the patches, see rule_paths
}


# -- rules -----------------------------------------------------------------------------

class Rule:
    def __init__(self, fields, number):
        (self.id, self.mechanism, self.path, attributes, checks, self.source,
         self.note) = fields
        self.number = number
        self.attributes = [a.strip() for a in attributes.split(",")]
        self.clauses = [c.strip() for c in checks.split(";") if c.strip()]
        self.used = 0


def load_rules(path):
    rules, ids = [], set()
    src = records.RELEASE_SRC
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 7:
                records.fail(f"{path}, line {number}: {len(fields)} fields instead of 7")
            rule = Rule(fields, number)
            where = f"{path}, line {number} ({rule.id})"
            if rule.id in ids:
                records.fail(f"{where}: rule id occurs twice")
            ids.add(rule.id)
            if rule.mechanism not in MECHANISMS:
                records.fail(f"{where}: unknown mechanism {rule.mechanism!r}")
            if rule.path.startswith("pattern:"):
                if rule.path[8:] not in PATTERNS:
                    records.fail(f"{where}: unknown pattern")
                if "pattern" not in rule.note:
                    records.fail(f"{where}: a pattern rule must say in its note what the pattern is")
            elif not rule.path.startswith("/") or any(c in rule.path for c in "*?[{"):
                records.fail(f"{where}: the path is not one literal absolute path")
            for attribute in rule.attributes:
                if attribute not in ATTRIBUTES:
                    records.fail(f"{where}: unknown attribute {attribute!r}")
            covered = set()
            for clause in rule.clauses:
                if "=" in clause:
                    name, value = clause.split("=", 1)
                    if name not in COMPARED:
                        records.fail(f"{where}: unknown attribute in {clause!r}")
                    covered.add(name)
                else:
                    name = clause.split(":", 1)[0]
                    if name not in CHECKS:
                        records.fail(f"{where}: unknown check {clause!r}")
                    covered.update(CHECKS[name][0])
            missing = [a for a in rule.attributes if a not in covered]
            if missing:
                records.fail(f"{where}: no check covers {', '.join(missing)}")
            if not rule.source:
                records.fail(f"{where}: no source")
            for part in rule.source.split(", "):
                match = re.fullmatch(r"(.+):([0-9]+)(?:-([0-9]+))?", part)
                if not match:
                    records.fail(f"{where}: source {part!r} is not FILE:FIRST-LAST")
                first = int(match.group(2))
                last = int(match.group(3) or first)
                try:
                    with open(os.path.join(src, match.group(1)), "rb") as f:
                        length = sum(1 for _ in f)
                except OSError:
                    records.fail(f"{where}: no file {match.group(1)} in the release sources")
                if not 1 <= first <= last <= length:
                    records.fail(f"{where}: lines {first}-{last} are not in {match.group(1)}")
            rules.append(rule)
    return rules


def check_rule_paths(rules, reference):
    """A rule explains a difference from the file sets: its path must be one
    of the reference (review of H-001-03, R-4)."""
    for rule in rules:
        if not rule.path.startswith("pattern:") and records.encode(rule.path.encode()) not in reference:
            records.fail(f"rule {rule.id} (line {rule.number}): the reference does not hold "
                         f"{rule.path}; a rule names a path of the file sets")


def rule_paths(rule, reference, patches):
    if rule.path == "pattern:patch-members":
        return {records.encode(p.encode()) for p in pattern_patch_members(reference, patches)}
    if rule.path.startswith("pattern:"):
        return {records.encode(p.encode()) for p in PATTERNS[rule.path[8:]](reference)}
    return {records.encode(rule.path.encode())}


def apply_clause(ctx, rule, clause, path, difference):
    if "=" in clause:
        name, value = clause.split("=", 1)
        measured = difference["measured"]
        got = None if measured is None else measured[INDEX[name]]
        if got != value:
            raise CheckFailed(f"{name} is {got}, the rule requires {value}")
        return
    name, _, arg = clause.partition(":")
    CHECKS[name][1](ctx, path, arg)


# -- deviations ------------------------------------------------------------------------

def load_deviations(path):
    entries = []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 4:
                records.fail(f"{path}, line {number}: {len(fields)} fields instead of 4")
            entry_path, pinned, reason, decision = fields
            values = {}
            for item in pinned.split(","):
                name, _, value = item.partition("=")
                if name not in COMPARED + ("absent",) or not value:
                    records.fail(f"{path}, line {number}: bad value {item!r}")
                values[name] = value
            entries.append({"path": records.encode(entry_path.encode()), "values": values,
                            "reason": reason, "decision": decision, "used": False,
                            "line": number})
    return entries


def deviation_matches(entry, difference):
    if entry["path"] != difference["path"]:
        return False
    if set(entry["values"]) != set(difference["attributes"]):
        return False
    measured = difference["measured"]
    for name, value in entry["values"].items():
        if name == "absent":
            if measured is not None or value != "yes":
                return False
        elif measured is None or measured[INDEX[name]] != value:
            return False
    return True


# -- the comparison ----------------------------------------------------------------------

def differences(reference, measurement):
    found = []
    for path, ref in reference.items():
        meas = measurement.objects.get(path)
        if meas is None:
            found.append({"path": path, "attributes": ["absent"], "reference": ref,
                          "measured": None})
            continue
        attributes = []
        for name in COMPARED:
            i = INDEX[name]
            if ref[i] == "-":
                if name in UNSTATED_CHECKED and meas[i] != "-":
                    attributes.append(name)
            elif ref[i] != meas[i]:
                attributes.append(name)
        if attributes:
            found.append({"path": path, "attributes": attributes, "reference": ref,
                          "measured": meas})
    return found


def unpatched(reference, measurement, ctx, found):
    """Paths of the reference that an installed patch holds, that do not
    differ from the reference, and for which the newest member that holds the
    path differs from the reference (R-2 of the review)."""
    differing = {d["path"] for d in found}
    result = []
    for path in sorted(pattern_patch_members(reference, ctx.patches)):
        key = records.encode(path.encode())
        if key in differing:
            continue
        name, member = ctx.newest_patch_member(path)
        ref = reference[key]
        if any(member[INDEX[a]] != ref[INDEX[a]] for a in PATCHED):
            result.append({"path": key, "attributes": [], "reference": ref,
                           "measured": measurement.objects[key], "patch": name})
    return result


def classify(difference, rules_for_path, ctx):
    """Return (class, rule id or deviation, reason)."""
    reasons = []
    if "patch" in difference:
        rules_for_path = [r for r in rules_for_path if r.mechanism in RELINKING]
    for rule in rules_for_path:
        outside = [a for a in difference["attributes"] if a not in rule.attributes]
        if outside:
            reasons.append(f"rule {rule.id} does not allow: {', '.join(outside)}")
            continue
        try:
            for clause in rule.clauses:
                apply_clause(ctx, rule, clause, records.decode(difference["path"]).decode("latin-1"),
                             difference)
        except CheckFailed as failure:
            reasons.append(f"rule {rule.id}: {failure}")
            continue
        rule.used += 1
        return "mechanism", rule.id, ""
    if "patch" in difference and not reasons:
        reasons.append("no rule of kernel or library relinking names the path")
    return "not explained", "-", "; ".join(reasons) or "no rule names the path"


def info_value(measurement_path, key):
    """A value of the .info file that 55-extract.py wrote beside the measurement."""
    try:
        with open(measurement_path[:-4] + ".info", encoding="ascii") as f:
            for line in f:
                name, _, value = line.rstrip("\n").partition("\t")
                if name == key:
                    return value
    except OSError:
        pass
    return "unknown"


# Checks that do not need the reference. Two measurements are compared with
# these (90-repeat.py); a rule with another check is not used for that.
PAIR_CHECKS = {"kernel-sha256", "record-size", "same-content-as",
               "differs-between-starts", "syslog-destination", "group-of-directory"}


def pair_usable(rule):
    for clause in rule.clauses:
        if "=" not in clause and clause.split(":", 1)[0] not in PAIR_CHECKS:
            return False
    return True


def classify_pair(rules_for_path, ctx, path, attributes, permitted):
    """Accept a difference between two measurements of the same system.
    permitted: the mechanisms that may change a file between these two
    measurements. Returns (rule id, reason)."""
    reasons = []
    mine = ctx.measured_fields(records.decode(path).decode("latin-1"))
    difference = {"measured": mine, "reference": None, "attributes": attributes}
    for rule in rules_for_path:
        if rule.mechanism not in permitted:
            reasons.append(f"rule {rule.id} ({rule.mechanism}) does not apply between these measurements")
            continue
        if not pair_usable(rule):
            reasons.append(f"rule {rule.id} needs the reference")
            continue
        outside = [a for a in attributes if a not in rule.attributes]
        if outside:
            reasons.append(f"rule {rule.id} does not allow: {', '.join(outside)}")
            continue
        try:
            for clause in rule.clauses:
                apply_clause(ctx, rule, clause, records.decode(path).decode("latin-1"), difference)
        except CheckFailed as failure:
            reasons.append(f"rule {rule.id}: {failure}")
            continue
        return rule.id, ""
    return None, "; ".join(reasons) or "no rule names the path"


def show(value):
    return value if value != "-" else "unstated"


def describe(difference):
    ref, meas = difference["reference"], difference["measured"]
    if meas is None:
        return "absent in the measurement"
    if "patch" in difference:
        return (f"has the attributes of the file sets; the newest installed patch that "
                f"holds it ({difference['patch']}) has other ones")
    parts = []
    for name in difference["attributes"]:
        i = INDEX[name]
        parts.append(f"{name} {show(ref[i])} -> {meas[i]}")
    return "; ".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("state")
    parser.add_argument("reference")
    parser.add_argument("measurement")
    parser.add_argument("--other")
    parser.add_argument("--patches", nargs="*", default=[])
    parser.add_argument("--rules", default=records.HERE + "/rules.txt")
    parser.add_argument("--deviations", default=records.HERE + "/deviations.txt")
    parser.add_argument("--response", default="validation/vt-032/install.conf")
    parser.add_argument("--reference-etc")
    parser.add_argument("--evidence")
    args = parser.parse_args()
    records.check_place()

    reference = records.read_records(args.reference)
    measurement = Measurement(args.measurement)
    other = Measurement(args.other) if args.other else None
    etc_dir = args.reference_etc or args.reference[:-4] + "-etc"
    patches = []
    for patch_file in args.patches:
        stem = os.path.basename(patch_file)[:-4]
        patches.append((stem.split("-", 2)[-1], Measurement(patch_file)))
    ctx = Context(reference, measurement, other, patches,
                  read_response(args.response), etc_dir)
    rules = load_rules(args.rules)
    check_rule_paths(rules, reference)
    deviations = load_deviations(args.deviations)

    by_path = collections.defaultdict(list)
    for rule in rules:
        for path in rule_paths(rule, reference, ctx.patches):
            by_path[path].append(rule)

    diffs = differences(reference, measurement)
    not_patched = unpatched(reference, measurement, ctx, diffs) if patches else []
    diffs += not_patched
    counts = collections.Counter()
    rows = []
    for difference in sorted(diffs, key=lambda d: records.decode(d["path"])):
        klass, ident, reason = classify(difference, by_path.get(difference["path"], []), ctx)
        if klass == "not explained":
            for entry in deviations:
                if deviation_matches(entry, difference):
                    entry["used"] = True
                    klass, ident, reason = "deviation", f"line {entry['line']}", ""
                    break
        counts[klass] += 1
        rows.append((difference, klass, ident, reason))

    # Objects that no set contains, counted by directory.
    extra = collections.Counter()
    extra_paths = []
    for path in measurement.objects:
        if path not in reference:
            raw = records.decode(path)
            extra[raw.rsplit(b"/", 1)[0].decode("latin-1") or "/"] += 1
            extra_paths.append(raw.decode("latin-1"))
    unused = [e for e in deviations if not e["used"]]

    total = sum(counts.values())
    lines = [
        f"Comparison of state {args.state} (VT-027, WP-4)",
        "",
        f"Reference: {len(reference)} paths, SHA-256 {records.sha256_file(args.reference)}",
        f"Measurement: {len(measurement.objects)} objects, "
        f"{len(measurement.notes)} notes; the guest reported SHA-256 {info_value(args.measurement, 'sha256')}",
        "Other start for the check of relinked files: " + ("given" if other else "none"),
        f"Rules: {len(rules)} ({args.rules}); deviation list: {len(deviations)} entries",
        f"Patch measurements: {len(patches)}" + (": " + ", ".join(n for n, _ in patches) if patches else ""),
        "",
        f"Differences: {total}"
        + (f" (of them {len(not_patched)} with the attributes of the sets where a patch "
           "brings other ones)" if patches else ""),
        f"  mechanism: {counts['mechanism']}",
        f"  deviation: {counts['deviation']}",
        f"  not explained: {counts['not explained']}",
        f"Objects that no set contains: {sum(extra.values())} in {len(extra)} directories "
        "(not classified)",
        "",
        "class\tpath\tdifference\trule\tnote",
    ]
    for difference, klass, ident, reason in rows:
        lines.append("\t".join([klass, records.decode(difference["path"]).decode("latin-1"),
                                describe(difference), ident, reason]))
    unused_rules = [r.id for r in rules if r.used == 0]
    lines += ["", "Rules that accepted no difference in this state: "
              + (", ".join(unused_rules) if unused_rules else "none")]
    if unused:
        lines += ["", "Entries of the deviation list that match no difference (the procedure fails):"]
        lines += [f"  line {e['line']}: {records.decode(e['path']).decode('latin-1')}" for e in unused]
    result = "FAILED" if counts["not explained"] or unused else "all differences explained"
    lines += ["", "Result: " + result]
    print("\n".join(lines))

    os.makedirs(records.WORK + "/compare", mode=0o700, exist_ok=True)
    listing = records.WORK + f"/compare/{args.state}-objects-in-no-set.txt"
    with open(listing, "w", encoding="utf-8") as out:
        out.write("\n".join(sorted(extra_paths)) + "\n")
    if args.evidence:
        text = list(lines)
        text += ["", "Objects that no set contains, by directory "
                     f"(the list of the objects is in the work area): {len(extra)} directories"]
        text += [f"  {n}\t{d}" for d, n in sorted(extra.items())]
        records.write_text(f"{records.EVID}/{args.evidence}.txt", text)
    sys.exit(1 if counts["not explained"] or unused else 0)


if __name__ == "__main__":
    main()
