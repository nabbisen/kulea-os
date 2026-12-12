"""VT-039, addition of Handoff H-001-06: searches the release for the absences
that the documents take from the two entries on whole trees.

usage: python3 -I -B validation/vt-039/60-absences.py check
       python3 -I -B validation/vt-039/60-absences.py list
       python3 -I -B validation/vt-039/60-absences.py search

"check" reads the file of the terms and the documents, and no source.
"list" writes evidence/absences.txt, the citations with their classification.
"search" verifies the archives of the local copy, compares the trees of the
work area with them, searches, and writes evidence/absences-results.txt and, for
the terms with many hits, the distinct words that contain the text to
evidence/absences-words.txt. All
hits are also written to the work area, which is not versioned.

The search works in parts of PART seconds and rests REST seconds between them
(review of H-001-06, section 5). This is beside the guard, not in its place.

Run from the top directory of the repository. The archives are data: their
members are read and searched, and nothing of them is built, run, or unpacked.
"""

import os
import re
import subprocess
import sys
import tarfile
import time

sys.dont_write_bytecode = True

HERE = "validation/vt-039"
TERMS = HERE + "/absences-terms.txt"
EVID = HERE + "/evidence"
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
LOCAL = WORK + "/mirror/pub/OpenBSD/8.0"
RELEASE = WORK + "/release"
BASE_KEY = WORK + "/keys/openbsd-80-base.pub"
PKG_KEY = RELEASE + "/src/etc/signify/openbsd-80-pkg.pub"

ARCHIVES = (("src", "src.tar.gz", RELEASE + "/src", ""),
            ("src", "sys.tar.gz", RELEASE + "/src", ""),
            ("xenocara", "xenocara.tar.gz", RELEASE + "/xenocara", ""),
            ("ports", "ports.tar.gz", RELEASE + "/ports", "ports/"))
ENTRY = {"SRC": "S-SRC-TREE", "PORTS": "S-PORTS-TREE"}
CITATION = re.compile(r"\[S-(SRC|PORTS)-TREE\]")
MANY, FIRST = 100, 20                  # hits listed in full up to MANY
PART, REST = 3.0, 9.0                  # seconds of work, seconds of rest
CLOCK = re.compile(r"\d+(?:[.,]\d+)?([ \t]*[MG]Hz)", re.IGNORECASE)


def fail(message):
    sys.exit("error: " + message)


part_start = 0.0


def pace():
    """Rest when a part of the work is over."""
    global part_start
    if time.monotonic() - part_start >= PART:
        time.sleep(REST)
        part_start = time.monotonic()


# --- The file of the terms ----------------------------------------------------

