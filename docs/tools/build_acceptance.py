"""Generate the traceability matrix, section 6 of docs/src/requirements/acceptance.md,
from the requirement records and the items of the document on disk.
Usage: build_acceptance.py [--check] DOCS_SRC_DIR
With --check it writes nothing and fails when the document differs from what it would write."""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import reqs as reqmod

check = "--check" in sys.argv[1:]
args = [a for a in sys.argv[1:] if a != "--check"]
if len(args) != 1:
    sys.exit(__doc__)
docs = pathlib.Path(args[0])
ITEM = re.compile(r"^#### (AT-[A-Z]+-\d{2}) (.+)$")
REQID = re.compile(r"\b(?:(?:FR|NFR)-[A-Z]+-\d{3}|(?:HW|AX|LN)-\d{3})\b")
CODES = set("TRDIAMBP")

def parse_items(text):
    items, cur = [], None
    for line in text.splitlines():
        m = ITEM.match(line)
        if m:
            cur = {"id": m.group(1), "title": m.group(2)}
            items.append(cur)
            continue
        if line.startswith("#"):
            cur = None
            continue
        if cur is not None:
            m = re.match(r"^- \*\*(Objective|Requirements|Environment|Procedure|Expected result|Method):\*\*\s*(.*)$", line)
            if m:
                cur[m.group(1)] = m.group(2).strip()
    for it in items:
        it["reqs"] = REQID.findall(it.get("Requirements", ""))
        it["codes"] = [c.strip() for c in it.get("Method", "").split(",") if c.strip()]
    return items

def parse_q(path):
    out, cur = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^### (Q-[A-Z]+) (.+)$", line)
        if m:
            cur = {"id": m.group(1), "title": m.group(2)}
            out.append(cur)
            continue
        if line.startswith("## ") or line.startswith("### "):
            cur = None
            continue
        if cur is not None:
            m = re.match(r"^- \*\*(Requirement|Method):\*\*\s*(.*)$", line)
            if m:
                cur[m.group(1)] = m.group(2).strip()
    for q in out:
        q["reqs"] = REQID.findall(q.get("Requirement", ""))
        q["codes"] = [c.strip() for c in q.get("Method", "").split(",") if c.strip()]
    return out

cur_doc = (docs / "requirements/acceptance.md").read_text(encoding="utf-8")
i6, i7 = cur_doc.index("## 6. Traceability matrix"), cur_doc.index("## 7. ")
text_body, text_tail = cur_doc[:i6], cur_doc[i7:]

items = parse_items(text_body)
qitems = parse_q(docs / "operations/hardware-qualification.md")
reqs = reqmod.load(docs)

by_req = {}
for it in items + qitems:
    for r in it["reqs"]:
        by_req.setdefault(r, []).append(it)

ORDER = "TRDIAMBP"
def row(r):
    its = by_req.get(r["id"], [])
    ids = ", ".join(i["id"] for i in its) if its else "**none**"
    have = sorted({c for i in its for c in i["codes"] if c in CODES}, key=ORDER.index)
    need = r["Verification"].rstrip(".") if not all(c in CODES for c in r["codes"]) else ", ".join(r["codes"])
    return "| %s | %s | %s | %s | %s |" % (r["id"], r["Priority"], need, ids, ", ".join(have))

SECTIONS = [
    ("6.1 Functional requirements", "requirements/functional.md", "KOS-REQ-01"),
    ("6.2 Non-functional requirements", "requirements/non-functional.md", "KOS-REQ-02"),
    ("6.3 Hardware requirements", "requirements/hardware.md", "KOS-REQ-03"),
    ("6.4 Accessibility and localization requirements", "requirements/accessibility-localization.md", "KOS-REQ-04"),
]
out = []
out.append("## 6. Traceability matrix\n")
out.append("The matrix lists every requirement of [KOS-REQ-01](functional.md), [KOS-REQ-02](non-functional.md), [KOS-REQ-03](hardware.md), and [KOS-REQ-04](accessibility-localization.md) with the items that verify it. It is generated from the requirement records and from the fields \"Requirements\" and \"Method\" of the items in sections 4 and 5 and of the qualification items in [KOS-OPS-03](../operations/hardware-qualification.md), section 4. It is not edited by hand. The column \"Methods required\" repeats the field \"Verification\" of the requirement record. The column \"Methods of the items\" is the union of the methods of the listed items.\n")
out.append("The traceability check of AT-NFR-49 fails when a requirement has no item, when an item names a requirement that does not exist, when a listed item is not defined, or when the methods of the items do not include a method that the requirement record names.\n")
for title, doc, kid in SECTIONS:
    out.append("### %s\n" % title)
    out.append("| Requirement | Priority | Methods required | Items | Methods of the items |")
    out.append("|---|---|---|---|---|")
    for r in reqs:
        if r["doc"] == doc:
            out.append(row(r))
    out.append("")
# summary
out.append("### 6.5 Summary\n")
out.append("| Requirement document | Requirements | Of priority P1 | Requirements with at least one item |")
out.append("|---|---|---|---|")
tot = [0, 0, 0]
for title, doc, kid in SECTIONS:
    rs = [r for r in reqs if r["doc"] == doc]
    n, p1, cov = len(rs), sum(1 for r in rs if r["Priority"] == "P1"), sum(1 for r in rs if by_req.get(r["id"]))
    tot = [tot[0] + n, tot[1] + p1, tot[2] + cov]
    out.append("| %s | %d | %d | %d |" % (kid, n, p1, cov))
out.append("| Total | %d | %d | %d |" % tuple(tot))
out.append("")
groups = {}
for it in items:
    groups.setdefault(it["id"].rsplit("-", 1)[0], []).append(it)
out.append("| Items | Number |")
out.append("|---|---|")
fn = sum(len(v) for k, v in groups.items() if k not in ("AT-NFR", "AT-AX", "AT-LN"))
out.append("| Acceptance test cases in the thirteen groups of section 4 | %d |" % fn)
for k, label in (("AT-NFR", "Verification items `AT-NFR`"), ("AT-AX", "Verification items `AT-AX`"), ("AT-LN", "Verification items `AT-LN`")):
    out.append("| %s | %d |" % (label, len(groups.get(k, []))))
out.append("| Qualification items of KOS-OPS-03 | %d |" % len(qitems))
out.append("| Total | %d |" % (len(items) + len(qitems)))
out.append("")
matrix = "\n".join(out)

final = text_body.rstrip("\n") + "\n\n" + matrix.rstrip("\n") + "\n\n" + text_tail
final = re.sub(r"\n{3,}", "\n\n", final)
missing = [r["id"] for r in reqs if not by_req.get(r["id"])]
print("items:", len(items), "q-items:", len(qitems), "requirements:", len(reqs), "uncovered:", len(missing))
if missing:
    print("uncovered ids:", " ".join(missing))
if final != cur_doc:
    if check:
        print("differs from the output of its generator:", docs / "requirements/acceptance.md")
        sys.exit(1)
    (docs / "requirements/acceptance.md").write_text(final, encoding="utf-8")
