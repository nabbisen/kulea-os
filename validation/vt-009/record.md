# VT-009 The kulea package repository

| Item | Value |
|---|---|
| Task | VT-009 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.2) |
| RFC and Handoff | [RFC 005](../../rfcs/accepted/005-updates-upgrade-repository-offline-packages.md); [H-005-03](../../rfcs/handoffs/005-updates-upgrade-repository-offline-packages/H-005-03-package-repository.md) |
| Date | 2026-12-27. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, no base patch |
| Carried out by | The developer role |
| State | Complete. Every row has a result. Reviewed and accepted on 2026-12-28; the decisions are in section 11 |
| Result | Partly confirmed |

## 1. Question

Test packages are built from a project ports directory with the ports framework of OpenBSD 8.0, signed with test keys, and offered as a second package repository. What do `pkg_add(1)` and `pkg_delete(1)` do with them: which signatures do they accept, from which repository do they take a name, what do they do with an account, a service script, and a sample file, and how do they deliver and change the public keys of the project? The record is evidence for [ADR-0005](../../docs/src/adr/0005-kulea-package-repository-scope.md), [ADR-0020](../../docs/src/adr/0020-release-signing-and-trust-anchors.md), and [ADR-0021](../../docs/src/adr/0021-packaging-of-kulea-software.md).

## 2. Result

Test packages of a project port are built and signed with the framework and the tools of the release, and `pkg_add(1)` accepts and refuses them by their keys as KOS-ARC-06, section 3.2, describes. **The restriction of signers by `-D SIGNER` does nothing.** The order of the package path protects a request by name, **not an installed official package against a dependency on a higher version under its name**, and nothing is printed when a package of an official name is replaced. `pkg_add(1)` ends with 0 when a name is not found, and also when an account could not be created. The account, the service script, and the sample file behave as ADR-0021 expects, except that an identifier held by another account does not stop the installation and that no update or removal stops the daemon. The public keys are delivered and changed by the package tools; a changed old key stays trusted, and removing the key package removes the trust. The bulk build tool builds the port with official dependencies, and a build finds programs that it does not declare.

The words of a result are those of RFC 003, section 5.2.

| Row | Result | In one line |
|---|---|---|
| B-1 | Shown | A port in a project directory builds with the framework unchanged, with the directory in `PORTSDIR_PATH` beside `/usr/ports`, a category directory, and read access for the build users |
| B-2 | Shown | The one line in `infrastructure/db/user.list` is needed; without it, or with another identifier, packaging fails; no other file of the infrastructure differs from the release |
| B-3 | Shown | `pkg_sign(1)` as an unprivileged user signs; the package directory of the framework holds no `index.txt` and no `SHA256` |
| B-4 | Shown for the build with official packages; Shown not to hold for the separation of the dependencies | `dpb(1)` builds the daemon in the chroot; a later build of the run finds a program of a package that it does not declare |
| S-1 | Shown | Packages signed with `kuleatest-80-pkg` and `-81-pkg` are accepted; the installed packing list records signer, date, and address |
| S-2 | Shown | All five are refused with status 1, and no path differs |
| S-3 | Shown not to hold: the restriction that the manual page describes | `-D SIGNER` restricts nothing: both packages are accepted, and nothing is said about the definition |
| S-4 | Shown | A package under an official name, signed with a test key, is accepted; a request by its name replaces the official package and prints nothing |
| R-1 | Shown | `installpath` asks `packages-stable` and then `packages`; a repository written with `%v` and `%a` is asked at that path |
| R-2 | Shown | With official and test, each package comes from the repository that has it; with test alone a missing dependency ends with status 1 and nothing is installed |
| R-3 | Shown | The first entry of the path that has the name wins; `-u` respects the package path of the port, a request by name does not |
| R-4 | Shown | A dependency on a higher version takes the package under the official name from the test repository, although official comes first |
| R-5 | Shown | A name that is not found ends with status 0; `-u` with official alone keeps the test packages and ends with status 1 for those under own names |
| R-6 | Shown | Several forms of a listing are accepted; HTTPS needs the authority in `/etc/ssl/cert.pem`; a listed file that is missing is passed over for an older one without a message |
| R-7 | Shown | A file that exists stops the installation with status 1, also when its content is equal |
| R-8 | Shown | `index.txt` finds a name of the release; the official package `pkglocatedb` gives the paths of all official packages; a path that no official package owns cannot be found by it |
| A-1 | Shown | Account, group, script, and sample file as declared; the service is not enabled |
| A-2 | Shown not to hold for an identifier that another account holds; Shown for the other two cases | An account or group with another identifier is refused; with `60199` under another name the package is installed without its account, status 0 |
| A-3 | Shown | An update keeps a changed configuration file and says so; the daemon is not restarted |
| A-4 | Shown | A removal does not stop the daemon; `-c` also removes the account while the process runs |
| A-5 | Shown | A package that another needs is not deleted, status 1 |
| A-6 | Shown | Files of equal content are neither retrieved in full nor written again |
| T-1 | Shown | The package creates an absent key file and keeps one that exists, equal or different, without a message |
| T-2 | Shown | The change of the series removes the unchanged old keys and adds the new ones; a changed old key file is kept, named, and still trusted |
| T-3 | Shown | Removing the package removes the key files, also those placed before it was installed; packages of the project are refused afterwards |

