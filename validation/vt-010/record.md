# VT-010 Installation of packages without a network

| Item | Value |
|---|---|
| Task | VT-010 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.2) |
| RFC and Handoff | [RFC 005](../../rfcs/accepted/005-updates-upgrade-repository-offline-packages.md); [H-005-04](../../rfcs/handoffs/005-updates-upgrade-repository-offline-packages/H-005-04-offline-packages.md) |
| Date | 2026-12-28. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, no base patch |
| Carried out by | The developer role |
| State | Complete. Every row has a result. Reviewed and accepted on 2026-12-29; the decisions are in section 11 |
| Result | Partly confirmed |

## 1. Question

Which packages does a default installation need, how many and how large are they, and can `pkg_add(1)` install them without a network from directories of a local medium, verifying every signature? The record is evidence for the package set of the installation image ([KOS-ARC-05](../../docs/src/architecture/install-boot-storage.md), section 2.1; [KOS-OPS-01](../../docs/src/operations/build-release.md), section 6.4), for NFR-PRF-003, and for FR-INS-013.

## 2. Result

**Every sum of this record is of the working set**, which [`names.txt`](./names.txt) lists with the line that names each package. It is a means of the measurement and no decision; no sum is the size of a default application set.

**The working set is larger than any default installation by one input method framework.** It holds both candidates, IBus and fcitx5 with their Anthy engines, so that the closure of each is installed. No document selects one, and the frameworks and the language packs are installed only when a language needs them ([KOS-ARC-04](../../docs/src/architecture/desktop.md), section 3.2). An image holds one framework.

The working set is 337 packages: 334 official packages and the three signed test packages, 1,437,199,604 bytes of package files. **It installs without a network from two directories of a medium in one run of `pkg_add(1)`**, every signature verified, and the run installs exactly the closure that was computed before. It takes about 4.46 GiB of `/usr/local`, more than the automatic layout of the installer on the disk of the guest leaves to others than `root`. **What `pkg_add(1)` prints and returns does not say whether the set is complete:** without `quirks` on the medium it ends with status 0 and says nothing, and after a damaged package it ends without naming what is missing. **Packages installed from a medium are updated from a repository like others, but on the disk of the guest no room is left to do it** after the working set.

The words of a result are those of RFC 003, section 5.2.

| Row | Case | Result | In one line |
|---|---|---|---|
| C-1 | | Shown | 337 packages, 1,437,199,604 bytes as the medium holds them |
| C-2 | | Shown, by computation | The 18 candidates of the five open functions add from 0.2 MiB to 958.3 MiB |
| C-3 | | Shown | Between 4,137.4 and 5,146.6 MiB of 7,000 remain for the rest of the image |
| I-1 | installation | Shown | 337 packages, status 0, from two directories named in `PKG_PATH`, no listing file |
| I-1 | duration | Shown | 72.4 s, in a run whose timed installation no pause of the heat guard touched |
| I-2 | a package of the release removed (`libffi`) | Shown | Status 1, the missing file is named, the 142 packages not installed are listed, the other 195 are installed |
| I-2 | `quirks` removed | Shown not to hold: that a missing package of the set is reported | **Status 0 and nothing printed**; 335 packages installed, `quirks` and `updatedb` are not |
| I-3 | one byte changed, single request | Shown | Refused, status 1, "Error while reading header" |
| I-3 | not signed, single request | Shown | Refused, status 1, "unsigned package" |
| I-3 | signed with `kuleatest-00-pkg`, single request | Shown | Refused, status 1, the public key is not on the system |
| I-3 | official package changed, single request | Shown not to hold: that a refused package leaves nothing installed | Status 1; `partial-xz-5.8.5` is left, no file of it differs in content |
| I-3 | not signed, signed with `kuleatest-00-pkg`: as a part of the run of I-1 | Shown | Refused, status 1, the package is named; the other 336 are installed |
| I-3 | one byte changed, as a part of the run of I-1 | Shown | Refused, status 1; **the run ends there**: the two packages requested after it are not installed and no line names them |
| I-3 | official package changed, as a part of the run of I-1 | Shown not to hold: that the rest of the set is installed or named | Status 1; **the run ends at `xz`**: 12 of 337 packages, `partial-xz-5.8.5` among them; no line names the 325 that are missing |
| I-4 | signed file | Shown | Installed; without `PKG_PATH`, dependencies are not looked for beside the file |
| I-4 | unsigned file, changed file | Shown | Refused, status 1 |
| I-5 | both versions in the directory | Shown | The updated package is installed; nothing is printed about the choice |
| I-5 | the release directory alone | Shown | The package of the release is installed |
| I-6 | after I-1 | Shown | Nothing is changed, status 1; the local copy holds no newer package that can be taken |
| I-6 | medium of release packages, the disk as it is | Shown not to hold: that the installed set can be updated on this disk | Refused, `/usr/local` is not large enough; no path differs |
| I-6 | the same with `/usr/local` on a larger partition | Shown | The 18 packages with a newer version are updated from the service, as VT-007 saw |

