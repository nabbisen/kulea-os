# VT-007 Update mechanics

| Item | Value |
|---|---|
| Task | VT-007 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.2) |
| RFC and Handoff | [RFC 005](../../rfcs/accepted/005-updates-upgrade-repository-offline-packages.md); [H-005-01](../../rfcs/handoffs/005-updates-upgrade-repository-offline-packages/H-005-01-update-tools.md) (first part), [H-005-02](../../rfcs/handoffs/005-updates-upgrade-repository-offline-packages/H-005-02-loss-of-power-and-repair.md) (second part) |
| Date | 2026-12-23 and 2026-12-24 (first part), 2026-12-26 and 2026-12-27 (second part). The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64. The patch level of each guest is stated in section 3 |
| Carried out by | The developer role |
| State | Complete. Every row has a result. The first part (sections 1 to 11) was reviewed and accepted on 2026-12-26, the second part (sections 12 to 19) on 2026-12-27; the decisions are in the sections 11 and 19. The results of the rows XP-1 to XP-5 are withheld for now (coverage table) |
| Result | Partly confirmed |

## 1. Question

KOS-PMG-04 asks, for `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, and `fw_update(8)`: the options for a check without change, the output and exit status under success and under each failure, the conditions that require a restart, the behavior when one step fails, the installation of firmware with `fw_update -p` from a local copy, the source of the description of a base patch, the duration and data volume of one check, the way in which the applications to restart are determined, the dry run of a user without privilege, the agreement of the search index with the repositories, and the check commands that the performance indicator measures. The repair of an interrupted package operation belongs to the second part.

## 2. Result

The three tools `syspatch(8)`, `pkg_add(1)`, and `fw_update(8)` run without interaction as a daemon runs them and check without installing. **None of the three can be judged by its exit status alone**, and `pkg_add(1)` and `fw_update(8)` end with 0 in cases in which something was not installed. The comparison by name of KOS-ARC-06, section 4.5, item 2, misses applications, and a failed `syspatch(8)` run can leave a directory that the restart rule of item 1 reads as an installed patch. `dbupdate(8)` takes no other source; its rows ran against a stand-in for `ftp.openbsd.org` inside the guest (section 3.3). It ends with 0 when it could not retrieve anything, and it installs the zone files and the certificates in two steps of which the second can fail.

The words of a result are those of RFC 003, section 5.2.

| Row | Result | In one line |
|---|---|---|
| P-1 | Shown | With 35 patches missing `syspatch -c` lists 35 identifiers, status 0, and changes no path; as another user status 1, "need root privileges" |
| P-2 | Shown | One run installs all 35; a second prints nothing, status 2; during the kernel relink status 1, while `-c` still works |
| P-3 | Shown | All six failures end with status 1; a later run installs the rest |
| P-4 | Shown not to hold | A failed run can leave the directory of a patch that is not installed; 26 of the 35 patches hold files of the kernel relink |
| P-5 | Shown | Each of the 35 identifiers leads to one signed patch file, which verifies with the base key and begins with the description |
| B-1 | Shown | `dbupdate(8)` is absent before erratum 005 and present after it, needs `root`, and takes its two addresses from its own text only |
| B-2 | Shown | With an update present and with none, `-n` and the run end with 0; the text tells them apart. An update changes `cert.pem`, the zone files, and their mode and group |
| B-3 | Shown | A source that cannot be reached and a server that is not trusted end with status **0**; a changed list and archive with 1; a full `/` leaves a part installed, status 1 |
| B-4 | Shown | The output names no restart. A program that loaded `cert.pem` before the update keeps trusting a certificate that the update removed |
| K-1 | Shown | `-u -s` lists the candidates for 24.0 MB; `-u -n` retrieves the whole packages. With updates present both report five packages as not installable, status 1 |
| K-2 | Shown | `pkg_add -u -I -x` asks nothing, ends with 0, and updates all 19 packages; a second run changes nothing |
| K-3 | Shown for the six failures; Not determined for the one form | Six failures shown; a needed package that is missing is passed over with status 0. Not determined: a missing package that the installed version does not satisfy |
| K-4 | Shown | An unchanged configuration file is replaced by the new sample; a changed one is kept and named |
| K-5 | Shown not to hold | The comparison by name misses the package of a script, and libraries that are used indirectly |
| K-6 | Shown | As another user `pkg_add -n` ends with 0 and writes only under `/tmp` |
| K-7 | Shown | The index of `portslist` and the listing of the repository agree for 11,423 of 13,060 names with version |
| F-1 | Shown | `fw_update -n` installs nothing; without a driver it asks for nothing; as another user status 1 |
| F-2 | Shown | `fw_update -p` installs from a URL and from a directory; a second run keeps the package |
| F-3 | Shown | Four failures. A changed and a missing firmware package end with status **0** |
| F-4 | Not observable in the rig | The local copy holds one signed version of one firmware package |
| F-5 | Shown | No output names a restart; the entry of the package database is newer than the start of the system, the installed files are not |
| M-1 | Shown | A complete check receives 24.3 to 25.3 million bytes in 6.4 to 6.6 s with updates present, and 6.6 to 6.8 million in 3.0 to 3.1 s with none; nearly all is `pkg_add`. Step 2 is composed from row B-2 |
| M-2 | Shown not to hold for step 2; Shown for steps 1, 3, and 5 | Steps 1, 3, and 5 change no path in either state. Step 2, `dbupdate -n`, creates `/var/dbupdate` and a file in it |
| M-3 | Shown | `syspatch -c`, `pkg_add -u -s`, and `fw_update -n`; `syspatch` and `fw_update` need `root` |

### 2.1 The table of outcomes

Each command ran as a daemon runs it (section 3.2). "Restart required" is stated in section 6.

**`syspatch`**

| Outcome | Status | What marks it |
|---|---|---|
| Installed | 0 | "Installing patch …", then "Errata can be reviewed under /var/syspatch" |
| Nothing to install | 2 | no output |
| Failed, nothing changed: source not reachable | 1 | standard error "syspatch: connect: Operation timed out", after 75 s |
| Failed, nothing changed: signed list changed | 1 | "signify: signature verification failed" |
| Failed, nothing changed: file system full, read-only | 1 | "syspatch: No space left on sd0f, aborting", "syspatch: Read-only filesystem, aborting"; standard output already says "Installing patch 001_ppp" |
| Failed, part installed: archive 010 changed or shortened | 1 | **standard output** "(SHA256) syspatch80-010_xserver.tgz: FAILED"; 001 to 009 installed |
| Restart required | 0 | "Relinking to create unique kernel... done; reboot to load the new kernel", by the source only for patches with kernel objects |

Status and text together tell the lines apart. The status 1 alone does not say whether something was installed. "Installing patch X" does not say that X was installed. Updated itself and run again: not observable, no patch of the 35 updates `syspatch(8)`.

**`dbupdate`** (all of it observed against the stand-in of section 3.3; the source that cannot be reached also without it, row B-1)

| Outcome | Status | What marks it |
|---|---|---|
| Installed | 0 | "dbupdate: installed new zoneinfo", "dbupdate: installed new cert.pem" (`-n`: "would have installed new …") |
| Nothing to install | 0 | "dbupdate: databases have not changed." |
| Failed, nothing changed: source not reachable | **0** | "dbupdate: no databases available." |
| Failed, nothing changed: server not trusted | **0** | "dbupdate: no databases available." |
| Failed, nothing changed: signed list changed | 1 | standard error "signify: signature verification failed" |
| Failed, nothing changed: archive changed | 1 | standard error "dbupdates.tgz: FAIL" |
| Failed, part installed: `/` full | 1 | standard output "dbupdate: installed new zoneinfo", standard error "cat: stdout: No space left on device"; `cert.pem` unchanged |
| Restart required | — | no output names it |

The status does not tell a failed retrieval from a success. Status and text together tell every line apart, except that the two causes of a failed retrieval give the same line. A caller has to know the three texts of standard output.

**`pkg_add -u -I -x`**

| Outcome | Status | What marks it |
|---|---|---|
| Installed | 0 | the line of `quirks`, and here "Updating font cache: ok". No package is named |
| Nothing to install | 0 | the line of `quirks` |
| Failed, nothing changed: source not reachable | 1 | "Couldn't find any update", "ftp: connect: Operation timed out", within 151 s |
| Failed, nothing changed: `/usr/local` full, read-only | 1 | "… is not large enough (file)", "… is read-only (file)" |
| Failed, part installed: one archive changed or shortened | 1 | "Premature end of archive", "Installation of curl-8.24.0 failed, partial installation recorded as partial-curl-8.24.0" |
| A needed package missing from the source, the installed version still serving | **0** | **nothing**; 18 packages updated, one not |
| Restart required | — | no output names it |

"Installed", "nothing to install", and "a package was passed over" are **not** told apart by status and text. The installed packages before and after do.

**`fw_update -p`**

| Outcome | Status | What marks it |
|---|---|---|
| Installed | 0 | "fw_update: add vmm; update none" (`-n` prints the same line and installs nothing) |
| Nothing to install | 0 | "fw_update: add none; update none", with "; keep vmm" when installed |
| Failed, nothing changed: source not reachable | 1 | "fw_update: failed.", "Cannot fetch …/SHA256.sig" |
| Failed, nothing changed: signed list changed | 1 | "fw_update: failed.", "Signature check of SHA256.sig failed" |
| Failed, nothing changed: firmware package changed | **0** | "add vmm failed (…)", "Checksum test for … failed." |
| Failed, nothing changed: firmware package missing | **0** | "add vmm failed (…)", "Cannot fetch … (404 Not Found)" |
| Failed, part installed | not produced | the local copy holds one firmware package |
| Restart required | — | no output names it |

The status does not tell a failed package from success. The text does.

### 2.2 The command sequences as run

**Check** (KOS-ARC-06, section 4.2), rows M:

| Step | Command |
|---|---|
| 1 | `syspatch -c` |
| 2 | `dbupdate -n`, run apart, in the guest of the stand-in (row B-2) |
| 3 | `pkg_add -u -s -I -x` |
| 4 | no subject: the rig holds no kulea package |
| 5 | `fw_update -n -p http://10.0.2.100/firmware/8.0` |
| 6 | no subject: there is no release descriptor |

