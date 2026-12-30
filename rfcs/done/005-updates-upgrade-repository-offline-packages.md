# RFC 005 — Updates, release upgrade, package repository, and offline packages

**Status.** Implemented
**Tracks.** The third group of Phase 1 (KOS-PMG-04, section 4.2): validation tasks VT-007, VT-008, VT-009, and VT-010. Related decisions: ADR-0001, ADR-0002, and ADR-0004 (Accepted); ADR-0005, ADR-0012, ADR-0013, ADR-0017, ADR-0020, ADR-0021, ADR-0030, and ADR-0032 (Proposed).
**Touches.** New directories under `validation/`, one for each task. After the review of the records: the documents of section 14.

## 1. Summary

This RFC carries out the third group of Phase 1. It answers, on OpenBSD 8.0 in the test rig, the questions on which the design of updates depends: how the update tools of the base system are run without interaction and what they report, what a loss of power leaves behind, how `pkg_add(1)` behaves with a second signed repository, what the default installation needs when no network is present, and whether a system of the previous release with the configuration of the documents is upgraded to the baseline release.

No product component is developed. The result is evidence.

## 2. Motivation

The documents specify the update check, the routine update, the release upgrade, the package repository of the project, and the offline package set from sources and manual pages. None of it has been run. Eight decisions that are still Proposed and three that are Accepted name these four tasks, most of them in their verification requirements.

The rig can install a guest, serve it a verified local copy, end it at a chosen step, and build a package in a build host with the network blocked. VT-012 built a package of the project's kind, with an account and a service script. That is the base for this group.

## 3. Goals and non-goals

**Goals**

1. For each of the four tasks, a record in which every item of its exit evidence (KOS-PMG-04, section 3) and every requirement that an ADR or a document places on the task has exactly one result (section 5.2).
2. A statement, for every item that the rig cannot present, of what is missing and which later task or resource answers it.
3. The first rehearsal of a release upgrade, from OpenBSD 7.9 to OpenBSD 8.0, with its procedure written so that it can be repeated for the next release.

**Non-goals**

1. No kulea OS component, package, repository, or key is produced. What the tasks write is a prototype (section 5.3), and what they sign is signed with test keys (section 5.6).
2. No decision is taken. The records are input for the validation report (BL-010) and for the decisions at gate G1 (BL-011).
3. The Update Manager, the Privileged Helper, and the Installer. The tools are run by `root` in a guest, under the conditions of section 5.8. The prototype of VT-012 is not extended.
4. The interruption of an installation and of a release upgrade (VT-006), the installation media (VT-001, VT-002), and the capture of network connections (VT-026).
5. Durations on a reference machine and over the internet. The rig gives the amount of data and the order of the steps (section 5.4).

## 4. Scope

### 4.1 What is produced

1. `validation/vt-007/`, `vt-009/`, `vt-010/`, and `vt-008/`, each with its record, procedure files, and evidence, in the form of RFC 001, section 5.1.
2. The entries of `validation/README.md`.

### 4.2 What must not change

1. No file of `docs/src` is changed by the person who carries out a task. The record proposes corrections, and the architecture role makes them.
2. No OpenBSD artifact is modified. A file of the local copy is altered only in a copy that a row names, to observe a refused verification.
3. The published evidence of the earlier tasks stays reproducible. Their procedure files are imported, not copied. A change to a file of the rig is made only where a Handoff names it, and the checks of the earlier records are run again after it.

### 4.3 Resources

The host and the work area of RFC 001. Added to the local copy, from the mirrors that OpenBSD lists and under the rules of RFC 001, section 5.2:

1. The packages of the default application set of OpenBSD 8.0 that are not yet there, with their dependencies.
2. The updated packages of OpenBSD 8.0 (the directory `packages-stable`) for the packages that the guests have installed, so that an update of an official package can be observed.
3. The directory of `dbupdate(8)` for OpenBSD 8.0, if a mirror that OpenBSD lists carries it. The tool names one fixed host. If only that host carries the directory, the need is reported, and the retrieval is a decision of the project owner, as it was for the firmware server.
4. For VT-008, OpenBSD 7.9 for amd64: the release directory, its base patches, and the packages that the profile needs on that release.

The size of items 1, 2, and 4 is not known. Each Handoff reports the list and the size before anything is retrieved.

**Not requested:** nothing further from the firmware server of OpenBSD. The two files that the project owner authorized on 2026-12-12 are used. A need for another file is reported and not worked around.

**Not required, and a decision of the project owner:** a physical computer on which OpenBSD may be installed, as in RFC 003, section 4.3.

