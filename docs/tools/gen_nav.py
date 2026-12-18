#!/usr/bin/env python3
"""Generate docs/src/SUMMARY.md and the document map in docs/src/index.md from the documents on disk.

Run from the repository root:
    python3 docs/tools/gen_nav.py [--check]

With --check it writes nothing and fails when a file differs from what it would write.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint import DOC_IDS, ROOT, put  # noqa: E402

PARTS = [
    ("A. Project foundation", "FND"),
    ("B. Requirements", "REQ"),
    ("C. Technical architecture", "ARC"),
    ("D. Security and assurance", "SEC"),
    ("E. Project operations", "OPS"),
    ("F. Project management", "PMG"),
    ("Reference", "REF"),
]
MARK_BEGIN = "<!-- document-map:begin -->"
MARK_END = "<!-- document-map:end -->"


def h1(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return None
    first = open(p, encoding="utf-8").readline().strip()
    return first[2:].strip() if first.startswith("# ") else None


def adrs():
    d = os.path.join(ROOT, "adr")
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            m = re.match(r"(\d{4})-.*\.md$", f)
            if m:
                out.append((m.group(1), "adr/" + f, h1("adr/" + f)))
    return out


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        print(__doc__)
        return 2
    missing = []
    summary = ["# Summary", "", "[Introduction](index.md)", ""]
    table = ["| Identifier | Document |", "|---|---|"]
    for title, group in PARTS:
        summary += [f"# {title}", ""]
        table.append(f"| **{title}** | |")
        for did, rel in DOC_IDS.items():
            if did.split("-")[1] != group:
                continue
            t = h1(rel)
            if t is None:
                missing.append(rel)
                continue
            summary.append(f"- [{t}]({rel})")
            table.append(f"| {did} | [{t}]({rel}) |")
            if did == "KOS-PMG-02":
                for num, arel, at in adrs():
                    if at is None:
                        missing.append(arel)
                        continue
                    label = at if at.startswith("ADR-") else f"ADR-{num} {at}"
                    summary.append(f"  - [{label}]({arel})")
                    table.append(f"| ADR-{num} | [{re.sub(r'^ADR-[0-9]{4}[:. ]*', '', at)}]({arel}) |")
        summary.append("")
    diff = put(os.path.join(ROOT, "SUMMARY.md"), "\n".join(summary).rstrip() + "\n", check)

    ip = os.path.join(ROOT, "index.md")
    if os.path.exists(ip):
        text = open(ip, encoding="utf-8").read()
        if MARK_BEGIN in text and MARK_END in text:
            pre, rest = text.split(MARK_BEGIN, 1)
            _, post = rest.split(MARK_END, 1)
            text = pre + MARK_BEGIN + "\n\n" + "\n".join(table) + "\n\n" + MARK_END + post
            diff |= put(ip, text, check)
        else:
            print("index.md has no document-map markers; not updated")
    for m in missing:
        print("missing:", m)
    print(f"SUMMARY.md: {len(summary)} lines; {len(missing)} documents missing")
    return 1 if missing or diff else 0


if __name__ == "__main__":
    sys.exit(main())
