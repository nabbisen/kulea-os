"""VT-039, WP-4: the result for each entry, from the comparison and from
the judgements, with a check of every basis that a judgement names.

usage: python3 -I validation/vt-039/40-results.py [FILE]

With FILE, the judgements of that file are checked and nothing is written.

An entry whose files are all identical has the result "identical". Every
other entry needs a judgement in judgements.txt. A judgement is a block:

  == S-EXAMPLE
  result: differs, claim holds
  difference: what differs between the tree that was read and the release
  quote: src path/of/file 120-124 | text that the release has in these lines
  search: src path/of/file/or/directory | regular expression | 0
  reason: why the claims hold, or which do not
  fails: the claim that does not hold | the documents that rest on it
  errata: NNN_name.patch | what the patch changes for the claims

The tree of a "quote" or "search" is src, ports, or xenocara for the release
archives, or errata for a verified patch file of 15-errata.sh. An entry
that cites a file which an erratum changes (evidence/errata-cited.txt)
needs an "errata" line for each such patch.

This procedure checks each basis against the release trees: the text of a
"quote" has to occur in the named lines of the file, apart from white
space, and a "search" has to match the stated count of lines ("3", or "3+"
for at least three). A basis that does not check stops the procedure.

Writes evidence/results.txt and evidence/claims-not-holding.txt.
"""

import os
import re
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
# With -I, the directory of this file is not searched for modules.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

RESULTS = ("identical",
           "differs, claim holds",
           "differs, claim does not hold",
           "absent from the release",
           "not compared, claim holds",
           "not compared, claim does not hold")
KEYS = ("result", "difference", "quote", "search", "reason", "fails", "errata")
PLACES = dict(common.RELEASE, errata=common.WORK + "/mirror/pub/OpenBSD/patches/8.0/common")


