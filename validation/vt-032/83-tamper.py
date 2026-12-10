#!/usr/bin/env python3
"""VT-032, step 2, review R-3: pkg_add(1) and a changed package file.

usage: python3 validation/vt-032/83-tamper.py NAME body|header

  NAME   the guest of the session (guests/NAME.qcow2), started with
         "snapshot" and "transfer" (desk.py)

The host takes the file of PACKAGE from the local copy and checks it against
the verified signed list. It makes changed copies and offers each file in a
directory of its own of the service of the rig, with a listing in the form
that 22-packages.sh writes:

  rig/body/     one byte changed at three quarters of the file
  rig/header/   one byte changed in the signed list of block checksums, in
                the comment of the gzip header (signify(1), zsig.c)
  rig/genuine/  the unchanged file (control)

The host reads the gzip header to find the signed list, and unpacks nothing.
No copy is part of the local copy, and the directories are removed after the
run.

In the guest, a job of root (session/job-tamper.sh) carries out the steps of
PLANS[VARIANT]: it removes the package with pkg_delete(1); it passes files
through the command with which pkg_add reads a package, signify -zV -t pkg
(PackageRepository.pm, signify_pipe), with the output discarded; and it asks
pkg_add for the package from one directory after the other, with its
signature check as it is. After each step it reports whether the package or
a partial installation of it (partial-NAME) is installed.

  body     the run vt032-g-tamper-2: pkg_add with the changed body, then the
           control. (Before the review of question 03 the job had no plan
           and did not look for partial-NAME; its steps were the same.)
  header   review 9.2: signify alone on the three files, then pkg_add with
           the changed header, then the control

Writes evidence/package-tamper-VARIANT.txt.
"""

import base64
import hashlib
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk  # noqa: E402  (procedure files beside this one)
import rig  # noqa: E402

# Installed on request in the guest of the session; no other package of the
# guest depends on it (mousepad, the first choice, is required by the
# meta-package xfce, so that pkg_delete refused it: run vt032-g-tamper-1).
PACKAGE = "py3-atspi"
PKGS = os.path.join(rig.WORK, "mirror/pub/OpenBSD/8.0/packages/amd64")
KINDS = ("body", "header", "genuine")
PLANS = {
    # run vt032-g-tamper-2: the changed file of the body, then the control
    "body": ["delete", "add body", "add genuine"],
    # review 9.2: signify alone on the three files, then pkg_add with the
    # changed header, then the control
    "header": ["delete", "signify body", "signify genuine", "signify header",
               "add header", "add genuine"],
}


def listing(kind, name):
    """The listing of one package file, as 22-packages.sh writes it."""
    return (f"<html><head><title>Index of /rig/{kind}/</title></head><body><pre>\n"
            f'<a href="{name}">{name}</a>\n</pre></body></html>\n')


def offer(kind, name, data):
    directory = os.path.join(rig.OFFER_DIR, kind)
    os.makedirs(directory, mode=0o700)
    with open(os.path.join(directory, name), "wb") as f:
        f.write(data)
    with open(os.path.join(directory, "index.html"), "w", encoding="ascii") as f:
        f.write(listing(kind, name))


def remove_offers():
    for kind in KINDS + ("tamper",):
        directory = os.path.join(rig.OFFER_DIR, kind)
        if os.path.isdir(directory):
            shutil.rmtree(directory)


def header_comment(data):
    """Start and end of the comment of the gzip header, in which signify(1)
    stores the signature and the signed list of block checksums (zsig.c).
    Only the header is read; nothing is unpacked."""
    if data[:3] != b"\x1f\x8b\x08":
        rig.fail("not a gzip file")
    flags, pos = data[3], 10
    if flags & ~(8 | 16):
        rig.fail("unexpected flags of the gzip header")
    if flags & 8:                                   # file name
        pos = data.index(b"\0", pos) + 1
    if not flags & 16:
        rig.fail("the gzip header has no comment")
    return pos, data.index(b"\0", pos)


def b64(data):
    return base64.b64encode(hashlib.sha256(data).digest()).decode()


