"""Extract requirement records from the four requirement documents.
Usage: reqs.py DOCS_SRC_DIR [--json OUT] [--show PREFIX]"""
import re, sys, json, pathlib

FILES = ["requirements/functional.md", "requirements/non-functional.md",
         "requirements/hardware.md", "requirements/accessibility-localization.md"]
HEAD = re.compile(r"^### ((?:FR|NFR)-[A-Z]+-\d{3}|(?:HW|AX|LN)-\d{3})\b\s*(.*)$")
FIELD = re.compile(r"^- \*\*(Statement|Priority|Rationale|Dependencies|Acceptance criterion|Verification):\*\*\s*(.*)$")

def load(root):
    out = []
    for f in FILES:
        cur = None
        for line in (pathlib.Path(root) / f).read_text(encoding="utf-8").splitlines():
            m = HEAD.match(line)
            if m:
                cur = {"id": m.group(1), "title": m.group(2).strip(), "doc": f}
                out.append(cur)
                continue
            if line.startswith("## ") or line.startswith("### "):
                cur = None
                continue
            if cur is not None:
                m = FIELD.match(line)
                if m:
                    cur[m.group(1)] = m.group(2).strip()
    for r in out:
        st = r.get("Statement", "")
        kws = [k for k in ("MUST NOT", "MUST", "SHOULD", "MAY") if re.search(r"\b" + k + r"\b", st)]
        r["keyword"] = "MUST" if any(k.startswith("MUST") for k in kws) else (kws[0] if kws else "?")
        r["codes"] = [c.strip() for c in r.get("Verification", "").split(",") if c.strip()]
    return out

if __name__ == "__main__":
    reqs = load(sys.argv[1])
    if "--json" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(reqs, indent=1), encoding="utf-8")
    if "--show" in sys.argv:
        pre = sys.argv[sys.argv.index("--show") + 1]
        for r in reqs:
            if r["id"].startswith(pre):
                print("## %s %s [%s %s; %s]" % (r["id"], r["title"], r["keyword"], r.get("Priority"), r.get("Verification")))
                print("S:", r.get("Statement", "")[:520])
                print("A:", r.get("Acceptance criterion", "")[:520])
    if "--count" in sys.argv:
        from collections import Counter
        c = Counter(r["doc"] for r in reqs)
        print(dict(c), "total", len(reqs), "unique", len({r["id"] for r in reqs}))
        print(Counter((r["Priority"]) for r in reqs))
        missing = [r["id"] for r in reqs if not r.get("Verification") or not r.get("Priority")]
        print("missing fields:", missing)
