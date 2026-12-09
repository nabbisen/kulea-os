"""Common settings and functions of the procedure files of VT-039.

This file is imported by the other files. It is not run by itself.
Run every procedure file from the top directory of the repository, with
"python3 -I", because the files read source trees that are data.
"""

import os
import re
import sys

sys.dont_write_bytecode = True

HERE = "validation/vt-039"
EVID = HERE + "/evidence"
REGISTER = "docs/src/reference/sources.md"
SECTIONS = (5, 6, 7)                     # manual pages, source tree, ports tree
WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
TREES = os.environ.get("KULEA_OPENBSD_TREES", ".git-exclude/projects/openbsd")

# The development trees that the documentation was written from, and the
# trees of the release. Xenocara was read from a public conversion and has
# no development copy here.
DEVELOPMENT = {"src": TREES + "/src", "ports": TREES + "/ports", "xenocara": None}
RELEASE = {"src": WORK + "/release/src", "ports": WORK + "/release/ports",
           "xenocara": WORK + "/release/xenocara"}

# Not part of the sources: the administrative directories of CVS in the
# release archives and of git in the development trees.
IGNORED = ("CVS", ".git")


def fail(message):
    sys.exit("error: " + message)


def check_place():
    if not os.path.isfile(HERE + "/common.py"):
        fail("run from the top directory of the repository")
    for tree, path in RELEASE.items():
        if not os.path.isdir(path):
            fail(f"no release tree {tree}: run 10-sources.sh first")


def entries():
    """Return the entries of the register in scope, in the order of the
    register: a list of dicts with the cells of each row."""
    found, section = [], None
    with open(REGISTER, encoding="utf-8") as register:
        for line in register:
            heading = re.match(r"## (\d+)\.", line)
            if heading:
                section = int(heading.group(1))
                continue
            if section not in SECTIONS or not line.startswith("| <a id="):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
            if len(cells) != 6:
                fail(f"a row of the register has {len(cells)} cells: {line[:60]}")
            found.append({
                "id": re.sub(r"<a id=[^>]*></a>", "", cells[0]),
                "section": section,
                "location": cells[1],
                "version": cells[2],
                "accessed": cells[3],
                "claims": cells[4],
                "cited": cells[5],
            })
    identifiers = [entry["id"] for entry in found]
    if len(set(identifiers)) != len(identifiers):
        fail("an identifier occurs twice in the register")
    return found


def read_table(path, columns):
    """Read a tab-separated file. Lines that are empty or begin with "#" are
    skipped, and so is a heading line that begins with the name "entry"."""
    rows = []
    with open(path, encoding="utf-8") as table:
        for number, line in enumerate(table, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#") or line.startswith("entry\t"):
                continue
            cells = line.split("\t")
            if len(cells) != columns:
                fail(f"{path}, line {number}: {len(cells)} cells, expected {columns}")
            rows.append(cells)
    return rows


def write_lines(path, lines):
    """Write a text file completely or not at all."""
    with open(path + ".new", "w", encoding="utf-8") as out:
        out.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
    print("written:", path)
