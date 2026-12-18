"""Independent check of docs/src/requirements/acceptance.md.
Reads the four requirement documents, the final acceptance document, and
KOS-OPS-03. Does not import the build script.
Usage: check_acceptance.py DOCS_SRC_DIR"""
import re, sys, pathlib, collections

docs = pathlib.Path(sys.argv[1])
REQ_FILES = ["requirements/functional.md", "requirements/non-functional.md",
             "requirements/hardware.md", "requirements/accessibility-localization.md"]
HEAD = re.compile(r"^### ((?:FR|NFR)-[A-Z]+-\d{3}|(?:HW|AX|LN)-\d{3})\b")
REQID = re.compile(r"\b(?:(?:FR|NFR)-[A-Z]+-\d{3}|(?:HW|AX|LN)-\d{3})\b")
ATID = re.compile(r"\bAT-[A-Z]{2,3}-\d{2}\b")
QID = re.compile(r"\bQ-[A-Z]+\b")
CODES = set("TRDIAMBP")
errors, warnings = [], []

# 1. requirement IDs, priorities, verification codes from the four documents
reqs = collections.OrderedDict()
for f in REQ_FILES:
    cur = None
    for line in (docs / f).read_text(encoding="utf-8").splitlines():
        m = HEAD.match(line)
        if m:
            if m.group(1) in reqs:
                errors.append("duplicate requirement id %s" % m.group(1))
            cur = reqs[m.group(1)] = {"doc": f}
            continue
        if line.startswith("## ") or line.startswith("### "):
            cur = None
        elif cur is not None:
            m = re.match(r"^- \*\*(Priority|Verification):\*\*\s*(.*)$", line)
            if m:
                cur[m.group(1)] = m.group(2).strip()
per_doc = collections.Counter(r["doc"] for r in reqs.values())

# 2. items of the acceptance document
text = (docs / "requirements/acceptance.md").read_text(encoding="utf-8")
lines = text.splitlines()
items, cur, section = collections.OrderedDict(), None, None
matrix = collections.OrderedDict()
for n, line in enumerate(lines, 1):
    if line.startswith("## "):
        section = line
    m = re.match(r"^#### (AT-[A-Z]+-\d{2}) ", line)
    if m:
        if m.group(1) in items:
            errors.append("duplicate item %s (line %d)" % (m.group(1), n))
        cur = items[m.group(1)] = {"line": n, "fields": {}}
        continue
    if line.startswith("#"):
        cur = None
    elif cur is not None:
        m = re.match(r"^- \*\*([A-Za-z ]+):\*\*\s*(.*)$", line)
        if m:
            if m.group(1) in cur["fields"]:
                errors.append("%s: field %s twice" % (list(items)[-1], m.group(1)))
            cur["fields"][m.group(1)] = m.group(2).strip()
    if section and section.startswith("## 6.") and line.startswith("| ") and REQID.match(line[2:]):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] in matrix:
            errors.append("matrix: requirement %s listed twice" % cells[0])
        matrix[cells[0]] = cells

FIELDS = ["Objective", "Requirements", "Environment", "Procedure", "Expected result", "Method"]
for iid, it in items.items():
    f = it["fields"]
    if list(f) != FIELDS:
        errors.append("%s: fields are %s" % (iid, list(f)))
        continue
    if any(not f[k] for k in FIELDS):
        errors.append("%s: empty field" % iid)
    it["reqs"] = REQID.findall(f["Requirements"])
    if not it["reqs"]:
        errors.append("%s: no requirement" % iid)
    rest = REQID.sub("", f["Requirements"]).replace(",", "").strip()
    if rest:
        errors.append("%s: text other than requirement ids in Requirements: %r" % (iid, rest))
    it["codes"] = [c.strip() for c in f["Method"].split(",")]
    if not it["codes"] or any(c not in CODES for c in it["codes"]) or len(set(it["codes"])) != len(it["codes"]):
        errors.append("%s: bad method codes %r" % (iid, f["Method"]))
    if "D" in it["codes"] and "E-REF" not in f["Environment"]:
        errors.append("%s: method D without E-REF" % iid)
    if not re.search(r"E-(VM|REF|NET|OBSD|REC)", f["Environment"]):
        errors.append("%s: no environment code" % iid)
    for r in it["reqs"]:
        if r not in reqs:
            errors.append("%s: cites undefined requirement %s" % (iid, r))

# 3. numbering contiguous per group, group table ranges
groups = collections.OrderedDict()
for iid in items:
    g, num = iid.rsplit("-", 1)
    groups.setdefault(g, []).append(int(num))
for g, nums in groups.items():
    if nums != list(range(1, len(nums) + 1)):
        errors.append("group %s: numbering not contiguous: %s" % (g, nums))
for m in re.finditer(r"^\| (AT-[A-Z]+) \|.*\| (AT-[A-Z]+-\d{2}) to (AT-[A-Z]+-\d{2}) \|$", text, re.M):
    g = m.group(1)
    want = "%s-01 to %s-%02d" % (g, g, len(groups.get(g, [])))
    if "%s to %s" % (m.group(2), m.group(3)) != want:
        errors.append("group table: %s says %s to %s, items give %s" % (g, m.group(2), m.group(3), want))

