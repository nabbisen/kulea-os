#!/usr/bin/env python3
"""Structure and editorial check of the kulea OS documentation (docs/src).

Usage (from the repository root):
    python3 docs/tools/lint.py            # all files
    python3 docs/tools/lint.py FILE...    # selected files

Checks: banned wording, document header, requirement / ADR / document / VT
identifiers, source references, relative links. Exit status 1 on any ERROR.
WARN lines need a human look but do not fail the run.
"""
import os
import re
import sys

ROOT = "docs/src"
MASTER = "docs/tools/sources-master.md"

DOC_IDS = {
    "KOS-FND-01": "foundation/charter.md", "KOS-FND-02": "foundation/vision.md",
    "KOS-FND-03": "foundation/users.md", "KOS-FND-04": "foundation/principles.md",
    "KOS-REQ-01": "requirements/functional.md", "KOS-REQ-02": "requirements/non-functional.md",
    "KOS-REQ-03": "requirements/hardware.md", "KOS-REQ-04": "requirements/accessibility-localization.md",
    "KOS-REQ-05": "requirements/acceptance.md",
    "KOS-ARC-01": "architecture/system.md", "KOS-ARC-02": "architecture/openbsd-integration.md",
    "KOS-ARC-03": "architecture/languages-toolchain.md", "KOS-ARC-04": "architecture/desktop.md",
    "KOS-ARC-05": "architecture/install-boot-storage.md", "KOS-ARC-06": "architecture/packages-updates.md",
    "KOS-ARC-07": "architecture/network-services.md", "KOS-ARC-08": "architecture/configuration.md",
    "KOS-SEC-01": "security/threat-model.md", "KOS-SEC-02": "security/security-architecture.md",
    "KOS-SEC-03": "security/privilege-trust.md", "KOS-SEC-04": "security/formal-methods.md",
    "KOS-SEC-05": "security/verification-testing.md", "KOS-SEC-06": "security/supply-chain.md",
    "KOS-OPS-01": "operations/build-release.md", "KOS-OPS-02": "operations/ci.md",
    "KOS-OPS-03": "operations/hardware-qualification.md", "KOS-OPS-04": "operations/quality-assurance.md",
    "KOS-OPS-05": "operations/maintenance-support.md", "KOS-OPS-06": "operations/licensing.md",
    "KOS-PMG-01": "project/roadmap.md", "KOS-PMG-02": "project/decisions.md",
    "KOS-PMG-03": "project/risks.md", "KOS-PMG-04": "project/backlog.md",
    "KOS-PMG-05": "project/release-readiness.md",
    "KOS-REF-01": "reference/glossary.md", "KOS-REF-02": "reference/sources.md",
    "KOS-REF-03": "reference/conventions.md",
}
ADR_MAX = 32
VT_MAX = 44

# (pattern, level, note). Checked outside fenced code blocks, case-insensitive.
BANNED = [
    (r"\bnovices?\b|\bbeginners?\b|non-technical|newbie|less experienced|inexperienced", "ERROR", "describes users by presumed skill"),
    (r"\bnot sure\b|might be possible|could not determine|unresolved question|\bhopefully\b|\bprobably\b|\bperhaps\b|\bmaybe\b|we believe|we think|it seems|appears to be|\bpresumably\b|\bsupposedly\b", "ERROR", "hedging or speculation"),
    (r"\bTBD\b|\bTODO\b|\bFIXME\b|\bXXX\b|to be determined|to be decided later", "ERROR", "placeholder"),
    (r"world-class|blazing|military-grade|bulletproof|unbreakable|rock-solid|best-in-class|cutting-edge|state-of-the-art|seamless(ly)?|effortless(ly)?|revolutionary|next-generation", "ERROR", "promotional language"),
    (r"\bguarantee[sd]?\b|\bensures? (that )?security\b|\b100 ?% secure\b|\bfully secure\b|\bcompletely secure\b|\bunhackable\b|\bimpenetrable\b", "WARN", "security or guarantee wording: allowed only in a negated or precisely scoped statement"),
    (r"\bformally (verified|proven)\b|\bproven (correct|secure)\b|\bmathematically (proven|verified)\b", "WARN", "proof wording: only for an actual proof, or in a statement of what is not claimed"),
    (r"\bsimply\b|\bjust\b|\bobviously\b|\beasily\b|\bof course\b", "WARN", "filler or patronizing word"),
    (r"\bsuccessor\b|\binspired by\b|\bfollowing in the footsteps\b|\bspiritual\b", "WARN", "framing relative to another project"),
    (r"\bLinux distributions?\b.*\b(better|worse|unlike|superior|inferior)\b", "WARN", "comparison used as justification"),
]

HEADER_FIELDS = ("Document ID", "Version", "Status", "Date")
ADR_HEADER_FIELDS = ("Decision ID", "Status", "Date")
ADR_SECTIONS = [
    "## 1. Context", "## 2. Requirements involved", "## 3. Alternatives considered",
    "## 4. Technical and security evaluation", "## 5. Maintenance implications",
    "## 6. Selected approach", "## 7. Consequences", "## 8. Verification requirements",
    "## 9. Supporting references",
]


def md_files(args):
    if args:
        return [a for a in args if a.endswith(".md")]
    out = []
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith(".md"):
                out.append(os.path.join(d, f))
    return sorted(out)


