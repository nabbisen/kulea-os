#!/usr/bin/env python3
"""VT-008, design item 4: the test keys, the packages of the test series, and
their repositories on the service of the rig.

usage: python3 -I -B validation/vt-008/40-build.py ACTION

distfiles     the distribution files of the daemon port, made from the files
              of validation/vt-009/source with the functions of
              validation/vt-032/95-distfile.py, offered in
              served/vt-008/distfiles/. They must have the checksums of
              ports/kulea/kulea-test-daemon/distinfo-*.
keys          job-keys.sh on vt008-b (its state is recorded); the public keys
              go to the work area.
build80       job-build.sh on vt008-b.
build79       job-build79.sh on a snapshot of vt008-b9 (OpenBSD 7.9).
sign79        job-sign79.sh on a snapshot of vt008-b, with the daemon of the
              series 79 that the build on OpenBSD 7.9 returned
              (vt-008/pkgs/unsigned/).
repositories  the directories served/vt-008/series79 and series80 with their
              listings, from the signed packages.

The signed packages stay in the work area (vt-008/pkgs/). No key and no
package is committed.
"""

import glob
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

guest7 = common.load("guest007", os.path.join(TOP, "vt-007", "20-guest.py"))
d95 = common.load("distfile095", os.path.join(TOP, "vt-032", "95-distfile.py"))
PKGS = os.path.join(common.WORK, "pkgs")
KEYS = os.path.join(common.WORK, "keys")
DISTFILES = os.path.join(common.SERVED, "distfiles")
SERIES = {"79": ["kulea-test-config-79.0.0", "kulea-test-daemon-0.1.0"],
          "80": ["kulea-test-config-80.0.0", "kulea-test-daemon-0.2.0"]}


def distfiles():
    port = os.path.join(HERE, "ports", "kulea", "kulea-test-daemon")
    source = os.path.join(TOP, "vt-009", "source")
    os.makedirs(DISTFILES, mode=0o700, exist_ok=True)
    for version in ("0.1.0", "0.2.0"):
        name = f"kulea-test-daemon-{version}"
        staged = os.path.join(common.WORK, "source", name)
        shutil.rmtree(staged, ignore_errors=True)
        os.makedirs(staged, mode=0o700)
        for directory in ("kulea-test-daemon", name):
            for entry in os.listdir(os.path.join(source, directory)):
                shutil.copyfile(os.path.join(source, directory, entry), os.path.join(staged, entry))
        d95.SOURCE, d95.DISTNAME, d95.ARCHIVE = staged, name, name + ".tar.gz"
        data, _ = d95.build()
        with open(os.path.join(port, f"distinfo-{version}"), encoding="ascii") as f:
            if f.read().split("\n")[:-1] != d95.distinfo_lines(data):
                rig.fail(f"{name}.tar.gz does not have the checksum of distinfo-{version}")
        with open(os.path.join(DISTFILES, name + ".tar.gz"), "wb") as f:
            f.write(data)
        print(f"{name}.tar.gz: {len(data)} bytes, checksum as in distinfo-{version}")
    return 0


def keep(result, directory):
    """The packages and public keys of a run, into the work area."""
    os.makedirs(directory, mode=0o700, exist_ok=True)
    found = []
    for path in glob.glob(os.path.join(result.run, "o", "*")):
        if path.endswith((".tgz", ".pub")):
            shutil.copyfile(path, os.path.join(directory, os.path.basename(path)))
            found.append(os.path.basename(path))
    print(f"kept: {' '.join(sorted(found))}")


def run(label, extra=(), persist=False, directory=None, limit=3600, name="vt008-b"):
    """job-LABEL.sh in the guest; with persist its state is recorded."""
    def one():
        result = common.run_job(name, label, label, limit=limit, extra=extra,
                                options=[] if persist else ["snapshot"])
        if result is None or result.status != 0 or result.problems:
            return False
        if directory:
            keep(result, directory)
        return True

    if persist:
        return guest7.persist(name, one)
    return 0 if one() else 1


def repositories():
    for series, packages in SERIES.items():
        directory = os.path.join(common.SERVED, "series" + series)
        os.makedirs(directory, mode=0o700, exist_ok=True)
        names = []
        for package in packages:
            source = os.path.join(PKGS, "signed", f"s{series}-pkg-{package}.tgz")
            shutil.copyfile(source, os.path.join(directory, package + ".tgz"))
            names.append(package + ".tgz")
        with open(os.path.join(directory, "index.html"), "w", encoding="ascii") as f:
            f.write("<html><body><pre>\n")
            f.write("".join(f'<a href="{n}">{n}</a>\n' for n in names))
            f.write("</pre></body></html>\n")
        print(f"series{series}: {' '.join(names)}")
    return 0


def main():
    action = sys.argv[1] if len(sys.argv) == 2 else None
    if action == "distfiles":
        return distfiles()
    if action == "keys":
        return run("keys", persist=True, directory=KEYS)
    if action == "build80":
        extra = [("ports.tar", common.archive(os.path.join(HERE, "ports"))),
                 ("source.tar", common.archive(os.path.join(HERE, "source", "kulea-test-config")))]
        return run("build", extra=extra, persist=True,
                   directory=os.path.join(PKGS, "signed"), limit=7200)
    if action == "build79":
        extra = [("ports.tar", common.archive(os.path.join(HERE, "ports")))]
        return run("build79", extra=extra, directory=os.path.join(PKGS, "unsigned"),
                   limit=7200, name="vt008-b9")
    if action == "sign79":
        name = "kulea-test-daemon-0.1.0.tgz"
        extra = [(name, common.read(os.path.join(PKGS, "unsigned", name)))]
        return run("sign79", extra=extra, directory=os.path.join(PKGS, "signed"))
    if action == "repositories":
        return repositories()
    rig.fail("usage: 40-build.py distfiles | keys | build79 | build80 | sign79 | repositories")


if __name__ == "__main__":
    sys.exit(main())