### 2.1 The table of outcomes

`pkg_add(1)` and `pkg_delete(1)`, each run as a daemon runs it (section 3.2). Every run prints a line "quirks-… signed on …" when the official repository is in the path; it is not repeated below.

| Tool | Outcome | Status | What marks it | Told apart by status and text |
|---|---|---|---|---|
| `pkg_add` | Installed | 0 | Nothing, or "The following new rcscripts were installed: …" | **No**: see the next two lines |
| `pkg_add` | Installed, replacing a package of an official name with one of another signer (S-4, R-3) | 0 | **Nothing** | **No** |
| `pkg_add` | Nothing to install or update (R-3) | 0 | Nothing | **No** |
| `pkg_add` | Updated, changed configuration kept | 0 | "You should also check … (which was modified)" | Yes |
| `pkg_add` | Name not found | **0** | "Can't find …" | By the text only |
| `pkg_add` | Name not found because the listing failed (R-6) | **0** | The message of `ftp(1)`, "empty", "Can't find …" | By the text only |
| `pkg_add` | Failed, nothing changed: dependency not found | 1 | "Can't find …", "can't resolve …" | Yes |
| `pkg_add` | Refused for the signature: not signed | 1 | "unsigned package" | Yes |
| `pkg_add` | Refused for the signature: key not on the system | 1 | "signify: can't open /etc/signify/….pub for reading" | Yes |
| `pkg_add` | Refused for the signature: key of another type | 1 | "signify: incorrect keytype: … is not pkg" | Yes |
| `pkg_add` | Refused for the signature: other key under the name | 1 | "signify: verification failed: checked against wrong key" | Yes |
| `pkg_add` | Refused, content changed | 1 | "Error while reading header"; **the signature is not named** | **No**: not from a damaged file |
| `pkg_add` | Refused for a file that exists | 1 | "Collision in …: the following files already exist", with owner or "same checksum" / "different checksum" | Yes |
| `pkg_add` | Refused for an account or group with another identifier | 1 | "user _kuleatest does not match", "group _kuleatest does not match" | Yes |
| `pkg_add` | Identifier held by another account: installed **without the account** | **0** | "useradd: uid 60199 is already in use" among the lines | By the text only |
| `pkg_add` | Failed, part installed: a dependency stays (A-2, R-4) | 1 | The message of the failure; the dependency is not named as left | **No**: not from a failure with nothing changed |
| `pkg_add` | Refused, conflict with an installed package (R-4) | 1 | "because of conflicts (…)" | Yes |
| `pkg_add` | Update found no candidate (R-5) | 1 | "Couldn't find updates for …" | Yes |
| `pkg_delete` | Removed | 0 | "You should also run /usr/sbin/userdel …", "… groupdel …", "You should also remove … (which was modified)" | Yes |
| `pkg_delete` | Removal refused: needed | 1 | "can't delete … without deleting …" | Yes |
| both | Restart required | | Not produced in any row | |