**Installation** (section 4.4), each step in its own rows, not as one run:

| Step | Command |
|---|---|
| 1a | `syspatch`, and again while `syspatch -c` lists a patch |
| 1b | `dbupdate`, in the guest of the stand-in (rows B-2 to B-4) |
| 2 | `pkg_add -u -I -x` |
| 3 | no subject |
| 4 | `fw_update -p http://10.0.2.100/firmware/8.0`; the product has no `-p` |

## 3. Environment

### 3.1 Host and guests

The host operating system is that of the record of [VT-032](../vt-032/record.md), section 3, with QEMU 11.2.0, KVM, the firmware of the checksum stated there, `signify` 33, and Python 3.14.10 with the standard library only. The processor model is not published. Every run ran under [`guard.py`](../vt-027/guard.py) at the lowest priority, one guest at a time. The guest is that of [`30-guest.sh`](../vt-032/30-guest.sh), with no network but the service of the rig at `http://10.0.2.100`.

| Guest | Made from | State at the start of its rows | Image and variable store, SHA-256 |
|---|---|---|---|
| `vt007-s` | `vt027-a` of VT-027, with the agent of the rig and `/etc/installurl` of the service (`setup-s.sh`) | no base patch, no package | `b03ef4feac0701d7bfd232dc798a5f4a07e9b9be6211355fd45b360886333898`, `ff97fe90f81de7cd5f59498278c2774a266d0782ca3cb5a686e01b1779bf7d92` |
| `vt007-p` | `vt007-s` after row P-2 | 35 patches | `f22d94e0e462c6d83aeca2c5bc417ac0518e06590aadf952c61324270357e23b`, `4013b7bb3316099440ff82b44dff708a4d028c3df099b0d0c3c39b031e03f38a` |
| `vt007-d` | `vt015-d` of VT-015 | the desktop of the profile, no base patch, 19 updates present | `1b852318121dee63631d43561304982424aadd33c2cfa4afa87710d83117be0d`, `9772e01d3ffbeb0035cab113d58078db80b4bce60d48f19c4cb9272a539beb16` |
| `vt007-du` | `vt007-d` after row K-2 | the 19 updates installed | `024a3ddb707711944b03b58fe051453b2c1113b9ca50341d174838373ffd13c8`, `6f8b09c473f8041e0ea56e739d98d5d29ddf10cd9808fc87695e37d6fae7f2af` |
| `vt007-dm` | `vt007-d` after `job-m0.sh` | patches 001 to 034, 035 missing, packages as `vt007-d` | `da0a5e5e3555f90573033ca3d8a079a30c95d43e7329f2e98f30ef0d8f62724c`, `6f8b09c473f8041e0ea56e739d98d5d29ddf10cd9808fc87695e37d6fae7f2af` |
| `vt007-dn` | `vt007-du` after `job-m0.sh` | 35 patches, packages updated | `edbd163c716c0c9823c1b1ba69a0b85cfdfb466803d1e2fc89ab35fad811be14`, `a8a349fc9ff9ced0904455fd15f39997817cb9cc41247637fce60396861c9342` |

The desktop guests have the base image `vt032-g` (`157d56f078618d07360763a326ca681dad3e879334ed84a1ee1fbfc847a3af68`). `vt027-a` had no recorded state before this task, so that its identity with the guest of VT-027 rests on the read-back before the change (no patch, no package); it was recorded when it was copied (image `2ff40f7a76af0fecaf84fd84772e43e040ab05875c39a794a42d4b195567ca9e`).

Accounts of the guests (test data): `root` with `rig-root-password`, `tester` with `rig-user-password`.

### 3.2 The conditions of a run

A job of the agent of the rig runs each command as `rc.d(8)` runs a daemon, `su -fl -c daemon -s /bin/sh root -c "COMMAND"`: as `root`, without a controlling terminal, standard input from `/dev/null`, standard output and standard error into two files, the data size limit 4194304 KB and 128 open files, and this environment:

```text
HOME=/root
LOGNAME=root
PATH=/usr/bin:/bin:/usr/sbin:/sbin:/usr/X11R6/bin:/usr/local/bin:/usr/local/sbin
PWD=/root
SHELL=/bin/sh
USER=root
```

The files of a run lie on a memory file system, which the measurement of VT-027 does not walk. "At the console" means that `root` signed in at a text console and ran the command under `script(1)`; the command wrote its status itself. Traffic is captured in the guest on port 80; an amount is what the guest received over HTTP from the service of the rig. The transport of the product adds to it.

### 3.3 The stand-in for `ftp.openbsd.org`

`dbupdate(8)` takes its two addresses from its own text only (O-7). The rows **B-2, B-3, and B-4** therefore ran against a stand-in ([`standin.sh`](./standin.sh)). This is an exception to H-005-01, section 9, item 4, which the project owner approved on 2026-12-24, for these rows only. The guest of each such run was changed in two ways, and its state was discarded after the run:

1. the name `ftp.openbsd.org` resolves to the guest itself (`/etc/hosts`), where `httpd(8)` serves the files of the local copy, or for a failure the changed copy;
2. one certificate authority more is trusted: a test authority, constrained to that name, valid two days, whose key was removed after one signature.

`dbupdate(8)`, the key with which it verifies, its addresses, HTTPS, and its certificate check are unchanged. **What the stand-in does not show: the certificate chain, the server, and the name resolution of `ftp.openbsd.org` itself.**

In `B-2` and `B-3` the authority stands in `/etc/ssl/cert.pem` and in `/etc/ssl/cert.local.pem`, a file that a system of the product does not have and that `dbupdate(8)` puts in front of the certificates it installs. The 113 certificates after an update are the 112 of the archive and the authority of the test. In `B-4` it stands in `cert.pem` only, so that the update removes it. The checksums of `cert.pem` in the evidence are of a file with the authority in it.

