# RFC 001 — Validation environment, release facts, and base conformance

**Status.** Implemented
**Tracks.** The first group of Phase 1 (KOS-PMG-04, section 4.2): validation tasks VT-032, VT-039, and VT-027, and backlog item BL-012. Related decisions: ADR-0001 (Accepted) and ADR-0019 (Proposed).
**Touches.** The new directory `validation/`. After the review of the records: KOS-OPS-02, KOS-OPS-03, KOS-ARC-02, KOS-REF-02, and each document in which VT-039 finds a statement to correct (section 14).

## 1. Summary

This RFC carries out the first group of Phase 1 of the roadmap (KOS-PMG-04, section 4.2). It produces three things on which every later validation task depends: a test environment in which OpenBSD 8.0 is installed and operated by an automated procedure, a check of every fact of the documentation baseline that was read from development trees against the 8.0 release, and a procedure that compares an installed system with the official file sets.

It also fixes where and in which form the results of all Phase 1 validation tasks are recorded.

No product component is developed. The result is evidence.

## 2. Motivation

The documentation baseline was written without running OpenBSD. It states this limit, and 20 of its 32 ADRs depend on behavior that has not been observed. Three gaps come before all others:

1. No environment exists in which an observation can be made and repeated (VT-032).
2. The 254 entries of the source register for manual pages, sources, and ports were read from development trees that are about six weeks newer than the 8.0 release. Until they are checked, no statement that rests on them is known to hold for the baseline release (VT-039).
3. The distribution model (ADR-0001) promises a base system identical to the official file sets. The comparison that shows this does not exist (VT-027).

## 3. Goals and non-goals

**Goals**

1. A test rig on which a guest with OpenBSD 8.0 is installed without manual steps, operated by a program, observed, stopped at a chosen moment, and started again.
2. The exact configuration of the virtual reference machine and of its four variants (KOS-OPS-03, section 3.1).
3. A build host on which a test package is built through the ports infrastructure with the network blocked.
4. A result for every fact in the scope of VT-039.
5. A repeatable base conformance procedure with the classification of every differing file.
6. One form and one location for validation records.

**Non-goals**

1. No kulea OS component, package, image, or configuration is produced. The rig controller of the product (KC-19) is specified and implemented later, from the specification.
2. No permanent infrastructure is set up: no job scheduler, no build host that stays in operation, no hosting.
3. No physical reference machine is selected or qualified (VT-034).
4. The validation of the desktop profile itself is not part of this RFC (VT-015). The graphical session of section 5.3 exists to show that the rig can operate one.

## 4. Scope

### 4.1 What is produced

1. The directory `validation/` in the repository, with an index and one record for each of VT-032, VT-039, and VT-027.
2. Updates of the documents named in section 14, made by the architecture role from the reviewed records.
3. The supplement to the development and test rules for OpenBSD hosts (BL-012), written by the architecture role.

### 4.2 What must not change

1. No file of `docs/src` is changed by the person who carries out a validation task. The record proposes corrections. The architecture role makes them.
2. No OpenBSD artifact is modified: no file set, no kernel, no installation ramdisk, no package.
3. The local OpenBSD trees that the baseline was read from stay at their examined commits (src `9720849d`, ports `0d297332`, www `e5820f5b`). They are the reference for VT-039 and are not updated.

### 4.3 Resource that the project owner provides

One amd64 computer with hardware virtualization as the host of the test rig for Phase 1. The needs are: QEMU with KVM for the account that runs the tests, UEFI firmware for QEMU, `signify`, 100 GB of free disk space, and 16 GB of memory for two guests at a time.

On 2026-12-09 the project owner provided the host: a workstation that meets these needs, with `signify` installed.

## 5. Design

### 5.1 Validation records

Every validation task of Phase 1 is recorded in this form.

```
validation/
  README.md          index: task, state, date, result in one line, link to the record
  vt-032/
    record.md        the record
    ...              the files of the procedure and the evidence the record cites
```

A record has these sections, in this order:

| Section | Content |
|---|---|
| Header | Task, date, baseline release with its patch level, who carried it out, state (In progress, Complete), result (Confirmed, Partly confirmed, Not confirmed) |
| 1. Question | The question of the task and its exit evidence, as KOS-PMG-04 states them |
| 2. Result | The answer in one paragraph |
| 3. Environment | Host operating system and kernel, QEMU version, firmware image with checksum, acceleration, guest configuration |
| 4. Artifacts | Every OpenBSD artifact used, with size, SHA-256, and the result of its signature verification |
| 5. Procedure | The steps, such that another person can repeat them, with the files of the procedure |
| 6. Observations | Each observation as a numbered statement with a reference to its evidence |
| 7. Differences | Every difference from the Developer Handoff, with the reason |
| 8. Limits | What the result does not show |
| 9. Proposed consequences | The statements of documents and ADRs that the observations confirm or contradict, each with the proposed correction |

Rules:

1. **Observation and conclusion are separate.** Section 6 states what was seen. Section 9 states what follows. A statement that was not observed is not written as an observation.
2. **A negative result is recorded like a positive one.** A step that failed is part of the record, with its output.
3. **Evidence is text where text exists.** Logs and command output are stored as text files. A screen capture is stored only where an observation rests on it.
4. **No large or foreign file is committed.** Disk images, installation images, packages, file sets, and source archives stay in the work area (section 5.2). The record names them by checksum.
5. **Nothing private is committed.** The repository is public. Before a commit, the files are checked for host names, account names, home directory paths, network and hardware addresses, and serial numbers of the host. Procedures use relative paths.
6. **Procedure files are evidence, not components.** KOS-PMG-04, section 2, rule 1, discards the prototypes of validation tasks. This RFC applies the rule as follows: the files that are needed to repeat an observation are kept with the record, and nothing under `validation/` is built into, shipped with, or used as the starting point of a product component.
7. **Languages of the procedure files.** POSIX shell and Python 3 with its standard library only on the host; `sh(1)`, `ksh(1)`, and the tools of the base system in a guest. This is a rule for validation work. It sets no precedent for the language policy of the product (ADR-0006).

### 5.2 Work area and local copy of the baseline release

1. All downloaded and generated files are kept in one work area outside the tracked files of the repository.
2. The work area holds a local copy of what the tasks need from OpenBSD 8.0 for amd64, in the directory layout of the OpenBSD mirrors: the release directory with file sets, kernels, and installation images; the packages that the tasks install, with their dependencies; the base patches; the firmware files; and the source archives `src.tar.gz`, `sys.tar.gz`, `xenocara.tar.gz`, and `ports.tar.gz`.
3. Files are retrieved only from the mirrors that OpenBSD lists, over HTTPS, with a client identification that names neither the project nor a person.
4. **Trust starts at the base key of OpenBSD 8.0.** The public key is compared in three copies before its first use: the file in the local src tree, the value printed on the release page in the local www tree, and the file retrieved from the mirror. The record states the comparison. On 2026-12-08 the first two were equal.
5. Every file of the release directory and every source archive is verified with `signify` against the signed checksum list before it is used. A file that fails is not used, and the failure is recorded.
6. Packages, base patches, and firmware are verified in the guest by the tools of OpenBSD, as on a user system (KOS-OPS-02, section 2.4, rule 2). The host does not unpack or trust them.

### 5.3 Test rig (VT-032)

The rig starts as QEMU with KVM on the Linux host of section 4.3. ADR-0019 leaves the host operating system of the rig to VT-032, and the record ends with a statement on that selection.

The rig is established in three steps. Each has its own Developer Handoff.

**Step 1: installation.** OpenBSD 8.0 is installed in a guest by a procedure that needs no manual input, from unmodified artifacts. The guest has the device classes of KOS-OPS-03, section 3.1. The record states the complete QEMU command line, the firmware image, and for each device class whether the driver that the table names attached. It shows the three mechanisms that KOS-OPS-02, section 2.4, specifies: input sent to the guest as key events, capture of the display, and a guest that starts from a recorded disk state.

**Step 2: graphical session and fault injection.** A guest with an Xfce session from official packages, on a display of 1366 by 768 pixels, in which a test program that runs as the session user operates one program through the accessibility interface (AT-SPI). Transfer of test programs into the guest and of results out of it. The procedure that removes power at a chosen step and starts the guest again. The four variants of the virtual reference machine, among them the devices without a driver and the network adapter whose firmware is not available.