Each line marked **No** is a finding. The first three are one: status 0 and no text is what a plain installation, the replacement of an official package, and a request with nothing to do give alike. No restart of the system is asked for by any of them.

### 2.2 The commands of building and signing

On `vt009-b`, as `tester`, with the line `PORTSDIR_PATH=/usr/ports:/usr/ports/mystuff:/home/kulea-ports` in `/etc/mk.conf`:

```text
cd /home/kulea-ports/kulea/PORT && make [VARIABLES] package
pkg_sign -v -s signify2 -s /home/tester/keys/kuleatest-80-pkg.sec -o OUT -S IN
```

The keys were made with `signify -G -n` ([`job-keys.sh`](./job-keys.sh)).

### 2.3 From which repository each package came (rows R)

"official" is `http://10.0.2.100/pub/OpenBSD/8.0/packages/amd64/`; `test`, `own`, `r4`, `r4own`, `s80` are the test repositories of section 3.3. `quirks` is taken from the official repository in every case that has it, and is left out.

| Case | `PKG_PATH` | Request | Package | From | Signer |
|---|---|---|---|---|---|
| R-1, R-2 | official, test | `pkg_add kulea-test-daemon` | the daemon | test | `kuleatest-80-pkg` |
| | | | `json-c` | official | `openbsd-80-pkg` |
| | | | `py3-atspi` | installed before, official | `openbsd-80-pkg` |
| R-1 | `installpath`, test | `pkg_add kulea-test-daemon` | none installed: `json-c-0.19p0` of `packages-stable` is not in the copy | | |
| R-1 | `installpath`, test | `pkg_add kulea-test-same` | `kulea-test-same` | test | `kuleatest-80-pkg` |
| R-2 | test | `pkg_add kulea-test-daemon` | none installed | | |
| R-3 | official, test | `pkg_add -u xfce4-xkb` | none | (0.9.0p0 stays) | |
| R-3 | official, test | `pkg_add xfce4-xkb` | 0.9.0p0 | official | `openbsd-80-pkg` |
| R-3 | test, official | `pkg_add -u`, `pkg_add` | 99.0 | test | `kuleatest-80-pkg` |
| R-3 | official, own | `pkg_add -u`, `pkg_add` | as for official, test | official | `openbsd-80-pkg` |
| R-3 | own, official | `pkg_add -u xfce4-xkb` | none: the file of `own` is retrieved and passed over | | |
| R-3 | own, official | `pkg_add xfce4-xkb` | 99.0 | own | `kuleatest-80-pkg` |
| R-4 | official, r4 | `pkg_add kulea-test-daemon` | the daemon; `xfce4-xkb` 99.0 | r4 | `kuleatest-80-pkg` |
| | | | `json-c` | official | `openbsd-80-pkg` |
| R-4 | s80, official; then official, r4 | `pkg_add`; `pkg_add -u kulea-test-daemon` | the daemon anew; `xfce4-xkb` 99.0 | r4 | `kuleatest-80-pkg` |
| R-4 | official, r4own | `pkg_add kulea-test-daemon` | `json-c` only; the rest fails | official | `openbsd-80-pkg` |
| R-5 | `installpath` | `pkg_add -u` | the updated packages of the release | `packages-stable`, `packages` | `openbsd-80-pkg` |
| R-7 | test, official | `pkg_add kulea-test-clash` | none installed | | |

The requests of each run, in order, are in its `service.log` and `*.net` under [`evidence/`](./evidence/). No run of `pkg_add` asked a repository for `index.txt`, `SHA256`, or `SHA256.sig`.

## 3. Environment

### 3.1 Host and guests

The host is that of the record of [VT-032](../vt-032/record.md), section 3. The processor model is not published. Every run of a guest ran under [`guard.py`](../vt-027/guard.py), one guest at a time, and no guest had a route beyond the service of the rig.