## 4. Artifacts

| What | Where stated |
|---|---|
| The installation sets and the 35 binary base patches | records of [VT-032](../vt-032/record.md) and [VT-027](../vt-027/record.md), section 4 |
| The signed patch files of the errata | record of VT-027; verified again in the guest (row P-5) |
| The packages of the desktop guest | record of [VT-015](../vt-015/record.md), section 4 |
| `vmm-firmware-1.16.3p12.tgz`, 2,238,590 bytes, SHA-256 `a99d495eb7d0b556397bea8a60406254c5c8fbfd41015d790ad0130093808d73`, and its signed list | record of VT-032 (firmware key verified there) |
| The files that this task added to the local copy: the updated packages, `portslist`, two versions each of `vnstat` and `ngircd`, `index.txt`, the directory of `dbupdate(8)` | [`evidence/inputs.txt`](./evidence/inputs.txt), with size, SHA-256, and verification; the list written before the retrieval is [`evidence/inputs-list.txt`](./evidence/inputs-list.txt) |

## 5. Procedure

Each command runs from the project root. A command that starts a guest runs under `python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`.

1. `sh validation/vt-007/10-inputs.sh list`, then `fetch`: the files of section 4.
2. `python3 -I -B validation/vt-007/20-guest.py make`, `setup-s`: `vt007-s` and `vt007-d`. `vt007-p`, `vt007-dm`, and `vt007-dn` are copies (`20-guest.py copy SOURCE NAME`); `vt007-du` is made by the run `k2`.
3. `python3 -I -B validation/vt-007/30-variants.py syspatch`, `packages`, `firmware`, `dbupdates`: the changed, shortened, and missing copies. No file of the local copy is written.
4. `python3 -I -B validation/vt-007/40-rows.py RUN...`: the rows. `40-rows.py` lists each run with its guest, job, and time limit.
5. `python3 -I -B validation/vt-007/50-evidence.py RUN...`: the evidence. For the run of section 7 whose side on the host failed, `python3 -I -B validation/vt-007/45-recover.py m-updates RUN` comes before it. Of rows M each command has twelve runs in the guest; the evidence holds the first five whose duration no pause of the heat guard touched, under the numbers 1 to 5 of their order, and `service.log` of these two rows holds the requests of those runs and of the commands at the console and of the other user, ordered by command and without times; no amount and no duration is taken from it.
6. `python3 -I -B validation/vt-007/35-depends.py BEFORE AFTER`: the dependencies of the updates (row K-3).

| Rows | Runs | Job |
|---|---|---|
| P-1, B-1 | `p1`, `p4` | `job-p1.sh`, `job-p4.sh` |
| P-2 | `p2`, `p2-again`, `p2t` | `job-p2.sh`, `job-p2t.sh` |
| P-3 | `p3-*` | `job-p3.sh` |
| P-4, P-5 | `p2`, `p4` | `job-p4.sh` |
| B-2 to B-4 | `b2-daemon`, `b2-console`, `b3-*`, `b4` | `job-b2.sh` to `job-b4.sh`, `standin.sh` |
| K-1 to K-7 | `k*`, `libs-*` | `job-k*.sh`, `job-libs.sh` |
| F-1 to F-3, F-5 | `f1`, `f1-driver`, `f2`, `f3` | `job-f1.sh` to `job-f3.sh` |
| M-1 to M-3 | `m0-dm`, `m0-dn`, `m-updates`, `m-none` | `job-m0.sh`, `job-m.sh` |

## 6. Observations

The evidence of a run is in `evidence/RUN/`: for each command `.cmd`, `.out`, `.err`, `.status`, `.time`, where captured `.net`, at the console `.tty`, for measurements `paths-A-B.txt`, and `service.log`.

### 6.1 `syspatch(8)` (P)

- **O-1.** `syspatch -c` with patches missing and with none ends with 0; only the output differs. It does not verify archives: with archive 010 changed it lists all 35. No path of 27,913 changes (`p1`).
- **O-2.** A second `syspatch` after an installation ends with 2. No further run was needed to install all 35 (`p2`).
- **O-3.** While the kernel relink runs, `syspatch` ends with 1, "cannot apply patches while reorder_kernel is running" (`p2`). The failures of `syspatch` end within 8 s, except that of the source that cannot be reached, after 75 s (`p3-*/p3-run.time`).
- **O-4.** With `/usr` full or read-only nothing is installed and `syspatch -l` lists nothing, and `/var/syspatch/80-001_ppp` exists as a new, empty directory. A patch counts as installed only with its `rollback.tgz` (`p3-full`, `p3-readonly`).
- **O-5.** 26 of the 35 patches hold files of `usr/share/relink/kernel` (`p4/p4-relink.txt`).
- **O-6.** For each identifier there is one `patches/8.0/common/ID.patch.sig`; all 35 verify with the base key; the description is the text before "Apply by", at most 10 lines (`p4/p5.txt`).

### 6.2 `dbupdate(8)` (B)

- **O-7.** Absent before erratum 005, present after it (`p1/b1-before.txt`, `p4`). Its options are `-f` and `-n`. Both addresses are in the script, on `https://ftp.openbsd.org/`; it reads no `/etc/installurl`, variable, or configuration file for a source.
- **O-8.** `dbupdate -n` with no reachable source ends with 0, "dbupdate: no databases available.", and creates `/var/dbupdate` (`p4/b1-n.*`, `p4/paths-b1-a-b1-b.txt`). As another user it does not run.
- **O-9.** With an update present, `dbupdate -n` ends with 0 and names what it would install; a second `-n` does the same and retrieves the archive again. `dbupdate` ends with 0 and installs; a second run and `-n` then print "databases have not changed." and retrieve the signed list only (242 bytes; with an update 242 and 346,087) (`b2-daemon`). At the console the outputs are the same, status 0 (`b2-console`).
- **O-10.** After the update `cert.pem` is `cert.local.pem` followed by the `cert.pem` of the archive, and the zone files equal those of the archive (`b2-daemon/b2-readback.txt`). **`/etc/ssl/cert.pem` changes from mode 0444, group `bin`, to mode 0644, group `wheel`, and the group of the zone files and directories from `bin` to `wheel`** (`b2-daemon/paths-b2-c-b2-d.txt`).
- **O-11.** With the server stopped and with a certificate that is not trusted, `-n` and the run print "no databases available." and end with 0; `ftp(1)` alone ends with 1, "certificate verification failed" (`b3-unreach`, `b3-untrusted`). With a changed list or archive both end with 1 and nothing changes but `/var/dbupdate` (`b3-badlist`, `b3-badarch`). After the cause is removed a run installs.
- **O-12.** With `/` full, `dbupdate -n` ends with 0, "would have installed …"; the run installs the zone files, then ends with 1. `cert.pem` is unchanged, the temporary file `/etc/ssl/cert.*` of the run stays behind (623 bytes, mode 0600), and `/var/dbupdate/in-SHA256` is empty. With space again, a run installs both and ends with 0 (`b3-rootfull`).
- **O-13.** No output names a restart. A program that had loaded `cert.pem` with libssl before the update still accepts a server whose authority the update removed; a connection of libtls, which reads the file when it connects, and a program started afterwards reject it (`b4`).

### 6.3 `pkg_add(1)` (K)

