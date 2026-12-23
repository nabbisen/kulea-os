#!/usr/bin/env python3
"""VT-012, WP-1, item 1: the crates of the prototype and their archives.

usage: python3 -I -B validation/vt-012/10-crates.py

For each crate of CRATES the procedure reads the list of one port of the release
tree (PORT): the crate and its version are in MODCARGO_CRATES, and distinfo
records the size and the SHA-256 of its archive. The archive of the local copy
is compared with both. An archive that is absent is retrieved from the server
that the Handoff of VT-017 names, over HTTPS, with a client identification that
names neither the project nor a person. The manifest (Cargo.toml) is read in
memory by the tarfile module: no file of the archive is written to disk, and
nothing of it is run.

The procedure fails when a crate has a dependency that is not optional and that
CRATES does not name, or when it asks for a compiler newer than the one of the
release. The result is written to evidence/crates.txt.
"""

import base64
import hashlib
import io
import os
import re
import sys
import tarfile
import tomllib
import urllib.request

sys.dont_write_bytecode = True

WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
PORTS = os.path.join(WORK, "release", "ports")
STORE = os.path.join(WORK, "distfiles", "cargo")
SERVER = "https://ftp.openbsd.org/pub/OpenBSD/distfiles/cargo/"
AGENT = "curl/8 (research-client)"          # names neither the project nor a person
OUT = "validation/vt-012/evidence/crates.txt"

PORT = "security/pizauth"
CRATES = ("libc",)


def fail(text):
    sys.exit(f"error: {text}")


def read_port(name):
    """version, size, and SHA-256 (base64) of a crate in the list of PORT."""
    base = os.path.join(PORTS, PORT)
    with open(os.path.join(base, "crates.inc")) as f:
        found = re.findall(rf"^MODCARGO_CRATES \+=\t{re.escape(name)}\t(\S+)\t",
                           f.read(), re.M)
    if len(found) != 1:
        fail(f"{PORT}: {name} is listed {len(found)} times")
    version = found[0]
    with open(os.path.join(base, "distinfo")) as f:
        text = f.read()
    key = re.escape(f"cargo/{name}-{version}.tar.gz")
    sha = re.search(rf"^SHA256 \({key}\) = (\S+)$", text, re.M)
    size = re.search(rf"^SIZE \({key}\) = (\d+)$", text, re.M)
    if not sha or not size:
        fail(f"{PORT}: distinfo does not record {name}-{version}")
    return version, int(size.group(1)), sha.group(1)


def archive(name, version):
    path = os.path.join(STORE, f"{name}-{version}.tar.gz")
    if not os.path.exists(path):
        os.makedirs(STORE, exist_ok=True)
        request = urllib.request.Request(SERVER + os.path.basename(path),
                                         headers={"User-Agent": AGENT})
        with urllib.request.urlopen(request, timeout=300) as reply:
            if not reply.geturl().startswith("https://"):
                fail("the server left HTTPS")
            data = reply.read()
        with open(path + ".part", "wb") as f:
            f.write(data)
        os.rename(path + ".part", path)
    with open(path, "rb") as f:
        return f.read()


def required(manifest):
    """Names of the dependencies that are not optional and not for tests."""
    tables = [manifest.get("dependencies", {}), manifest.get("build-dependencies", {})]
    for target in manifest.get("target", {}).values():
        tables += [target.get("dependencies", {}), target.get("build-dependencies", {})]
    names = set()
    for table in tables:
        for key, spec in table.items():
            if not isinstance(spec, dict):
                names.add(key)
            elif not spec.get("optional"):
                names.add(spec.get("package", key))
    return names


def compiler():
    with open(os.path.join(PORTS, "lang", "rust", "Makefile")) as f:
        return re.search(r"^V =\s+(\S+)$", f.read(), re.M).group(1)


def numbers(version):
    return tuple(int(part) for part in (version + ".0.0").split(".")[:3])


def main():
    if not os.path.isdir("validation/vt-012"):
        fail("run from the root of the repository")
    lines = [f"port of the release tree: {PORT}",
             f"compiler of the release tree (lang/rust): {compiler()}"]
    for name in CRATES:
        version, size, sha = read_port(name)
        data = archive(name, version)
        if len(data) != size or base64.b64encode(hashlib.sha256(data).digest()).decode() != sha:
            fail(f"{name}-{version}: size or checksum differs from distinfo")
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
            member = t.getmember(f"{name}-{version}/Cargo.toml")
            manifest = tomllib.loads(t.extractfile(member).read().decode())
        package = manifest["package"]
        minimum = package.get("rust-version", "not stated")
        if minimum != "not stated" and numbers(minimum) > numbers(compiler()):
            fail(f"{name}-{version} asks for compiler {minimum}")
        missing = required(manifest) - set(CRATES)
        if missing:
            fail(f"{name}-{version} requires {sorted(missing)}")
        lines += ["",
                  f"{name} {version}",
                  f"  size {size}, equal to distinfo",
                  f"  SHA256 {sha}, equal to distinfo",
                  f"  license (manifest): {package.get('license', 'not stated')}",
                  f"  rust-version (manifest): {minimum}",
                  f"  build script: {'yes' if package.get('build', True) else 'no'}",
                  "  dependencies that are not optional: none"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


main()