| Guest | Made from | State at the start of its rows | Image and variable store, SHA-256 |
|---|---|---|---|
| `vt009-b` (builds, holds the keys, signs) | `vt032-build` of VT-032, copied | the framework configuration of VT-032, the agent of the rig, `/etc/installurl` of the service, the seven test keys | `aeb87da86630b1ff8008e7733d560ae8653ecef57b3d1027c857442695ad0385`, `7722fa3cffd615e6c3bf72f0b5569ec33f97fc83e39f33b12789f0454a90fd8a` |
| `vt009-d` (installs) | `vt015-d` of VT-015, copied | the desktop of the profile, no base patch, the four public keys of 80 and 81 in `/etc/signify` | `6177534cdd8c638d7f6fc19281a17273a2361e21b68d9610a3efddcb9b9b74ed`, `6f8b09c473f8041e0ea56e739d98d5d29ddf10cd9808fc87695e37d6fae7f2af` |

`vt009-d` has the base image `vt032-g` (`157d56f078618d07360763a326ca681dad3e879334ed84a1ee1fbfc847a3af68`). The states of `vt032-build` and `vt015-d` are unchanged. Every row starts from the state above, with `snapshot`. Accounts of the guests (test data): `root` with `rig-root-password`, `tester` with `rig-user-password`.

### 3.2 The conditions of a run

As in the record of [VT-007](../vt-007/record.md), section 3.2: a job of the agent of the rig runs each command as `rc.d(8)` runs a daemon (`su -fl -c daemon -s /bin/sh root -c "COMMAND"`), without a terminal, standard input from `/dev/null`, with the requests captured in the guest and the measurement of [VT-027](../vt-027/record.md) before and after where a row states "no path differs". The exit status, both outputs, the time, and the requests with their sizes are recorded.

### 3.3 The test repositories and the keys

[`50-repo.py`](./50-repo.py) lays the signed packages out as `vt-009/NAME/8.0/amd64/` of the service, each with a listing of the form that the rig gives for the package directory of OpenBSD:

| Repository | Holds |
|---|---|
| `test` | the daemon 0.1.0, `kulea-test-same` 0.1.0, `kulea-test-clash`, `xfce4-xkb` 99.0 (official package path), `kulea-test-config` 80.0.0 |
| `updated` | the daemon 0.1.0 and 0.2.0, `kulea-test-same` 0.1.0 and 0.2.0, `kulea-test-config` 80.0.0 and 81.0.0 (signed with `81`) |
| `own` | `xfce4-xkb` 99.0 with the package path `kulea/official-name` |
| `r4`, `r4own` | the daemon that needs `xfce4-xkb>=99`, with the one or the other `xfce4-xkb` |
| `s80`, `s81`, `s82`, `s00`, `smedia` | the daemon 0.1.0, signed with that key (`smedia`: `kuleatest-80-media`) |
| `unsigned`, `changed` | the daemon not signed; the daemon of `s80` with one byte in the middle changed |
| `absolute`, `ghost` | the daemon, with links as absolute paths; with a listed file that is not there |

Seven keys were made in `vt009-b`: `kuleatest-80`, `-81`, and `-82`, each `-pkg` and `-media`, and `kuleatest-00-pkg`. The private keys did not leave that guest, and the guest is deleted with them. No key, no checksum of one, no package, and no checksum of a signed package is committed.

### 3.4 The test ports

The ports are under [`ports/kulea/`](./ports/kulea/); the sources under [`source/`](./source/).

| Port | Versions | What it holds |
|---|---|---|
| `kulea-test-daemon` | 0.1.0, 0.2.0 | a daemon that waits; `_kuleatest` (60199, in the form that names the identifier), `@rcscript`, a `@sample` configuration, a data file, a manual page; needs `x11/gnome/py-atspi` (installed on `vt009-d`) and `devel/json-c` (not installed). 0.2.0 differs in the data file and the sample only |
| `kulea-test-config` | 80.0.0, 81.0.0 | the package and media keys of 80 and 81, and of 81 and 82, each as `@sample` into `/etc/signify`; its distfile is made in the guest |
| `kulea-test-same` | 0.1.0, 0.2.0 | three data files of 5 MB, the same in both |
| `kulea-test-clash` | 0.1.0 | one path that `bzip2` owns, one existing path that no package owns, one new path |
| `official-name` | `xfce4-xkb` 99.0 | **the official name chosen** (0.9.0p0 is installed on `vt009-d`), one file |
| `kulea-test-first`, `kulea-test-second` | 0.1.0 | row B-4: one declares `archivers/bzip2`, the other runs its program without declaring it |