- **O-14.** With no update, `-u -n` and `-u -s` print the line of `quirks`, end with 0, and receive 6.7 to 6.8 MB in 23 requests. No path changes in either state (`k1-*`).
- **O-15.** With updates present `-u -s` receives 24,030,968 bytes and `-u -n` 217,309,007; the installation receives 217,702,437 (`k1-present`, `k2-again`).
- **O-16.** With updates present both dry runs print 73 lines "name-old->new: ok", 18 with a new version and 55 with the same, and "Couldn't find updates for …", "Couldn't install …" for `glib2-networking`, `gtk+3`, `gtk+4`, `gvfs`, `mousepad`, with "@tag … definition not found", status 1. The installation installs them without an error (`k1-present`, `k2-again`).
- **O-17.** All 237 installed packages name the signer `openbsd-80-pkg` in `+CONTENTS` (`k2-again`, `k1-none`).
- **O-18.** At a console without `-I` and `-x` there are progress meters and no question (`k2p-console`).
- **O-19.** The outcomes of section 2.1. The failures end within 9 s, except that of the source that cannot be reached, which ends within 151 s (twice the 75 s of `syspatch`). After each failure a second run with the cause removed ends with 0 and leaves no partial package (`k3-*`).
- **O-20.** With `nss` missing, the update ends with 0 and says nothing. None of the 19 updates needs a newer version of a dependency than the old system has, and none adds a package (`libs-d`, `libs-du`).
- **O-21.** An unchanged `/etc/vnstat.conf` is replaced by the new sample without a word. A changed one is kept: "You should also check /etc/vnstat.conf (which was modified)", status 0; the output does not say where the new sample is (`k4`, `k4-changed`).
- **O-22.** An ambiguous name and a name that is not installed end with 0 and install nothing (`k4`).
- **O-23.** With a session of 41 processes, all 32 processes that load a file of an updated package were named by the comparison of names with direct dependents, and no other. Of 71 pairs of process and package that `ldd(1)` shows, 65 were found and 6 missed: `harfbuzz`, `fribidi`, and `jpeg`, which `mousepad` reaches through other packages. A script of `glib2`, `gdbus-codegen`, is seen as `python3.14`, so `glib2` was not matched to it. 46 pairs were named that `ldd(1)` does not show. With dependents of dependents no pair was missed, 200 were named that `ldd(1)` does not show, and `gpg-agent`, which loads nothing of them, was named (`k5`).
- **O-24.** `pkg_add -n` of another user retrieves the whole package (200,906 bytes in 3 requests), writes only under `/tmp`, changes none of 91,530 paths, and prints "The following new rcscripts were installed: /etc/rc.d/vnstatd" (`k6`).
- **O-25.** `portslist`: 685,838 bytes received, 4,468,853 bytes installed. Its index and `index.txt` (13,060 names) have 11,423 names with version in common; 1,120 are only in `index.txt`, 1,119 of them `debug-` packages; 193 only in the index of `portslist`, 34 of them firmware; 344 differ in version (`k7`).

### 6.4 `fw_update(8)` (F)

- **O-26.** Without a driver, `fw_update -n`, with and without `-p` and `-v`, ends with 0, "add none; update none", and sends no request (`f1`).
- **O-27.** With `vmm(4)`, `-n -p` retrieves the signed list only (2,985 bytes) and prints "add vmm"; with `-v` also "Get/Verify …", although the package is not retrieved. No path changes. Without `-p`, status 1, "no address associated with name" (`f1-driver`).
- **O-28.** As another user `-n` ends with 1, "need root privileges"; `-l` ends with 0.
- **O-29.** `-p` installs from the service (2,241,678 bytes, 2.2 s) and from a directory with the signed list. Ten paths are added: seven files under `/etc/firmware` and the entry `/var/db/pkg/vmm-firmware-1.16.3p12`. A second run ends with 0, "keep vmm" (`f2`).
- **O-30.** `fw_update -d vmm` removes the package and ends with **1** (`f2`).
- **O-31.** The four failures of section 2.1 end within 2.2 s and install nothing; no path changes (`f3`). The unreachable host was a name that does not resolve; a host that does not answer was not run.
- **O-32.** After the installation, the entry of the package database and its `+CONTENTS` carry the time of the installation, later than the start of the system. The files under `/etc/firmware` and `+DESC` keep the times of the package (`f2/f5.txt`, `f2/f2-after.txt`).

### 6.5 The complete check (M)

- **O-33.** The complete check, with 237 installed packages in both states. "Updates present": patch 035 missing and the 19 package updates of `vt007-d`. Of each command the figures are those of the first five runs whose duration no pause of the heat guard touched (`m-updates/m-durations.txt`, `m-none/m-durations.txt`). The amounts are those of the service of the rig over HTTP, with its headers; name resolution, TLS, and redirects of the product add to them, and its duration depends on the mirror and the network.

| Step | Command | Updates present: bytes; requests; seconds | No update: bytes; requests; seconds |
|---|---|---|---|
| 1 | `syspatch -c` | 254,960 to 407,768; 2; 0.1 | 3,840; 1; 0.1 |
| 2 | `dbupdate -n` | 346,329; 2; 0.1 | 242; 1; 0.0 |
| 3 | `pkg_add -u -s -I -x` | 23,746,294 to 24,544,888; 86 or 87; 6.1 to 6.3 | 6,562,179 to 6,827,899; 23; 2.8 to 2.9 |
| 5 | `fw_update -n -p …` | 0; 0; 0.1 | 0; 0; 0.1 |
| Sum | | 24,347,583 to 25,298,985; 6.4 to 6.6 | 6,566,261 to 6,831,981; 3.0 to 3.1 |

**The sum is composed of two measurements and is not one run.** Steps 1, 3, and 5 are from the rows M. Step 2 is from row B-2 (`b2-daemon`), in the guest of the stand-in: the bytes of the bodies from the log of its server (`standin-access.txt`), without headers and TLS, one run for each state, over the loopback interface of the guest.

- **O-34.** The requests (`*.net` and `service.log` of the two runs).
  - `syspatch -c` asks for the signed list and for the archive of each missing patch, and does not wait for all of it: of the archive of patch 035 (403,826 bytes) between about 251,000 bytes and the whole arrive. With 35 patches missing it receives 6,648,937 bytes in 36 requests (row P-1).
  - `pkg_add -u -s` with updates asks for 81 paths, in some runs for one archive twice. With no update it sends 23 requests: the two directory listings (43,622 and 825,206 bytes), `quirks`, `updatedb` twice, and the beginnings of the archives of the 18 installed packages that `packages-stable` holds. **A check with nothing to update still receives 6.6 to 6.8 million bytes, and its requests name those 18 packages to the mirror.**
  - `fw_update -n` sends no request: no device of the guest of these rows asks for firmware. With such a device it retrieves the signed list, 2,985 bytes (O-27).
- **O-35.** No path differs between the measurement before and the one after twelve runs of steps 1, 3, and 5, in either state, of 91,635 and 91,654 objects (`paths-m-a-m-b.txt`). Step 2 adds `/var/dbupdate` and `/var/dbupdate/in-SHA256` (`b2-daemon/paths-b2-a-b2-b.txt`).
- **O-36.** The commands as an administrator types them, as `root` at a console under `script(1)`, one run each (`*.tty`). As typed on a system, `fw_update -n` has no `-p`.

| Command | Requires | Updates present: real time, status | No update: real time, status |
|---|---|---|---|
| `time syspatch -c` | `root`, `/etc/installurl` | 0.12 s, 0 | 0.07 s, 0 |
| `time pkg_add -u -s` | `/etc/installurl`; not `root` | 6.59 s, 1 | 2.92 s, 0 |
| `time fw_update -n` | `root` | 0.11 s, 0 | 0.09 s, 0 |

As another user `syspatch -c` and `fw_update -n` end with 1, "need root privileges", and `pkg_add -u -s -I -x` runs with the status of `root` (`m-user-*`). The indicator of KOS-OPS-04, section 6.3, is taken with no update available: the three commands together take about 3.1 s in the rig.

## 7. Differences

