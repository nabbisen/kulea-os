#!/usr/bin/env python3
"""VT-044, WP-7: the objects outside the sets at two starts of one state.

usage: python3 -I validation/vt-044/75-starts.py [--evidence NAME] STATE \\
           JUDGMENT1 MEASUREMENT1 JUDGMENT2 MEASUREMENT2

  JUDGMENTn    the name that 70-judge.py was given for the measurement; its
               results are read from the work area (vt044-judge/NAME-results.txt)
  MEASUREMENTn the measurement that it judged

For the objects that the reference does not hold, the program reports:
  1. the objects that only one start has, with their result and rule;
  2. the objects whose result or rule differs;
  3. the objects whose type, mode, owner, or group differs;
  4. the objects whose content differs (size, checksum, link target, device
     numbers), with the rule, its mechanism, and its source: the writer that
     writes the object at every start.
It names no checksum (H-002-01, section 6). Exit status 1 when a list 1, 2,
or 3 is not empty, or when an object of list 4 has a rule of a mechanism that
does not run at every start (installer, syspatch).

One exception (review of H-002-01, section 4.2): an object of one start only
whose result is a rule of RENAMED does not fail. Its writer gives it a new
random name at every start, so two starts that both have one still differ.
Such objects are listed under a heading of their own, with the rule.
"""

import collections
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import records  # noqa: E402  (VT-027, unchanged)

HERE = "validation/vt-044"
EVIDENCE = HERE + "/evidence"
JUDGE_WORK = os.path.join(records.WORK, "vt044-judge")
ONCE = ("installer", "syspatch")
# Rules whose objects are named anew at every start, with the source of the
# naming. Only these; every other difference between two starts fails.
RENAMED = {
    "P-10": "usr.sbin/smtpd/util.c:283-312 (purge/ and arc4random() at each rename), "
            "usr.sbin/smtpd/queue_backend.c:130-138 (the rename of temporary/ at each start)",
}


def read_results(name):
    found = {}
    with open(os.path.join(JUDGE_WORK, f"{name}-results.txt"), encoding="utf-8") as f:
        for line in f:
            path, _, result, rule, _ = line.rstrip("\n").split("\t", 4)
            found[path] = (result, rule)
    return found


def read_objects(path):
    found = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            if line.startswith(("# ", "x ", "v ")):
                continue
            fields = records.parse_line(line)
            found[records.decode(fields[1]).decode("latin-1")] = fields
    return found


def read_rules(path):
    rules = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            rules[fields[0]] = (fields[1], fields[8])
    return rules


def main():
    args = sys.argv[1:]
    evidence = None
    if args[:1] == ["--evidence"]:
        evidence, args = args[1], args[2:]
    if len(args) != 5:
        records.fail("usage: 75-starts.py [--evidence NAME] STATE J1 M1 J2 M2")
    records.check_place()
    state, j1, m1, j2, m2 = args
    r1, r2 = read_results(j1), read_results(j2)
    o1, o2 = read_objects(m1), read_objects(m2)
    rules = read_rules(HERE + "/rules.txt")

    one = [(p, "first", r1[p]) for p in sorted(set(r1) - set(r2))] + \
          [(p, "second", r2[p]) for p in sorted(set(r2) - set(r1))]
    renamed = [x for x in one if x[2][0] == "mechanism" and x[2][1] in RENAMED]
    only = [x for x in one if x not in renamed]
    common = sorted(set(r1) & set(r2), key=lambda p: p.encode("latin-1"))
    other_result = [p for p in common if r1[p] != r2[p]]
    attributes, content = [], []
    for path in common:
        a, b = o1.get(path), o2.get(path)
        if a is None or b is None:
            continue
        if a[0] != b[0] or a[2:5] != b[2:5]:
            attributes.append(path)
        elif a[5:9] != b[5:9]:
            content.append(path)

    lines =[f"Two starts of state {state} (VT-044, WP-7)", "",
             f"first:  {os.path.basename(m1)} ({len(r1)} objects outside the sets)",
             f"second: {os.path.basename(m2)} ({len(r2)} objects outside the sets)", "",
             f"1. Objects of one start only: {len(only)}"]
    lines += [f"  {p}\tonly at the {which} start\t{res}\t{rule}" for p, which, (res, rule) in only]
    lines += ["", f"1a. Objects of one start only that their writer names anew at every start: "
                  f"{len(renamed)}"]
    lines += [f"  {p}\tonly at the {which} start\t{res}\t{rule}\t{RENAMED[rule]}"
              for p, which, (res, rule) in renamed]
    lines += ["", f"2. Objects with another result or rule: {len(other_result)}"]
    lines += [f"  {p}\t{r1[p]}\t{r2[p]}" for p in other_result]
    lines += ["", f"3. Objects with another type, mode, owner, or group: {len(attributes)}"]
    lines += [f"  {p}\t{' '.join(o1[p][i] for i in (0, 2, 3, 4))}\t"
              f"{' '.join(o2[p][i] for i in (0, 2, 3, 4))}" for p in attributes]
    lines += ["", f"4. Objects whose content differs: {len(content)}",
              "  path\twhat differs\trule\tmechanism\tsource"]
    once = []
    by_rule = collections.Counter()
    for path in content:
        a, b = o1[path], o2[path]
        what = [n for n, i in (("size", 5), ("content", 6), ("target", 7), ("device", 8))
                if a[i] != b[i]]
        rule = r1[path][1]
        mechanism, source = rules.get(rule, ("-", "-"))
        if mechanism in ONCE:
            once.append(path)
        by_rule[rule] += 1
        lines.append(f"  {path}\t{', '.join(what)}\t{rule}\t{mechanism}\t{source}")
    lines += ["", "  by rule: " + ", ".join(f"{r} {n}" for r, n in sorted(by_rule.items()))]
    if once:
        lines += ["", "  content differs although the writer runs once:"] + [f"  {p}" for p in once]
    failed = bool(only or other_result or attributes or once)
    lines += ["", "Result: " + ("the starts differ beyond the writers of every start" if failed
                                else "same objects, same results and rules; every content that "
                                     "differs has a writer of every start")]
    print("\n".join(lines))
    if evidence:
        records.write_text(f"{EVIDENCE}/{evidence}.txt", lines)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