## 4. Artifacts

| What | Where stated |
|---|---|
| The installation sets, the ports tree, and the packages of the build host | record of [VT-032](../vt-032/record.md), section 4 |
| The packages of the desktop guest | record of [VT-015](../vt-015/record.md), section 4 |
| The updated packages of the release | record of VT-007, section 4 |
| Added by this task to the local copy, checked against the signed list: `pkglocatedb-1.5.tgz`, 11,210,321 bytes, SHA-256 `83972271d67c887ad66d3b4ae0ce9b2b47df05ab92a02931e722aff9a390c7c7` | here |

## 5. Procedure

Each command runs from the project root. A command that starts a guest runs under `python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`. With keys of its own, another run gives other keys, signatures, and packages.

1. `python3 -I -B validation/vt-009/distfile.py`: the distribution files and their `distinfo`.
2. `python3 -I -B validation/vt-009/20-guest.py make`, `setup-b`, `stage vt009-b keys`: the two guests and the keys.
3. `python3 -I -B validation/vt-009/40-rows.py b12 b3`: the rows B-1 to B-3. `40-rows.py` lists each run with its guest, job, case, and time limit.
4. `python3 -I -B validation/vt-009/20-guest.py stage vt009-d keysin FILE...`, with the four public keys of 80 and 81 from the run of step 2.
5. `python3 -I -B validation/vt-009/50-repo.py`: the test repositories.
6. `python3 -I -B validation/vt-009/40-rows.py RUN...`: the rows S, R, A, T, and B-4.
7. `python3 -I -B validation/vt-009/60-evidence.py RUN...`: the evidence.

## 6. Observations

### 6.1 Building and signing (B)

- **O-1.** A project ports directory works from the environment of `make` as well as from `/etc/mk.conf`. Without `/usr/ports` in the path the dependencies are not found; a port directly in an entry of the path, without a category directory, is refused; a directory that the build users cannot read fails at extraction.
- **O-2.** `make package` does not install the run dependencies.
- **O-3.** Without the line of the account registry, packaging ends with status 2 at `checksumming`, "not registered"; with the identifier 60198 with "id mismatch". The infrastructure differs from the release archive in that one line only, and after its removal in nothing.
- **O-4.** `pkg_info(1)` reads nothing from a signed file whose key it does not trust. With the key in `/etc/signify`, `pkg_info -f` shows no signer, and `pkg_info -C` prints "No digital signature" for a file that it has verified. Signer and date stand in the comment of the gzip header; `pkg_add` adds them to the installed packing list.
- **O-5.** The framework refuses, without a new `REVISION`, a packing list that differs from the one that it registered for the same name, and a version older than a registered one. It refuses a `distinfo` file that holds a distribution file of another version.
- **O-6.** A dependency `x11/xfce4/xfce4-xkb>=99` cannot be declared: `pkg_create` resolves the path to the official port, whose version does not match.

### 6.2 Signatures (S)

- **O-7.** A refused package leaves no path changed, and its dependencies are not requested.
- **O-8.** `-D SIGNER` has no effect in both directions, as KOS-ARC-06, section 3.2, rule 3, states from the sources.
- **O-9.** `pkg_add -I -x xfce4-xkb`, with a test repository alone in the path, replaces the installed official 0.9.0p0 with 99.0 of the test key, status 0, without output. The signers of all installed packages, read with `grep -h "^@signer" /var/db/pkg/*/+CONTENTS | sort | uniq -c` in 0.0 s: 236 `openbsd-80-pkg`, 1 `kuleatest-80-pkg`.
- **O-10.** An installation that is accepted asks for the file of the test package twice.

### 6.3 Repositories (R)