### 2.1 Three sums of row C-3

The file sets of the release in the local copy are 831,980,229 bytes (793.4 MiB). 1 MiB is 1,048,576 bytes; the limit of NFR-PRF-003 is read as 7,000 MiB. The package bytes are those of the files as the medium holds them.

| Case | Packages | Package bytes | MiB | Remains of 7,000 MiB |
|---|---|---|---|---|
| The working set (both frameworks) | 337 | 1,437,199,604 | 1370.6 | 4835.9 |
| Smallest candidates of the open functions: `abiword` with `gnumeric`, `zathura` with its Poppler plugin, `parole`, `xarchiver`, `galculator` | 325 | 1,111,415,477 | 1059.9 | 5146.6 |
| Largest candidates: `calligra`, `atril`, `vlc`, `engrampa`, `gnome-calculator` | 444 | 2,169,667,234 | 2069.2 | 4137.4 |

The smaller sums of the working set with one framework, as an image would hold it: with IBus only 331 packages, 1356.1 MiB, 4850.4 remaining; with fcitx5 only 334 packages, 1356.7 MiB, 4849.9 remaining.

**Every sum above is of a mixture of versions**: the updated package where the local copy holds one, and the package of the release otherwise. [`evidence/closure/sums.txt`](./evidence/closure/sums.txt) names the 18 updated packages taken and the 13 names of the closure for which `packages-stable` lists a newer package that the medium does not hold; one of the 13, `harfbuzz`, is in the local copy and not taken (O-3). An image built under KOS-OPS-01, section 6.4, holds other versions and so another sum.

The record does not judge whether what remains suffices; VT-002 and VT-033 measure the rest. These are sums of package files. The installed size is another number (O-6).

### 2.2 The command of the installation

```text
PKG_PATH=/mnt/medium/official/:/mnt/medium/kulea/ pkg_add -I -x xfce xfce4-power-manager xfce4-xkb noto-cjk orca speech-dispatcher espeak toad xfce4-screenshooter ibus ibus-gtk4 ibus-anthy fcitx fcitx-gtk fcitx-anthy firefox-esr thunderbird libreoffice atril mpv xarchiver galculator firefox-esr-i18n-ja thunderbird-i18n-ja libreoffice-i18n-ja kulea-test-daemon kulea-test-same kulea-test-config
```

The medium is mounted read-only. Each directory is written with its path and a final slash. Neither needs a listing file or a layout by release and architecture. With `PKG_PATH` set to the two directories, no address was asked: the capture shows no packet for port 53, 80, or 443 on the adapter and none for port 53 on the loopback interface.

### 2.3 The table of outcomes, continued for a local directory

`pkg_add -I -x`, each run as a daemon runs it (section 3.2), with `PKG_PATH` of directories of the medium; the rows of `pkg_add -u` are the update from the service after such an installation (I-6). Every run prints "quirks-7.228 signed on …".