**Step 3: build host.** A guest installed from the official file sets and packages, on which a test package is built through the ports infrastructure under separate fetch and build accounts with outbound network access blocked. A statement of whether a `vmd(8)` guest is adequate as a build host. An evaluation of the packaged job schedulers against the criteria of KOS-OPS-02, section 2.6.

Behavior on failure: when a step cannot be established as specified, the work stops at that step, the record states what was tried with the output, and the architecture role decides how to continue. ADR-0019, section 8, names the consequences of a negative result.

### 5.4 Re-verification of release facts (VT-039)

1. **Scope.** Every entry of sections 5, 6, and 7 of the source register (KOS-REF-02): the manual pages, the source tree with the Xenocara files, and the ports tree. On 2026-12-08 these are 254 entries. The particular facts that VT-039 lists in KOS-PMG-04 are each answered by name.
2. **Method.** For each file that an entry cites, the version in the verified 8.0 source archive is compared with the version that was read. Where the two are identical, the fact holds for the release. Where they differ, the cited lines are read in the release version, and the claim of the register entry is judged against them. Where the file does not exist in the release, the fact is not a fact of the release.
3. **Result per entry.** One of: identical; differs, claim holds; differs, claim does not hold; absent from the release. For every claim that does not hold, the record names the statements of the documents that rest on it.
4. **Facts about an installed system.** Three of the named facts describe the state of an installed system and are also observed on the guest of step 1: the ownership and mode of the video device nodes, the group that a console session receives, and the default `ntpd.conf`.
5. Manual pages of the website are not in scope where the register entry was read from the src tree: the file in the source archive decides.

### 5.5 Base conformance procedure (VT-027)

1. The procedure takes an installed system and the verified file sets, and lists every file of the sets whose content, type, owner, group, or mode differs on the system, and every file of the sets that is missing.
2. It assigns each difference to one class: changed by a mechanism of the baseline release (with the mechanism: kernel and library relinking, `syspatch(8)`, `sysmerge(8)`, the installer, the first start); or not explained.
3. It is run on a standard installation of OpenBSD 8.0 after the first start, and again after all published base patches are installed. On both, every difference must have a class. A difference that is not explained fails the procedure.
4. It is run twice on the same state to show that its result is repeatable.
5. The deviation register of kulea OS is empty at this point, because no kulea configuration exists. The procedure has the input for it, and the record shows with one deliberately changed file that a deviation outside the register is reported.

## 6. Compatibility and migration

Not applicable. No product and no installation exists.

## 7. Security

The work runs software from the network on a computer of the project owner. These rules bound it.

1. **No administrator rights on the host.** The work uses the account of the person who carries it out. It changes no system configuration and no network configuration of the host. A need for a host package is reported to the project owner and not worked around.
2. **Guests are isolated.** A guest has no route to the internet or to the local network. It reaches only the local copy of section 5.2. Control channels of QEMU are sockets in the work area with access for the owning account only.
3. **Verified inputs only** (section 5.2, rules 4 to 6).
4. **No secret enters a guest.** Accounts in guests use passwords that the record states. No key, credential, or personal file of the host is copied into a guest. Keys generated for a task are test keys and are deleted with the guest.
5. **Nothing private is published** (section 5.1, rule 5).

The threat model of the product does not change. The infrastructure rules of KOS-OPS-02, section 6, describe the later pipeline and are not implemented here.

## 8. Operation

The work area is temporary. After the RFC is Implemented it can be deleted. Everything needed to rebuild it is in the records.

## 9. Verification

The evidence is the three records. Each observation refers to a file of the record directory. The architecture role reviews each record against the exit evidence of its task in KOS-PMG-04, section 3, and for VT-032 against ADR-0019, section 8, items 1 to 4.

## 10. Alternatives

1. **Physical computers first.** Rejected as the start: no computer is provided yet, a physical installation is not repeatable without manual work, and the acceptance suite of the product is specified for a virtual machine (HW-015).
2. **A rig on an OpenBSD host from the start.** Not chosen as the start, because it needs a second computer. The operation of QEMU on an OpenBSD host has not been examined (KOS-OPS-02, section 2.4). The record of VT-032 states what an OpenBSD host would need.
3. **Rented virtual machines.** Rejected: an external service, a cost, and no better evidence.
4. **VT-039 by comparison with the release branch of the source repository.** Not chosen: the signed source archives of the release are the published sources of the release, and their integrity is verifiable.

## 11. Risks and open questions