def judge(variant, report):
    """Return the list of differences from the expected result."""
    status, states, label = {}, {}, None
    for line in report.split("\n"):
        if line.startswith("--- pkg_delete"):
            label = "delete"
        elif line.startswith("--- signify -zV"):
            label = "signify " + line.split()[-2].split("/")[0]
        elif line.startswith("--- PKG_PATH="):
            label = "add " + line.split("/rig/")[1].split("/")[0]
        elif line.startswith("status ") and label:
            status[label] = line.split()[1]
        elif line.startswith("--- state after "):
            states[line[len("--- state after "):].split(":")[0]] = line.split(": ", 1)[1]
    name = PACKAGE
    none = f"{name}: not installed; partial-{name}: not present"
    installed = f"{name}: installed; partial-{name}: not present"
    wrong = []

    def want(ok, text):
        if not ok:
            wrong.append(text)

    want(states.get("delete") == none, "the package is not removed")
    if variant == "body":
        want(status.get("add body", "0") != "0", "pkg_add accepted the changed body")
        want(states.get("add body", "").startswith(f"{name}: not installed"),
             "the package with the changed body is installed")
    else:
        want(status.get("signify body", "0") != "0", "signify accepted the changed body")
        want(status.get("signify header", "0") != "0", "signify accepted the changed header")
        want(status.get("signify genuine") == "0", "signify refused the unchanged file")
        want(status.get("add header", "0") != "0", "pkg_add accepted the changed header")
        want(states.get("add header") == none,
             "after the changed header: package or partial installation present")
    want(status.get("add genuine") == "0" and states.get("add genuine") == installed,
         "the unchanged file was not installed")
    return wrong, status, states


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in PLANS:
        rig.fail("usage: 83-tamper.py NAME body|header")
    name, variant = sys.argv[1], sys.argv[2]

    with open(os.path.join(PKGS, "SHA256"), encoding="ascii") as f:
        signed = dict(re.findall(r"^SHA256 \((" + PACKAGE + r"-[0-9][^)]*\.tgz)\) = (\S+)$",
                                 f.read(), re.M))
    if len(signed) != 1:
        rig.fail(f"the signed list names {len(signed)} files of {PACKAGE}")
    (filename, digest), = signed.items()
    with open(os.path.join(PKGS, filename), "rb") as f:
        original = f.read()
    if b64(original) != digest:
        rig.fail(f"{filename} of the local copy does not agree with the signed list")

    # body: one byte at three quarters of the file, every bit inverted.
    body_at = len(original) * 3 // 4
    body = bytearray(original)
    body[body_at] ^= 0xFF
    # header: one character of the first checksum of the signed list in the
    # comment of the gzip header (after the empty line that ends the lines
    # date, key, algorithm, blocksize), lowest bit inverted, so that the
    # header stays printable text.
    first, end = header_comment(original)
    comment = original[first:end]
    head_at = first + comment.index(b"\n\n") + 2 + 5
    header = bytearray(original)
    header[head_at] ^= 0x01
    files = {"body": bytes(body), "header": bytes(header), "genuine": original}
    described = {
        "body": f"offset {body_at} (three quarters of the length), "
                f"0x{original[body_at]:02x} -> 0x{body[body_at]:02x}",
        "header": f"offset {head_at}, in the comment of the gzip header (bytes {first} to "
                  f"{end}), the sixth character of the first block checksum of the signed "
                  f"list: {chr(original[head_at])!r} -> {chr(header[head_at])!r}",
        "genuine": "unchanged",
    }
    kinds = sorted({step.split()[1] for step in PLANS[variant] if " " in step})

    remove_offers()
    try:
        for kind in kinds:
            offer(kind, filename, files[kind])
        with open(os.path.join(rig.HERE, "session", "job-tamper.sh"), "rb") as f:
            job = [("job.sh", f.read()), ("package", PACKAGE.encode() + b"\n"),
                   ("plan", ("\n".join(PLANS[variant]) + "\n").encode())]
        result = desk.session_run(name, "tamper", job, limit=900)
    finally:
        remove_offers()
    if result is None:
        rig.fail("the rig failed; see rig.log of the run")

    report = (result.result("tamper.txt") or b"").decode("utf-8", "replace")
    wrong, status, states = judge(variant, report)
    wrong += result.problems
    requests = []
    with open(os.path.join(result.run, "http.log"), encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 4 and parts[3].startswith(tuple(f"/rig/{k}/" for k in kinds)):
                requests.append(f"  {parts[1]} {parts[2]} {parts[3]}")

    lines = [
        f"pkg_add, signify, and a changed package file (VT-032, step 2, review R-3, {variant})",
        "",
        f"Run: {os.path.basename(result.run)}, guest {name} with snapshot.",
        f"Package file: {filename}, {len(original)} bytes, from the local copy;",
        f"its SHA-256 (base64) {digest} agrees with the signed list.",
        "Steps of the job: " + "; ".join(PLANS[variant]),
        "Files offered, each in a directory of its own below served/rig/ with a listing,",
        "removed after the run. The host did not unpack any of them.",
        *(f"  {kind}: {described[kind]}; SHA-256 (base64) {b64(files[kind])}" for kind in kinds),
        "",
        "Requests of the guest for these directories (status, method, path):",
        *requests,
        "",
        "Output of the job in the guest (tamper.txt, through the second disk):",
        *("  | " + line for line in report.rstrip("\n").split("\n")),
        "",
        "Result: " + ("as expected" if not wrong else "NOT as expected: " + "; ".join(wrong)),
    ]
    rig.write_evidence(f"package-tamper-{variant}.txt", lines)
    return 0 if not wrong else 1


if __name__ == "__main__":
    sys.exit(main())
