# Handoff H-005-04 — Installation of packages without a network (VT-010)

| Field | Value |
|---|---|
| Handoff | H-005-04 |
| RFC | [RFC 005](../../accepted/005-updates-upgrade-repository-offline-packages.md), sections 4.3, 5.1, 5.2, 5.4, 5.5, 5.7, 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-010 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.2) |
| Issued by | Architecture role, 2026-12-28 |
| For | Implementation and testing role |
| Depends on | H-005-01: the guest `vt007-s`, the conditions of a run, and the measurement of "changes nothing". H-005-03: the signed test packages, the public test keys, and how the signer of an installed package is read (record of VT-009) |
| Review request | `.git-exclude/review-requests/H-005-04-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Determine the packages that a default installation needs, with their number and their size, and install them on a system without a network from directories of a local medium, with `pkg_add(1)` verifying every signature. The record is the evidence for the package set of the installation image ([KOS-ARC-05](../../../docs/src/architecture/install-boot-storage.md), section 2.1; [KOS-OPS-01](../../../docs/src/operations/build-release.md), section 6.4), for NFR-PRF-003, and for FR-INS-013.

## 2. Background

1. The installation image carries the official packages of the default desktop profile and of the default application set with everything that they need, and the kulea packages. The site script installs them with `pkg_add(1)` from the directories of the media (KOS-ARC-05, section 3.5, step 2). The documents name VT-010 for the closure of the set, its size, and the installation from a local directory.
2. **The default application set is not decided.** [ADR-0030](../../../docs/src/adr/0030-default-application-set.md) proposes the browser and the email client and leaves five functions open; the project owner fixes the set at gate G2. This Handoff therefore measures a working set (section 5, design item 1). The working set is a means of the measurement and no decision.
3. Facts that I checked on 2026-12-28. Verify each before you rely on it.
   - `index.txt` of the package directory is a listing with the size of every package file (1,000,382 bytes, 13060 package files; record of VT-009, row R-8). It is not signed.
   - The package directory holds the official package `sqlports-7.55` (46,279,267 bytes by `index.txt`). The local copy holds 305 package files and not this one.
   - VT-009: `pkg_add(1)` asks a repository for its listing and for package files, and for nothing else; it ends with status 0 when a name is not found; a package with one changed byte is refused with "Error while reading header" (rows R-1, R-5, S-2). All of this was observed over HTTP. **Nothing was observed for a directory of the local filesystem.**
   - VT-009: with the word `installpath`, `pkg_add(1)` asks the directory of the updated packages before the directory of the release (row R-1).
   - VT-007: `pkg_add(1)` updates the package `quirks` in every run that has a repository (record of VT-007, row K-2).
4. The installation from the site script in the installation environment is VT-001 and VT-003. The assembly of the image and the sizes of its partitions are VT-033. The choice among the candidates of an application is VT-020. None is a subject of this Handoff.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-010; NFR-PRF-003; FR-INS-013; ADR-0012, section 7, item 3; ADR-0030, section 4 (the candidates) and section 7, item 6; KOS-ARC-05, sections 2.1, 3.5 (step 2), and 4.3; KOS-OPS-01, section 6.4; KOS-ARC-06, sections 3.2 and 6.2, item 6.

## 4. Scope

### 4.1 Change scope

`validation/vt-010/` (procedure files, the record, the evidence) and a row for VT-010 in `validation/README.md`.

### 4.2 Non-change scope

Everything else. The files of the rig and of the earlier tasks are used and not changed. The recorded states of the earlier guests are copied and not changed. No document under `docs/` is changed.

## 5. Required work

### Design that is fixed

1. **Three sets of names.**

   | Set | Content |
   |---|---|
   | P, the profile | The packages that [KOS-ARC-04](../../../docs/src/architecture/desktop.md), section 3.2, names, and for each line that says "Selected by" the packages that the named decision proposes. Where a decision names several candidates without a proposal, the one that an earlier task installed (VT-015, VT-017); say which |
   | A, the applications | `firefox-esr` and `thunderbird`, and for each of the five open functions of ADR-0030, section 4, the first candidate of its line: `libreoffice`, `atril`, `mpv`, `xarchiver`, `galculator`. With them the Japanese language pack of each of these applications for which the package index holds one (ADR-0025, section 6, rule 8) |
   | K, the kulea packages | The signed test packages of VT-009: `kulea-test-daemon` 0.1.0, `kulea-test-same` 0.1.0, and `kulea-test-config` 80.0.0 |

   The working set is P, A, and K with everything that they need. Report your reading of P and A in Part 1, with the document line for each name, before the first installation.
2. **The closure is computed before it is installed.** State the means: the ports tree of `vt032-build`, the official package `sqlports`, or the packing lists. Row I-1 then checks the computed closure against what `pkg_add(1)` installs.
3. **Versions.** For each name, the updated package of `packages-stable` where the local copy holds one, and the package of the release otherwise (KOS-OPS-01, section 6.4). The record lists which names have an updated package.
4. **The medium** is a disk image of the work area with one filesystem, attached to the guest as a second disk and mounted read-only. It holds two directories: the official packages of the closure, and the kulea test packages. It holds no listing file unless a row says so.
5. **The guest** `vt010-s` is a copy of the recorded state of `vt007-s`: OpenBSD 8.0 as installed, without packages. The four public test keys of the series 80 and 81 are placed in `/etc/signify`, as the site set places them. Each row starts from the recorded state.
6. **Without a network.** In every row of group I the guest has no network adapter, or the service of the rig is stopped; state which. Where the service runs, its log shows that no request arrived. `/etc/installurl` is as the installation left it; state its content.
7. **The conditions of a run, what is recorded, and "changes nothing"** are the design items 4, 5, and 6 of H-005-01. `TRUSTED_PKG_PATH` and `-D unsigned` are not used.
8. **Space** is read before and after each installation, for each filesystem (RFC 005, section 5.7).

### WP-1 Inputs

1. The names of P and A, and the computed closure with the number and the sum of the sizes by `index.txt`, before anything is retrieved.
2. Retrieval under RFC 001, section 5.2: from a mirror that OpenBSD lists, over HTTPS, verified against the signed list. Go on without waiting when the sum of what is to be added is below 3 GB and every file is on such a mirror. A file that does not match the signed list of the local copy is not added, and the list is not changed.
3. The medium of design item 4.

### WP-2 The rows

| Row | What is observed | For |
|---|---|---|
| C-1 | The closure of P, and of P with A: the number of packages and the sum of the sizes of their files, with the list. The same for the packages that P and A need and do not name | KOS-PMG-04; KOS-ARC-05 §2.1 |
| C-2 | For each candidate of each open function of ADR-0030, section 4: the number and the size of the packages that it adds to the closure of P with `firefox-esr` and `thunderbird`. By computation only; no candidate outside set A is retrieved for this row | ADR-0030 §7 item 6; NFR-PRF-003 |
| C-3 | The size of the package set against NFR-PRF-003: the sum of row C-1; the smallest and the largest sum that the candidates of row C-2 give; the sum of the file sets of the release in the local copy. The record states what of 7,000 MiB remains for the rest of the image in each case. It does not judge whether that suffices: the rest is measured by VT-002 and VT-033 | NFR-PRF-003; ADR-0012 §7 item 3 |
| I-1 | The installation of the working set from the medium, in one run of `pkg_add(1)`: how the two local directories are written in `PKG_PATH`, and whether a directory needs a listing or a layout by release and architecture; the outputs and the exit status; the duration; every package installed against the computed closure; the signer of every installed package; the space of each filesystem before and after | KOS-PMG-04; KOS-ARC-05 §3.5 step 2, §4.3; KOS-OPS-01 §6.4 |
| I-2 | The set is closed: the same run with one package that another needs removed from a copy of the medium, once a package of the release and once `quirks`. For each: the outputs, the exit status, what is installed, and whether the missing file is named | KOS-OPS-01 §6.4; KOS-ARC-06 §3.2 rule 6 |
| I-3 | Signatures from a local directory, each as a request for one test package and as a part of the run of I-1: a package with one byte changed; a package that is not signed; a package signed with `kuleatest-00-pkg`; an official package with one byte changed. For each: the outputs, the exit status, whether the package is named, what else is installed, and whether the run as a whole can be told from a success | FR-INS-013; KOS-ARC-06 §3.2 |
| I-4 | A local file named directly: `pkg_add /PATH/FILE.tgz` for a signed test package, for the unsigned one, and for the one with a changed byte | FR-INS-013 |
| I-5 | Two versions of one name in the directory, the package of the release and its updated package: which is installed, and what is printed. Then the directory of the release alone | KOS-OPS-01 §6.4 |
| I-6 | After I-1, with the service of the rig reachable: `pkg_add -u` as VT-007 ran it. Whether the packages that came from the medium are updated like those of VT-007, and what the installed packing lists record as their origin | KOS-ARC-06 §4.4, §6.2 item 6 |

### WP-3 The record

`validation/vt-010/record.md`, in the form of the earlier records. Its result contains: the three sums of row C-3 in one table; the command of the installation as it was run; the table of outcomes of H-005-01, design item 7, continued for an installation from a local directory; and the proposed consequences for KOS-ARC-05, KOS-OPS-01, ADR-0012, and ADR-0030. The coverage table has the rows above.

## 6. Required evidence

1. For each row of group I, the files of H-005-01, design item 5, under `validation/vt-010/evidence/`.
2. For row C-1 the list of the closure with the size of each file, and for row C-2 one table.
3. For each refusal, the list of the paths that differ before and after, also when it is empty.
4. For the rows without a network, the log of the service when it ran, or the statement that the guest had no adapter with the command line of the guest.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-2 has one result of RFC 003, section 5.2, for each of its cases, and each that is not "Shown" names what is missing or what was tried.
2. The working set is named as such wherever a sum is stated, and no sum is called the size of the default application set.
3. Another person can repeat each row from the record, the committed files, and the local copy, with test keys of their own.
4. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not alter a tool. Do not use `TRUSTED_PKG_PATH`, `-D unsigned`, or any other means that waives a verification.
2. Do not change a file of the local copy. A changed package is a copy on a copy of the medium.
3. Do not give the guest a route or a name service.
4. Do not take an exit status of 0 as the result of a row, and do not take a message as proof of a refusal. The result is what the state after the run shows.
5. Do not replace a case that you could not produce by a reading of the source. The case is then "Not determined", with what was tried.
6. Do not state a size from memory or from a document. A size is read from `index.txt`, from a file, or in the guest, and the record says from which.
7. Do not commit a package or the medium.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output that describes a processor is not copied.
2. No number of processors or threads of the host is written in a file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one. The image of the medium is made in a guest, or with a tool that the rig already uses.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time. A retrieval runs at the lowest priority too.
5. Every wait has an end, stated in the procedure before the run. A tool that does not end within its wait is stopped, and that is the observation of the row.
6. Figures of the host stay in the work area. Lines on a pause of the guard are not copied; one neutral note stands in their place. A duration is stated without the pauses.
7. **Keys.** As in H-005-03, section 10, item 7. No private key exists for this task: the test packages are those that VT-009 signed. If a row needs a package that is not signed yet, stop and ask.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs is kept in the work area; one command starts the series again and skips the runs that have a result. An installation that would take longer than one hour is reported before it is started.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row. This applies in particular to row I-3: if `pkg_add(1)` installs from a local directory a package that it refuses over HTTP, stop.

## 11. Known risks

1. **The closure may be larger than 3 GB to retrieve.** Then the installation rows wait for the answer; the rows C-1 to C-3 need no retrieval beyond `sqlports`.
2. **A decision may name no package for a line of the profile.** Report it in Part 1 and leave the line out of P; the record names it.
3. **An updated package may need an updated dependency that the local copy cannot verify** (H-005-03, difference 1 of its Part 3). Take the package of the release for that name and say so.
4. **The disk of `vt010-s` may be too small for the working set.** That is an observation for KOS-ARC-05, section 4.3. A larger disk for the guest is within this Handoff; state the sizes.
5. **A pause of the guard may fall into the timed installation.** A duration that a pause touched is taken again.

## 12. Questions and stop conditions

Stop and write a question when:

1. the sum of WP-1 is 3 GB or more, or a file is on no listed mirror;
2. a name of set P or A cannot be read from the documents;
3. a row needs a change of a file of the rig or anything of the host;
4. a guest stops answering;
5. constraint 9 of section 10 applies;
6. an instruction of this Handoff contradicts RFC 005, RFC 001, or a document.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-005-04-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-010 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. **Report in three parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1 after WP-1 and the rows C-1 to C-3: the sets P and A with their sources, the closure, the sums, and what is retrieved. Go on without waiting when no stop condition applies.
   - Part 2: the rows I-1 and I-2.
   - Part 3: the rows I-3 to I-6, with the record complete.
6. Delete files by name. `git clean` is not used in the shared working tree.
