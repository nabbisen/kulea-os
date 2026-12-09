"""VT-039: the files that the errata patches change, and which of them the
entries of the register cite.

usage: python3 -I validation/vt-039/16-errata-files.py

Reads the verified patch files of 15-errata.sh in the local copy, those
that evidence/errata.txt records, and the inventory of 20-inventory.py.
Writes evidence/errata-files.txt and evidence/errata-cited.txt.
"""

import os
import re
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
# With -I, the directory of this file is not searched for modules.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def main():
    common.check_place()
    directory = common.WORK + "/mirror/pub/OpenBSD/patches/8.0/common"
    listed = set()
    with open(common.EVID + "/errata.txt", encoding="utf-8") as record:
        for line in record:
            if line.split("\t")[0].endswith(".patch.sig") and "signature verified" in line:
                listed.add(line.split("\t")[0][:-len(".sig")])
    changed = {}                           # (tree, file) -> [patch]
    rows = ["patch\ttree\tfile that the patch changes"]
    for name in sorted(os.listdir(directory)):
        if name not in listed:             # only the patches that errata.txt records
            continue
        with open(os.path.join(directory, name), encoding="utf-8", errors="replace") as patch:
            text = patch.read()
        # The patches say where they apply: "cd /usr/src" or "cd /usr/xenocara".
        tree = "xenocara" if re.search(r"cd /usr/xenocara", text) else "src"
        files = sorted(set(re.findall(r"^Index: (\S+)", text, re.M)))
        if not files:
            common.fail(f"{name}: no line 'Index:'")
        for path in files:
            rows.append(f"{name}\t{tree}\t{path}")
            changed.setdefault((tree, path), []).append(name)

    cited = ["entry\ttree\tcited location\tfile that a patch changes\tpatch"]
    for ident, section, tree, path, kind, how, lines in common.read_table(
            common.EVID + "/inventory.txt", 7):
        for (patch_tree, name), patches in sorted(changed.items()):
            if patch_tree == tree and (name == path or name.startswith(path + "/")):
                cited += [f"{ident}\t{tree}\t{path}\t{name}\t{patch}" for patch in patches]
    distinct = len({(row.split("\t")[1], row.split("\t")[2]) for row in rows[1:]})
    common.write_lines(common.EVID + "/errata-files.txt", rows)
    common.write_lines(common.EVID + "/errata-cited.txt", cited)
    print(f"{len(listed)} patches, {len(rows) - 1} changes of {distinct} files,"
          f" {len(cited) - 1} of the changes at cited locations")


if __name__ == "__main__":
    main()