| Difference | Reason |
|---|---|
| Rows B-2 to B-4 ran against a stand-in (section 3.3) | An exception to section 9, item 4, approved by the project owner on 2026-12-24 |
| The complete check of rows M leaves out `dbupdate -n`; its figures for that step are those of row B-2 | No step of another tool runs in a guest with the stand-in |
| Row B-4 compiles a program in C in the guest with `cc(1)` | To hold certificates in a running program in two known ways. `cc(1)` is a tool of the base system (RFC 001, section 5.1, rule 7); the other procedure files are shell or Perl |
| Files added to the local copy during the runs were not listed with their size before they were retrieved | They are listed in `evidence/inputs.txt`; from now on the list is written first |
| The source that cannot be reached is an address where nothing answers (`syspatch`, `pkg_add`), and a name that does not resolve (`fw_update`) | One form each |
| `p2-again` and `k2-again` repeat rows P-2 and K-2 without keeping the new state | The sizes of the first runs were computed from captured segments, which are lost under load. They are now computed from TCP sequence numbers |
| Files were added to the local copy during the runs: `portslist` of `packages-stable`, two versions of `vnstat` and `ngircd` | Asked for by a run, each verified with the package key |
| `vt007-dm` and `vt007-dn` are made for rows M | M-1 asks for both states |
| Outside rows M, a duration that a pause of the heat guard touched was not taken again. Section 6 gives an upper bound or no duration, and the `.time` files of those rows can include a pause | The results of those rows rest on statuses, outputs, requests, and paths, not on durations. For the duration of a check see rows M |
| One run of `m-updates` passed the limit of 1800 s of a run at the console: the command that the rig typed had a letter twice and did not start. The row was run again, once. `job-m.sh` now delays the repeat of the keyboard of the guest to an hour before the runs at the console | A cause in the rig: a pause of the heat guard during a keystroke makes the guest repeat the key |
| The repeated run also passed that limit, on the host only: the signal of the job for the third command at the console followed a transcript without an end of line, and the rig did not read it. The job ran to its end with status 0, and the command at the console ran, after the job had stopped waiting for it. **The evidence of `m-updates` is the archive of this run**, taken with [`45-recover.py`](./45-recover.py), every file with the checksum that the guest printed. No third run was made. `job-lib.sh` now ends the line | A cause in the rig. The twelve checks of M-1 and both measurements of M-2 ran before the missed signal |

## 8. Limits

- The source is the service of the rig over HTTP. Name resolution, TLS, redirects, and a mirror that changes during a run are not observed.
- "Loads" is what `ldd(1)` lists. What a program opens with `dlopen(3)` or reads as data is not seen (O-23).
- One set of updates, one firmware package, one desktop. The amounts of a check hold for the number of installed packages stated (section 6.5).
- A guest of the rig, not hardware.
- Rows M: the firmware step retrieves nothing in this guest (O-34), and the figure of step 2 is one run for each state over a loopback interface (O-33).
- `dbupdate(8)`: the certificate chain, the server, and the name resolution of `ftp.openbsd.org` are not observed (section 3.3). One set of databases.

## 9. Proposed consequences

| No. | For | Proposal |
|---|---|---|
| 1 | KOS-ARC-06, section 4.4, and OP-10 | No step takes the exit status for the result. The read-back decides: `syspatch -c` and `-l`, the installed packages before and after, `fw_update`'s entries (O-2, O-19, O-20, O-31) |
| 2 | KOS-ARC-06, section 4.2, step 3 | State that the dry run reports packages as not installable that the installation then installs, and how the check shows them (O-16) |
| 3 | KOS-ARC-06, section 4.2, step 3 | The mode is `-u -s` (O-15) |
| 4 | KOS-ARC-06, section 4.2, "changes nothing" | `dbupdate -n` creates `/var/dbupdate` (O-8) |
| 5 | KOS-ARC-06, section 4.5, item 1 | A patch counts as installed with its `rollback.tgz`, not with its directory (O-4). For firmware the time of the entry of the package database, not of the files (O-32) |
| 6 | KOS-ARC-06, section 4.5, item 2 | Say whether dependents are direct or all. A script is seen under the name of its interpreter (O-23) |
| 7 | KOS-ARC-06, section 4.6, item 3 | A changed package is reported as "Premature end of archive", not as a signature that does not match (O-19) |
| 8 | KOS-ARC-06, sections 4.2 and 4.4, step 1b | The result of `dbupdate(8)` is taken from its text, not from its status: a failed retrieval ends with 0 (O-8, O-11) |
| 9 | KOS-ARC-06, sections 4.4 and 10.2 | A run of `dbupdate(8)` can install the zone files and not the certificates, and leaves a file in `/etc/ssl` (O-12) |
| 10 | KOS-ARC-06, section 4.5 | After a change of `cert.pem`, running programs may keep the old certificates, and no output says so (O-13) |
| 11 | The checks of the file sets (VT-027, VT-044) and whatever verifies an installed system | After `dbupdate(8)`, `cert.pem` and the zone files differ from the file sets in mode or group as well as in content (O-10) |
| 12 | KOS-ARC-06, section 4.3 | The table says that the mirror gets data requests for the packages with a newer version. It also gets them for installed packages of `packages-stable` that are current, and a check with nothing to update receives 6.6 to 6.8 million bytes (O-34) |
| 13 | KOS-OPS-04, section 6.3, indicator 5 | Name the commands of step 3, `syspatch -c`, `pkg_add -u -s`, `fw_update -n`, and say whether `dbupdate -n`, which the unified check also runs, is timed (O-36) |

## 10. Coverage

| Subject of KOS-PMG-04 | Rows | Open |
|---|---|---|
| Check without change | P-1, B-2, K-1, F-1, M-1, M-2 | |
| Output and status under success and failure | P-2, P-3, B-2, B-3, K-2, K-3, F-2, F-3 | |
| Conditions that require a restart | P-4, B-4, F-5, K-5 | |
| One step fails | P-3, B-3, K-3, F-3 | |
| Firmware from a local copy | F-2 | |
| Description of a base patch | P-5 | |
| Duration and data volume of a check | M-1, B-2 | |
| Applications to restart | K-5 | |
| Dry run without privilege; search index | K-6, K-7, V-1 | |
| Commands of the performance indicator | M-3 | |
| Repair of a package operation after a loss of power | XK-1 to XK-9, XS-1, XS-2, XF-1 to XF-3, XR-1 to XR-3 (section 13) | Section 17 |
| Base patches after a loss of power | XP-1 to XP-5 | The rows XP-1 to XP-5 (a loss of power during `syspatch(8)`) are run. Their results are withheld for now ([KOS-OPS-05](../../docs/src/operations/maintenance-support.md), section 5.6) |

## 11. Decisions

Decided by the architecture role and approved by the project owner with version 0.15.0 of the project (`CHANGELOG.md`). The numbers are those of section 9. ADR-0032 stays Proposed; gate G1 decides it.

| Consequence | Decision |
|---|---|
| The rows as a whole | The headers of ADR-0004 and ADR-0032 record the results |
| 1, 8 (no exit status as a result) | KOS-ARC-06, section 4.2, item 4, and section 4.4, note 5; KOS-SEC-03, section 4.3, OP-01 and OP-10: taken as proposed. A category that was not checked is part of the result as not checked (section 4.2, item 5), and the read-back of `dbupdate(8)` is the one line for no change (section 4.4) |
| 2 (packages that the dry run reports as not installable) | KOS-ARC-06, section 4.2, item 4: stated. The check does not report a package as not installable on the word of the dry run alone. How it presents them is specified with the helper |
| 3 (the mode of the dry run) | KOS-ARC-06, section 4.2: `-u -s` |
| 4 (`dbupdate -n` creates a directory) | KOS-ARC-06, section 4.2; KOS-SEC-03, OP-01; KOS-SEC-04, section 6.6, assumption A4: the check installs nothing, and this one step writes |
| 5 (what counts as an installed patch) | KOS-ARC-06, sections 4.5, 10.2, and 10.4: a patch directory counts with its rollback archive. The check of section 10.2 does not find a patch replaced in part; that belongs to the second part. For firmware the design already uses the entry of the package database |
| 6 (applications to restart) | KOS-ARC-06, section 4.5, item 2: the dependents of dependents are included, so that no application that uses an updated library is missed. The comparison can then name an application too many, and it does not find scripts; section 11 has it as a limitation. One session was examined |
| 7 (a changed package) | KOS-ARC-06, section 4.6, item 3, and section 10.1: stated |
| 9 (a part of the databases installed) | KOS-ARC-06, section 4.4, note 6: stated. What the repair does with it belongs to the second part |
| 10 (programs keep the old certificates) | KOS-ARC-06, section 4.5, item 1: an update of the system databases leads to the restart indication. From which state of the system it is derived is open |
| 11 (mode and group after `dbupdate`) | KOS-ARC-06, section 4.4, note 6: stated. The file set checks of VT-027 and VT-044 are not changed; they describe a system as installed |
| 12 (what a check names to the mirror) | KOS-ARC-06, section 4.3, and the header of ADR-0032: corrected. It is part of what gate G1 weighs for the daily check |
| 13 (the commands of the indicator) | KOS-OPS-04, section 6.3: the three commands, and `dbupdate -n` where the tool is present |
| K-6, K-7 (the preview and the search index) | KOS-ARC-06, section 9: the preview uses the mode `-s`, since the mode `-n` of the row retrieves the complete package; `-s` is not yet run for this use. The output of the tool is not shown. The version of an entry comes from the repository listing |
| F-3 (a firmware package that fails) | KOS-ARC-05, section 3.5: stated |