| Outcome | Status | What marks it | Told apart by status and text |
|---|---|---|---|
| Installed | 0 | Nothing, or "The following new rcscripts were installed: …" and the notes of packages | **No**: nothing printed also when another version than expected was taken (I-5) |
| Installed, the path of a file named, no `PKG_PATH` | 0 | **Standard error holds three errors of `ftp(1)`** about the address of `/etc/installurl` | By the text only |
| Failed, part installed: a needed package missing (`libffi`) | 1 | "Can't find libffi-3.8.0", "Couldn't install …" with the 142 names | Yes, from the names |
| Failed, nothing of the request installed: not signed | 1 | "unsigned package" | Yes |
| Failed, nothing of the request installed: key not on the system | 1 | "signify: can't open /etc/signify/….pub for reading" | Yes |
| Failed, nothing of the request installed: content changed | 1 | "Error while reading header" with the path; the signature is not named | **No**: not from a damaged file |
| Failed, part installed: an official archive changed | 1 | "Premature end of archive", "Installation of xz-5.8.5 failed, partial installation recorded as partial-xz-5.8.5" | Yes |
| Failed, part installed: one package of a run refused, not signed or key missing | 1 | "unsigned package" or "signify: can't open …", "Couldn't install …" with the name | **No**: not by status from "nothing installed" |
| Failed, part installed: **the run ended** at a package with changed content | 1 | "Error while reading header" or "Premature end of archive"; **the packages that are not installed are not named** | **No**: what is missing is not told |
| Installed, `quirks` not on the medium | **0** | **nothing** | **No**: not from "Installed" |
| `quirks` not installed, **the request installed** (`updatedb` missing from the medium) | 1 | "Can't install quirks-7.228: can't resolve updatedb-0p0", "Couldn't install quirks-7.228 updatedb-0p0" | By the text only |
| `pkg_add -u`: 18 packages updated, one not | 1 | "Couldn't find updates for …", "Couldn't install harfbuzz-14.5.1", "Updating font cache: ok"; no updated package is named | **No**: see the next line |
| `pkg_add -u`: nothing updated, one not | 1 | The same lines without "Updating font cache: ok" | **No** |
| `pkg_add -u`: no room | 1 | "… is not large enough (file)", "Couldn't install …" with the names | Yes |
| Nothing to install | — | not produced for a local directory | |
| Restart required | — | no output names it | |

Each line marked **No** is a finding.

### 2.4 What matters for the design

1. **The exit status does not say whether the request was met.** Status 1 goes with "nothing of the request installed", with "part installed", and with "installed" (`i2-updatedb`).
2. **A refused request still changes the system:** `quirks` and `updatedb` are installed first and stay.
3. **A medium has to hold `quirks` and what it needs**, which no name of a package set says. Without `updatedb` the run ends with status 1 and says so; without `quirks` it ends with 0, says nothing, and the system has neither.
4. **A damaged package ends the whole run of `pkg_add(1)`** at that point, and the names not installed are not listed. With the official package `xz` changed, 12 of 337 packages are installed.
5. **A request for a local file without `PKG_PATH` asks the address of `/etc/installurl`**, waits for it, and does not look beside the file (`i4-daemon`, `i4-same`).

## 3. Environment

### 3.1 Host and guests

The host is that of the record of [VT-032](../vt-032/record.md), section 3. The processor model is not published. Every run of a guest ran under [`guard.py`](../vt-027/guard.py), one guest at a time.

| Guest | Made from | State at the start of each row | Image and variable store, SHA-256 |
|---|---|---|---|
| `vt010-s` | `vt007-s` of VT-007, copied | no package, no base patch; the four public test keys of 80 and 81 in `/etc/signify`; `/etc/installurl` as the installation left it, `https://cdn.openbsd.org/pub/OpenBSD`; the agent of this task | `2c2f115755dffced7805eac717cf0d84a95757171a2960c482726a7a874dd37b`, `4013b7bb3316099440ff82b44dff708a4d028c3df099b0d0c3c39b031e03f38a` |

Every row starts from that state, with `snapshot`. The state of `vt007-s` is unchanged. The disk has 40 GB with the automatic layout of the installer and no free space; `/usr/local` has 4,894,334 blocks of 1 KiB. Accounts of the guest (test data): `root` with `rig-root-password`, `tester` with `rig-user-password`.

### 3.2 The conditions of a run

As in the record of [VT-007](../vt-007/record.md), section 3.2: a job of an agent runs each command as `rc.d(8)` runs a daemon (`su -fl -c daemon -s /bin/sh root -c "COMMAND"`), without a terminal, standard input from `/dev/null`, with the requests captured in the guest and the measurement of [VT-027](../vt-027/record.md) before and after. Each request that succeeds is also run at the console. The medium is not mounted while a measurement runs.

**Without a network.** The guest of the rig has a network adapter and no file of the rig is changed. In the rows of group I the job cuts the link of the adapter over the control socket of the rig (`set_link`) before its first command and waits until the guest reads "no carrier". The service of the rig runs, and its log shows no request. The requests of the guest are captured on the adapter; in the cases `i1*`, `i2-*`, the runs of I-3 as part of I-1, `i3-official`, `i4-daemon`, and `i4-same` also on the loopback interface, where the resolver asks when the guest has no name server (O-10).

