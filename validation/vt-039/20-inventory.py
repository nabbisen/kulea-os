"""VT-039, WP-2: the entries in scope and the locations that each cites.

usage: python3 -I validation/vt-039/20-inventory.py

Reads sections 5, 6, and 7 of the source register and derives, from the
cell "Source and location" of each entry, the files and directories that
the entry cites. Writes evidence/inventory.txt.

How a location is derived from a word of the cell:

  exact      the word is a path that exists in one tree
  relative   the word exists below a directory that the entry named before;
             a plain word without "." and "/" only inside parentheses
  pattern    the word contains "*" and matches paths of one tree
  claims     the word is a path of one tree that the cell "Claims
             supported" names, and the cell of the location does not
  by hand    the location is assigned in locations-by-hand.txt

A word that looks like a location and is not resolved is listed in
evidence/inventory-unresolved.txt. An entry without any location stops the
procedure: it needs a line in locations-by-hand.txt, either a location or
the tree "none" with the reason.
"""

import glob
import os
import re
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
# With -I, the directory of this file is not searched for modules.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def exists(tree, path):
    """The kind of PATH in TREE, "file" or "directory", in the development
    tree or in the release tree, or None."""
    for root in (common.DEVELOPMENT[tree], common.RELEASE[tree]):
        if root is None:
            continue
        full = os.path.join(root, path)
        if os.path.isfile(full):
            return "file"
        if os.path.isdir(full):
            return "directory"
    return None


def words(cell):
    """Split the cell into words, in order. Return (word, quoted, listed)
    tuples: quoted is true for a word from a code span, listed for a word
    inside parentheses."""
    result, depth = [], 0
    for position, part in enumerate(cell.split("`")):
        quoted = position % 2 == 1
        if quoted and " " in part and "=" in part:
            continue                      # a quotation of content, not a path
        # The commas of a list of lines, ":437,448", do not end the word.
        part = re.sub(r":[\d,\-]*\d", lambda m: m.group(0).replace(",", "\x01"), part)
        for word in re.findall(r"[()]|[^\s,;()]+", part):
            if word == "(" and not quoted:
                depth += 1
            elif word == ")" and not quoted:
                depth = max(0, depth - 1)
            else:
                word = word.strip(".").replace("\x01", ",")
                if word and word not in "()":
                    result.append((word, quoted, depth > 0))
    return result


def preference(entry):
    """The order in which the trees are tried for a path of this entry. It
    decides only where a path exists in more than one tree."""
    if entry["id"].startswith("S-PORTS-"):
        return ("ports", "src", "xenocara")
    if entry["id"].startswith("S-XENOCARA-"):
        return ("xenocara", "src", "ports")
    return ("src", "ports", "xenocara")


def derive(entry):
    """Return (locations, unresolved) for one entry. A location is a tuple
    (tree, path, kind, how, lines)."""
    locations, unresolved, context = [], [], []    # context: (tree, directory)
    order = preference(entry)

    def add(tree, path, kind, how, lines=""):
        for index, known in enumerate(locations):
            if known[:2] == (tree, path):
                if lines and lines not in known[4]:
                    locations[index] = known[:4] + ((known[4] + "," + lines).strip(","),)
                break
        else:
            locations.append((tree, path, kind, how, lines))
        directory = path if kind == "directory" else os.path.dirname(path)
        if (tree, directory) in context:
            context.remove((tree, directory))
        context.insert(0, (tree, directory))

    for word, quoted, listed in words(entry["location"]):
        if "://" in word or word.startswith(("http", "github.com", "raw.github")):
            continue
        lines = ""
        match = re.match(r"^(.*?):([\d,\-]+)$", word)
        if match:
            word, lines = match.group(1), match.group(2)
        if not word:                      # ":205-207" refers to the file before
            if locations:
                tree, path, kind, how, known = locations[-1]
                locations[-1] = (tree, path, kind, how, (known + "," + lines).strip(","))
            continue
        named_path = "/" in word          # also "etc/", a directory by its form
        word = word.rstrip(":/") if word.rstrip(":/") else word
        for prefix in ("src/", "xenocara/", "ports/"):
            if word.startswith(prefix) and "/" in word[len(prefix):] + "/":
                stripped = word[len(prefix):]
                if any(exists(tree, stripped) for tree in common.RELEASE) and stripped:
                    word = stripped
                break
        if "*" in word:
            matches = set()
            for tree in common.RELEASE:
                for root in (common.DEVELOPMENT[tree], common.RELEASE[tree]):
                    if root is None:
                        continue
                    for hit in glob.glob(os.path.join(root, word)):
                        name = os.path.relpath(hit, root)
                        if os.path.basename(name) not in common.IGNORED:
                            matches.add((tree, name))
            if len({tree for tree, _ in matches}) == 1:
                for tree, name in sorted(matches):
                    add(tree, name, exists(tree, name), "pattern " + word)
            else:
                unresolved.append(word)
            continue
        if named_path:
            trees = [tree for tree in order if exists(tree, word)]
            if trees:
                how = "exact" if len(trees) == 1 else "exact, in the first of " + " ".join(trees)
                add(trees[0], word, exists(trees[0], word), how, lines)
                continue
        # Below a directory that the entry named before, or below the
        # directory above it: "OpenBSD/Vstat.pm" after "OpenBSD/Add.pm".
        places = []
        for tree, directory in context:
            places.append((tree, directory))
            if "/" in word and directory:
                places.append((tree, os.path.dirname(directory)))
        for tree, directory in places:
            path = os.path.join(directory, word)
            plain = not quoted and "/" not in word and "." not in word
            if plain and not listed:
                continue                  # a word of the sentence, not a name
            if exists(tree, path):
                how = "relative to " + (directory or ".")
                if plain:
                    how += ", plain word in parentheses"
                add(tree, path, exists(tree, path), how, lines)
                break
        else:
            if named_path or quoted or re.search(r"\.[a-z0-9]{1,4}$", word):
                unresolved.append(word)
    # A claim can rest on a file that only the cell of the claims names.
    # Only a complete path of a tree counts there; a path that begins with
    # "/" is a path of an installed system and no path of a tree.
    for word, quoted, listed in words(entry["claims"]):
        word = re.sub(r":[\d,\-]+$", "", word).rstrip(":")
        if word.startswith("/") or "*" in word or "://" in word:
            continue
        if "/" not in word.strip("/"):
            # A file name without a directory, as in "softraid.c:152", cannot
            # be resolved here. It is listed, so that it can be assigned by hand.
            if quoted and re.fullmatch(r"[A-Za-z][\w+-]*(\.[A-Za-z_]\w*)*\.(c|h|sh|pm|mk|in|am|ac|[1-9])", word):
                unresolved.append(word + " (in the claims)")
            continue
        word = word.rstrip("/")
        for prefix in ("src/", "xenocara/", "ports/"):
            if word.startswith(prefix) and any(exists(tree, word[len(prefix):])
                                               for tree in common.RELEASE):
                word = word[len(prefix):]
        trees = [tree for tree in order if exists(tree, word)]
        if trees and (trees[0], word) not in {loc[:2] for loc in locations}:
            locations.append((trees[0], word, exists(trees[0], word), "claims", ""))
    return locations, unresolved


