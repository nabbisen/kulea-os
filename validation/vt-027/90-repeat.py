#!/usr/bin/env python3
"""VT-027, WP-5: repeatability of the measurement.

usage: python3 -I validation/vt-027/90-repeat.py [options] KIND STATE REFERENCE FIRST SECOND

  KIND       session: two measurements in one session of the guest
             start:   two measurements of two starts of the same state
  STATE      name of the state, for the evidence file
  REFERENCE  reference list (some rules need its relink archives)
  FIRST, SECOND  accepted measurements of 55-extract.py

  --patches FILE...  patch measurements (not needed by the rules used here)
  --evidence NAME    write validation/vt-027/evidence/NAME.txt

Both measurements are read as they are. The procedure judges the paths of
the reference list, as the comparison with the file sets does. Each of them
must be in both measurements or in neither, and each one whose attributes
differ must be named by a rule of rules.txt that is made for the case:

  session: only the rules of a "running program": a program that writes while
           the system runs
  start:   also the rules of "kernel relinking", "library relinking" and
           "start script", because rc(8) relinks the kernel and the libraries
           at every start and writes the files of the start

and the rule must allow the attributes that differ and pass its checks that do
not need the reference. Objects that the reference does not hold are listed
when they differ or are in one measurement only, and not judged (review of
H-001-03, R-4). Exit status 1 if a difference is not explained.
"""

import argparse
import collections
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import records  # noqa: E402

spec = importlib.util.spec_from_file_location("compare70", os.path.join(HERE, "70-compare.py"))
compare70 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare70)

PERMITTED = {
    "session": {"running program"},
    "start": {"running program", "kernel relinking", "library relinking", "start script"},
}
NAMES = compare70.NAMES


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("kind", choices=sorted(PERMITTED))
    parser.add_argument("state")
    parser.add_argument("reference")
    parser.add_argument("first")
    parser.add_argument("second")
    parser.add_argument("--patches", nargs="*", default=[])
    parser.add_argument("--rules", default=records.HERE + "/rules.txt")
    parser.add_argument("--response", default="validation/vt-032/install.conf")
    parser.add_argument("--evidence")
    args = parser.parse_args()
    records.check_place()

    reference = records.read_records(args.reference)
    first = compare70.Measurement(args.first)
    second = compare70.Measurement(args.second)
    patches = [(os.path.basename(f)[:-4].split("-", 2)[-1], compare70.Measurement(f))
               for f in args.patches]
    ctx = compare70.Context(reference, first, second, patches,
                            compare70.read_response(args.response),
                            args.reference[:-4] + "-etc")
    rules = compare70.load_rules(args.rules)
    compare70.check_rule_paths(rules, reference)
    by_path = collections.defaultdict(list)
    for rule in rules:
        for path in compare70.rule_paths(rule, reference, patches):
            by_path[path].append(rule)

    only_first = sorted(set(first.objects) - set(second.objects), key=records.decode)
    only_second = sorted(set(second.objects) - set(first.objects), key=records.decode)
    outside = []            # objects that the reference does not hold: listed, not judged
    for label_, paths in (("only in the first", only_first), ("only in the second", only_second)):
        outside += [(records.decode(p).decode("latin-1"), label_) for p in paths if p not in reference]
    only_first = [p for p in only_first if p in reference]
    only_second = [p for p in only_second if p in reference]
    rows, counts = [], collections.Counter()
    for path in sorted(set(first.objects) & set(second.objects), key=records.decode):
        a, b = first.objects[path], second.objects[path]
        if a == b:
            continue
        attributes = [name for name in compare70.COMPARED if a[compare70.INDEX[name]] != b[compare70.INDEX[name]]]
        if path not in reference:
            outside.append((records.decode(path).decode("latin-1"), ", ".join(attributes)))
            continue
        rule_id, reason = compare70.classify_pair(by_path.get(path, []), ctx, path, attributes,
                                                  PERMITTED[args.kind])
        klass = "mechanism" if rule_id else "not explained"
        counts[klass] += 1
        rows.append((klass, records.decode(path).decode("latin-1"), ", ".join(attributes),
                     rule_id or "-", reason))
    by_mechanism = collections.Counter()
    rule_mechanism = {r.id: r.mechanism for r in rules}
    for klass, _, _, rule_id, _ in rows:
        if rule_id != "-":
            by_mechanism[rule_mechanism[rule_id]] += 1

    paths_same = not only_first and not only_second
    failed = bool(counts["not explained"]) or not paths_same
    label = {"session": "two measurements in one session", "start": "two starts of the same state"}[args.kind]
    lines = [
        f"Repeatability of state {args.state}: {label} (VT-027, WP-5)",
        "",
        f"First measurement: {len(first.objects)} objects, SHA-256 of its lines "
        f"{compare70.info_value(args.first, 'sha256')}, run {compare70.info_value(args.first, 'run')}",
        f"Second measurement: {len(second.objects)} objects, SHA-256 of its lines "
        f"{compare70.info_value(args.second, 'sha256')}, run {compare70.info_value(args.second, 'run')}",
        f"Rules: {len(rules)}; mechanisms that may change a file between these measurements: "
        + ", ".join(sorted(PERMITTED[args.kind])),
        "",
        "Paths of the reference (judged):",
        f"  only in the first: {len(only_first)}; only in the second: {len(only_second)}",
        f"  with different attributes: {len(rows)}",
        f"    explained by a rule: {counts['mechanism']}"
        + ("".join(f"; {n} by {m}" for m, n in sorted(by_mechanism.items()))),
        f"    not explained: {counts['not explained']}",
        f"Objects that the reference does not hold and that differ or are in one measurement only "
        f"(listed below, not judged): {len(outside)}",
        "",
        "class\tpath\tattributes that differ\trule\tnote",
    ]
    lines += ["\t".join(row) for row in rows]
    for label_, paths in (("only in the first", only_first), ("only in the second", only_second)):
        for path in paths:
            lines.append(f"not explained\t{records.decode(path).decode('latin-1')}\t{label_}\t-\t")
    if outside:
        lines += ["", "Objects that the reference does not hold (not judged):", "path\tattributes that differ"]
        lines += [f"{path}\t{what}" for path, what in outside]
    lines += ["", "Result: " + ("FAILED" if failed else "the measurements agree, except for objects that a rule explains")]
    print("\n".join(lines))
    if args.evidence:
        records.write_text(f"{records.EVID}/{args.evidence}.txt", lines)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