- **O-11.** When the first entry of the path has the name, later entries are not asked for it, and nothing is printed about the other.
- **O-12.** `installpath` asks `packages-stable/amd64/` before `packages/amd64/`. When the first holds a newer version whose file is missing, `pkg_add` does not fall back to the version of the second ("can't resolve"). Within one repository it does fall back: with a listed 0.2.0 that is missing, it installs 0.1.0 without a message.
- **O-13.** `pkg_add -u` passes over a candidate whose package path differs from that of the installed package; `pkg_add` by name does not.
- **O-14.** A dependency on a higher version of an official name is met from the second repository, although the official one comes first: the official package is replaced without a message. With the other package path it fails as a conflict, and the dependency `json-c`, installed for the same request, stays.
- **O-15.** `pkg_add -u` of an installed package whose two builds of one version differ in their dependencies prints "exists in two non-comparable versions" and "Someone forgot to bump a REVISION", and updates, status 0.
- **O-16.** `pkg_add -u` of everything with the official repository alone neither replaces nor mentions `xfce4-xkb` 99.0 of the test key. It reports the packages under own names as "Couldn't find updates", status 1; the same 18 packages of the release and `quirks` are updated as without them.
- **O-17.** A listing is read for its links that end in `.tgz`. The path of a link is dropped: the file is asked beside the listing.
- **O-18.** HTTPS without the authority in `/etc/ssl/cert.pem`: "certificate verification failed", "empty", "Can't find …", status 0.
- **O-19.** A collision is reported with the owning package for a path of another package, and with "same checksum" or "different checksum" for a path that no package owns; both stop the installation.
- **O-20.** The names of the test packages against `index.txt` (1,000,382 bytes, 13060 package files): `xfce4-xkb` only. The paths against `/usr/local/share/pkglocatedb` of `pkglocatedb-1.5` (37,184,986 bytes), read with `pkg_locate(1)` in 1.4 s: `bzip2.1` is in `bzip2-1.0.8p0`; no other path is in an official package, also not the existing path that no package owns.

### 6.4 Account, service, and files (A)

- **O-21.** The account is made with the login class `daemon`.
- **O-22.** With the identifier `60199` held by another account, `useradd(8)` fails, the message is printed, and `pkg_add` installs the package and ends with status 0. The account does not exist afterwards; the group does.
- **O-23.** An account or group with another identifier stops the installation; the dependency stays.
- **O-24.** An update replaces an unchanged configuration file with the new sample and keeps a changed one. The daemon is not restarted: the same process runs on. The program is the same file in both versions, so a changed program was not examined.
- **O-25.** `pkg_delete` removes the files and not the process, the account, or the group, and leaves the name of the service in `pkg_scripts` of `/etc/rc.conf.local`. It keeps a changed configuration file. With `-c` it removes the account, the group, and also the changed file; the process runs on under an identifier that has no account.
- **O-26.** Directories that other files share are kept, with "Error deleting directory …: Directory not empty", status 0.
- **O-27.** In an update, files whose content does not change keep their inodes. `kulea-test-same`, a file of 5.0 MB with the same content: three requests that end early, together 0.9 million bytes.

### 6.5 Keys (T)

In every case the four key files of the series 80 and 81 stood in `/etc/signify` before the package, as the site set would place them. Files were compared with `cmp(1)`; only "equal", "different", name, size, and mode were written out.

- **O-28.** At installation an absent key file is created, and one that exists is left as it is, also when it differs from the copy of the package. `pkg_add` prints nothing in any of the three cases.
- **O-29.** The update from 80.0.0 to 81.0.0, signed with `kuleatest-81-pkg`, removes the two files of the series 80, writes those of 81 anew with the same content, adds those of 82, and prints nothing. Afterwards a package signed with `kuleatest-82-pkg` is accepted and one signed with `kuleatest-80-pkg` refused.
- **O-30.** When the comment line of `kuleatest-80-pkg.pub` was changed, the update keeps the file, prints "You should also check /etc/signify/kuleatest-80-pkg.pub (which was modified)", and a package signed with `kuleatest-80-pkg` is **still accepted**.
- **O-31.** `pkg_delete`, with and without `-c`, removes all four key files and prints nothing. A test package signed with `kuleatest-80-pkg` is then refused.

### 6.6 The bulk build (B-4)