# 4. qualification items of KOS-OPS-03
q, cur = collections.OrderedDict(), None
for line in (docs / "operations/hardware-qualification.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^### (Q-[A-Z]+) ", line)
    if m:
        cur = q[m.group(1)] = {}
        continue
    if line.startswith("## ") or line.startswith("### "):
        cur = None
    elif cur is not None:
        m = re.match(r"^- \*\*(Requirement|Method):\*\*\s*(.*)$", line)
        if m:
            cur[m.group(1)] = m.group(2).strip()
for qid, d in q.items():
    if "Requirement" not in d or "Method" not in d:
        errors.append("%s: no Requirement or Method line in KOS-OPS-03" % qid)
    d["reqs"] = REQID.findall(d.get("Requirement", ""))
    d["codes"] = [c.strip() for c in d.get("Method", "").split(",") if c.strip()]
    for r in d["reqs"]:
        if r not in reqs:
            errors.append("%s: cites undefined requirement %s" % (qid, r))

# 5. matrix: complete, consistent with the items, methods covered
alldefs = dict(items); alldefs.update(q)
expected = collections.defaultdict(list)
for iid, it in list(items.items()) + list(q.items()):
    for r in it.get("reqs", []):
        expected[r].append(iid)
no_item, uncovered_codes, unscheduled = [], [], []
for rid, r in reqs.items():
    row = matrix.get(rid)
    if row is None:
        errors.append("matrix: requirement %s missing" % rid)
        continue
    listed = [x.strip() for x in row[3].split(",") if x.strip()]
    if not listed or listed == ["**none**"]:
        no_item.append(rid)
        continue
    for x in listed:
        if x not in alldefs:
            errors.append("matrix: %s lists undefined item %s" % (rid, x))
    if sorted(listed) != sorted(expected[rid]):
        errors.append("matrix: %s lists %s, items give %s" % (rid, listed, expected[rid]))
    if row[1] != r["Priority"]:
        errors.append("matrix: %s priority %s, record %s" % (rid, row[1], r["Priority"]))
    need = [c.strip() for c in r["Verification"].split(",")]
    have = {c for x in listed if x in alldefs for c in alldefs[x].get("codes", [])}
    if all(c in CODES for c in need):
        if row[2] != ", ".join(need):
            errors.append("matrix: %s methods required %r, record %r" % (rid, row[2], r["Verification"]))
        miss = [c for c in need if c not in have]
        if miss:
            uncovered_codes.append((rid, miss))
    else:
        unscheduled.append(rid)
        if "I" not in have:
            errors.append("%s: unscheduled requirement without an inspection item" % rid)
for rid in matrix:
    if rid not in reqs:
        errors.append("matrix: row for undefined requirement %s" % rid)
if no_item:
    errors.append("requirements without item: %s" % " ".join(no_item))
for rid, miss in uncovered_codes:
    errors.append("%s: methods %s not provided by its items" % (rid, miss))

# 6. item method codes that no requirement of the item names
for iid, it in items.items():
    if "reqs" not in it:
        continue
    named = set()
    for r in it["reqs"]:
        if r in reqs:
            named |= {c.strip() for c in reqs[r]["Verification"].split(",") if c.strip() in CODES}
    extra = [c for c in it["codes"] if c not in named]
    if extra and named:
        warnings.append("%s: method %s is named by none of its requirements %s" % (iid, extra, it["reqs"]))

# 7. every requirement id and item id cited anywhere exists
for n, line in enumerate(lines, 1):
    for r in REQID.findall(line):
        if r not in reqs:
            errors.append("line %d: undefined requirement %s" % (n, r))
    for a in ATID.findall(line):
        if a not in items:
            errors.append("line %d: undefined item %s" % (n, a))
    for x in QID.findall(line):
        if x not in q:
            errors.append("line %d: undefined qualification item %s" % (n, x))
used = {x for row in matrix.values() for x in [y.strip() for y in row[3].split(",")]}
for iid in items:
    if iid not in used:
        errors.append("item %s is listed for no requirement" % iid)

p1 = [r for r in reqs.values() if r.get("Priority") == "P1"]
print("requirement ids:", len(reqs), dict((k.split("/")[1], v) for k, v in per_doc.items()))
print("priority P1:", len(p1), " P2:", sum(1 for r in reqs.values() if r["Priority"] == "P2"), " P3:", sum(1 for r in reqs.values() if r["Priority"] == "P3"))
print("matrix rows:", len(matrix), " requirements with at least one item:", len(reqs) - len(no_item))
print("items defined in KOS-REQ-05:", len(items), dict((g, len(v)) for g, v in groups.items()))
print("qualification items in KOS-OPS-03:", len(q), " cited in the matrix:", len([x for x in q if x in used]))
print("requirement citations in item fields:", sum(len(it.get("reqs", [])) for it in items.values()), " distinct ids cited in the document:", len({r for l in lines for r in REQID.findall(l)}))
print("requirements without acceptance criterion until scheduled:", len(unscheduled), " ".join(unscheduled))
print("errors:", len(errors), " warnings:", len(warnings))
for e in errors:
    print("ERROR:", e)
for w in warnings:
    print("WARN:", w)
sys.exit(1 if errors else 0)
