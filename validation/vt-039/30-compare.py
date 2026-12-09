"""VT-039, WP-3: compares each cited location in the development tree that
was read with the same location in the release.

usage: python3 -I validation/vt-039/30-compare.py

Reads evidence/inventory.txt. Files are compared byte by byte. A directory
is compared file by file, without the administrative directories of CVS
and git. Xenocara has no development copy and is not compared.

Writes:
  evidence/comparison.txt        one line for each location
  evidence/comparison-files.txt  each file that is not identical, once
  evidence/comparison-entries.txt  one line for each entry
and, in the work area only, the differences as text for the judgement
(release/../vt-039/diff/TREE/PATH.diff). The differences are source text of
OpenBSD and are not part of the repository.
"""

import difflib
import filecmp
import os
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
# With -I, the directory of this file is not searched for modules.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

DIFFS = common.WORK + "/vt-039/diff"


def files_below(root, path):
    """The files at or below PATH of the tree at ROOT, as paths relative to
    the tree, or an empty set when PATH does not exist."""
    full = os.path.join(root, path)
    if os.path.isfile(full):
        return {path}
    found = set()
    for directory, names, files in os.walk(full):
        names[:] = [name for name in names if name not in common.IGNORED]
        for name in files:
            found.add(os.path.relpath(os.path.join(directory, name), root))
    return found


def text_lines(path):
    with open(path, "rb") as source:
        data = source.read()
    if b"\0" in data:
        return None
    return data.decode("utf-8", "replace").splitlines(keepends=True)


def difference(tree, path, development, release):
    """Store the difference of one file in the work area and return the
    count of lines that only the release has and that only the development
    tree has, as text."""
    old, new = text_lines(release), text_lines(development)
    if old is None or new is None:
        return "binary"
    diff = list(difflib.unified_diff(old, new, "release/" + path, "development/" + path, n=3))
    removed = sum(1 for line in diff[2:] if line.startswith("-"))
    added = sum(1 for line in diff[2:] if line.startswith("+"))
    target = os.path.join(DIFFS, tree, path + ".diff")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as out:
        out.writelines(line if line.endswith("\n") else line + "\n" for line in diff)
    return f"-{removed} +{added}"


def main():
    common.check_place()
    inventory = common.read_table(common.EVID + "/inventory.txt", 7)
    known = {}                             # (tree, file) -> state
    notes = {}                             # (tree, file) -> changed lines
    locations = ["entry\ttree\tpath\tkind\tidentical\tdiffering\tonly in the development tree"
                 "\tonly in the release\tresult"]
    per_entry = {}

    def state(tree, name):
        if (tree, name) not in known:
            development = os.path.join(common.DEVELOPMENT[tree], name)
            release = os.path.join(common.RELEASE[tree], name)
            if not os.path.isfile(release):
                known[tree, name] = "only in the development tree"
            elif not os.path.isfile(development):
                known[tree, name] = "only in the release"
            elif filecmp.cmp(development, release, shallow=False):
                known[tree, name] = "identical"
            else:
                known[tree, name] = "differs"
                notes[tree, name] = difference(tree, name, development, release)
        return known[tree, name]

    for ident, section, tree, path, kind, how, lines in inventory:
        results = per_entry.setdefault(ident, [])
        if tree == "none":
            results.append("no location")
            locations.append(f"{ident}\tnone\t-\t-\t\t\t\t\tno location")
            continue
        if common.DEVELOPMENT[tree] is None:
            present = files_below(common.RELEASE[tree], path)
            result = "not compared" if present else "absent from the release"
            results.append(result)
            locations.append(f"{ident}\t{tree}\t{path}\t{kind}\t\t\t\t{len(present)}\t{result}")
            continue
        names = files_below(common.DEVELOPMENT[tree], path) | files_below(common.RELEASE[tree], path)
        counts = {"identical": 0, "differs": 0, "only in the development tree": 0,
                  "only in the release": 0}
        for name in sorted(names):
            counts[state(tree, name)] += 1
        in_release = counts["identical"] + counts["differs"] + counts["only in the release"]
        in_development = counts["identical"] + counts["differs"] + counts["only in the development tree"]
        if in_release == 0:
            result = "absent from the release"
        elif in_development == 0:
            result = "absent from the development tree"
        elif counts["identical"] == len(names):
            result = "identical"
        else:
            result = "differs"
        results.append(result)
        locations.append(f"{ident}\t{tree}\t{path}\t{kind}\t{counts['identical']}\t{counts['differs']}"
                         f"\t{counts['only in the development tree']}\t{counts['only in the release']}"
                         f"\t{result}")

    files = ["tree\tfile\tstate\tlines only in the release (-) and only in the development tree (+)"]
    for (tree, name), value in sorted(known.items()):
        if value != "identical":
            files.append(f"{tree}\t{name}\t{value}\t{notes.get((tree, name), '')}")

    entries = ["entry\tlocations\tresult of the comparison"]
    summary = {}
    for entry in common.entries():
        results = per_entry.get(entry["id"])
        if results is None:
            common.fail(f"the inventory has no line for {entry['id']}")
        if all(result == "identical" for result in results):
            result = "identical"
        elif all(result == "no location" for result in results):
            result = "no location: to judge"
        elif all(result in ("identical", "not compared") for result in results):
            result = "not compared: to judge"
        else:
            result = "differs: to judge"
        summary[result] = summary.get(result, 0) + 1
        entries.append(f"{entry['id']}\t{len(results)}\t{result}")

    common.write_lines(common.EVID + "/comparison.txt", locations)
    common.write_lines(common.EVID + "/comparison-files.txt", files)
    common.write_lines(common.EVID + "/comparison-entries.txt", entries)
    print(f"{len(known)} files compared, {len(files) - 1} not identical")
    for result, count in sorted(summary.items()):
        print(f"{count:4d} entries: {result}")


if __name__ == "__main__":
    main()