The build directory and the settings are those of VT-032 (`/usr/obj` mounted again with `dev` and `wxallowed`, mode 0755 for the run, the lines of `proot-conf.txt`). Beyond them the run needed: the line `PORTSDIR_PATH` in the `mk.conf` of the chroot; a copy of the project ports in the chroot; the line of the account registry, added before `proot(1)` copies the ports tree; and the official packages of the dependencies, 34 files, in `packages/amd64/all` and `no-arch` of the chroot.

- **O-32.** `dpb(1)` builds `kulea-test-daemon` and the two other ports; it takes `json-c`, `py3-atspi`, `bzip2`, and what they need as packages that are present.
- **O-33.** `bzip2`, installed for the first port, is still in the chroot when the second is built: "the undeclared program is found".
- **O-34.** `dpb(1)` passes `FETCH_PACKAGES=No` to the framework (`infrastructure/lib/DPB/Job/Port.pm`), so the framework does not retrieve missing packages under it. The files were retrieved and verified by `pkg_add(1)` on the build host with `PKG_CACHE` and placed by the job.
- **O-35.** `dpb(1)` also asks for the distribution files of ports of the dependency graph, from their master sites, which the guest cannot reach; it reports many errors, builds the three ports, and ends with status 0 after 11 minutes.

## 7. Differences

1. One `distinfo` file for each version (`CHECKSUM_FILE` in the fragment of the category), because of O-5.
2. A second build of the package under the official name, with the package path of this task's port: without it row R-3 could not tell the order of the path from the filter of O-13.
3. The daemon of row R-4 names `kulea/official-name>=99`, because of O-6.
4. Row R-1 has two runs with `installpath`: the one with the daemon could not install, because `packages-stable` names `json-c-0.19p0`, which the local copy does not hold, and whose file on the mirror does not match the signed list that the copy holds. It was not added, and the list was not changed. The second run takes a package without dependencies.
5. Row R-5 uses test packages without dependencies for the same reason.
6. For row B-3 the two package keys were placed in `/etc/signify` of `vt009-b` during the run, to read the signed files.
7. Row B-3 was run eight times: three runs stopped on O-5 and O-6, one on an output name that the transfer of the rig refuses, and three were repeated to read signer and date. The result is of the last run.
8. Row B-4: the undeclared program is run by a second small port that declares the first, not by a variant of the daemon's port, so that the daemon is built unchanged in the same run.

## 8. Limits

- The result of each case is of one run (RFC 003, section 5.7). Row B-3 was run eight times, and row R-1 has two runs (differences 4 and 7).
- Every key, package, and repository is a test one. The rows do not show what a key of the project or its custody does.
- The repositories are directories of the service of the rig, of `httpd(8)` in the guest, or over its loopback address. No repository on a network of its own was examined.
- One official name and one account identifier were used. The daemon does nothing; a daemon that holds files or sockets was not examined.
- Row A-3 shows that the process is not restarted, not what a changed program file would do to a running process.
- The key files of the series 82 were not placed beforehand in any row.

## 9. Proposed consequences

For the architecture role; no document is changed by this task.

**ADR-0005 and KOS-ARC-06**

1. The order "official, then kulea" holds for a request by name (O-11). It does not protect an installed official package when a package of the second repository needs a higher version under an official name (O-14). The check of the signer after each operation (KOS-ARC-06, section 3.2, rule 5) is therefore the control that catches it, and it has to run after installations and updates alike.
2. A tool of the project cannot take success from the exit status of `pkg_add(1)` (O-12, O-18, O-22): it reads back the installed packages, their signers, and the accounts.
3. `-D SIGNER` is confirmed to do nothing (O-8). ADR-0005, section 7, item 6, has the report to OpenBSD follow from this.
4. `pkg_add -u` with the official repository alone keeps a package of another signer (O-16). Leaving the project repository does not undo an installation.
5. KOS-ARC-06, section 6.2, item 3: a listing with links to the files suffices; the automatic index of `httpd(8)` is accepted (O-17).
6. The comparison of names at build time reads `index.txt`; that of paths can read `pkglocatedb` (O-20).

**ADR-0021**