**Pauses.** The heat guard paused runs. A duration is stated without the pauses, and a timed installation that a pause touched was taken again.

**The end of each wait.** A run of a row ends at 5,400 s of the clock of the rig at the latest, a command at the console at 3,600 s.

### 3.3 The medium

A disk image with one FFS filesystem, made in a guest that keeps nothing, attached to `vt010-s` as a second disk, and mounted read-only at `/mnt/medium`. It holds `official/`, the closure of the working set, and `kulea/`, the three signed test packages of VT-009. No listing file. [`40-media.py`](./40-media.py) makes the medium of the rows and its changed copies; [`evidence/media/`](./evidence/media/) states for each the operations and the dependency lines that the medium does not meet.

| Medium | Difference from the medium of the rows |
|---|---|
| `base` | the medium of the rows |
| `mixture` | `harfbuzz-14.5.1` of `packages-stable` in place of 14.5.0 (O-3) |
| `changed`, `unsigned`, `key00` | the test daemon with one byte changed, not signed, or signed with `kuleatest-00-pkg` |
| `official` | one byte of `xz-5.8.5.tgz` changed |
| `no-libffi`, `no-quirks`, `no-updatedb` | that package removed |
| `two-xz`, `release-xz` | `xz` of the release beside the updated one, or in its place |
| `release` | every updated package replaced by the package of the release (row I-6) |

## 4. Artifacts

| What | Where stated |
|---|---|
| The installation sets and the ports tree | record of [VT-032](../vt-032/record.md), section 4 |
| The updated packages of the release | record of VT-007, section 4 |
| The signed test packages and the public keys | record of [VT-009](../vt-009/record.md), section 3.3; made anew with keys of one's own |
| Added by this task to the local copy, checked against the signed list: `sqlports-7.55.tgz`, 46,279,267 bytes, SHA-256 `393d2bd6f5b23c8ba1809ec63f3e8310d7787d329b7350089609a078eb01a387` | here |
| Added by this task to the local copy, checked against the signed list: 57 package files of the release, 301,653,910 bytes | named in [`evidence/closure/c1.tsv`](./evidence/closure/c1.tsv) |

## 5. Procedure

Each command runs from the project root. A command that starts a guest runs under `python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`.

1. `python3 -I -B validation/vt-010/20-guest.py make`, then `stage setup` with the four public keys of 80 and 81: the guest.
2. `python3 -I -B validation/vt-010/30-closure.py --run`: the closure from `sqlports` ([`job-closure.sh`](./job-closure.sh)), the rows C-1 to C-3, and the lists of the medium.
3. The test packages of VT-009 in `vt-009/test` of the service, then `python3 -I -B validation/vt-010/40-media.py base mixture changed unsigned key00 official no-updatedb no-libffi no-quirks two-xz release-xz release`: the media.
4. `python3 -I -B validation/vt-010/50-rows.py CASE...`: the rows of group I. `50-rows.py` lists each case with its medium and commands.
5. `python3 -I -B validation/vt-010/60-evidence.py CASE...`: the evidence.

## 6. Observations

### 6.1 The closure (C)

- **O-1.** The closure is computed from the official package `sqlports-7.55`. The view `Depends` of that database has no row for a dependency that names an alias of a port, as `devel/gettext,-runtime` is one of `devel/gettext`: 740 library and 357 run dependencies have no row in the view. The table `_Depends` holds them, and the walk reads the tables. The result agrees with the packing lists of the 354 release packages of the closure of all names that the local copy holds.
- **O-2.** `pkg_add(1)` installs `quirks`, and with it `updatedb`, before the names of a request; every closure holds both.
- **O-3.** The versions of a closure are taken together. With `harfbuzz-14.5.1` beside `harfbuzz-icu-14.5.0`, which asks for `harfbuzz-=14.5.0`, a run installs 329 of the 337 packages with status 1 (`i1-mixture`). The `harfbuzz-icu-14.5.1` on the mirror did not match the signed list that the local copy holds and matched the signed list of 2026-12-28: the file was published again under the same name. It was not added; the medium takes the release pair.
- **O-4.** `xfce4-screenshooter` is not held by the meta-package `xfce`; ADR-0030, sections 4 and 6, names it as a part of the desktop environment.
- **O-5.** `zathura`, as ADR-0030, section 4, lists it, shows no PDF without a plugin package (`zathura-pdf-mupdf` or `zathura-pdf-poppler`).