def read_terms():
    cites, absences, controls, current = {}, [], [], None
    with open(TERMS, encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            key, _, rest = line.partition(": ")
            fields = [field.strip() for field in (rest + " ").split(" :: ")]
            if key == "cite":
                place, kind, names = fields[0], fields[1], fields[2].replace("::", "").split()
                if place in cites:
                    fail(f"{TERMS}:{number}: a citation occurs twice")
                cites[place] = (kind, names)
            elif key == "absence":
                current = {"id": fields[0], "title": fields[1], "place": fields[2],
                           "vt039": fields[3], "terms": []}
                absences.append(current)
            elif key == "term":
                current["terms"].append(tuple(fields[:4]))
            elif key == "control":
                controls.append(tuple(fields[:3]))
            else:
                fail(f"{TERMS}:{number}: unknown line")
    covered = {(kind, scope) for kind, scope, _ in controls}
    for absence in absences:
        for kind, scope, pattern, _ in absence["terms"]:
            if (kind, scope) not in covered:
                fail(f"{absence['id']}: no control for {kind} in {scope}")
    for kind, scope, pattern in controls + [t[:3] for a in absences for t in a["terms"]]:
        if kind not in ("word", "sub", "regex", "name", "pkg"):
            fail(f"unknown kind {kind}")
        if scope.split(":")[0].split("@")[0] not in ("src", "xenocara", "ports", "packages"):
            fail(f"unknown scope {scope}")
        if kind in ("regex", "name", "pkg"):
            re.compile(pattern)
    names = {absence["id"] for absence in absences}
    cited = {name for _, list_ in cites.values() for name in list_}
    if cited - names:
        fail(f"cited and not defined: {sorted(cited - names)}")
    if names - cited:
        fail(f"defined and not cited: {sorted(names - cited)}")
    return cites, absences, controls


# --- The citations --------------------------------------------------------------

def citations():
    found = {}
    for top, directories, files in os.walk("docs/src"):
        directories.sort()
        for name in sorted(files):
            path = os.path.join(top, name)
            if not name.endswith(".md") or path == "docs/src/reference/sources.md":
                continue
            with open(path, encoding="utf-8") as document:
                for number, line in enumerate(document, 1):
                    if re.match(r"\[S-[A-Z0-9-]+\]: ", line):
                        continue
                    matches = CITATION.findall(line)
                    seen = {}
                    for entry in matches:
                        seen[entry] = seen.get(entry, 0) + 1
                        key = f"{path}:{number}:{entry}"
                        if matches.count(entry) > 1:
                            key += f"#{seen[entry]}"
                        found[key] = line.strip()
    return found


def second_count():
    def grep(*arguments):
        result = subprocess.run(("grep", "-r", "-h", "-o", "-E", *arguments,
                                 "--include=*.md", "--exclude=sources.md", "docs/src"),
                                capture_output=True, text=True, check=True)
        return len(result.stdout.splitlines())
    every = grep(r"\[S-(SRC|PORTS)-TREE\]")
    definitions = grep(r"^\[S-(SRC|PORTS)-TREE\]: ")
    return every, definitions


def compare_citations(cites):
    found = citations()
    missing, stale = sorted(set(found) - set(cites)), sorted(set(cites) - set(found))
    if missing or stale:
        fail(f"citations without classification: {missing}; without a place: {stale}")
    every, definitions = second_count()
    if every - definitions != len(found):
        fail(f"the counts differ: {len(found)} and {every} - {definitions}")
    return found, every, definitions


def write_list():
    cites, absences, _ = read_terms()
    found, every, definitions = compare_citations(cites)
    out = ["VT-039, H-001-06, WP-1: the citations of S-SRC-TREE (SRC) and S-PORTS-TREE",
           "(PORTS) in docs/src outside the register, with their classification",
           "",
           f"Citations found by the procedure: {len(found)}",
           f"Citations counted by grep: {every - definitions} "
           f"({every} occurrences, of which {definitions} are link definitions)", ""]
    for kind in ("absence", "both", "presence", "list"):
        out.append(f"{kind}: {sum(1 for c, _ in cites.values() if c == kind)}")
    out += ["", "Absences:"]
    for absence in absences:
        places = [key for key, (_, names) in cites.items() if absence["id"] in names]
        out.append(f"  {absence['id']}  {absence['title']} "
                   f"(VT-039: {absence['vt039']}; citations: {len(places)})")
    out += ["", "Citations:", ""]
    for key in found:
        kind, names = cites[key]
        text = found[key]
        out.append(f"{key}  [{kind}] {' '.join(names)}".rstrip())
        out.append("    " + (text if len(text) <= 220 else text[:217] + "..."))
    write(EVID + "/absences.txt", out)


def write(path, lines):
    with open(path + ".new", "w", encoding="utf-8") as target:
        target.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print("written:", path)


# --- The search -----------------------------------------------------------------

class Term:
    def __init__(self, kind, scope, pattern):
        self.kind, self.scope, self.pattern = kind, scope, pattern
        rest, _, self.filter = scope.partition("@")
        self.tree, _, self.prefix = rest.partition(":")
        self.hits = []
        self.words = {}
        self.literal = None
        if kind in ("word", "sub"):
            self.literal = pattern.lower().encode()
            body = re.escape(self.literal)
            if kind == "word":
                body = rb"(?<![a-z0-9])" + body + rb"(?![a-z0-9])"
            self.expression = re.compile(body)
        elif kind == "regex":
            self.expression = re.compile(pattern.encode(), re.MULTILINE)
        else:
            self.expression = re.compile(pattern)

    def covers(self, tree, path):
        if tree != self.tree:
            return False
        if self.prefix and path != self.prefix and not path.startswith(self.prefix + "/"):
            return False
        name = path.rsplit("/", 1)[-1]
        if self.filter == "descr":
            return name.startswith("DESCR") and "/pkg/" in "/" + path
        if self.filter == "make":
            return name.startswith("Makefile") or name.endswith((".inc", ".port.mk"))
        return True

    def read(self, path, data, low):
        if self.literal is not None:
            if self.literal not in low:
                return
            subject = low
        else:
            subject = data
        lines, position, line = set(), 0, 1
        for match in self.expression.finditer(subject):
            self.note_word(data, match.start(), match.end())
            line += data.count(b"\n", position, match.start())
            position = match.start()
            if line in lines:
                continue
            lines.add(line)
            if b"\0" in data:
                self.hits.append((path, line, "(binary file)"))
                continue
            start = data.rfind(b"\n", 0, position) + 1
            end = data.find(b"\n", position)
            text = data[start:end if end >= 0 else len(data)].decode("latin-1").strip()
            self.hits.append((path, line, text[:160]))

    def note_word(self, data, start, end):
        """Keep the word of letters, digits, and "_" around a match."""
        while start > 0 and (data[start - 1:start].isalnum() or data[start - 1:start] == b"_"):
            start -= 1
        while end < len(data) and (data[end:end + 1].isalnum() or data[end:end + 1] == b"_"):
            end += 1
        word = data[start:min(end, start + 80)].decode("latin-1").lower()
        self.words[word] = self.words.get(word, 0) + 1


def verify():
    key = os.path.abspath(BASE_KEY)
    names = [archive for _, archive, _, _ in ARCHIVES]
    if subprocess.run(["signify", "-C", "-q", "-p", key, "-x", "SHA256.sig", *names],
                      cwd=LOCAL).returncode:
        fail("an archive does not match the signed checksum list")


def package_names():
    listing = subprocess.run(["signify", "-V", "-e", "-q", "-p", PKG_KEY, "-x",
                              LOCAL + "/packages/amd64/SHA256.sig", "-m", "-"],
                             capture_output=True, text=True)
    if listing.returncode:
        fail("the signature of the package list does not verify")
    names = re.findall(r"^SHA256 \(([^)]+)\.tgz\) = ", listing.stdout, re.MULTILINE)
    if not names:
        fail("the package list is empty")
    return sorted(names)


def read_archive(tree, archive, extracted, strip, terms, seen, counts):
    """Search the members of one archive. Where the work area has an extracted
    tree, the member and the extracted file must be the same."""
    content = [t for t in terms if t.kind in ("word", "sub", "regex") and t.tree == tree]
    with tarfile.open(f"{LOCAL}/{archive}", "r|gz") as tar:
        for member in tar:
            path = os.path.normpath(member.name)
            if strip:
                if path == strip.rstrip("/"):
                    continue
                if not path.startswith(strip):
                    fail(f"{archive}: a member outside {strip}: {path!r}")
                path = path[len(strip):]
            if path == "." or "CVS" in path.split("/"):
                continue
            parts = path.split("/")
            for length in range(1, len(parts)):
                seen.setdefault((tree, "/".join(parts[:length])), "directory")
            if member.isdir():
                seen.setdefault((tree, path), "directory")
                continue
            if not member.isreg():
                seen[(tree, path)] = "link or other"
                counts[tree, "other"] = counts.get((tree, "other"), 0) + 1
                continue
            seen[(tree, path)] = "file"
            counts[tree, "files"] = counts.get((tree, "files"), 0) + 1
            pace()
            data = tar.extractfile(member).read()
            if extracted:
                with open(os.path.join(extracted, path), "rb") as copy:
                    if copy.read() != data:
                        fail(f"the work area differs from {archive}: {path}")
            wanted = [t for t in content if t.covers(tree, path)]
            if not wanted:
                continue
            low = data.lower()
            for term in wanted:
                pace()
                term.read(path, data, low)


def check_no_extra(extracted, tree, seen):
    for top, directories, files in os.walk(extracted):
        directories[:] = [d for d in directories if d != "CVS"]
        for name in files:
            path = os.path.relpath(os.path.join(top, name), extracted)
            if seen.get((tree, path)) != "file":
                fail(f"the work area has a file that no archive has: {tree}/{path}")


def mask(text):
    """Remove clock rates from a quoted line: the check of the repository
    refuses them (validation/vt-032/90-check.sh)."""
    return CLOCK.sub(r"[rate]\1", text)


def show(term, out, indent="    "):
    hits = sorted(term.hits)
    listed = hits if len(hits) <= MANY else hits[:FIRST]
    for path, line, text in listed:
        where = f"{term.tree}/{path}" if term.tree != "packages" else path
        out.append(mask(f"{indent}{where}" + (f":{line}" if line else "") +
                        (f": {text}" if text else "")))
    if len(hits) > MANY:
        files = {}
        for path, _, _ in hits:
            files[path] = files.get(path, 0) + 1
        out.append(f"{indent}(first {FIRST} of {len(hits)}; lines per file, {len(files)} files:)")
        for path, number in sorted(files.items()):
            out.append(f"{indent}  {term.tree}/{path} {number}")


def search():
    cites, absences, controls = read_terms()
    compare_citations(cites)
    time.sleep(REST)
    verify()
    time.sleep(REST)
    control_terms = [Term(*control) for control in controls]
    search_terms = {a["id"]: [(Term(*t[:3]), t[3]) for t in a["terms"]] for a in absences}
    terms = control_terms + [term for pairs in search_terms.values() for term, _ in pairs]
    seen, counts = {}, {}
    for tree, archive, extracted, strip in ARCHIVES:
        print("searching", archive, flush=True)
        read_archive(tree, archive, extracted, strip, terms, seen, counts)
    for tree, extracted in (("src", RELEASE + "/src"), ("xenocara", RELEASE + "/xenocara"),
                            ("ports", RELEASE + "/ports")):
        check_no_extra(extracted, tree, seen)
    packages = package_names()
    for term in terms:
        if term.kind == "name":
            for (tree, path), what in seen.items():
                if term.covers(tree, path) and term.expression.search(path.rsplit("/", 1)[-1]):
                    term.hits.append((path, 0, f"({what})"))
        elif term.kind == "pkg":
            term.hits = [(name, 0, "") for name in packages if term.expression.search(name)]

    out = ["VT-039, H-001-06, WP-3: the search of the release",
           "",
           "Inputs: src.tar.gz, sys.tar.gz, xenocara.tar.gz, and ports.tar.gz match the signed",
           "checksum list (signify -C). release/src, release/xenocara, and release/ports of the",
           "work area have the same files with the same content as their archives. The list",
           "of the packages of amd64 verifies (signify -V). Directories named CVS are not read.",
           ""]
    for tree in ("src", "xenocara", "ports"):
        out.append(f"{tree}: {counts.get((tree, 'files'), 0)} files read, "
                   f"{counts.get((tree, 'other'), 0)} links or other members not read")
    out += [f"packages: {len(packages)} names", "",
            "A clock rate in a quoted line is replaced by \"[rate]\". A quoted line is cut at 160",
            "characters. Up to 100 hits of a term are listed; above that, the first 20 and the",
            "number of lines in every file.",
            "", "Controls (each must be found):"]
    absent = [f"{t.kind} {t.scope} {t.pattern}" for t in control_terms if not t.hits]
    if absent:
        fail("controls not found: " + "; ".join(absent))
    for term in control_terms:
        out.append(f"  {term.kind} :: {term.scope} :: {term.pattern} :: {len(term.hits)} hits")
    for absence in absences:
        out += ["", "", f"== {absence['id']}: {absence['title']}"]
        for term, meaning in search_terms[absence["id"]]:
            out += ["", f"  {term.kind} :: {term.scope} :: {term.pattern} "
                        f":: {len(term.hits)} hits", f"    meaning: {meaning}"]
            show(term, out)
    write(EVID + "/absences-results.txt", out)

    words = ["VT-039, H-001-06, WP-3: for each term of the content with more than "
             f"{FIRST} hits,",
             "the distinct words of letters, digits, and \"_\" around its matches, in lower",
             "case, with the number of matches. A word is cut at 80 characters."]
    for absence in absences:
        for term, _ in search_terms[absence["id"]]:
            if term.words and len(term.hits) > FIRST:
                words += ["", f"== {absence['id']}  {term.kind} :: {term.scope} :: "
                              f"{term.pattern} :: {len(term.words)} words"]
                words += [mask(f"  {word} {number}") for word, number in sorted(term.words.items())]
    write(EVID + "/absences-words.txt", words)

    os.makedirs(WORK + "/absences", exist_ok=True)
    full = []
    for absence in absences:
        for term, _ in search_terms[absence["id"]]:
            for path, line, text in sorted(term.hits):
                full.append(f"{absence['id']}\t{term.kind} {term.scope} {term.pattern}"
                            f"\t{term.tree}/{path}:{line}\t{text}")
    write(WORK + "/absences/hits.tsv", full)


def main():
    if not os.path.isfile(TERMS):
        fail("run from the top directory of the repository")
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode == "check":
        cites, absences, controls = read_terms()
        found, every, definitions = compare_citations(cites)
        print(f"terms: {len(absences)} absences, "
              f"{sum(len(a['terms']) for a in absences)} terms, {len(controls)} controls")
        print(f"citations: {len(found)}; grep: {every} - {definitions}")
    elif mode == "list":
        write_list()
    elif mode == "search":
        search()
    else:
        fail(__doc__)


if __name__ == "__main__":
    main()