## 12. Second part: the question

What does a loss of power leave at the steps of a package update, a package reinstallation and removal, and a firmware installation, and do the tools' own means bring the system back to the state of a run that was not interrupted? ([H-005-02](../../rfcs/handoffs/005-updates-upgrade-repository-offline-packages/H-005-02-loss-of-power-and-repair.md); KOS-ARC-06, sections 10.1 and 10.2.) And does a mount with the option `sync` during an update keep the state one that can be repaired?

## 13. Second part: result

**Of the 13 rows with a removal of power and without the mount, 3 are "Shown": XK-1, XK-8, and XF-1.** Of the other 10, clause a fails in 2 (XK-2 and XK-3, where b to d cannot be observed), b in 7 (XK-4 to XK-7, XF-2, XF-3, XR-1), c in 6 (XK-4 to XK-7, XF-3, XR-1), and d in 8 (XK-4 to XK-7, XK-9, XF-2, XF-3, XR-1). The clauses are those of statement X below. While `pkg_add -u` replaces packages, and in the second after it has reported success, a loss of power left a guest that does not start without input, or files that are neither old nor new under packages that are listed as installed; neither means of repair brought the state back. No package was recorded as `partial-`, and `pkg_check(8)` and `fw_update(8)` can end with status 0 while something is wrong. After `sync(8)` the same loss of power left nothing but the order of lines.

**The mount with the option `sync` during the update narrows the damage and does not remove it.** The two rows with it, XS-1 and XS-2, are not "Shown" either: at the point in the middle of the update the guest still did not start in one repetition of three and in the trial; at the point after the last package every file of the update was the old or the new one, except one generated file that was empty in every repetition and, once, two symbolic links without a target, with every check reporting nothing.

**Statement X of a row**: a, the guest starts without input; b, every item of the interrupted step is not installed, installed, or recorded as partial, and no file is neither the old nor the new one; c, no read-back and no check reports an item as installed that is not completely installed; d, the first means of repair brings the state of a run that was not interrupted. A row is "Shown" when all four hold in every repetition. For XR-1 clause d names the second means. XR-2 and V-1 are measured against the sentence of the document that they name, and XR-3 against the clauses b, c, and d after its three steps.

| Row | The power is removed | Result | In one line |
|---|---|---|---|
| XK-1 | while the first package is retrieved | Shown | Nothing is replaced; a new run completes the update |
| XK-2 | while the files of the middle package are replaced | Shown not to hold: a (all 3) | The guest does not start: the check of `/usr/local` stops |
| XK-3 | between two packages | Shown not to hold: a (all 3) | The same |
| XK-4 | after the last package, before the command ends | Shown not to hold: b, c, d (all 3) | About 2840 of 2962 replaced paths neither old nor new |
| XK-5 | within 1 s after the command has ended | Shown not to hold: b, c, d (all 3) | The same |
| XK-6 | while the second package of a set is installed | Shown not to hold: b, c, d (all 3) | Packages are listed with damaged packing lists, and files are neither |
| XK-7 | while the files of a package are removed | Shown not to hold: b, c, d (all 3) | The package stays listed with files gone; a new run ends with 0, leaves the icon cache as it was before, and leaves `mandoc.db` other than an uninterrupted run does |
| XK-8 | within 1 s after `sync` has ended | Shown | Only the order of lines in lists of dependencies differs |
| XK-9 | 60 s after the command has ended | Shown not to hold: d (all 3) | a, b, and c hold. One file without a name is reconnected to `/var/lost+found` and stays |
| XF-1 | while the firmware package is retrieved | Shown | Nothing installed; a new run installs it |
| XF-2 | while the firmware package is installed | Shown not to hold: b (repetition 3), d (all 3) | A temporary entry stays in the package database; once, two files partly written |
| XF-3 | within 1 s after the command has ended | Shown not to hold: b, c, d (all 3) | The entry and the files exist with other content; a new run does not repair the entry and ends with 0 |
| XS-1 | as XK-2, with the mount `sync` | Shown not to hold: a (repetition 2); b, d (repetitions 1 and 3) | Once no start, as in the trial; else temporary files stay after the repair |
| XS-2 | as XK-4, with the mount `sync` | Shown not to hold: b (all 3), c (repetition 2), d (all 3) | A generated font list is empty, once two links have no target; no means restores them and no check says so |
| XR-1 | once more, during the second means of repair | Shown not to hold: b, c, d (1 repetition) | As damaged as before |
| XR-2, state of XR-3 | not removed: the check of the packages | Shown not to hold: assumption A3 of KOS-SEC-04, section 6.5 | After `pkg_check -f` the database does not pass its own check (O-50) |
| XR-2, state of XK-6 | the same | Shown: the same assumption | The database passes its check; 69 files that are neither stay, which no entry names (O-50) |
| XR-3 | not removed: `fsck -y` by hand after XK-2 | Shown not to hold: b, c, d; the guest starts after the three steps | 2704 of 2962 paths neither |
| V-1 | not removed: the two previews of an installation | Shown: KOS-ARC-06, section 9, "Preview" | Both name the additional packages; `-s` also the disk use, and it retrieves far less |

## 14. Second part: the means

### 14.1 The removal of power and the points

The power is removed by `SIGKILL` of the QEMU process on a raw copy of the recorded disk image; the recorded state is not written. The disk is `virtio-blk` with the default cache of QEMU: what the guest had not written to its device is lost, and what QEMU had taken is kept by the host. A loss in the write cache of a drive is not modelled.

A point is an event that the rig observes and a delay after it: a request that the service receives, a line that the tool prints (`follow.pl` sends new output to the serial port every 5 ms), or the end of the command. The rig looks every 2 ms. A repetition counts when the event was seen and the tool had not gone on to what shows that the point was passed, and no pause of the heat guard lay between event and removal. Event and delay were fixed before the first repetition of a row. A trial of a point is not a repetition. A start whose point was not hit is discarded and repeated: one in XK-6, where `pkg_add` had gone on, and none in another row. A start is also discarded for a cause of the rig.

| Row | Event | Delay | Passed when seen |
|---|---|---|---|
| XK-1 | second request of `quirks`, the first package replaced | 0 | request of `xz` |
| XK-2 | second request of `firefox-esr`, the middle package (27th of 73, 58 files, 360 MB) | 1.2 s | request of `garcon` |
| XK-3 | request of `garcon` | 0 | request of `libunbound` |
| XK-4 | line `Updating font cache` | 0 | `ok` after it |
| XK-5 | end of the command | 0 | — |
| XK-6 | second request for one of the nine packages that are installed before `vlc` | 0.03 s | the third such request |
| XK-7 | line `Deleting vlc-3.0.24` | 0.1 s | end of the command |
| XK-8 | end of `pkg_add`, then `sync` | 0 | — |
| XK-9 | end of the command | 60 s | — |
| XS-1 | as XK-2 | 1.2 s | as XK-2 |
| XS-2 | as XK-4 | 0 | as XK-4 |
| XF-1 | request of the `vmm-firmware` package | 0 | line `; update` |
| XF-2 | line ` add vmm` | 1.02 s | line `; update` |
| XF-3 | end of the command | 0 | — |
| XR-1 | line `xfce4-settings-4.20.5 is missing dependencies` of `pkg_check -f -I` | 5.0 s | end of the command |