def main():
    common.check_place()
    entries = common.entries()
    known = {entry["id"] for entry in entries}
    by_hand, removed = {}, set()
    for ident, tree, path, note in common.read_table(common.HERE + "/locations-by-hand.txt", 4):
        if ident not in known:
            common.fail(f"locations-by-hand.txt names an unknown entry: {ident}")
        if tree == "none":
            by_hand.setdefault(ident, [])
        elif tree == "not":
            removed.add((ident, path))
        elif tree in common.RELEASE and "*" in path:
            names = set()
            for root in (common.DEVELOPMENT[tree], common.RELEASE[tree]):
                if root is not None:
                    names |= {os.path.relpath(hit, root) for hit in glob.glob(os.path.join(root, path))}
            if not names:
                common.fail(f"locations-by-hand.txt: {ident}: {tree} {path} matches nothing")
            by_hand.setdefault(ident, []).extend(
                (tree, name, exists(tree, name), "by hand, pattern " + path, "") for name in sorted(names))
        elif tree in common.RELEASE and exists(tree, path):
            by_hand.setdefault(ident, []).append((tree, path, exists(tree, path), "by hand", ""))
        else:
            common.fail(f"locations-by-hand.txt: {ident}: {tree} {path} does not exist")

    rows = ["entry\tsection\ttree\tpath\tkind\thow derived\tcited lines"]
    open_words = ["entry\tword of the cell that looks like a location and was not resolved"]
    without, total = [], 0
    for entry in entries:
        locations, unresolved = derive(entry)
        locations = [loc for loc in locations if (entry["id"], loc[1]) not in removed]
        have = {loc[:2] for loc in locations}
        locations += [loc for loc in by_hand.get(entry["id"], []) if loc[:2] not in have]
        if not locations and entry["id"] not in by_hand:
            without.append(entry["id"])
        # A file name of the claims is open only when no location has it.
        names = {os.path.basename(loc[1]) for loc in locations}
        unresolved = [word for word in dict.fromkeys(unresolved)
                      if not (word.endswith(" (in the claims)") and word.split(" ")[0] in names)]
        if not locations:
            rows.append(f"{entry['id']}\t{entry['section']}\tnone\t-\t-\tby hand\t")
        for tree, path, kind, how, lines in locations:
            rows.append(f"{entry['id']}\t{entry['section']}\t{tree}\t{path}\t{kind}\t{how}\t{lines}")
            total += 1
        open_words += [f"{entry['id']}\t{word}" for word in unresolved]
    if without:
        common.fail("entries without a location: " + " ".join(without))
    common.write_lines(common.EVID + "/inventory.txt", rows)
    common.write_lines(common.EVID + "/inventory-unresolved.txt", open_words)
    per_section = {s: sum(1 for e in entries if e["section"] == s) for s in common.SECTIONS}
    print(f"{len(entries)} entries: " + ", ".join(
        f"section {s}: {n}" for s, n in per_section.items()) + f"; {total} locations")


if __name__ == "__main__":
    main()