7. `PORTSDIR_PATH` with the project directory beside `/usr/ports`, a category directory, and the line of the account registry are what a build of the project needs (O-1, O-3).
8. The form of `@newuser` that names the identifier does not refuse an identifier that another account holds (O-22). The conformance test, or the tool after an installation, has to check that the account exists with its identifier.
9. An update does not restart a service and a removal does not stop one (O-24, O-25): the tool of the project does both, and disables the service before a removal.
10. A failed installation can leave dependencies (O-14, O-23).

**ADR-0020**

11. The package delivers the keys through `@sample`, and this keeps a file that exists without saying so (O-28). That the delivered keys are the ones on the system has to be checked by comparison, not taken from the installation.
12. The rollover works by the package tools (O-29). An old key file that was changed, even in its comment line, stays trusted (O-30): the end of trust of a series needs a check of `/etc/signify`, not only the update of the package.
13. Removing the package removes the trust, also of keys that the installation placed (O-31). The package needs protection from removal, and the recovery of WF-07 (KOS-SEC-05, section 6.4) cannot come from the project repository, whose packages are then refused.

**KOS-OPS-01**

14. Section 5.2, item 2: a port can see more than its declared dependencies, since what an earlier build installed stays in the chroot (O-33). Whether a setting of `dpb(1)` or a chroot for each port prevents it was not examined.
15. The retrieval of official packages that the framework offers is switched off by `dpb(1)` (O-34). The release procedure places them in the repository of the chroot after verifying them, since the framework installs from that directory without a signature check.

## 10. Coverage

| Row | Run | Evidence |
|---|---|---|
| B-1, B-2 | `b12` | [`evidence/b12/`](./evidence/b12/) |
| B-3 | `b3` | [`evidence/b3/`](./evidence/b3/) |
| B-4 | `b4` | [`evidence/b4/`](./evidence/b4/) |
| S-1 to S-4 | `s1-80`, `s1-81`, `s2-*`, `s3-*`, `s4` | the directory of each run |
| R-1, R-2 | `r1-address`, `r1-installpath`, `r1-installpath-same`, `r2-test-alone` | the same |
| R-3, R-4 | `r3-*`, `r4-add`, `r4own-add`, `r4-update` | the same |
| R-5 to R-8 | `r5-*`, `r6-*`, `r7-*`, `r8` | the same |
| A-1 to A-6 | `a1`, `a2-*`, `a3-*`, `a4-*`, `a5`, `a6` | the same |
| T-1 to T-3 | `t1-*`, `t2`, `t2-edited`, `t3`, `t3-purge` | the same |

## 11. Decisions

Taken by the architecture role at its review on 2026-12-28, and entered in the documents with version 0.17.0 of the project.

| Proposed consequence | Decision |
|---|---|
| 1 | Taken. KOS-ARC-06, section 6.3, states it, and the signer check of section 3.2, rule 5, reads every installed package |
| 2, 8 | Taken: KOS-ARC-06, section 3.2, rule 6. The read-back includes the accounts and groups |
| 3 | Recorded in KOS-ARC-06, KOS-SEC-06, and ADR-0005. Whether it is reported to OpenBSD is a decision of the project owner |
| 4 | Recorded in KOS-ARC-06, section 6.3. How a replaced official package is put back was not examined and is open |
| 5, 6 | Taken: KOS-ARC-06, sections 6.2 and 6.4 |
| 7 | Recorded: KOS-OPS-01, section 5.2, and the header of ADR-0021 |
| 9 | Recorded in KOS-ARC-06, section 4.5. How the helper restarts a daemon of the project is not decided with this version |
| 10 | Recorded: KOS-ARC-06, section 3.2, rule 6 |
| 11, 12 | Taken as a comparison of the key files after every package operation (KOS-SEC-06, section 3.1, item 5). What removes a changed key file of a series that has ended is not decided with this version |
| 13 | Taken in part: the package of the helper requires the key package (KOS-SEC-06, section 3.1, item 6). How the keys are put back is not decided with this version |
| 14, 15 | Recorded: KOS-OPS-01, section 5.2, and KOS-SEC-06, section 7.2. Which setting separates the dependencies was not examined and is open |