**Where the points lie.** `pkg_add(1)` wrote the files of `firefox-esr` under temporary names for about 2.1 s and renamed them into place within about 10 ms: the point of XK-2 lies in the writing, and the moment of the renaming was not hit. The order in which the nine packages of XK-6 are installed differs from run to run; which package a repetition reached is in its `point.txt`. `pkg_delete -I -v` prints its one line before it removes a file: with no delay no file had been removed in a trial.

### 14.2 States, references, and comparison

After the removal the same copy is started once without the tool: the state of the guest, its messages of the start, and the read-backs. From that disk a copy is taken for each means of repair, so that one does not hide what the other does. The first means is a new run of the command; the second, for `pkg_add` and `pkg_delete`, is `pkg_check -f -I` and then the command. `fw_update` has the first only. No other means is used; where a start stops and waits for input, the repetition ends there, except in XR-3.

For each tool two starts without it and two uninterrupted runs give the references. A path is replaced when it differs between them, and varying when it differs between two runs of the same kind. A replaced path after the removal is old, new, or neither. After a repair every path is listed that differs from the uninterrupted run and is not varying. Four paths that a start writes by itself are left out (`/bsd.booted`, `/usr/libexec/ld.so.save`, `/etc/motd`, `/var/spool/smtpd/purge/`), and the files of the rig under `/tmp`.

| Tool | Guest | Command | Replaced | Varying |
|---|---|---|---|---|
| `pkg_add` update | `vt007-d` | `pkg_add -u -I -x` | 2962 | 239 |
| `pkg_add` update, mount `sync` | `vt007-d` | `pkg_add -u -I -x` | 2958 | 246 |
| `pkg_add` reinstallation | a copy of `vt007-du` from which `vlc` and nine packages that only it needs are removed | `pkg_add -I -x vlc` | 1224 | 121 |
| `pkg_delete` | `vt007-du` | `pkg_delete -I -v vlc` | 831 | 101 |
| `fw_update` | `vt007-s`, with `vmm(4)` | `fw_update -p http://10.0.2.100/firmware/8.0` | 10 | 36 |

The lines of `+REQUIRED_BY` and `+REQUIRING` stand in an order that differs from run to run. Their checksum with the lines sorted is taken too, and the evidence marks a list as "the same lines in another order" or "other lines".

**Differences that are not counted against clause d**, beside the order of lines, because a start writes these paths by itself: `/etc/X11/xenodm/authdir/authfiles/A:0-*` (another name at every start), `/var/log/Xorg.0.log.old`, and in some repetitions the rotation of two logs (`/var/log/authlog`, `/var/log/authlog.0.gz`, `/var/log/maillog.0.gz`, `/var/log/maillog.1.gz`).

**Mount options** of every guest: each local file system is `ffs` with `local`, with `nodev`, `nosuid`, and `wxallowed` as usual, without `softdep` and without `sync` (`evidence/x-*/mount.txt`).

**The mount of the rows XS.** Before the command, `mount -u -o sync` is run on `/`, `/var`, and `/usr/local`, the file systems that the update writes to, and on `/tmp`, where a tool can put temporary files. `mount(8)` then reports `synchronous` for each of them beside its other options, which stay. `mount -u -o nosync` after a run that was not interrupted brings back the options of before (`evidence/x-ref-pkg-add-sync/mount-*.txt`). The references of these rows are two starts and two uninterrupted runs with the mount; the means of repair run with the mount; the state after a removal is taken without it. The update took about 49 s with the mount and 17 s without it (one run each, timed by the rig).

**Outputs with other bytes.** After some removals the outputs of `pkg_check(8)` hold bytes outside printable ASCII that can come from other blocks of the disk. Such an output is not in the evidence: `NAME.left-out` says so and counts its lines by kind. The ten or so random characters of a temporary directory of `fw_update(8)` are written as `XXXXXXXXXX`.

## 15. Second part: observations

The evidence of a repetition is in `evidence/x-ROW-N/`: `point.txt`, `state.txt`, the outputs, statuses, and read-backs after the start, and for each means `meansM-*` and `meansM.txt`, the paths that differ from the uninterrupted run.

### 15.1 Update of packages (`pkg_add -u`)

- **O-37.** Removed while the first package is retrieved: the guest starts, every replaced path is old, `pkg_check` finds nothing, and a new run ends with 0 in the state of an uninterrupted run (XK-1).
- **O-38.** Removed during the replacement of `firefox-esr` or before the next package: in six of six repetitions `fsck -p` stops at `/usr/local` with "UNEXPECTED INCONSISTENCY; RUN fsck_ffs MANUALLY", each time on the same inconsistency: a directory entry (`FILE=/man/man3/curl_free.3`, a manual page of a package that was replaced earlier) for an inode that is not allocated (`UNALLOCATED I=31494`). The start waits for input (XK-2, XK-3; `start-screen.txt`, written down by hand from the display).
- **O-39.** `fsck -y` at that prompt ends with 0 and the guest then starts (XR-3). 2704 of 2962 replaced paths are neither old nor new.
- **O-40.** Removed after the last package, or within 1 s after the command ended with 0: the guest starts; 2837 to 2840 of 2962 replaced paths are neither, 117 new, the rest old (XK-4, XK-5). The files have their new size and other content, and lists of the package database are damaged.
- **O-41.** In these states all 237 packages stay listed as installed and none as `partial-`.
- **O-42.** A new run of the update ends with 1: in six of seven repetitions on an error of Perl (`Can't locate object method "compare"`), in one on a package that it cannot locate (XK-5, repetition 2). `pkg_check -f -I` and then the update end with 1, "Couldn't install …". More than 3000 paths differ from the uninterrupted run after either (XK-4, XK-5, XR-3).
- **O-43.** With `sync(8)` between the end of the command and the removal, the guest starts, every package is installed, `pkg_check -n -I` finds nothing, and only the order of lines differs (XK-8).
- **O-44.** 60 s after the end of the command without `sync`: as XK-8, and in all three repetitions `fsck -p` reconnects one file of 64,641 bytes without a name to `/var/lost+found`, which neither means removes (XK-9).

### 15.2 Reinstallation and removal

- **O-45.** Removed while the second package of the reinstalled set is installed: the guest starts; 44 to 126 of 1224 paths are neither old nor new. One or two packages of the set are listed as installed with a packing list that `pkg_check(8)` cannot read ("no pkgname in plist", "bad packing-list"), and it passes over them with status 0. None is listed as `partial-`. A new run of the installation and the second means end with 1, and more than 800 paths differ from the uninterrupted run (XK-6).
- **O-46.** Removed while the files of `vlc` are deleted: the guest starts; 567 to 707 of 831 paths are already new, and `vlc` is still listed as installed, not as `partial-`. `pkg_check -n -I` names the missing files and ends with 0. A new run of `pkg_delete` ends with 0 and `vlc` is gone. In all three repetitions `icons/hicolor/icon-theme.cache` then keeps the size it had before the removal, and `man/mandoc.db` differs in content from the uninterrupted run; the second means gives the same two. In one repetition the lists of dependencies of other packages had lost lines, which the first means did not restore and the second did (XK-7).

### 15.3 Firmware

- **O-47.** Removed while the package is retrieved: nothing is installed, `fw_update -n` offers it, and a new run installs it completely (XF-1).
- **O-48.** Removed while it is installed: the database holds a directory `.firmware-XXXXXXXXXX`, and in one repetition of three two of the firmware files are partly written. A new run installs the firmware and ends with 0; the directory stays, and `pkg_check` passes over it with "skipping" (XF-2).
- **O-49.** Removed within 1 s after the command ended: the entry and the seven files exist, with the right names and mostly the right sizes and other content; the entry is damaged. The read-back of the database shows the firmware; `fw_update -n` offers to add it. A new run writes the files, then prints "Failed to register: … is not firmware" and "add vmm failed", **and ends with status 0**; the entry stays damaged (XF-3).

