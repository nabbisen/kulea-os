#!/usr/bin/env python3
"""VT-010, rows C-1 to C-3 (H-005-04): the sets of packages, their number and
their size.

usage: python3 -I -B validation/vt-010/30-closure.py RUNDIR
       python3 -I -B validation/vt-010/30-closure.py --run

RUNDIR is the run of job-closure.sh, which holds o/edges.txt (the run and
library dependencies of the closure of all names, from the official package
sqlports), o/roots.txt (the names that the database knows), and o/plists.txt
(what the packing lists of the packages that the service holds depend on). The
names and their sets are in names.txt. Nothing is written when a name is not a
root of the walk, when a release package and its packing list disagree, or when
a file of a medium depends on a package of which the medium holds no file.

A size is that of the package file as index.txt of the package directory of
the release states it (not signed). Where the local copy holds an updated
package of a name (packages-stable), the file that the medium holds is that
one, and its size is that of the file. The dependencies are those of the
release for every name.

With --run, job-closure.sh is run first, in vt010-s from its recorded state.

Written below evidence/closure/:
  c1.tsv    the working set: each package, its size in index.txt, the file
            that the medium holds and its size, and the sets that need it
  c2.tsv    for each candidate of each open function: the packages that it
            adds to the closure of P with firefox-esr and thunderbird
  sums.txt  the sums of the rows C-1 and C-3
  edges.txt, roots.txt, types.txt, tools.txt, plists.txt   the files of the run
The list of the package files of the medium is written to the state of the
task in the work area (medium-ibus.txt, medium-fcitx.txt, medium-both.txt).
"""

import itertools
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

MIB = 1048576
LIMIT_MIB = 7000                        # NFR-PRF-003
MIRROR = os.path.join(rig.WORK, "mirror/pub/OpenBSD/8.0")
STABLE = os.path.join(MIRROR, "packages-stable/amd64")
STABLE_INDEX = os.path.join(rig.WORK, "vt-007/lists/stable.index.txt")
KULEA = os.path.join(rig.WORK, "served/vt-009/test/8.0/amd64")
KULEA_FILES = ["kulea-test-daemon-0.1.0.tgz", "kulea-test-same-0.1.0.tgz",
               "kulea-test-config-80.0.0.tgz"]
SETS = ["base80.tgz", "comp80.tgz", "game80.tgz", "man80.tgz", "xbase80.tgz", "xfont80.tgz",
        "xserv80.tgz", "xshare80.tgz", "bsd", "bsd.mp", "bsd.rd"]
# held updated packages that the medium does not take, with the reason
NOT_TAKEN = {"harfbuzz-14.5.1": "harfbuzz-icu of the release asks for harfbuzz-14.5.0 exactly, "
                                "and the harfbuzz-icu-14.5.1 of the mirror no longer agrees with "
                                "the signed list of the local copy"}
QUIRKS = "quirks-7.227"                 # pkg_add installs it with every request
OPEN = ["office", "pdf", "media", "archive", "calc"]


def index_sizes(path):
    sizes = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            fields = line.split()
            if len(fields) > 5 and fields[-1].endswith(".tgz"):
                sizes[fields[-1][:-4]] = int(fields[4])
    return sizes


def split(name):
    """A package name as (stem, version, flavor)."""
    m = re.match(r"^(.*)-(\d[^-]*)((?:-[^\d-][^-]*)*)$", name)
    return m.groups() if m else (name, "", "")