### 6.2 The installation (I-1, I-2)

- **O-6.** The working set takes 4,676,738 blocks of 1 KiB of `/usr/local` (about 4.46 GiB) and 15,116 of `/var`. On the disk of the guest `/usr/local` then stands at 101 % with −27,266 blocks available: the installation used the space that the filesystem reserves for `root`, and `pkg_add(1)` printed nothing about it.
- **O-7.** All 337 installed packages are those of the computed closure, no more and no fewer. 334 are signed by `openbsd-80-pkg` and 3 by `kuleatest-80-pkg`. Each installed packing list holds `@url file:/mnt/medium/…` as its origin.
- **O-8.** The installation takes 72.4 s (`i1`), by the clock of the guest. It is one run, on the virtio disk and the two processors of the guest of the rig; it says nothing about a computer and its medium.
- **O-21.** At the console the same request prints the same lines, ends with status 0, and installs the same 337 packages (`i1-console`). Without `quirks` on the medium it does the same as a daemon (`i2-quirks-console`).
- **O-15.** A successful installation writes to standard error: "useradd: Warning: home directory `/var/run/pulse' doesn't exist" and "IBUS-WARNING … Engines exec:/usr/local/libexec/ibus-engine-anthy --xml is failed". Whether the input engine works afterwards was not examined.
- **O-16.** The medium holds `firefox-esr-153.9.0` of `packages-stable` with `firefox-esr-i18n-ja-153.4.0` of the release, for which `packages-stable` lists no update; the dependency lines accept it. Whether the browser accepts that language pack was not examined.
- **O-9.** The installation changes 8 files outside `/usr/local` (the account and group databases, `/etc/shells`, the log, and the library cache) and adds 1,690 paths there, 1,554 of them below `/var/db`; below `/usr/local` it adds 96,792. `/etc/signify` is unchanged.

### 6.3 Signatures, files, and versions (I-3 to I-5)

- **O-10.** Without a carrier the guest has no name server and its resolver asks 127.0.0.1, which a capture on the adapter does not see.
- **O-11.** The official package with one changed byte is left partly installed: 13 files of `partial-xz-5.8.5` below `/usr/local` are equal to those of the unchanged package, `lib/liblzma.a` is empty (of 1,621,520 bytes), and every other added path is the directory `include/lzma`, a file of `quirks` or `updatedb`, the package database, or the log ([`evidence/i3-official/add-compare.txt`](./evidence/i3-official/add-compare.txt)). The same file asked from the service of the rig (`i3-official-http`, not asked by the Handoff) gives the same messages and the same result, as VT-007 recorded for a changed archive.
- **O-12.** The three refusals of test packages read as VT-009 recorded them over HTTP.
- **O-13.** A request for the path of a signed file without `PKG_PATH` installs it when it needs nothing (`i4-same`, status 0, with errors on standard error). One with dependencies installs nothing after 76 s (`i4-daemon`). With `PKG_PATH` of the official directory it is installed with them in 4.8 s (`i4-daemon-path`).
- **O-14.** With the release package and the updated package of `xz` in one directory, the updated one is installed and nothing is printed about the other.

### 6.4 A set that is not closed, and refusals in the run of I-1

- **O-17.** With `libffi` removed from the medium, `pkg_add(1)` installs what does not need it, 195 packages, ends with status 1, prints "Can't find libffi-3.8.0", and lists after "Couldn't install" the 142 names that are not installed (`i2-libffi`).
- **O-18.** With `quirks` removed, the run installs the 335 other packages of the request's closure, ends with status 0, and prints nothing about it; `quirks` and `updatedb` are not installed (`i2-quirks`).
- **O-19.** A test package that is not signed, or signed with a key that the system does not hold, is left out and named, and the run goes on (`i3-set-unsigned`, `i3-set-key00`).
- **O-20.** A package with changed content ends the run. The test daemon stands third from the end of the request, and the two after it are not installed (`i3-set-changed`). `xz` is needed early, and the run installs 9 packages beside `quirks`, `updatedb`, and `partial-xz-5.8.5` (`i3-set-official`). In both, the output does not name what is not installed. No file of `partial-xz-5.8.5` differs in content from the unchanged package: 13 equal, `lib/liblzma.a` empty, 69 absent.