### 15.4 The check and the repair of the package database

- **O-50.** On the state of XR-3: `pkg_check -n -I` changes no path and ends with 0 although it reports mismatches. `pkg_check -f -I` ends with 0 and changes 95 paths: among them it removes the entries of 14 packages, `quirks`, `xz`, `zstd`, `nss`, and `ffmpeg` of them. The check afterwards ends with 0 and still reports 402 lines of checksums that do not match and 1802 of paths that should exist (XR-2). On the state of XK-6, repetition 1: `-n` changes nothing; `-f` removes the one damaged entry, `libupnp`; the check afterwards ends with 0 and reports nothing. Of the 71 paths of that state that are neither old nor new, 2 are the files of that entry, which `-f` removes, 43 are files of `libupnp`, and 26 are files of `libidn`, which had no entry; the outputs of the means of repair name the package of each file (`x-XK-6-1/means*-means-run.*`). No entry of the database names the 69 files, so the check does not look at them (XR-2).
- **O-51.** A second loss of power during `pkg_check -f -I` leaves a guest that starts, with the database and files as damaged; the second means then ends with 1 (XR-1).

### 15.5 The preview of an installation

- **O-52.** `pkg_add -s -I -x` and `pkg_add -n -I -x` of the user `tester` end with 0 and change no path, `/tmp` included, after the run. Both name the additional packages ("vlc-3.0.24:libebml-1.4.7: ok"). `-s` states the change in disk use ("/dev/sd0h on /usr/local: 77250409 bytes"); `-n` does not. For `vlc` with nine further packages `-s` received 3,815,727 bytes and `-n` 27,855,841; for `firefox-esr` alone 366,063 and 122,020,723 (V-1).

### 15.6 The update with the mount `sync`

- **O-53.** Removed while the files of the middle package are replaced (XS-1). In one repetition of three, and in the trial before them (`x-trial-XS-1-1`), `fsck -p` stops at `/usr/local` with "UNEXPECTED INCONSISTENCY" after "PARTIALLY TRUNCATED INODE I=27723", and the start waits for input. In the other two the guest starts, no file of a package holds other content than the old or the new, and `pkg_check -n -I` finds nothing; the lists of dependencies are between the two states, and so is `ld.so.hints`, which the start writes. A new run ends with 0; 15 temporary files of the interrupted package (`pkg.*`, under `/usr/local/lib/firefox-esr`) stay, and neither means removes them. The file of XK-9 is reconnected to `/var/lost+found` as well (XS-1).
- **O-54.** Removed after the last package, before the command ends (XS-2). The guest starts in all three, and every list of dependencies holds the lines of the uninterrupted run. `/usr/local/share/fonts/firefox-esr/fonts.scale` is empty in all three, where it has 83 bytes before and after an uninterrupted run. In repetition 2 the links `/usr/local/bin/xfrun4` and `/usr/local/share/xdg-terminals/org.gnome.Vte.App.Gtk3.desktop` have an empty or unreadable target. The packages are listed as installed, `pkg_check -n -I` reports nothing, and a new run, of either means, ends with 0 and leaves all of them as they are. The file of XK-9 is reconnected to `/var/lost+found` in all three (XS-2).

## 16. Second part: differences

| Difference | Reason |
|---|---|
| XK-1 was run again after its three repetitions | The comparison of the lists of dependencies with their lines sorted was added after them. The first repetitions had the same outcomes |
| XR-2 on the state of XK-6 uses repetition 1 | The row names no repetition |
| The rows XS mount `/tmp` beside the three file systems that the update writes to | A tool can put temporary files there |
| The rows XS keep the delays of XK-2 and XK-4, although the writing takes longer with the mount | The rows name those points |
| XR-3 types `fsck -y` with its output sent to the serial port, followed by a line with its status | The rig reads it there |
| The control runs of `pkg_delete` were made again with `-v` | The amended command of XK-7 |
| `point.txt` of XR-1 does not quote the end of the output | It holds other bytes |

## 17. Second part: limits

- One point in time for each row. Every other point is not covered; in particular the renaming of the files of a package, a quarter, half, and three quarters of a step.
- `dbupdate(8)`, an update under the helper, and hardware are not covered. The removal of power is the end of a virtual machine; the write cache of a drive is not modelled.
- XK-8 shows what three repetitions gave. Whether `sync(8)` returns only when the data are on the disk was not examined.
- The mount `sync` was examined at two points of one update only, not for removal, installation, or firmware.
- One set of updates, one set of packages, one firmware package. `ffs` with the mount options of section 14.2 only.
- No data set was placed beside the system. What a loss of power does to files that no tool was writing was not examined.
- The damage that a repetition shows depends on what the guest had written to its device at that moment; three repetitions do not give the range.

## 18. Second part: proposed consequences

| No. | For | Proposal |
|---|---|---|
| 14 | KOS-ARC-06, section 4.4 | A step that installs is not ended until what it wrote is on the disk: `sync(8)` after each tool and before the result is reported (O-40, O-43) |
| 15 | KOS-ARC-06, section 10.1 | A `partial-` entry does not show an installation that a loss of power interrupted; the journal is the only sign, and it must itself be on the disk before the tool starts (O-41) |
| 16 | KOS-ARC-06, section 10.2, items 1 to 4 | The result of `pkg_check(8)` is taken from its output, not from its status. State what follows when the check still fails after the repair (O-42, O-50) |
| 17 | KOS-ARC-06, section 10.2, item 3 | `pkg_check -f` can remove the entries of packages that the system needs, `quirks` among them, before the tools can install them again (O-50) |
| 18 | KOS-ARC-06, section 10; KOS-SEC-05, section 6.3 | A loss of power during the replacement of packages can leave a system that the update tools do not repair and that does not start without a person. State what the product offers then: reinstallation, or a copy of the system taken before (O-38, O-42) |
| 19 | KOS-ARC-06, section 9, "Preview" | The mode `-s` gives the additional packages and the disk use without retrieving whole packages (O-52) |
| 20 | KOS-ARC-05, section 3.5 | After an interrupted firmware installation the entry of the database can stay damaged, and `fw_update(8)` ends with 0 (O-49) |
| 21 | KOS-ARC-06, section 4.4 | A mount with the option `sync` during the step does not make an update safe against a loss of power: the guest can still fail to start, and a file or a link can be left empty without any check saying so. If the design uses it, say what it does not give; an update takes about three times as long (O-53, O-54) |

## 19. Second part: decisions

Decided by the architecture role and approved by the project owner with version 0.16.0 of the project (`CHANGELOG.md`). The numbers are those of section 18. ADR-0032 stays Proposed; gate G1 decides it.

| Consequence | Decision |
|---|---|
| The rows as a whole | KOS-ARC-06, section 10.5, has what a loss of power left at each point. KOS-SEC-04, sections 6.5 and 6.6, and KOS-SEC-05, section 6.4, record what does not hold. The header of ADR-0032 records the result |
| 14 (`sync(8)` after each tool) | KOS-ARC-06, section 4.4, note 7: taken as proposed, for every tool of the installation |
| 15 (the journal is the only sign) | KOS-ARC-06, section 10.1: taken as proposed |
| 16 (`pkg_check(8)` by its output) | KOS-ARC-06, section 10.2, item 1: taken as proposed. What follows when the check still fails after the repair is part of the open question of section 10.5 |
| 17 (`pkg_check -f` removes entries) | KOS-ARC-06, section 10.2, item 3, records it. Whether the repair keeps this step is part of the open question |
| 18 (a system that the tools do not repair) | Not decided with this version. KOS-ARC-06, section 10.5 and section 11, limitations 1 and 11, state it, and `ROADMAP.md` says when it is decided |
| 19 (the preview) | KOS-ARC-06, section 9: taken as proposed |
| 20 (the entry of the firmware) | KOS-ARC-05, section 3.5: recorded |
| 21 (the mount with the option `sync`) | Not decided with this version; part of the open question. KOS-ARC-06, section 10.5, records what the rows showed |
