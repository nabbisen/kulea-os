# Handoff H-005-03 — The kulea package repository (VT-009)

| Field | Value |
|---|---|
| Handoff | H-005-03 |
| RFC | [RFC 005](../../accepted/005-updates-upgrade-repository-offline-packages.md), sections 4.3, 5.1 to 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7; of [RFC 002](../../done/002-objects-outside-the-file-sets.md) section 7 |
| Validation task | VT-009 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.2) |
| Issued by | Architecture role, 2026-12-28 |
| For | Implementation and testing role |
| Depends on | H-001-05: the build host `vt032-build` and the test port of VT-032. H-003-02: the guest with the profile (`vt015-d`). H-005-01: the conditions of a run, the measurement of "changes nothing", and how the signer of an installed package is read (record of VT-007) |
| Review request | `.git-exclude/review-requests/H-005-03-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Build test packages from a project ports directory with the ports framework of OpenBSD 8.0, sign them with test keys, offer them as a second package repository, and record what `pkg_add(1)` and `pkg_delete(1)` do with them: which signatures they accept, from which repository they take a name, what they do with an account, a service script, and a sample file, and how they deliver and change the public keys of the project. The record is the evidence for [ADR-0005](../../../docs/src/adr/0005-kulea-package-repository-scope.md), [ADR-0020](../../../docs/src/adr/0020-release-signing-and-trust-anchors.md), and [ADR-0021](../../../docs/src/adr/0021-packaging-of-kulea-software.md), which are Proposed.

## 2. Background

1. The three decisions and the sections that rest on them were written from manual pages and sources. Each names VT-009 for what was not observed: ADR-0005, section 8; ADR-0020, section 8; ADR-0021, sections 7 and 8; [KOS-ARC-06](../../../docs/src/architecture/packages-updates.md), sections 3.2 and 6; [KOS-SEC-06](../../../docs/src/security/supply-chain.md), sections 3.1, 3.3, and 7.2; [KOS-OPS-01](../../../docs/src/operations/build-release.md), section 5.2.
2. The design gives the package key of the project the same authority on an installed system as the package key of OpenBSD (KOS-ARC-06, section 3.2, rules 3 and 4). What limits it is the order of the package path, the scoping of names, and a check of the signer after each operation. The rows R and S show whether these three do what the design says.
3. Facts that I checked on 2026-12-28. Verify each before you rely on it.
   - `pkg_add(1)` verifies a package through `signify -zV -t pkg` (`usr.sbin/pkg_add/OpenBSD/PackageRepository.pm`, `signify_pipe` and `keytype`). `signify(1)` documents for `-t` that the key must match `/etc/signify/*-keytype.pub`.
   - The definition `SIGNER` is described in `pkg_add.1` and `pkg_info.1`. No other file under `usr.sbin/pkg_add` contains the word.
   - The package path is built from `TRUSTED_PKG_PATH`, then from `PKG_PATH`, and without both from the word `installpath` (`OpenBSD/PackageLocator.pm`, `add_default`).
   - `pkg_sign(1)` takes `-s signify2 -s priv`, `-o dir`, and `-S source` (`OpenBSD/PkgSign.pm`).
   - The framework passes the account registry to `pkg_create(1)`: `_PKG_ARGS = -u ${PORTSDIR}/infrastructure/db/user.list` (`infrastructure/mk/bsd.port.mk`). `pkg_create(1)` then reports an account that is "not registered" or has an "id mismatch" (`OpenBSD/PkgCreate.pm`). The registry of the release holds the identifiers 500 to 905, and none of the block 60100 to 60199.
   - VT-032 placed its test port under `/usr/ports/mystuff`, which the framework searches by default (`infrastructure/mk/pkgpath.mk`, `PORTSDIR_PATH`). A directory outside `/usr/ports` was not tried.
   - VT-032 established that the bulk build tool needs a build directory that its accounts can reach, and that it ends with status 0 when a port fails (record of VT-032).
4. ADR-0005 says that the difference between the manual page and the code on `SIGNER` is reported to OpenBSD after this task has confirmed it on the release. Row S-3 is that confirmation. The report is a decision of the project owner.
5. Installation from the media without a network is H-005-04. The release upgrade is H-005-05. The release descriptor is not a subject of this Handoff.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-009; ADR-0005, section 8; ADR-0020, section 8, items 2 and 3; ADR-0021, section 7, items 3 to 5, and section 8; KOS-ARC-06, sections 3.2, 6.2, 6.3, and 6.4; KOS-SEC-06, sections 3.1 and 3.3; KOS-SEC-04, section 6.8, property I7 and the assumptions A2 and A3; KOS-SEC-05, section 5 (package conformance test) and section 6.4 (WF-07); KOS-OPS-01, section 5.2; FR-SWM-003; NFR-CMP-004; NFR-SEC-013.

## 4. Scope

### 4.1 Change scope

`validation/vt-009/` (procedure files, the test ports, the record, the evidence) and a row for VT-009 in `validation/README.md`.

### 4.2 Non-change scope

Everything else. The files of the rig under `validation/vt-032/` and the files of the earlier tasks are used and not changed. The recorded states of the earlier guests are copied and not changed. No document under `docs/` is changed.

## 5. Required work

### Design that is fixed

1. **Two guests.** `vt009-b`: a copy of the recorded state of `vt032-build`. It builds the ports, generates the keys, and signs. `vt009-d`: a copy of the recorded state of `vt015-d`. It installs. One guest runs at a time. Each row starts from a recorded state and names it.
2. **Seven test keys**, generated in `vt009-b` with `signify -G -n`:

   | Key | Stands for | In `/etc/signify` of `vt009-d` |
   |---|---|---|
   | `kuleatest-80-pkg`, `kuleatest-80-media` | The installed series | Yes |
   | `kuleatest-81-pkg`, `kuleatest-81-media` | The following series | Yes |
   | `kuleatest-82-pkg`, `kuleatest-82-media` | The series after the next | Only through the package of row T-2 |
   | `kuleatest-00-pkg` | A key that the system does not trust | Never |

   A private key stays in `vt009-b` and is deleted with it. The four public keys of the series 80 and 81 are brought to `vt009-d` over the transfer of the rig and placed in `/etc/signify`, as the site set places them at installation (KOS-SEC-06, section 3.1, item 4); the recorded state of `vt009-d` holds them. The keys of the series 82 reach it only through the package of row T-2, and `kuleatest-00-pkg` never does. No key and no checksum of a key is committed (section 10, item 7).
3. **The test ports** are committed under `validation/vt-009/ports/kulea/`, one directory for each port, written from ADR-0021, section 6. In `vt009-b` they lie in a directory outside `/usr/ports`, which `PORTSDIR_PATH` names. Every package name begins with `kulea-test-`. The source of a port is a distribution file that is made as in VT-032 (`95-distfile.py`). The distribution file of `kulea-test-config` holds public keys: it is made in `vt009-b`, and neither it nor its `distinfo` is committed.

   | Port | Content |
   |---|---|
   | `kulea-test-daemon`, versions 0.1.0 and 0.2.0 | A program that runs as a daemon and does nothing else; the account `_kuleatest` and the group of the same name, both with the identifier 60199, in the form of `@newuser` and `@newgroup` that refuses another identifier; a service script with `@rcscript`; one configuration file with `@sample`; one ordinary file; a manual page. A dependency at run time on two official packages: one that `vt009-d` has installed, and one that it has not. Version 0.2.0 differs in the ordinary file and in the sample file |
   | `kulea-test-config`, versions 80.0.0 and 81.0.0 | The public keys, each as a `@sample` file for `/etc/signify`. Version 80.0.0 holds the four keys of the series 80 and 81, version 81.0.0 the four keys of the series 81 and 82 |
   | `kulea-test-same`, two builds of one content with the versions 0.1.0 and 0.2.0 | Three files of together about 5 MB that do not change between the two builds |
   | `kulea-test-clash` | One file at a path that an installed official package owns, one at a path that exists and belongs to no package, and one new file |
   | A package under an official name | The name of a small official package that `vt009-d` has installed, with a higher version and one file. Say in Part 1 which package you chose |

   The identifier 60199 is test data of this task. The task assigns no identifier of the block; the assignment is in KOS-SEC-03, section 5.
4. **The test repository** is a directory of the work area that the service of the rig offers to guests under a path of its own, with a listing in the form that the service gives for the package directory of OpenBSD. It holds signed packages only, unless a row says otherwise. A signed package leaves `vt009-b` over the transfer of the rig.
5. **The package path of a row** is given in the environment variable `PKG_PATH` and stated with the row. "Official" is the package directory of the local copy. `TRUSTED_PKG_PATH` and `-D unsigned` are not used on `vt009-d` in any row.
6. **The conditions of a run, what is recorded, and "changes nothing"** are the design items 4, 5, and 6 of H-005-01. For a row that expects a refusal, the measurement before and after is part of the row.
7. **The table of outcomes** of H-005-01, design item 7, is continued for `pkg_add(1)` and `pkg_delete(1)` with the outcomes of this Handoff: refused for the signature, refused for a file that exists, refused for an account, and name not found.
8. **A key file is compared in the guest** with `cmp(1)`, and the evidence holds the words "equal" or "different", the name, the size, and the mode. It holds no content and no checksum of a key file.

### WP-1 Guests, keys, ports, and the repository

The two guests, the keys of design item 2, the ports of design item 3, and the empty test repository. The record names the stages and the checksums of the recorded states of the guests, as before.

### WP-2 The rows

Every row follows design item 6. A row that names several cases has one result for each case when the cases differ.

**Building and signing, on `vt009-b`**

| Row | What is observed | For |
|---|---|---|
| B-1 | A port in a directory outside `/usr/ports`: what `PORTSDIR_PATH` must contain and where it is set; what the framework requires of the directory and of the category; `make package` of `kulea-test-daemon` under the conditions of the build of VT-032; that the framework and the modules of the tree are unchanged afterwards (a comparison of `/usr/ports/infrastructure` with the archive of the release, by path and checksum) | ADR-0021 §6 rule 2, §8 item 1 |
| B-2 | The account registry: `make package` of `kulea-test-daemon` without the added line, with the line, and with a line that names another identifier. For each: the output, the exit status, and the step at which it ends. With the line: the one difference of `/usr/ports/infrastructure` from the archive of the release | ADR-0021 §6 rule 7, §7 item 3, §8 item 1 |
| B-3 | Signing: `pkg_sign(1)` of the built packages with `kuleatest-80-pkg`: the command, the account, the output, the exit status. The signer and the date that `pkg_info(1)` reads from the signed file. What the package directory of the framework holds beside the packages, and whether `pkg_add(1)` requests any of it (row R-1) | ADR-0021 §6 rule 13; KOS-OPS-01 §5.2 item 3 |
| B-4 | The bulk build with a dependency: `kulea-test-daemon` built by `dpb(1)` in the build chroot, with its dependencies taken from the official packages of the local copy. Then a variant of the port whose build runs a program of an official package that it does not declare, built in the same run after a port that declares that package: whether the build finds the program. The settings that the run needed beyond those of VT-032 | KOS-OPS-01 §5.2 item 2; KOS-SEC-06 §7.2 item 5 |

**Signatures, on `vt009-d`**

| Row | What is observed | For |
|---|---|---|
| S-1 | Accepted: `pkg_add` of a test package signed with `kuleatest-80-pkg`, and of one signed with `kuleatest-81-pkg`. The signer that the installed packing list records for each | ADR-0020 §8 item 2; ADR-0005 §8; KOS-SEC-04 §6.8 A2 |
| S-2 | Refused: a package that is not signed; one signed with `kuleatest-00-pkg`; one signed with `kuleatest-80-media`; a signed package of which one byte was changed afterwards; a package signed with `kuleatest-80-pkg` while the file of that name in `/etc/signify` holds another public key. For each: the outputs, the exit status, and that nothing was installed | ADR-0020 §8 item 2; KOS-ARC-06 §3.2; KOS-SEC-06 §3.3 |
| S-3 | The definition `SIGNER`: `pkg_add -D SIGNER=openbsd-80-pkg` of a package signed with `kuleatest-80-pkg`, and `pkg_add -D SIGNER=kuleatest-80-pkg` of an official package. Whether either is refused, and what is printed | ADR-0005 §7 item 6, §8; KOS-ARC-06 §3.2 rule 3 |
| S-4 | The package under an official name, signed with `kuleatest-80-pkg`, installed from a path that holds the test repository only: whether `pkg_add` accepts it, and what the read of the signer gives for it. Then the signer of every installed package of `vt009-d`, read in the way of VT-007, row K-2: the command, the duration, and the list of the signers with the number of packages of each | KOS-ARC-06 §3.2 rule 5; KOS-SEC-04 §6.8 I7; KOS-SEC-05 §5 |

**Two repositories and the scoping of names, on `vt009-d`**

| Row | What is observed | For |
|---|---|---|
| R-1 | The form of the path: `PKG_PATH` with two entries, the official one written as the address and as the word `installpath`, the test repository written with the expansions of release and architecture and without `%c/packages/`. For each form: every request that the service received, in order, and which directories `pkg_add` asked for | KOS-ARC-06 §6.2 item 2, §6.3 |
| R-2 | `pkg_add kulea-test-daemon` with the path official, test: from which repository each of the three packages comes (the requests), and the signer of each. The same with the test repository alone: the output and the exit status for the dependency that is not found, and what is installed | ADR-0005 §8; KOS-ARC-06 §6.3; KOS-ARC-04 §3.1 |
| R-3 | A name that both repositories contain (the package of row S-4): `pkg_add NAME` and `pkg_add -u NAME` with the path official, test, and with the path test, official. For each of the four: which file is taken, and what is printed about the other | ADR-0005 §8; KOS-ARC-06 §6.3 |
| R-4 | A dependency that the test repository supplies: a build of `kulea-test-daemon` that requires the package of row S-4 in its higher version. `pkg_add` and `pkg_add -u` of `kulea-test-daemon` with the path official, test: whether the package under the official name is taken from the test repository | KOS-ARC-06 §6.3, last paragraph; KOS-SEC-04 §6.8 I7 |
| R-5 | The official path alone: `pkg_add kulea-test-daemon` (the output and the exit status for a name that is not found), and `pkg_add -u` of everything while test packages are installed: what is printed for them, the exit status, and whether the result differs from the same update without them | KOS-ARC-06 §4.4 and §6.3; ADR-0032 |
| R-6 | The listing of a repository: what `pkg_add` requests of a repository over HTTP, and which of these forms of the answer it accepts: the listing of the service of the rig; the automatic index of `httpd(8)`; a listing whose links are absolute paths; a listing that names a file that is not there. Then one installation over HTTPS from `httpd(8)` on the loopback address of the guest, with a certificate that a test authority signed and that authority added to the certificate file of the guest; and the same without that addition | ADR-0005 §8; KOS-ARC-06 §6.2 item 3; RFC 005 §5.4 |
| R-7 | A file that exists: `pkg_add kulea-test-clash`. For each of its three files what is printed, the exit status, and that nothing was installed. The same with the existing file equal in content to the file of the package | ADR-0005 §8; KOS-ARC-06 §6.4 |
| R-8 | The comparison at build time: the names of the test packages against `index.txt` of the package directory, and the paths of their packing lists against the paths of all official packages. State which file of the local copy or of an official package gives these paths, how large it is, and whether the comparison finds the two paths of `kulea-test-clash`. If nothing gives them, say so | NFR-CMP-004; KOS-SEC-05 §5; KOS-ARC-06 §6.4 |

**Account, service script, and sample file, on `vt009-d`**

| Row | What is observed | For |
|---|---|---|
| A-1 | `pkg_add kulea-test-daemon-0.1.0`: the entries of the account and the group; the service script, its mode, and that the service is not enabled; the sample file and its installed copy; everything that `pkg_add` prints | ADR-0021 §6 rules 7 to 9, §8 item 2 |
| A-2 | The account in conflict, each from the state before A-1: the account `_kuleatest` exists with another identifier; the identifier 60199 belongs to another account; the group exists with another identifier. For each: the outputs, the exit status, and what is installed | ADR-0021 §7 item 4, §8 item 1 |
| A-3 | `pkg_add -u` to version 0.2.0, once with the sample file unchanged and once changed, each with the service enabled and running: the account, the service script, both files, whether the daemon that runs afterwards is the new program, and what is printed | ADR-0021 §8 item 2; KOS-ARC-06 §4.4 note 3 |
| A-4 | `pkg_delete kulea-test-daemon` and `pkg_delete -c`, each with the sample file unchanged and changed and with the daemon running: the account and the group, the service script, the files, the process, the entry in `rc.conf.local`, and what is printed | ADR-0021 §8 item 2 |
| A-5 | `pkg_delete` of the official package that `kulea-test-daemon` needs, as a daemon runs it: the output, the exit status, and that both packages are still installed | FR-SWM-003; ADR-0021 §6 rule 10 |
| A-6 | The amount of data of an update in which nothing changed: `pkg_add -u kulea-test-same` from 0.1.0 to 0.2.0. The requests with their sizes against the size of the package, and the files that the update wrote (the measurement of design item 6). The same for `kulea-test-daemon`, where two files changed | ADR-0021 §7 item 5 |

**The public keys, on `vt009-d`**

| Row | What is observed | For |
|---|---|---|
| T-1 | Delivery: with the four keys of the series 80 and 81 placed beforehand, as the site set places them, `pkg_add kulea-test-config-80.0.0`: what is printed, and each key file compared before and after. The same with one of the four files different from the copy of the package, and with one of them absent | ADR-0020 §8 item 3; KOS-SEC-06 §3.1 items 3 and 4 |
| T-2 | The change of the series: `pkg_add -u` to `kulea-test-config-81.0.0`, signed with `kuleatest-81-pkg`: which key files are removed, kept, and added, and what is printed. The same when the administrator has changed one file of the series 80. Afterwards: a package signed with `kuleatest-80-pkg` and one signed with `kuleatest-82-pkg`, each accepted or refused | ADR-0020 §8 item 3; KOS-SEC-06 §3.1 item 3; KOS-SEC-04 §6.8 A3; KOS-SEC-05 §6.4 WF-07 |
| T-3 | The removal: `pkg_delete kulea-test-config`, with and without `-c`: what becomes of the key files, what is printed, and whether a signed test package is accepted afterwards | KOS-SEC-06 §3.1; KOS-SEC-05 §6.4 WF-07 |

### WP-3 The record

`validation/vt-009/record.md`, in the form of the earlier records. Its result contains: the table of outcomes of design item 7; the commands of building and signing as they were run; for the rows R, one table that states for each path and each request from which repository the package came; and the proposed consequences for the three decisions and the documents of section 2, item 1. The coverage table has the rows above.

## 6. Required evidence

1. For each row, the files of H-005-01, design item 5, under `validation/vt-009/evidence/`.
2. For each refusal, the list of the paths that differ before and after, also when it is empty.
3. For the rows R, the log of the service of the rig, from which the origin of each package is read.
4. For B-1 and B-2, the comparison of `/usr/ports/infrastructure` with the archive of the release.
5. The test ports as they were built. No package, and nothing of section 10, item 7.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-2 has one result of RFC 003, section 5.2, for each of its cases, and each that is not "Shown" names what is missing or what was tried.
2. Every result names the package path, the recorded state, and the conditions of its run.
3. Another person can repeat each row from the record, the committed files, and the local copy, with keys of their own.
4. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not alter a tool. Do not use `TRUSTED_PKG_PATH`, `-D unsigned`, or any other means that waives a verification on `vt009-d`. On `vt009-b` the framework uses `TRUSTED_PKG_PATH` for what it has built itself; that is its released behavior and is recorded.
2. Do not change the ports tree of `vt009-b` beyond the one line of row B-2.
3. Do not build a package by hand with `pkg_create(1)` where the row asks for a port. The package under an official name may be made in either way; say which.
4. Do not change a file of the local copy. The test repository is a directory of its own.
5. Do not give a guest a route or a name service. The certificate authority of row R-6 is added in that row only, on a copy of the state, and no other row runs on that copy.
6. Do not take an exit status of 0 as the result of a row, and do not take a message as proof of a refusal. The result is what the state after the run shows.
7. Do not replace a case that you could not produce by a reading of the source. The case is then "Not determined", with what was tried.
8. Do not offer a test package or a test key outside the rig.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output that describes a processor is not copied.
2. No number of processors or threads of the host is written in a file. The number of jobs of a build is set in the work area and not in a committed file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time.
5. Every wait has an end, stated in the procedure before the run. A tool that does not end within its wait is stopped, and that is the observation of the row.
6. Figures of the host stay in the work area. Lines on a pause of the guard are not copied; one neutral note stands in their place. A duration is stated without the pauses.
7. **Keys.** No private key, no public key, no certificate, and no checksum or fingerprint of one is committed or copied into the review request. A package is not committed, and neither is a checksum of a signed package, since the signature is part of it. This includes the packing list of `kulea-test-config`, which holds a checksum of each key file. Evidence that would hold one of these is counted and left out, as in H-005-02. Accounts and passwords of the guest are test data and are stated in the record.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs is kept in the work area; one command starts the series again and skips the runs that have a result. A build that would take longer than one hour is reported before it is started.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row. This does not apply to what the documents already state in public: that every package key in `/etc/signify` is accepted for every name, and the difference on `SIGNER`.

## 11. Known risks

1. **The build host may lack space or a setting for a port with dependencies.** VT-032 built a port without dependencies. Report what is missing with Part 1; a larger disk for `vt009-b` is within this Handoff, a change of the rig is not.
2. **Row B-4 may not be decidable in one run.** Whether a build sees a package depends on what the tool removed before it. State the order of the builds and what was installed at the start of each. The row is run last, so that it holds up no other.
3. **A refusal for an account may leave a part of the package installed.** That is the observation of row A-2; each case starts from a recorded state.
4. **The update of row T-2 may ask a question.** The run has no terminal. If the tool waits or ends for that reason, that is the observation.
5. **A pause of the guard may fall into a timed step.** A duration that a pause touched is taken again.
6. **`httpd(8)` in the guest serves the same guest.** Row R-6 shows the form of the listing and the transport, not a load.

## 12. Questions and stop conditions

Stop and write a question when:

1. a port of design item 3 cannot be written from ADR-0021, section 6, as it stands, or a rule of that section cannot be followed on the release;
2. `vt009-b` needs more than 10 GB of additional space, or a package of the local copy that a build needs is missing;
3. a row needs a change of a file of the rig or anything of the host;
4. a guest stops answering;
5. constraint 9 of section 10 applies;
6. an instruction of this Handoff contradicts RFC 005, RFC 001, or a document. Check the rows against ADR-0005, ADR-0020, and ADR-0021 before the first run, and ask at once if they differ.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-005-03-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-009 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. **Report in five parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1 after WP-1 and the rows B-1 to B-3: the guests, the ports, the package that you chose for the official name, and the commands of building and signing. Go on without waiting when no stop condition applies.
   - Part 2: the rows S-1 to S-4.
   - Part 3: the rows R-1 to R-8.
   - Part 4: the rows A-1 to A-6.
   - Part 5: the rows T-1 to T-3 and B-4, with the record complete.
6. Delete files by name. `git clean` is not used in the shared working tree.