### 6.5 The update after an installation from the medium (I-6)

- **O-22.** After the installation of I-1, `pkg_add -u -I -x` with the service in `/etc/installurl` changes nothing and ends with status 1 (`i6`). The one newer package of the local copy that the medium does not hold, `harfbuzz-14.5.1`, needs a `harfbuzz-icu-14.5.1` that the copy does not hold; the three test packages are in no repository of this run. Of the 14 files that the run asked for in vain, 2 were no longer on the mirror on 2026-12-28 and 12 did not match the signed list of the local copy; none was added and the list was not changed. A run that changes nothing receives 6.9 million bytes.
- **O-23.** After an installation from the medium of release packages, the same command ends with status 1, "/dev/sd0h on /usr/local is not large enough", and no path differs (`i6-release`). `/usr/local` is at 101 % after the installation (O-6).
- **O-24.** With the partition of `/home`, 9 GB, as `/usr/local`, the same installation and command update the 18 packages that have a newer version, from the service, 223 million bytes received (`i6-release-room`). Their installed packing lists then name the service as `@url`, and so do those of 86 packages whose version did not change; 233 keep `file:/mnt/medium/…`. The status is 1, for `harfbuzz` and the test packages.

## 7. Differences

1. **Without a network** (design item 6): neither a guest without an adapter nor a stopped service. The link of the adapter is cut over the control socket of the rig (section 3.2).
2. The agent of the rig takes the one disk that is not the system disk for the transfer. `vt010-s` has an agent of this task that takes the disk that holds a job; the medium is the other ([`agent.sh`](./agent.sh)). No file of the rig is changed.
3. The recorded state of `vt007-s` names the service of the rig in `/etc/installurl`. `vt010-s` holds what the installation leaves (design item 6); the case `i6` names the service again.
4. **Versions** (design item 3): the medium holds `harfbuzz-14.5.0` of the release although the local copy holds 14.5.1 (O-3, risk 3).
5. Cases that the Handoff does not ask for: `i1-mixture`, `i2-updatedb`, `i3-official-http`.
6. The single-request cases `i2-updatedb`, `i3-*` without `set`, `i4-*`, and `i5-*` ran on media made before the change of difference 4. What each tests is the same on the media of [`evidence/media/`](./evidence/media/). Their capture is on the adapter only, except `i3-official`, `i4-daemon`, and `i4-same`.
7. Row I-6 ran after the installation of I-1 and found nothing that could be updated, so that two cases were added: `i6-release`, and `i6-release-room`, in which `/usr/local` is the partition of `/home` for the run. No invocation of `pkg_add -u` ended with status 0, so none was run at the console.
8. The measurements around the installation are not kept in the archive of the cases `i6*`, which they would make larger than the rig takes; `i1` holds them.
9. Runs that count for nothing and were repeated: the first of `i6`, whose archive was too large; one of `i3-unsigned` passed a variable that the guest does not have; one was ended from outside before its job began; the first of `i3-official-http` found no listing in the served copy; the first comparison of `i3-official` listed a directory as a file; one of `i5-two-console` was stopped at its end after a character of the typed command was doubled.
10. A list of differing paths with more than 20,000 lines is given in the evidence as the paths outside `/usr/local` and counts by directory below it.

## 8. Limits

- The result of each case is of one run (RFC 003, section 5.7), except where section 7 says otherwise.
- The medium is a disk image on a virtio disk. No installation medium of an image was read: no USB device, no optical medium, and no run from the installation environment (VT-001, VT-003).
- The installation ran on the installed system as `root`, not by a site script.
- The set holds one candidate of each open function of ADR-0030 and no other candidate was installed; row C-2 is a computation.
- The kulea packages of the working set are test packages of 4.8 MiB and stand for no package of the product.
- The closure is that of the packages that the local copy and the index hold on the dates above.

## 9. Proposed consequences

For the architecture role; no document is changed by this task.

**KOS-ARC-05**

