#!/usr/bin/env python3
"""Source references of the kulea OS documentation.

Run from the repository root:
    python3 docs/tools/srcrefs.py check               # every cited source is in the master list
    python3 docs/tools/srcrefs.py register [--check]  # docs/src/reference/sources.md from the master list
    python3 docs/tools/srcrefs.py links [--check]     # the [S-X]: link definitions at the end of every document

With --check a command writes nothing and fails when a file differs from what it would write.

sources-head.md (this directory) holds the header and sections 1 to 3 of the register.
sources-master.md (this directory) holds one table per category:
    ## <Category title>
    | ID | Source and location | Version or date | Accessed | Claims supported |
The register lists the entries that a document cites, with the documents that cite each.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint import DOC_IDS, ROOT, put, strip_code  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = os.path.join(HERE, "sources-master.md")
REGISTER = os.path.join(ROOT, "reference/sources.md")
LINK_MARK = "<!-- source-links -->"
REL2ID = {v: k for k, v in DOC_IDS.items()}


def docs():
    out = []
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith(".md"):
                out.append(os.path.join(d, f))
    return sorted(out)


def doc_label(path):
    rel = os.path.relpath(path, ROOT)
    if rel in REL2ID:
        return REL2ID[rel]
    m = re.match(r"adr/(\d{4})-", rel)
    return f"ADR-{m.group(1)}" if m else rel


def body_without_links(text):
    return text.split(LINK_MARK)[0]


def citations():
    """Return {source id: [(doc label, sentence)]} for every [S-...] citation outside the register."""
    out = {}
    for p in docs():
        if os.path.abspath(p) == os.path.abspath(REGISTER):
            continue
        raw_lines = body_without_links(open(p, encoding="utf-8").read()).split("\n")
        text = strip_code("\n".join(raw_lines))
        for raw_line, line in zip(raw_lines, text.split("\n")):
            ids = re.findall(r"\[(S-[A-Z0-9-]+)\]", line)
            if not ids:
                continue
            # a line that only lists references (for example in "Supporting references") carries no claim
            rest = re.sub(r"\[S-[A-Z0-9-]+\]", "", line)
            if len(re.sub(r"[^A-Za-z]", "", rest)) < 12 and not raw_line.lstrip().startswith("|"):
                continue
            line = raw_line
            for sid in dict.fromkeys(ids):
                if sid == "S-NAME":
                    continue
                out.setdefault(sid, []).append((doc_label(p), line.strip()))
    return out


def read_master():
    cats, cur = [], None
    if not os.path.exists(MASTER):
        return cats
    for line in open(MASTER, encoding="utf-8"):
        line = line.rstrip("\n")
        m = re.match(r"## (.+)", line)
        if m:
            cur = (m.group(1).strip(), [], [])
            cats.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("| S-"):
            # split on unescaped pipes; an escaped pipe stays escaped for the output table
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip()[1:-1])]
            if len(cells) != 5:
                print(f"master row has {len(cells)} cells, expected 5: {line[:80]}")
                continue
            cur[1].append(cells)
        elif line.strip() and not line.startswith("|"):
            cur[2].append(line)
    return cats


def cmd_check():
    cit = citations()
    master = {row[0] for _, rows, _ in read_master() for row in rows}
    missing = sorted(set(cit) - master)
    unused = sorted(master - set(cit))
    print(f"cited {len(cit)}, in master {len(master)}")
    print("cited but not in master:", ", ".join(missing) or "none")
    print("in master but not cited:", ", ".join(unused) or "none")
    return 1 if missing else 0


RELEASE_CHECK = os.path.join("validation", "vt-039", "evidence", "results.txt")
RELEASE_LABEL = {
    "identical": "identical",
    "differs, claim holds": "differs, claims hold",
    "differs, claim does not hold": "differs, a claim did not hold and was corrected",
    "absent from the release": "not in the release archive, added by erratum 005",
    "not compared, claim holds": "claims hold on the release files",
    "not compared, claim does not hold": "a claim did not hold and was corrected",
}
# Entries whose claim describes the development tree and stays as it is.
RELEASE_DEVELOPMENT_ONLY = {"S-SRC-LOGIN-CAP", "S-SRC-LOGIN-WSCONS"}


def release_checks():
    """The result of VT-039 for each entry that was read from a development tree."""
    checks = {}
    if not os.path.exists(RELEASE_CHECK):
        sys.exit(f"missing: {RELEASE_CHECK}")
    for line in open(RELEASE_CHECK, encoding="utf-8"):
        cells = line.rstrip("\n").split("\t")
        if line.startswith("#") or cells[0] == "entry" or len(cells) < 4:
            continue
        if cells[0] in RELEASE_DEVELOPMENT_ONLY:
            text = "the claim describes the development tree and is not a fact of the release"
        else:
            text = RELEASE_LABEL[cells[3]]
        checks[cells[0]] = f"checked against OpenBSD 8.0 by VT-039: {text}"
    return checks


def cmd_register(check):
    cit = citations()
    cats = read_master()
    checks = release_checks()
    out = []
    head = open(os.path.join(HERE, "sources-head.md"), encoding="utf-8").read().rstrip() + "\n"
    out.append(head)
    n = 0
    sec = 3
    for title, rows, notes in cats:
        rows = [r for r in rows if r[0] in cit]
        if not rows:
            continue
        sec += 1
        out += [f"## {sec}. {title}", ""]
        if notes:
            out += notes + [""]
        out += ["| ID | Source and location | Version or date | Accessed | Claims supported | Cited in |", "|---|---|---|---|---|---|"]
        for r in sorted(rows, key=lambda r: r[0]):
            labels = sorted({lab for lab, _ in cit[r[0]]})
            anchor = r[0].lower()
            version = r[2] + ("; " + checks.pop(r[0]) if r[0] in checks else "")
            out.append(f'| <a id="{anchor}"></a>{r[0]} | {r[1]} | {version} | {r[3]} | {r[4]} | {", ".join(labels)} |')
            n += 1
        out.append("")
    if checks:
        sys.exit("checked by VT-039 and not in the register: " + ", ".join(sorted(checks)))
    diff = put(REGISTER, "\n".join(out).rstrip() + "\n", check)
    print(f"{n} sources in the register")
    return diff


def cmd_links(check):
    reg = open(REGISTER, encoding="utf-8").read() if os.path.exists(REGISTER) else ""
    anchors = set(re.findall(r'<a id="(s-[a-z0-9-]+)"', reg))
    changed = 0
    for p in docs():
        if os.path.abspath(p) == os.path.abspath(REGISTER) or os.path.basename(p) == "SUMMARY.md":
            continue
        raw = open(p, encoding="utf-8").read()
        body = body_without_links(raw).rstrip() + "\n"
        ids = sorted(set(re.findall(r"\[(S-[A-Z0-9-]+)\]", strip_code(body))) - {"S-NAME"})
        ids = [i for i in ids if i.lower() in anchors]
        if ids:
            relreg = os.path.relpath(REGISTER, os.path.dirname(p))
            defs = "\n".join(f"[{i}]: {relreg}#{i.lower()}" for i in ids)
            new = body + "\n" + LINK_MARK + "\n" + defs + "\n"
        else:
            new = body
        if new != raw:
            put(p, new, check)
            changed += 1
    print(f"link definitions {'differ' if check else 'updated'} in {changed} files")
    return 1 if check and changed else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    check = sys.argv[2:] == ["--check"]
    if sys.argv[2:] and not check:
        cmd = ""
    if cmd == "check" and not check:
        sys.exit(cmd_check())
    elif cmd == "register":
        sys.exit(cmd_register(check))
    elif cmd == "links":
        sys.exit(cmd_links(check))
    else:
        print(__doc__)
        sys.exit(2)