def strip_code(text):
    """Return text with fenced blocks and inline code spans blanked (same line count)."""
    out, fenced = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append("")
            continue
        out.append("" if fenced else re.sub(r"`[^`]*`", "``", line))
    return "\n".join(out)


def defined_requirements():
    ids = set()
    for rel in ("requirements/functional.md", "requirements/non-functional.md",
                "requirements/hardware.md", "requirements/accessibility-localization.md"):
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            for m in re.finditer(r"^### ((?:FR|NFR)-[A-Z]+-\d{3}|(?:HW|AX|LN)-\d{3})\b", open(p, encoding="utf-8").read(), re.M):
                ids.add(m.group(1))
    return ids


def defined_sources():
    ids = set()
    p = os.path.join(ROOT, "reference/sources.md")
    if os.path.exists(p):
        ids |= {m.group(1).upper() for m in re.finditer(r'<a id="(s-[a-z0-9-]+)"', open(p, encoding="utf-8").read())}
    # an entry of the master list that the register does not hold yet
    if os.path.exists(MASTER):
        for m in re.finditer(r"^\|\s*(S-[A-Z0-9-]+)\s*\|", open(MASTER, encoding="utf-8").read(), re.M):
            ids.add(m.group(1))
    return ids


def put(path, new, check):
    """Write a generated file. With check, write nothing and report a difference. Returns 1 on a difference."""
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if new == old:
        return 0
    if check:
        print(f"differs from the output of its generator: {path}")
        return 1
    open(path, "w", encoding="utf-8").write(new)
    return 0


def main():
    files = md_files(sys.argv[1:])
    reqs = defined_requirements()
    srcs = defined_sources()
    errors = warns = 0

    def report(level, path, lineno, msg):
        nonlocal errors, warns
        if level == "ERROR":
            errors += 1
        else:
            warns += 1
        print(f"{level}: {path}:{lineno}: {msg}")

    for path in files:
        raw = open(path, encoding="utf-8").read()
        text = strip_code(raw)
        lines = text.split("\n")
        rel = os.path.relpath(path, ROOT)
        is_adr = rel.startswith("adr/") and re.match(r"adr/\d{4}-", rel)
        is_nav = os.path.basename(path) in ("SUMMARY.md",)

        # header
        if not is_nav:
            head = "\n".join(raw.split("\n")[:14])
            for fld in (ADR_HEADER_FIELDS if is_adr else HEADER_FIELDS):
                if f"| {fld} |" not in head and os.path.basename(path) != "index.md":
                    report("ERROR", path, 1, f"header field missing: {fld}")
        if is_adr:
            pos = 0
            for sec in ADR_SECTIONS:
                i = raw.find("\n" + sec, pos)
                if i < 0:
                    report("ERROR", path, 1, f"ADR section missing or out of order: {sec}")
                else:
                    pos = i
            m = re.search(r"^\|\s*Status\s*\|\s*([^|]+?)\s*\|", raw, re.M)
            status = m.group(1) if m else ""
            if status not in ("Proposed", "Accepted", "Rejected", "Superseded"):
                report("ERROR", path, 1, f"ADR status is not a defined value: '{status}'")
            if status == "Accepted":
                for fld in ("Decision date", "Conditions"):
                    if f"| {fld} |" not in head:
                        report("ERROR", path, 1, f"accepted ADR without header field: {fld}")
                if "**Recommendation:**" in raw:
                    report("ERROR", path, 1, "accepted ADR still states a recommendation in section 6")

        for n, line in enumerate(lines, 1):
            for pat, level, note in BANNED:
                m = re.search(pat, line, re.I)
                if m:
                    report(level, path, n, f"{note}: '{m.group(0)}'")
            for m in re.finditer(r"\b((?:FR|NFR)-[A-Z]+-\d{3}|(?:HW|AX|LN)-\d{3})\b", line):
                if reqs and m.group(1) not in reqs:
                    report("ERROR", path, n, f"undefined requirement {m.group(1)}")
            for m in re.finditer(r"\bADR-(\d{4})\b", line):
                if not 1 <= int(m.group(1)) <= ADR_MAX:
                    report("ERROR", path, n, f"undefined ADR-{m.group(1)}")
            for m in re.finditer(r"\bKOS-[A-Z]{3}-\d{2}\b", line):
                if m.group(0) not in DOC_IDS:
                    report("ERROR", path, n, f"undefined document {m.group(0)}")
            for m in re.finditer(r"\bVT-(\d{3})\b", line):
                if not 1 <= int(m.group(1)) <= VT_MAX:
                    report("ERROR", path, n, f"undefined validation task VT-{m.group(1)}")
            for m in re.finditer(r"\[(S-[A-Z0-9-]+)\]", line):
                if m.group(1) not in srcs and m.group(1) != "S-NAME":
                    report("ERROR", path, n, f"source not registered: {m.group(1)}")
            for m in re.finditer(r"\]\(([^)#\s]+\.md)(#[^)]*)?\)", line):
                target = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
                if not os.path.exists(target):
                    # a document of the map that is missing is an error of the cross-reference check
                    known = os.path.relpath(target, ROOT) in DOC_IDS.values() or re.match(r"adr/\d{4}-", os.path.relpath(target, ROOT))
                    report("WARN" if known else "ERROR", path, n, f"link target missing: {m.group(1)}")
            if re.search(r"[“”‘’]", line):
                report("WARN", path, n, "typographic quote character; use ASCII quotes")
    print(f"-- {len(files)} files, {errors} errors, {warns} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
