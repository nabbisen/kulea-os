#!/usr/bin/env python3
"""VT-017, WP-1, item 1 and 2: the list of crates and their archives.

usage: python3 -I -B validation/vt-017/10-crates.py candidates
       python3 -I -B validation/vt-017/10-crates.py final LOCKFILE

candidates
    Reads the lists of two ports of the release tree: the port that gives the
    crates of gtk4 (PORT_GTK) and the port that gives pledge and unveil
    (PORT_SANDBOX). It compares every crate that both name. It follows the
    dependencies of gtk4, pledge, and unveil through the manifests (Cargo.toml)
    of the archives, takes each crate that a dependency names at the version of
    PORT_GTK, and retrieves each archive from the server of the Handoff, over
    HTTPS, with the client identification of the rig. An archive is kept only
    when its size and its SHA-256 agree with the distinfo file of the port. The
    manifests are read in memory by the tarfile module; no file of an archive is
    written to disk, and nothing of an archive is run. The closure follows every
    dependency of a manifest except the dependencies for tests and benchmarks,
    with its optional ones: the result is a superset of what the build uses, and
    the lock file of the guest decides (command "final").
    A crate that a manifest names as a dependency (not optional) and that the
    list of PORT_GTK does not hold is printed, and the procedure fails: nothing
    is retrieved from another place.
    Writes evidence/crates-candidates.txt.

final LOCKFILE
    Reads the Cargo.lock that cargo made in the build host. Every package of the
    registry in it must be a crate of the candidates, with the version of its
    distinfo file. Writes evidence/crates.txt: name, version, size, SHA-256 (in
    base64, as distinfo writes it, and in hex), and the distinfo file that
    records it. The list names each crate of the lock and no other. It also
    writes crates.inc for the port directory (same form as the ports tree).

The work area keeps the archives in distfiles/cargo/ (not committed).
"""

import base64
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import tomllib

sys.dont_write_bytecode = True

WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
PORTS = os.path.join(WORK, "release", "ports")
STORE = os.path.join(WORK, "distfiles", "cargo")
SERVER = "https://ftp.openbsd.org/pub/OpenBSD/distfiles/cargo/"
AGENT = "curl/8 (research-client)"          # names neither the project nor a person
HERE = "validation/vt-017"
EVID = os.path.join(HERE, "evidence")

PORT_GTK = "multimedia/pipewire/helvum"
PORT_SANDBOX = "security/pizauth"
ROOTS = ("gtk4", "pledge", "unveil")


def read_port(port):
    """name -> (version, size, sha256 in base64) of the crates of a port."""
    base = os.path.join(PORTS, port)
    crates = {}
    with open(os.path.join(base, "crates.inc")) as f:
        for line in f:
            m = re.match(r"MODCARGO_CRATES \+=\t(\S+)\t(\S+)\t", line)
            if m:
                crates[m.group(1)] = [m.group(2), None, None]
    size, sha = {}, {}
    with open(os.path.join(base, "distinfo")) as f:
        for line in f:
            m = re.match(r"(SHA256|SIZE) \(cargo/(.+)\.tar\.gz\) = (\S+)$", line.strip())
            if m:
                (sha if m.group(1) == "SHA256" else size)[m.group(2)] = m.group(3)
    for name, v in crates.items():
        key = f"{name}-{v[0]}"
        if key not in sha or key not in size:
            sys.exit(f"error: {port}: distinfo does not record {key}")
        v[1], v[2] = int(size[key]), sha[key]
    return crates


def fetch(name, version):
    path = os.path.join(STORE, f"{name}-{version}.tar.gz")
    if not os.path.exists(path):
        os.makedirs(STORE, exist_ok=True)
        tmp = path + ".part"
        subprocess.run(
            ["curl", "--fail", "--silent", "--show-error", "--location",
             "--proto", "=https", "--proto-redir", "=https", "--user-agent", AGENT,
             "--output", tmp, SERVER + f"{name}-{version}.tar.gz"], check=True)
        os.rename(tmp, path)
    return path


def checked(path, size, sha):
    with open(path, "rb") as f:
        data = f.read()
    ok = len(data) == size and base64.b64encode(hashlib.sha256(data).digest()).decode() == sha
    return ok, data


def manifest(data, name, version):
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
        member = t.getmember(f"{name}-{version}/Cargo.toml")
        return tomllib.loads(t.extractfile(member).read().decode())


def dependencies(man):
    """(real name, optional) of every dependency except those for tests."""
    out = []
    tables = [man.get("dependencies", {}), man.get("build-dependencies", {})]
    for tgt in man.get("target", {}).values():
        tables += [tgt.get("dependencies", {}), tgt.get("build-dependencies", {})]
    for table in tables:
        for key, spec in table.items():
            if isinstance(spec, dict):
                out.append((spec.get("package", key), bool(spec.get("optional"))))
            else:
                out.append((key, False))
    return out


