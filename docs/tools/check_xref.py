#!/usr/bin/env python3
"""Cross-reference check of the kulea OS documentation (complements lint.py).

Run from the repository root:
    python3 docs/tools/check_xref.py

Checks:
  1. "KOS-XXX-NN, section N[.M]" references point to an existing numbered heading.
  2. Identifiers with a home document (KC, DA, AR, DEV, UI, OP, TB, T, SCN, WF, AT, Q, RRC, RSK,
     DEP, BL, VT, UC, O, NG, SC, DLV, DP, PC, RC) are defined in that document when used anywhere.
  3. ADR headers agree with the register in project/decisions.md (title, evidence class, gate).
  4. Every document of the DOC_IDS map and every ADR of the register exists, and its header
     carries the expected identifier.
  5. Link anchors (#...) of relative links exist in the target file.
Exit status 1 on any ERROR.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint import DOC_IDS, ROOT, strip_code  # noqa: E402

HOMES = {
    # name: (regex for the identifier, [home documents])
    "KC": (r"\bKC-\d{2}\b", ["architecture/system.md"]),
    "DA": (r"\bDA-\d{2}\b", ["architecture/system.md"]),
    "AR": (r"\bAR-\d{1,2}\b", ["architecture/system.md"]),
    "DEV": (r"\bDEV-\d{2}\b", ["architecture/openbsd-integration.md"]),
    "UI": (r"\bUI-\d{2}\b", ["architecture/openbsd-integration.md"]),
    "OP": (r"\bOP-\d{2}\b", ["security/privilege-trust.md"]),
    "TB": (r"\bTB-\d\b", ["security/privilege-trust.md"]),
    "T": (r"\bT-\d{2}\b", ["security/threat-model.md"]),
    "SCN": (r"\bSCN-\d{2}\b", ["security/security-architecture.md"]),
    "WF": (r"\bWF-\d{2}\b", ["security/formal-methods.md"]),
    "AT": (r"\bAT-[A-Z]+-\d{2}\b", ["requirements/acceptance.md"]),
    "Q": (r"\bQ-[A-Z]{2,}\b", ["operations/hardware-qualification.md"]),
    "RRC": (r"\bRRC-\d{2}\b", ["project/release-readiness.md"]),
    "RSK": (r"\bRSK-\d{2}\b", ["project/risks.md"]),
    "DEP": (r"\bDEP-\d{2}\b", ["project/risks.md"]),
    "BL": (r"\bBL-\d{3}\b", ["project/backlog.md"]),
    "VT": (r"\bVT-\d{3}\b", ["project/backlog.md"]),
    "UC": (r"\bUC-\d{2}\b", ["foundation/users.md"]),
    "O": (r"\bO-\d\b", ["foundation/vision.md"]),
    "NG": (r"\bNG-\d{1,2}\b", ["foundation/vision.md"]),
    "SC": (r"\bSC-\d\b", ["foundation/charter.md"]),
    "DLV": (r"\bDLV-\d\b", ["foundation/charter.md"]),
    "DP": (r"\bDP-\d{1,2}\b", ["foundation/principles.md"]),
    "PC": (r"\bPC-\d{1,2}\b", ["foundation/principles.md"]),
    "RC": (r"\bRC-\d\b", ["foundation/principles.md"]),
    "M": (r"\bM\d\b", ["project/roadmap.md"]),
}


def read(rel):
    p = os.path.join(ROOT, rel)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else None


def all_md():
    out = []
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith(".md"):
                out.append(os.path.relpath(os.path.join(d, f), ROOT))
    return sorted(out)


def definitions(text, pat):
    """An identifier is defined where it starts a table row, a heading, or a bold lead-in."""
    ids = set()
    for line in text.split("\n"):
        s = line.strip()
        m = re.match(r"\|\s*(?:\*\*)?(" + pat.replace(r"\b", "") + r")(?:\*\*)?\s*\|", s)
        if m:
            ids.add(m.group(1))
        m = re.match(r"#{2,5}\s+(?:\d+(?:\.\d+)*\.?\s+)?(" + pat.replace(r"\b", "") + r")\b", s)
        if m:
            ids.add(m.group(1))
        m = re.match(r"(?:[-*]\s+|\d+\.\s+)?\*\*(" + pat.replace(r"\b", "") + r")\b", s)
        if m:
            ids.add(m.group(1))
    return ids


def headings(text):
    nums = set()
    for m in re.finditer(r"^#{2,5}\s+(\d+(?:\.\d+)*)\.?\s", text, re.M):
        nums.add(m.group(1))
    return nums


def anchors(text):
    out = set(re.findall(r'<a id="([^"]+)"', text))
    for m in re.finditer(r"^#{1,6}\s+(.*)$", text, re.M):
        t = m.group(1).strip().lower()
        t = re.sub(r"[`*_]", "", t)
        t = re.sub(r"[^\w\- ]", "", t, flags=re.U)
        out.add(t.replace(" ", "-"))
    return out


def main():
    errors = warns = 0

    def rep(level, where, msg):
        nonlocal errors, warns
        if level == "ERROR":
            errors += 1
        else:
            warns += 1
        print(f"{level}: {where}: {msg}")

    files = all_md()
    texts = {f: read(f) for f in files}

    # 4. existence and header identifiers
    for did, rel in DOC_IDS.items():
        t = texts.get(rel)
        if t is None:
            rep("ERROR", rel, f"document {did} missing")
        elif f"| Document ID | {did} |" not in t:
            rep("ERROR", rel, f"header does not carry {did}")
    reg = texts.get("project/decisions.md") or ""
    register = {}
    for m in re.finditer(r"^\| \[ADR-(\d{4})\]\(\.\./adr/([^)]+)\) \| ([^|]+) \| ([^|]+) \| [^|]+ \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", reg, re.M):
        register[m.group(1)] = dict(file="adr/" + m.group(2), title=m.group(3).strip(), status=m.group(4).strip(),
                                    evidence=m.group(5).strip(), vts=m.group(6).strip(), gate=m.group(7).strip())
    for num, r in sorted(register.items()):
        t = texts.get(r["file"])
        if t is None:
            rep("ERROR", r["file"], f"ADR-{num} missing")
            continue
        head = "\n".join(t.split("\n")[:16])
        if f"ADR-{num}" not in head:
            rep("ERROR", r["file"], f"header does not carry ADR-{num}")
        h1 = t.split("\n", 1)[0]
        if r["title"] not in h1 and r["title"] not in head:
            rep("WARN", r["file"], f"title differs from register: register '{r['title']}' / file '{h1}'")
        m = re.search(r"\|\s*Status\s*\|\s*([^|]+)\|", head)
        if not m or m.group(1).strip() != r["status"]:
            rep("ERROR", r["file"], f"status '{m.group(1).strip() if m else ''}' differs from register '{r['status']}'")
        m = re.search(r"\|\s*Evidence class\s*\|\s*([^|]+)\|", head)
        if not m:
            rep("ERROR", r["file"], "header has no Evidence class")
        elif m.group(1).strip() != r["evidence"]:
            rep("ERROR", r["file"], f"evidence class '{m.group(1).strip()}' differs from register '{r['evidence']}'")
        m = re.search(r"\|\s*Decision gate\s*\|\s*([^|]+)\|", head)
        if not m:
            rep("WARN", r["file"], "header has no Decision gate")
        elif r["gate"] not in m.group(1):
            rep("ERROR", r["file"], f"gate '{m.group(1).strip()}' differs from register '{r['gate']}'")
        for vt in re.findall(r"VT-\d{3}", r["vts"]):
            if vt not in t:
                rep("WARN", r["file"], f"register names {vt} but the ADR does not mention it")
    for f in files:
        if f.startswith("adr/") and f not in {r["file"] for r in register.values()}:
            rep("ERROR", f, "ADR file not in the register")

    # 2. identifier homes
    defined = {}
    for name, (pat, homes) in HOMES.items():
        ids = set()
        for h in homes:
            if texts.get(h):
                ids |= definitions(texts[h], pat)
        defined[name] = ids
    for f in files:
        body = strip_code(texts[f])
        for n, line in enumerate(body.split("\n"), 1):
            for name, (pat, homes) in HOMES.items():
                for m in re.finditer(pat, line):
                    tok = m.group(0)
                    if name == "M" and f != "project/roadmap.md" and not re.search(r"milestone", line, re.I):
                        continue
                    if name == "Q" and tok in ("Q-BOOT",) and not defined[name]:
                        pass
                    if not defined[name]:
                        continue  # home not written yet: reported once below
                    if tok not in defined[name]:
                        rep("ERROR", f"{f}:{n}", f"{tok} is not defined in {homes[0]}")
    for name, (pat, homes) in HOMES.items():
        if not defined[name]:
            rep("WARN", homes[0], f"no {name} identifiers defined (document missing or format not recognized)")

    # 1. section references
    secpat = re.compile(r"(KOS-[A-Z]{3}-\d{2})(?:\]\([^)]*\))?,\s+sections?\s+(\d+(?:\.\d+)*)((?:(?:,|,?\s+and|\s+to)\s+\d+(?:\.\d+)*)*)")
    for f in files:
        body = strip_code(texts[f])
        for n, line in enumerate(body.split("\n"), 1):
            for m in secpat.finditer(line):
                rel = DOC_IDS.get(m.group(1))
                t = texts.get(rel) if rel else None
                if t is None:
                    continue
                hs = headings(t)
                nums = [m.group(2)] + re.findall(r"\d+(?:\.\d+)*", m.group(3))
                for num in nums:
                    if num not in hs:
                        rep("ERROR", f"{f}:{n}", f"{m.group(1)} has no section {num}")
            # same-document references "section N" are not checked (ambiguous)

    # 5. link anchors
    for f in files:
        body = strip_code(texts[f])
        for n, line in enumerate(body.split("\n"), 1):
            for m in re.finditer(r"\]\(([^)#\s]*\.md)?#([^)\s]+)\)", line):
                target = os.path.normpath(os.path.join(os.path.dirname(f), m.group(1))) if m.group(1) else f
                t = texts.get(target)
                if t is None:
                    continue
                if m.group(2) not in anchors(t):
                    rep("ERROR", f"{f}:{n}", f"anchor #{m.group(2)} not found in {target}")

    print(f"-- {len(files)} files, {errors} errors, {warns} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