## 5. Design

Sections 5.1 and 5.2 of RFC 001 apply: the form of a record, the work area, and the verified local copy. The supplement of BL-012 applies to every run.

### 5.1 The tasks and their order

| Handoff | Task | Guest | Depends on |
|---|---|---|---|
| H-005-01 | VT-007, first part: the check and the installation with `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, and `fw_update(8)` | An installed guest of OpenBSD 8.0 without base patches, and the guest of VT-015 | Acceptance of this RFC |
| H-005-02 | VT-007, second part: a loss of power during a routine update, and the repair | The same | H-005-01 |
| H-005-03 | VT-009 kulea package repository | The build host, and the guest of VT-015 | H-005-01 |
| H-005-04 | VT-010 offline package installation | An installed guest without packages | H-005-03 |
| H-005-05 | VT-008 release upgrade rehearsal | New guests of OpenBSD 7.9, without and with disk encryption | H-005-01, H-005-03 |

The Handoffs are carried out one after another. A Handoff is issued when the one before it is reviewed. Each Handoff is divided into parts that end at a stopping point within two hours, and the state of a series of runs is kept in the work area.

VT-008 comes last. It needs the largest new input, and it uses what the other tasks establish: the invocations of the tools, and the test repository.

**The second part of VT-007.** The exit evidence of VT-007 names the repair of a package operation that a loss of power interrupted. The documents name, as a "proposed extension of VT-007", the states that every step of a routine update leaves after a loss of power (KOS-SEC-04, sections 6.5 and 6.6; KOS-SEC-05, section 6.4; ADR-0032, section 8). This RFC adopts the extension in a bounded form: H-005-02 fixes a list of points in the runs of `syspatch(8)`, `pkg_add(1)`, and `fw_update(8)`, removes the power at each, and records the state and the result of the repair. It is not a search of every point in time, and the record says that a point outside the list is not covered.

### 5.2 One result for every item

Section 5.2 of RFC 003 applies without change: the coverage table, its four results, and the rule that the Handoff lists the rows. A result names the condition under which it was observed.

### 5.3 Prototypes

Three things are written for the tasks, each from the specification and only as far as its task needs:

1. **A test port and a test package of the default configuration** (VT-009): a port in a project ports directory with an account, a service script, and a sample file (ADR-0021), and a package that delivers public keys as KOS-SEC-06, section 3.1, describes.
2. **The deviations** (VT-008): a script that applies the entries of the deviation register (KOS-ARC-02, section 6.2) to an installed system of OpenBSD 7.9, with the profile configuration of VT-015.
3. **The completion script** (VT-008): the steps U6 to U9 of KOS-ARC-06, section 5.3, as a shell script.

The rules of RFC 003, section 5.3, apply. In addition: where an entry of the deviation register or a step of the upgrade cannot be carried out on OpenBSD 7.9 as written for OpenBSD 8.0, the record states what was done in its place. The rehearsal shows the mechanism of the upgrade, not a release of the previous series, which does not exist.

### 5.4 What the rig cannot present

| Missing | Rows that depend on it |
|---|---|
| A connection to the mirrors and to the fixed hosts of `fw_update(8)` and `dbupdate(8)` over the internet | The duration of a check and of a download as a user has it. The rig records the amount of data that its service delivered, and durations as values of the rig |
| Two signed versions of one firmware package | `fw_update(8)` with an update available, unless the local copy holds such a pair |
| A Tier 1 reference machine | The rehearsal on such a machine (KOS-SEC-04, section 6.7), firmware for real devices, and the times of the upgrade |
| A release of kulea OS for OpenBSD 7.9 | An upgrade of a product installation. Section 5.3 states what stands in its place |

A tool is pointed to the local copy by its own option or by the file that it reads for the purpose. Where a tool has neither, the Handoff states how the guest reaches the service of the rig, and the record states it with the row.

Where a row needs HTTPS to the service of the rig or to a server in a guest, a certificate authority of the test is added to the certificate file of that guest. The record names these rows. No other row runs on a guest with this change.

An item of this section is not replaced by an argument from sources.

### 5.5 Inputs

1. Everything of OpenBSD 8.0 is verified as before, in the guest, by the tools of OpenBSD.
2. **OpenBSD 7.9.** The files are verified with the public keys of OpenBSD 7.9. H-005-05 first determines where these keys are taken from: a file of the verified OpenBSD 8.0 system, if it holds them. If it does not, the work stops, and the source of trust for the previous release is a decision of the project owner.
3. A guest of OpenBSD 7.9 is isolated like every guest. It runs a release with published errata and is never given a route.
4. Crates: section 5.5 of RFC 003 applies. No new program in Rust is planned.

### 5.6 Test keys and the test repository

1. The key pairs of the test are generated in a guest. Their names have the form that `pkg_add(1)` and the documents require and contain the word `test`, so that no file of a task can be taken for a key of the project.
2. A private key does not leave its guest and is deleted with it. No key of the test, public or private, and no checksum of one is committed (RFC 002, section 7).
3. The key of the certificate authority of section 5.4 is a key of the test under the same two rules.
4. The test repository is a directory in a guest or in the work area, served to guests only. No package of a task is offered outside the rig.

### 5.7 Measurements

Section 5.7 of RFC 003 applies. In addition:

1. The amount of data of a check or of an update is the sum that the service of the rig delivered for it, with the list of the requests.
2. A duration is a value of the rig. It is stated with the number of runs and the range, without the pauses of the heat guard, and it is no figure for a reference machine.
3. Space is read in the guest before and after each step, for each filesystem.

### 5.8 The conditions of an invocation, and what it tells

The product runs these tools from a daemon and shows their result to a user. Two rules follow for every row that runs a tool:

1. **As a daemon runs it.** The tool is run without a controlling terminal, with a standard input that is no terminal, and with an environment that the record states. Where the behavior or the output at a terminal differs, the record states both.
2. **What the result tells.** For each outcome the record states the exit status and the output, and whether the two together tell apart the outcomes that a user must not confuse: installed, nothing to install, failed with nothing changed, failed with a part installed, and restart required. An outcome that the tool does not tell apart from another is a finding. VT-012 found two such cases in other tools: an exit status of 0 for a suspend that did not take place, and for a password that was not changed.

## 6. Compatibility and migration

Not applicable. No product and no installation exists.

## 7. Security

Section 7 of RFC 001 applies completely, section 7 of RFC 002 applies to keys and password files of a guest, and items 1 to 3 of section 7 of RFC 003 apply. In addition:

1. **Test keys are not keys of the project** (section 5.6). No key of the project is generated by these tasks.
2. **The passphrase of an encrypted disk of a guest is test data.** The record states it. No passphrase of a person is used.
3. **A refused verification is observed on a copy.** The file that a row alters is a copy in the work area. The local copy itself is not changed.
4. **A finding in a tool of OpenBSD is reported by the project owner.** ADR-0005, section 7, item 6, foresees a report on `-D SIGNER`. The task records the observation. Whether, when, and how something is reported to OpenBSD is decided by the project owner, and a finding that looks like a vulnerability is handled under KOS-OPS-05, section 5.6, before anything is committed.

The threat model of the product does not change. The tasks test four of its controls: the verification of every update, the signer of a package, the delivery of the trust anchors, and the defined outcome of an interrupted update.

## 8. Operation

No effect. The work area stays temporary.

## 9. Verification

The evidence is the records. The architecture role reviews each one against its coverage table, with checks of its own: values recomputed from the evidence, at least one observation repeated from the recorded disk state, and for every sentence that it adds to a record a reading of the source or the evidence line that the sentence rests on.

## 10. Alternatives

| Alternative | Why not |
|---|---|
| Rehearse the upgrade from a snapshot of the development branch to the next release. | No next release exists. The previous and the present release are both signed and final, and the upgrade between them is the supported path. |
| Leave VT-008 until a release of the project exists for two series. | The behavior of `sysupgrade(8)` and `sysmerge(8)` with the deviations is what DEV-09 and three decisions wait for. It does not depend on product packages. |
| Extend the helper prototype of VT-012 to run the update tools. | The question is how the tools behave. A helper around them adds a second unknown. |
| Use the names of the project's keys for the test keys. | A committed file or a log line could be taken for a key of the project. |
| One RFC for each task. | The tasks share the local copy, the test repository, and the rules. |
| Search every point in time for the loss of power. | The number of runs has no bound. A fixed list of points gives the states that the repair must handle; a search belongs to the test of the implementation. |

## 11. Risks and open questions

| No. | Risk or question | Effect | Handling |
|---|---|---|---|
| 1 | The OpenBSD 8.0 system may not hold the public keys of OpenBSD 7.9. | The files of 7.9 cannot be verified under the rules | Section 5.5, item 2: determined first, and a decision of the project owner. |
| 2 | The packages of the profile on OpenBSD 7.9 may be large, or may differ in name and version from those of the profile of VT-015. | A long retrieval; differences in the prototype of section 5.3 | The list and the size are reported before the retrieval. The differences are stated in the record. |
| 3 | `dbupdate(8)` and `fw_update(8)` use fixed hosts, and the directory of `dbupdate(8)` may be on its fixed host only. | Rows on their retrieval may be "not observable in the rig" | Sections 4.3 and 5.4. |
| 4 | The directory `packages-stable` may hold no update for a package that a guest has installed. | The update of an official package is not observed | The row is then run with two versions of the test package of H-005-03, and the record says so. |
| 5 | The local copy may hold no firmware with an update available. | One row of VT-007 without an observation | Stated in the record. Another file from the firmware server needs the word of the project owner. |
| 6 | A pause of the heat guard falls into a step that is timed or that waits for input. | A run that is not valid, or a duration that is wrong | The jobs fail when a step did not take place, and a run is judged from its output, not from its exit status. |
| 7 | An upgrade in a guest takes long, twice, and more often when a step fails. | Long runs | Stopping points within two hours and a recorded disk state before each step. The architecture role reports the duration after each Handoff. |
| 8 | The specification of the upgrade may leave more open than a script can fill. | Findings in place of observations | RFC 003, section 5.3, rule 2. Each finding is a proposed consequence. |
| 9 | The amount of work is not estimated. | No date for the end of the group | The target window of `ROADMAP.md` is a plan. The architecture role reports after each Handoff. |

## 12. Acceptance criteria

1. The four records exist in the form of RFC 001, section 5.1, each with the state Complete.
2. Every coverage table has a result in every row, and every row that is not "Shown" names what is missing or what was tried.
3. Every proposed consequence of the records is decided: the document is corrected, or the reason for no change is recorded.
4. The evidence of the earlier tasks is unchanged when their own checks are run again.
5. The committed files contain no private information of the host, no OpenBSD artifact, no package, no key, and nothing that section 7 excludes.

## 13. Work breakdown

The Handoffs of section 5.1, in `handoffs/005-updates-upgrade-repository-offline-packages/`. After the review of each record, the architecture role updates the documents of section 14. When the criteria of section 12 are met, it moves the RFC to `done/`.

## 14. Effect on documents and releases

| Document | Change |
|---|---|
| ADR-0001, ADR-0002, ADR-0004, ADR-0005, ADR-0012, ADR-0013, ADR-0017, ADR-0020, ADR-0021, ADR-0030, ADR-0032 | The results that they ask of these tasks. In an Accepted ADR, in the header (KOS-PMG-02, section 2) |
| KOS-ARC-06, KOS-ARC-02, KOS-ARC-05, KOS-SEC-03, KOS-SEC-04, KOS-SEC-05, KOS-SEC-06, KOS-OPS-01, KOS-OPS-04 | Statements on the tools, the upgrade, the repository, the trust anchors, and the sizes that an observation confirms or contradicts |
| KOS-REQ-01, FR-UPD-003 | The source of the description of a base patch |
| KOS-PMG-04, VT-007 | The extension of section 5.1, in the form in which it was carried out, in place of "proposed extension" in the documents that use the words |
| `rfcs/README.md`, `ROADMAP.md` | The state of this RFC and of the group |

A change to an Approved document is shown to the project owner before it is made. Each reviewed record is one version of the project, from 0.15.0 on. No release is affected.

## History

| Date | Change |
|---|---|
| 2026-12-23 | Proposed. |
| 2026-12-23 | Accepted by the project owner. Before the move the architecture role checked each point of the design once more and added: the conditions of an invocation and what a result tells (section 5.8); the updated packages as an input, and the rule for the directory of `dbupdate(8)` (section 4.3); the statement on points outside the list (section 5.1); the key of the certificate authority (sections 5.4 and 5.6); KOS-PMG-04 in section 14; risks 3 and 4. Moved to `accepted/`. |
| 2026-12-30 | Implemented. The records of VT-007, VT-008, VT-009, and VT-010 are complete and reviewed, and each proposed consequence is decided or recorded with the versions 0.15.0 to 0.18.0 and 0.20.0 of the project (section 12). Of the record of VT-007 the results of five rows are withheld for now (KOS-OPS-05, section 5.6); they are published in the record when the project owner releases them. No decision is taken (section 3): the questions of design that the records leave open are the matters 8 to 12 and 14 of KOS-PMG-02, section 7. Two wordings that section 14 names stay as they are until the next version: the acceptance criterion of FR-UPD-003 names the task and not the source, which KOS-ARC-06, section 4.2, states since version 0.15.0; and the text of ADR-0032 says "proposed extension of VT-007" for the second part of the task, whose result is in the header of the ADR. Moved to `done/`. |