def candidates():
    gtk = read_port(PORT_GTK)
    sandbox = read_port(PORT_SANDBOX)
    both = sorted(set(gtk) & set(sandbox))
    differ = [(n, gtk[n][0], sandbox[n][0]) for n in both if gtk[n][0] != sandbox[n][0]]

    chosen = {}                      # name -> (version, size, sha, port)
    failures = []
    queue = []
    for r in ROOTS:
        src, port = (gtk, PORT_GTK) if r in gtk else (sandbox, PORT_SANDBOX)
        queue.append((r, src[r], port))
    skipped_optional = {}
    while queue:
        name, rec, port = queue.pop()
        if name in chosen:
            continue
        version, size, sha = rec
        path = fetch(name, version)
        ok, data = checked(path, size, sha)
        if not ok:
            os.rename(path, path + ".REJECTED")
            failures.append(f"{name}-{version}: size or checksum differs from distinfo of {port}")
            continue
        chosen[name] = (version, size, sha, port)
        for dep, optional in dependencies(manifest(data, name, version)):
            if dep in chosen:
                continue
            if dep in gtk:
                queue.append((dep, gtk[dep], PORT_GTK))
            elif dep in sandbox and dep == "libc":
                queue.append((dep, sandbox[dep], PORT_SANDBOX))
            elif optional:
                skipped_optional.setdefault(dep, set()).add(name)
            else:
                failures.append(f"{name}-{version} needs {dep}, which {PORT_GTK} does not record")

    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, "crates-candidates.txt"), "w") as out:
        out.write("VT-017, WP-1: the crates that the dependencies of gtk4, pledge, and unveil can reach\n")
        out.write(f"Crates of gtk4 and its dependencies: the distinfo file of {PORT_GTK}\n")
        out.write(f"Crates pledge and unveil: the distinfo file of {PORT_SANDBOX}\n")
        out.write(f"Archives: {SERVER}\n")
        out.write("Each archive agrees with the size and the SHA-256 of its distinfo file.\n")
        out.write("This list is a superset: the lock file of the build host decides (crates.txt).\n\n")
        out.write(f"Crates that both lists name: {len(both)}; with different versions: {len(differ)}\n")
        for n, a, b in differ:
            out.write(f"  differs: {n} {PORT_GTK} {a}, {PORT_SANDBOX} {b}\n")
        out.write("\nname\tversion\tsize\tdistinfo file\n")
        for n in sorted(chosen):
            v, s, _, p = chosen[n]
            out.write(f"{n}\t{v}\t{s}\t{p}/distinfo\n")
        out.write(f"\ncrates: {len(chosen)}; size in bytes: {sum(c[1] for c in chosen.values())}\n")
        if skipped_optional:
            out.write("\noptional dependencies that no list records, left out "
                      "(used only when a feature turns them on):\n")
            for d in sorted(skipped_optional):
                out.write(f"  {d} (of {', '.join(sorted(skipped_optional[d]))})\n")
    print(f"candidates: {len(chosen)} crates; both lists name {len(both)} crates, {len(differ)} differ")
    for f in failures:
        print("error:", f)
    return 1 if failures else 0


def final(lockfile):
    gtk = read_port(PORT_GTK)
    sandbox = read_port(PORT_SANDBOX)
    with open(lockfile, "rb") as f:
        lock = tomllib.load(f)
    used = []
    for pkg in lock["package"]:
        src = pkg.get("source", "")
        if src.startswith("registry+"):
            used.append((pkg["name"], pkg["version"]))
        elif pkg["name"] != "vt017-proto":
            sys.exit(f"error: package {pkg['name']} has no registry source")
    rows = []
    for name, version in sorted(used):
        for port, lst in ((PORT_GTK, gtk), (PORT_SANDBOX, sandbox)):
            rec = lst.get(name)
            if rec and rec[0] == version:
                break
        else:
            sys.exit(f"error: no distinfo file records {name} {version}")
        path = fetch(name, version)
        ok, data = checked(path, rec[1], rec[2])
        if not ok:
            sys.exit(f"error: {name}-{version} does not agree with {port}/distinfo")
        rows.append((name, version, rec[1], rec[2], hashlib.sha256(data).hexdigest(), port))
    with open(os.path.join(EVID, "crates.txt"), "w") as out:
        out.write("VT-017, B-1: the crates of the lock file of the prototype\n")
        out.write("Each crate with the size and the SHA-256 of the distinfo file that records it;\n")
        out.write("the host checked each archive against them (10-crates.py final).\n\n")
        out.write("name\tversion\tsize\tSHA-256 (base64, as in distinfo)\tSHA-256 (hex)\tdistinfo file\n")
        for r in rows:
            out.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}\t{r[5]}/distinfo\n")
        out.write(f"\ncrates: {len(rows)}; size in bytes: {sum(r[2] for r in rows)}\n")
    print(f"final: {len(rows)} crates, all agree with their distinfo files")
    return 0


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "candidates":
        return candidates()
    if len(sys.argv) == 3 and sys.argv[1] == "final":
        return final(sys.argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