| No. | Risk or question | Effect | Handling |
|---|---|---|---|
| 1 | An unattended installation from unmodified artifacts may need a network start of the guest, or input sent as key events. | More work in step 1 | The method is a result of step 1. A modified ramdisk is excluded. |
| 2 | The firmware frame buffer may not provide 1366 by 768 pixels. | The display requirement of the minimum configuration is tested differently | Recorded in step 2. The architecture role decides. |
| 3 | The accessibility interface may not operate programs in a session on an unaccelerated display. | ADR-0019, section 8: graphical tests move to the hardware lane | Recorded in step 2. |
| 4 | A `vmd(8)` guest can be examined on this host only inside another virtual machine. Build times measured that way are not representative. | The statement on `vmd(8)` stays provisional | The record states the limit. The measurement is repeated when a physical OpenBSD host exists. |
| 5 | VT-039 may find that a claim does not hold for the release. | Corrections of documents, and possibly a reopened ADR | Each finding is reported with the affected statements. A finding that touches an Accepted ADR goes to the project owner. |
| 6 | The amount of work is not estimated. | No date for the end of the group | The architecture role reports after each Handoff. |

## 12. Acceptance criteria

1. `validation/README.md` and the records of VT-032, VT-039, and VT-027 exist in the form of section 5.1, and each has the state Complete.
2. The record of VT-032 contains the evidence of ADR-0019, section 8, items 1 to 4, the configuration of the virtual reference machine in its four variants with the QEMU version and the firmware image, and the scheduler evaluation, or it states for each missing item what was tried and why it failed.
3. The record of VT-039 has a result for every entry in scope and an answer for every fact that VT-039 names.
4. The record of VT-027 shows the procedure with every difference classified, on a new installation and after the base patches, with a repeated run and the detection of one deliberate deviation.
5. Every proposed consequence of the three records is decided: the document is corrected, or the reason for no change is recorded.
6. The supplement of BL-012 exists.
7. The committed files contain no private information of the host and no OpenBSD artifact.

## 13. Work breakdown

The Handoffs are in [`handoffs/001-validation-environment-and-baseline-facts/`](../handoffs/001-validation-environment-and-baseline-facts/README.md). They are carried out one after another.

| Handoff | Content | Depends on |
|---|---|---|
| H-001-01 | Work area, verified local copy, and step 1 of the rig | Acceptance of this RFC, `signify` on the host |
| H-001-02 | VT-039 | H-001-01 |
| H-001-03 | VT-027 | H-001-01 |
| H-001-04 | Step 2 of the rig | H-001-01 |
| H-001-05 | Step 3 of the rig | H-001-04 |

After the review of each record, the architecture role updates the documents of section 14. After H-001-05 it writes the supplement of BL-012 and, when the acceptance criteria of section 12 are met, moves the RFC to `done/`.

## 14. Effect on documents and releases

| Document | Change |
|---|---|
| KOS-OPS-03, section 3.1 | The exact configuration of the virtual reference machine and its variants |
| KOS-OPS-02, sections 2.4 and 2.6 | The host operating system and the mechanisms of the rig; the result of the scheduler evaluation as input for BL-020 |
| KOS-ARC-02 | The classes of the base conformance comparison |
| KOS-REF-02 | For each entry in scope, the release version that was checked |
| Documents with a statement that VT-039 contradicts | The correction |
| ADR-0001, ADR-0019 | The results that their section 8 calls for, recorded under KOS-PMG-02, section 2 |
| The project's development and test rules | The supplement of BL-012 |

No release is affected.

## History

| Date | Change |
|---|---|
| 2026-12-08 | Proposed. |
| 2026-12-09 | Accepted by the project owner, who provided the host of section 4.3. Moved to `accepted/`. Header brought to the form of RFC 000. |
| 2026-12-09 | Handoffs are kept in `rfcs/handoffs/`, as RFC 000 provides. |
| 2026-12-12 | Handoff H-001-06 added to the work of section 13: it searched in the release the absences that the documents take from the entries on whole trees, which the record of VT-039 had left open (its C-16). |
| 2026-12-12 | Implemented. The records of VT-032, VT-039, and VT-027 are complete and reviewed, their consequences are decided with documentation baselines 1.0.1 to 1.0.4, and the supplement of BL-012 is written (section 12). Moved to `done/`. |