def read_names():
    sets, lines = {}, {}
    with open(os.path.join(HERE, "names.txt"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            kind, name, where = line.rstrip("\n").split("|")
            sets.setdefault(kind, []).append(name)
            lines.setdefault(name, []).append((kind, where))
    return sets, lines


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 30-closure.py RUNDIR")
    run = sys.argv[1]
    if run == "--run":
        with open(os.path.join(HERE, "names.txt"), "rb") as f:
            result = common.run_job("vt010-s", "closure", "closure", limit=5400,
                                    extra=[("names.txt", f.read())])
        if result is None or result.status != 0 or result.problems:
            rig.fail("the run of job-closure.sh did not end well")
        run = result.run
    sets, _ = read_names()
    release = index_sizes(common.INDEX)

    needs = {}
    with open(os.path.join(run, "o", "edges.txt"), encoding="utf-8") as f:
        for line in f:
            a, b = line.split("|")[:2]
            needs.setdefault(a, set()).add(b)
    with open(os.path.join(run, "o", "roots.txt"), encoding="utf-8") as f:
        roots = dict(line.rstrip("\n").split("|") for line in f)
    unknown = [n for n, paths in roots.items() if not paths]
    if unknown:
        rig.fail(f"names that the database does not know: {unknown}")
    missing = {n for names in sets.values() for n in names} - set(roots)
    if missing or sets["Q"] != [QUIRKS]:
        rig.fail(f"names that are not roots of the walk: {sorted(missing)}")

    read, listed = {"release": set(), "updated": set()}, {"release": {}, "updated": {}}
    with open(os.path.join(run, "o", "plists.txt"), encoding="utf-8") as f:
        for line in f:
            kind, name, value = line.rstrip("\n").split("|")
            if value == "+":
                read[kind].add(name)
            elif value != "-":
                listed[kind].setdefault(name, set()).add(value)
    differing = [f"{n}: database {sorted(needs.get(n, set()))}, packing list "
                 f"{sorted(listed['release'].get(n, set()))}"
                 for n in sorted(read["release"])
                 if needs.get(n, set()) != listed["release"].get(n, set())]
    if differing:
        rig.fail("the database and the packing lists differ:\n" + "\n".join(differing))

    def closure(names):
        seen, todo = set(), list(names)
        while todo:
            name = todo.pop()
            if name not in seen:
                seen.add(name)
                todo.extend(needs.get(name, ()))
        return seen

    held = {}
    for entry in sorted(os.listdir(STABLE)):
        if entry.endswith(".tgz") and entry[:-4] not in NOT_TAKEN:
            stem, _, flavor = split(entry[:-4])
            held[(stem, flavor)] = (entry[:-4], os.path.getsize(os.path.join(STABLE, entry)))

    def medium(name):
        stem, _, flavor = split(name)
        if (stem, flavor) in held:
            return held[(stem, flavor)]
        return name, release[name]

    def size(names):
        return sum(release[n] for n in names)

    def held_size(names):
        return sum(medium(n)[1] for n in names)

    def line(label, names):
        return (f"{label}\t{len(names)}\t{size(names)}\t{size(names) / MIB:.1f}\t"
                f"{held_size(names)}\t{held_size(names) / MIB:.1f}")

    kulea = sum(os.path.getsize(os.path.join(KULEA, n)) for n in KULEA_FILES)
    head = "set\tpackages\tbytes by index.txt\tMiB\tbytes as the medium holds them\tMiB"
    out = ["VT-010, rows C-1 and C-3. Every sum is of the working set of names.txt or of a",
           "part of it; no sum is the size of a default application set. P: profile; A:",
           "applications; L: their Japanese language packs; K: what the kulea test packages",
           f"need from the release. Every closure holds {QUIRKS}, which pkg_add(1) installs",
           f"before the names of a request, with what it needs. 1 MiB is {MIB} bytes.",
           "", "Row C-1", head]

    variants = {"ibus": sets["I-ibus"], "fcitx": sets["I-fcitx"],
                "both": sets["I-ibus"] + sets["I-fcitx"]}
    applications = sets["A"] + sets["L"]
    for label, im in [("no input method", [])] + list(variants.items()):
        p = closure(sets["P"] + im + [QUIRKS])
        pa = closure(sets["P"] + im + applications + [QUIRKS])
        working = closure(sets["P"] + im + applications + sets["K"] + [QUIRKS])
        named = set(sets["P"] + im + applications) | {QUIRKS}
        out += [line(f"P ({label})", p), line(f"P with A and L ({label})", pa),
                line(f"of P with A and L, not named ({label})", pa - named),
                line(f"P, A, L, and what K needs ({label})", working)]
    out += [f"the three kulea test packages of K, to be added for the working set\t3\t\t\t{kulea}\t{kulea / MIB:.3f}",
            line("A without the language packs, added to P (ibus)",
                 closure(sets["P"] + sets["I-ibus"] + sets["A"] + [QUIRKS])
                 - closure(sets["P"] + sets["I-ibus"] + [QUIRKS])),
            line("the language packs L, added to P with A (ibus)",
                 closure(sets["P"] + sets["I-ibus"] + applications + [QUIRKS])
                 - closure(sets["P"] + sets["I-ibus"] + sets["A"] + [QUIRKS]))]

    # Row C-2: what each candidate adds to P with the browser and the email
    # client, without language packs
    browser_mail = [n for n in sets["A"] if split(n)[0] in ("firefox-esr", "thunderbird")]
    candidates = sorted(k for k in sets if k.startswith("C-"))
    bases = {v: closure(sets["P"] + im + browser_mail + [QUIRKS]) for v, im in variants.items()}
    rows = ["VT-010, row C-2: the packages that each candidate adds to the closure of P with",
            "firefox-esr and thunderbird, by computation. No language pack is counted.",
            "", "function\tcandidate\tpackages added (ibus)\tbytes by index.txt\tMiB\t"
            "packages added (fcitx)\tMiB\tpackages added by name"]
    for key in candidates:
        function = key.split("-")[1]
        added = closure(list(bases["ibus"]) + sets[key]) - bases["ibus"]
        other = closure(list(bases["fcitx"]) + sets[key]) - bases["fcitx"]
        rows.append(f"{function}\t{' with '.join(sets[key])}\t{len(added)}\t{size(added)}\t"
                    f"{size(added) / MIB:.1f}\t{len(other)}\t{size(other) / MIB:.1f}\t"
                    f"{' '.join(sorted(added))}")

    # Row C-3: the smallest and the largest set that the candidates give, and
    # the file sets of the release
    files = sum(os.path.getsize(os.path.join(MIRROR, "amd64", n)) for n in SETS)
    # zathura without a plugin shows no PDF: it is not counted as a candidate
    by_function = [[k for k in candidates if k.split("-")[1] == f and k != "C-pdf-4"]
                   for f in OPEN]
    totals = []
    for choice in itertools.product(*by_function):
        names = sets["P"] + variants["both"] + browser_mail + [QUIRKS] + sets["K"]
        names += [n for k in choice for n in sets[k]]
        packs = [n for n in sets["L"] if split(n)[0].split("-i18n")[0]
                 in {split(x)[0] for x in names}]
        total = closure(names + packs)
        totals.append((held_size(total) + kulea, len(total) + 3, choice))
    totals.sort()
    out += ["", "Row C-3 (both input methods, as the working set holds them; an image holds one,",
            "so that each of the last two lines is the smaller sum of the working set)", "",
            "file sets of the release in the local copy",
            "file\tbytes"]
    out += [f"{n}\t{os.path.getsize(os.path.join(MIRROR, 'amd64', n))}" for n in SETS]
    out += [f"all\t{files}\t({files / MIB:.1f} MiB)", "",
            "case\tpackages\tpackage bytes\tMiB\tfile sets MiB\tremains of 7,000 MiB\t"
            "candidates"]
    def working_sum(im):
        work = closure(sets["P"] + variants[im] + applications + sets["K"] + [QUIRKS])
        return held_size(work) + kulea, len(work) + 3, ()

    cases = [("the working set", working_sum("both")),
             ("smallest candidates", totals[0]), ("largest candidates", totals[-1]),
             ("the working set with ibus only", working_sum("ibus")),
             ("the working set with fcitx only", working_sum("fcitx"))]
    for label, (bytes_, count, choice) in cases:
        rest = LIMIT_MIB * MIB - files - bytes_
        chosen = " ".join(n for k in choice for n in sets[k]) or "the set A of names.txt"
        out.append(f"{label}\t{count}\t{bytes_}\t{bytes_ / MIB:.1f}\t{files / MIB:.1f}\t"
                   f"{rest / MIB:.1f}\t{chosen}")
    out.append(f"combinations computed: {len(totals)}; zathura is counted with a plugin only")

    # the updated packages: those that the medium holds, and those that the
    # listing of the directory offers and the local copy does not hold
    everything = closure(sets["P"] + variants["both"] + applications + sets["K"] + [QUIRKS])
    newer = {}
    with open(STABLE_INDEX, encoding="utf-8") as f:
        for text in f:
            fields = text.split()
            if fields and fields[-1].endswith(".tgz"):
                stem, _, flavor = split(fields[-1][:-4])
                newer.setdefault((stem, flavor), []).append(fields[-1][:-4])
    out += ["", "Updated packages of names of the closure (both input methods)",
            "release name\tupdated package that the medium holds"]
    out += [f"{n}\t{medium(n)[0]}" for n in sorted(everything) if medium(n)[0] != n]
    out += ["", "Updated packages that the local copy holds and the medium does not take"]
    out += [f"{n}\t{why}" for n, why in NOT_TAKEN.items()]
    out += ["", "Names with an updated package in the listing of packages-stable that the",
            "medium does not hold (the package of the release is taken)",
            "release name\tupdated packages listed"]
    for n in sorted(everything):
        stem, _, flavor = split(n)
        if (stem, flavor) in newer and (stem, flavor) not in held:
            out.append(f"{n}\t{' '.join(sorted(newer[(stem, flavor)]))}")

    # every file of a medium: each package that its packing list names has a
    # file of the same stem and flavor on that medium
    checked = {}
    for label, im in variants.items():
        chosen = closure(sets["P"] + im + applications + sets["K"] + [QUIRKS])
        stems = {(split(n)[0], split(n)[2]) for n in chosen}
        for n in chosen:
            file = medium(n)[0]
            kind = "release" if file == n else "updated"
            if file not in read[kind]:
                rig.fail(f"{label}: no packing list of {file} was read")
            for need in listed[kind].get(file, ()):
                if (split(need)[0], split(need)[2]) not in stems:
                    rig.fail(f"{label}: {file} needs {need}, which the medium does not hold")
        checked[label] = len(chosen)
    out += ["", "Check against the packing lists",
            f"release packages of the closure of all names whose packing list was read and agrees "
            f"with the database: {len(read['release'])}",
            "files of each medium whose dependencies are all on that medium by stem and flavor: "
            + ", ".join(f"{k} {v}" for k, v in checked.items()),
            "the versions that the dependencies ask for are matched in job-medium.sh, "
            "evidence/media/base.txt"]

    directory = os.path.join(HERE, "evidence", "closure")
    os.makedirs(directory, exist_ok=True)
    for name in ("edges.txt", "roots.txt", "types.txt", "tools.txt", "plists.txt"):   # as the guest wrote them
        shutil.copyfile(os.path.join(run, "o", name), os.path.join(directory, name))
    with open(os.path.join(directory, "sums.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(directory, "c2.tsv"), "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")

    part = {"P": closure(sets["P"] + [QUIRKS]), "I-ibus": closure(sets["I-ibus"]),
            "I-fcitx": closure(sets["I-fcitx"]), "A": closure(sets["A"]),
            "L": closure(sets["L"]), "K": closure(sets["K"])}
    table = ["VT-010, row C-1: the closure of the working set, with both candidates of the",
             "input method. \"needed by\" names each part whose closure holds the package.", "",
             "release name\tbytes by index.txt\tfile on the medium\tbytes\tneeded by"]
    for n in sorted(everything):
        of = " ".join(k for k, v in part.items() if n in v)
        table.append(f"{n}\t{release[n]}\t{medium(n)[0]}\t{medium(n)[1]}\t{of}")
    with open(os.path.join(directory, "c1.tsv"), "w", encoding="utf-8") as f:
        f.write("\n".join(table) + "\n")

    os.makedirs(common.WORK, mode=0o700, exist_ok=True)
    for label, im in variants.items():
        chosen = closure(sets["P"] + im + applications + sets["K"] + [QUIRKS])
        with open(os.path.join(common.WORK, f"medium-{label}.txt"), "w", encoding="ascii") as f:
            for n in sorted(chosen):
                where = "packages-stable" if medium(n)[0] != n else "packages"
                f.write(f"{where}/{medium(n)[0]}.tgz\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