def judgements(path):
    """Read a file of judgements. Return {entry: {key: [values]}}."""
    blocks, current = {}, None
    with open(path, encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            if line.startswith("== "):
                current = line[3:].strip()
                if current in blocks:
                    common.fail(f"{path}, line {number}: second block for {current}")
                blocks[current] = {key: [] for key in KEYS}
                continue
            key, separator, value = line.partition(":")
            if current is None or not separator or key not in KEYS:
                common.fail(f"{path}, line {number}: not understood")
            blocks[current][key].append(value.strip())
    return blocks


def squeeze(text):
    return " ".join(text.split())


def release_file(tree, path):
    if tree not in PLACES:
        return None
    full = os.path.join(PLACES[tree], path)
    return full if os.path.exists(full) else None


def check_quote(entry, value):
    place, separator, text = value.partition(" | ")
    parts = place.split()
    if not separator or len(parts) != 3 or not re.fullmatch(r"\d+(-\d+)?", parts[2]):
        common.fail(f"{entry}: quote not understood: {value[:60]}")
    tree, path, lines = parts
    full = release_file(tree, path)
    if full is None or not os.path.isfile(full):
        common.fail(f"{entry}: quote names no file of the release: {tree} {path}")
    first, _, last = lines.partition("-")
    first, last = int(first), int(last or first)
    with open(full, encoding="utf-8", errors="replace") as source:
        content = source.readlines()
    if not 1 <= first <= last <= len(content):
        common.fail(f"{entry}: {path} has no lines {lines}")
    if squeeze(text) not in squeeze(" ".join(content[first - 1:last])):
        common.fail(f"{entry}: {path}, lines {lines}, do not contain: {text[:60]}")


def check_search(entry, value):
    parts = value.split(" | ")
    if len(parts) != 3 or len(parts[0].split()) != 2:
        common.fail(f"{entry}: search not understood: {value[:60]}")
    (tree, path), pattern, expected = parts[0].split(), parts[1], parts[2].strip()
    full = release_file(tree, path)
    if full is None:
        common.fail(f"{entry}: search names no path of the release: {tree} {path}")
    try:
        expression = re.compile(pattern)
    except re.error as error:
        common.fail(f"{entry}: search pattern: {error}")
    files = [full]
    if os.path.isdir(full):
        files = []
        for directory, names, found in os.walk(full):
            names[:] = sorted(name for name in names if name not in common.IGNORED)
            files += [os.path.join(directory, name) for name in sorted(found)]
    count = 0
    for name in files:
        with open(name, encoding="utf-8", errors="replace") as source:
            count += sum(1 for line in source if expression.search(line))
    at_least = expected.endswith("+")
    if not re.fullmatch(r"\d+\+?", expected):
        common.fail(f"{entry}: search count not understood: {expected}")
    wanted = int(expected.rstrip("+"))
    if (count < wanted) if at_least else (count != wanted):
        common.fail(f"{entry}: search {pattern!r} in {path}: {count} lines, stated {expected}")


def main():
    common.check_place()
    compared = dict((row[0], row[2]) for row in
                    common.read_table(common.EVID + "/comparison-entries.txt", 3))
    partial = len(sys.argv) > 1
    blocks = judgements(sys.argv[1] if partial else common.HERE + "/judgements.txt")
    patched = {}
    for row in common.read_table(common.EVID + "/errata-cited.txt", 5):
        patched.setdefault(row[0], set()).add(row[4])
    entries = common.entries()
    unknown = set(blocks) - {entry["id"] for entry in entries}
    if unknown:
        common.fail("judgements for unknown entries: " + " ".join(sorted(unknown)))

    rows = ["entry\tsection\tcomparison\tresult\tquotes checked\tsearches checked"
            "\terrata that change a cited file"]
    failing = ["entry\tclaim that does not hold for the release\tcited in"]
    counts = {result: 0 for result in RESULTS}
    missing = []
    for entry in entries:
        ident, comparison = entry["id"], compared[entry["id"]]
        block = blocks.get(ident)
        if comparison == "identical":
            if block is not None:
                common.fail(f"{ident}: is identical and has a judgement")
            result, quotes, searches = "identical", 0, 0
        elif block is None:
            missing.append(ident)
            continue
        else:
            if len(block["result"]) != 1 or block["result"][0] not in RESULTS[1:]:
                common.fail(f"{ident}: needs one result of: " + "; ".join(RESULTS[1:]))
            result = block["result"][0]
            compared_kind = "differs" if comparison.startswith("differs") else "not compared"
            if result != "absent from the release" and not result.startswith(compared_kind):
                common.fail(f"{ident}: result '{result}' does not fit the comparison '{comparison}'")
            if not block["reason"]:
                common.fail(f"{ident}: a judgement needs a reason")
            if compared_kind == "differs" and not block["difference"]:
                common.fail(f"{ident}: a judgement on a difference states the difference")
            if not block["quote"] and not block["search"]:
                common.fail(f"{ident}: a judgement names at least one basis in the release")
            # An entry that is absent from the release and that an erratum
            # adds is judged on the patch: its claims can hold.
            added_later = result == "absent from the release" and block["errata"]
            negative = result.endswith("does not hold") or result == "absent from the release"
            if not added_later and negative != bool(block["fails"]):
                common.fail(f"{ident}: 'fails' lines are needed exactly when a claim does not hold")
            named = {value.partition(" | ")[0].strip() for value in block["errata"]}
            if named != patched.get(ident, set()):
                message = (f"{ident}: 'errata' lines are needed for exactly: "
                           + (" ".join(sorted(patched.get(ident, set()))) or "no patch"))
                if not partial:
                    common.fail(message)
                print("still open:", message)
            for value in block["quote"]:
                check_quote(ident, value)
            for value in block["search"]:
                check_search(ident, value)
            for value in block["fails"]:
                claim, separator, documents = value.partition(" | ")
                if not separator:
                    common.fail(f"{ident}: fails: claim | documents")
                failing.append(f"{ident}\t{claim}\t{documents}")
            quotes, searches = len(block["quote"]), len(block["search"])
        counts[result] += 1
        rows.append(f"{ident}\t{entry['section']}\t{comparison}\t{result}\t{quotes}\t{searches}"
                    f"\t{' '.join(sorted(patched.get(ident, set())))}")

    if partial:
        print(f"{len(blocks)} judgements checked, {len(missing)} entries without a judgement")
        return
    if missing:
        common.fail(f"{len(missing)} entries without a judgement: " + " ".join(missing))
    if sum(counts.values()) != len(entries):
        common.fail("the counts of the results do not add up")
    common.write_lines(common.EVID + "/results.txt", rows)
    common.write_lines(common.EVID + "/claims-not-holding.txt", failing)
    for result in RESULTS:
        print(f"{counts[result]:4d}  {result}")
    print(f"{len(entries):4d}  entries")


if __name__ == "__main__":
    main()