1. Section 2.1: the official packages of the working set are 334 files of 1,365.8 MiB (O-6 for the installed size). The set of the image follows the decisions of gate G2.
2. Sections 3.5, step 2, and 4.3: the site script names the directories of the media in `PKG_PATH` and needs neither a listing nor a layout. It reads back the installed packages and their signers against the set; the exit status does not say what was installed (section 2.4).
3. Section 4.3: with the automatic layout of the installer on a 40 GB disk the working set fills `/usr/local` into the space that the filesystem reserves for `root` (O-6). The partition sizes of the project need the installed size of the set with room for updates and for the applications of the user; VT-033 sets them.

**KOS-OPS-01**

4. Section 6.4: the set of the image is checked for closure **with versions**, with the matching of `pkg_add(1)`, and not by names (O-3). The build takes the signed list and the files of `packages-stable` together, since a file can be published again under its name.
5. Section 6.4: the set holds `quirks` and what it needs (O-2), whatever names the profile and the application set give.
6. Section 6.4: a closure computed from `sqlports` reads the table `_Depends`, not the view `Depends` (O-1), or is checked against the packing lists.

**ADR-0012 and NFR-PRF-003**

7. Section 7, item 3: with the working set, between 4,137 and 5,147 MiB of 7,000 remain for the rest of the image (section 2.1). The rest is not measured here.

**ADR-0030**

8. Section 7, item 6: the sizes of [`evidence/closure/c2.tsv`](./evidence/closure/c2.tsv); the office suite decides most of the difference (101.6 to 958.3 MiB).
9. Section 4: a candidate is named with the plugin that it needs (`zathura`, O-5).
10. Sections 4 and 6: the profile package names `xfce4-screenshooter`, which the meta-package does not hold (O-4).

**KOS-ARC-06**

11. Section 3.2: a tool of the project that installs a local file sets `PKG_PATH`, so that the dependencies are not looked for at the address of `/etc/installurl` (O-13).
12. Section 3.2, rule 6: an installation is judged by the installed packages against the set, not by the status or the output of `pkg_add(1)`: status 0 goes with a missing `quirks` (O-18), and after a damaged package the missing names are not printed (O-20). The site script of the media reads back the set and stops the installation when a name is missing.
13. Sections 4.4 and 6.2, item 6: packages installed from a medium need no step before they are updated from a repository (O-24). An update needs room beside the installed set (O-23), so that consequence 3 holds for updates too.

## 10. Coverage

| Row | Cases | Evidence |
|---|---|---|
| C-1, C-3 | computation | [`evidence/closure/`](./evidence/closure/): `c1.tsv`, `sums.txt` |
| C-2 | computation | [`evidence/closure/c2.tsv`](./evidence/closure/c2.tsv) |
| I-1 | `i1`, `i1-console`, `i1-mixture` | the directory of each case under [`evidence/`](./evidence/) |
| I-2 | `i2-libffi`, `i2-quirks`, `i2-quirks-console`, `i2-updatedb` | the same |
| I-3 | `i3-unsigned`, `i3-changed`, `i3-key00`, `i3-official`, `i3-official-http`, `i3-set-*` | the same |
| I-4 | `i4-same`, `i4-daemon`, `i4-daemon-path`, `i4-unsigned`, `i4-changed`, and `*-console` | the same |
| I-5 | `i5-two`, `i5-release`, and `*-console` | the same |
| I-6 | `i6`, `i6-release`, `i6-release-room` | the same |

## 11. Decisions

Taken by the architecture role at its review on 2026-12-29, and entered in the documents with version 0.18.0 of the project.

| Proposed consequence | Decision |
|---|---|
| 1, 7 | Taken: KOS-ARC-05, section 2.1, and the header of ADR-0012 |
| 2, 12 | Taken: KOS-ARC-05, section 3.5, and KOS-ARC-06, section 3.2, rule 6. Whether the Installer can tell a changed package from a damaged one is not decided with this version |
| 3 | Recorded: KOS-ARC-05, section 4.3, and the header of ADR-0013. The template of the partitions is derived by VT-004, not by VT-033 |
| 4, 5, 6 | Taken: KOS-OPS-01, section 6.4 |
| 8, 9 | Recorded in the header of ADR-0030. The set is decided at gate G2 |
| 10 | Recorded in the header of ADR-0030, with another conclusion: by ADR-0030, section 6, rule 9, the screenshot tool is installed as a package of its own, and the profile package does not depend on it |
| 11 | Recorded for the site script: KOS-ARC-05, section 3.5. The Privileged Helper installs by name and not by file |
| 13 | Taken: KOS-ARC-06, section 6.2, item 6 |
