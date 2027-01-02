# RFC 006 — Installation and storage

**Status.** Accepted
**Tracks.** The fourth group of Phase 1 (KOS-PMG-04, section 4.2): validation tasks VT-001, VT-002, VT-003, VT-033, VT-004, and VT-005. Related decisions: ADR-0001, ADR-0003, and ADR-0023 (Accepted); ADR-0007, ADR-0012, ADR-0013, ADR-0017, and ADR-0028 (Proposed).
**Touches.** New directories under `validation/`, one for each task. After the review of the records: the documents of section 14.

## 1. Summary

This RFC carries out the fourth group of Phase 1. It answers, on OpenBSD 8.0 in the test rig, the questions on which the design of the installation depends: whether the unmodified installation script of OpenBSD can be run in a changed root under the standard kernel; whether an installation image can be assembled from the files that OpenBSD published, without building anything of OpenBSD; whether such an image starts a graphical program and stays unchanged; whether the text installer with a site set reaches the default configuration; how much disk and memory the default installation needs; and how the encrypted disk behaves when its passphrase is changed and when the computer sleeps.

No product component is developed. The result is evidence.

## 2. Motivation

ADR-0012 and ADR-0013 are Proposed, and each names tasks of this group as the condition of its acceptance. ADR-0012 states what follows when the condition is not met: the text installer becomes the installation path of the first general release. The size table of KOS-ARC-05, section 4.4, is empty until VT-004 has measured. None of the design of the installation has been run.

The earlier groups give the base. The rig installs a guest from a response file, without and with disk encryption. VT-010 installed the working set of packages from two directories of a medium without a network. VT-008 wrote the apply script for the deviations. VT-027 and VT-044 compare an installed system with the file sets. VT-013 found how a guest of the rig suspends and hibernates.

## 3. Goals and non-goals

**Goals**

1. For each of the six tasks, a record in which every item of its exit evidence (KOS-PMG-04, section 3) and every requirement that an ADR or a document places on the task has exactly one result (section 5.2).
2. A statement, for every item that the rig cannot present, of what is missing and which later task or resource answers it.
3. The first assembled image, with its procedure written so that it can be repeated.

**Non-goals**

1. No kulea OS component, installer, image, or key is produced. What the tasks write is a prototype (section 5.3). An image of a task is a test image (section 5.6).
2. No decision is taken. The records are input for the validation report (BL-010) and for the decisions at gate G1 (BL-011). The minimum sizes that VT-004 delivers are proposals.
3. The screens of the Installer. The prototype of VT-001 has no user interface.
4. The interruption of an installation by a loss of power (VT-006). The failures that ADR-0012, section 8, item 7, asks VT-001 to inject are failures of a step, not a loss of power.
5. A physical computer. The project owner decided on 2026-12-30 that none is bought for Phase 1. The items that need one are stated as open (section 5.4).
6. arm64, and computers that start only through legacy BIOS firmware, except the one row of VT-033 on the firmware interfaces of the image.

## 4. Scope

### 4.1 What is produced

1. `validation/vt-001/`, `vt-033/`, `vt-002/`, `vt-003/`, `vt-004/`, and `vt-005/`, each with its record, procedure files, and evidence, in the form of RFC 001, section 5.1.
2. The entries of `validation/README.md`.

### 4.2 What must not change

1. No file of `docs/src` is changed by the person who carries out a task. The record proposes corrections, and the architecture role makes them.
2. No OpenBSD artifact is modified. The installation script is run as OpenBSD released it. A file of the local copy is altered only in a copy that a row names, to observe a refused verification.
3. The published evidence of the earlier tasks stays reproducible. Their procedure files are imported, not copied. A change to a file of the rig is made only where a Handoff names it, and the checks of the earlier records are run again after it.

### 4.3 Resources

The host and the work area of RFC 001, and the local copy as it stands after RFC 005. It holds the release directory of OpenBSD 8.0, its base patches, and the working set of packages of VT-010.

**One retrieval is needed.** VT-033 has to show that an input from a snapshot directory is rejected. The rule of KOS-OPS-01, section 3.5, reads the version string of a kernel, because the signature alone does not tell a snapshot from a release. For that row, the signed checksum list of the snapshot directory for amd64 and one kernel file of it are retrieved from a mirror that OpenBSD lists, under the rules of RFC 001, section 5.2, and verified. The Handoff reports the files and the size before anything is retrieved. The kernel is read and is offered to the assembly, which must refuse it. It is never started, and nothing of a snapshot is installed in a guest.

**Not requested:** nothing from the firmware server of OpenBSD, and nothing from the fixed host of `dbupdate(8)`. A need is reported and not worked around.

**Not used:** a physical computer (non-goal 5).

## 5. Design

Sections 5.1 and 5.2 of RFC 001 apply: the form of a record, the work area, and the verified local copy. The supplement of BL-012 applies to every run.

### 5.1 The tasks and their order

| Handoff | Task | Guest | Depends on |
|---|---|---|---|
| H-006-01 | VT-001 installer prototype: the installation script in a changed root under the standard kernel | An installed guest of OpenBSD 8.0 as the environment, with further virtual disks: the target, the source of the sets, and one that must stay unchanged | RFC 005 done |
| H-006-02 | VT-033 installation image assembly | The build host | H-006-01 |
| H-006-03 | VT-002 live installation medium | A guest that starts from the image of H-006-02 | H-006-02 |
| H-006-04 | VT-003 standard installer path: the text installer with a site set | A guest installed from the same image | H-006-03 |
| H-006-05 | VT-004 storage layout and minimum resources | Guests installed by H-006-04, with disks and memory of several sizes | H-006-04 |
| H-006-06 | VT-005 disk encryption operations | An encrypted guest, with the additions of the rig that VT-013 found for suspend and hibernation | RFC 005 done |

The Handoffs are carried out one after another. A Handoff is issued when the one before it is reviewed. Each Handoff is divided into parts that end at a stopping point within two hours, and the state of a series of runs is kept in the work area.

VT-001 comes first, because ADR-0012 depends on it most: if the script cannot be run this way without a change, the graphical path falls away, and the tasks after it are carried out for the text installer alone. The order of the others follows what each needs: VT-002 and VT-003 start from the image of VT-033, and VT-004 measures the installation of VT-003. One row of VT-002 waits for VT-004: that the installation environment runs within the proposed minimum memory size (ADR-0012, section 8, item 12). It is closed in H-006-05.

### 5.2 One result for every item

Section 5.2 of RFC 003 applies without change: the coverage table, its four results, and the rule that the Handoff lists the rows. A result names the condition under which it was observed.

The rows come from KOS-PMG-04, section 3, and from these places: ADR-0012, section 8, items 1 to 17; ADR-0013, section 6, rule 11, and section 8, items 1 and 2; KOS-ARC-05, section 5.5, on a volume that an earlier installation left; the entries UI-01 to UI-04 of KOS-ARC-02, section 7.2; the verification requirement of ADR-0028 on the root password; the assumptions that KOS-SEC-04 assigns to VT-002 and VT-005 for the workflows WF-01 and WF-02; and the invocations that KOS-OPS-01, section 6, leaves to VT-002 and VT-033.

### 5.3 Prototypes

Four things are written for the tasks, each from the specification and only as far as its task needs:

1. **The back end of the installation** (VT-001): a shell script that prepares the changed root from the file tree of the `bsd.rd` of the release, writes the response file to a memory filesystem, runs the installation script, and reports its end. It has no user interface.
2. **The assembly** (VT-033): the procedure that puts an image together from the verified sets, the packages, and the project content, in a guest, with the tools of the base system.
3. **The start configuration of the installation environment** (VT-002): what the image needs so that the standard kernel starts from a medium that is not written to and shows one graphical program. The program is the one of VT-017, as it is published.
4. **The site set** (VT-003): the site script of KOS-ARC-05, section 3.5, with the apply script of VT-008 in its mode `install`.

The rules of RFC 003, section 5.3, apply. In addition:

1. Where the specification leaves open what a prototype needs, the record states the choice and lists it as a finding with a proposed consequence.
2. The packages are the working set of VT-010 and the test packages of the earlier tasks, built again with test keys of this RFC. The default application set is decided at gate G2; the record says that every size is one of the working set.

### 5.4 What the rig cannot present

| Missing | Rows that depend on it |
|---|---|
| Two physical computers with different graphics hardware | The start of the image on them, also without graphics firmware on the image (ADR-0012, section 8, item 10), and the start time on two machines (VT-002). The rig shows the start in a virtual machine with UEFI firmware |
| A removable medium and its write protection | That a session leaves the medium unchanged is shown on the disk image from which the guest starts |
| A battery | The swap size of a computer with a battery is tried by the rule, with the memory of the guest set; the behavior at a critical battery level is not |
| A Tier 1 reference machine | Durations, and the memory use of the session on real graphics hardware. The rig gives values of the rig |

The guests of the rig start through UEFI firmware. Whether the virtual machine program of the host also starts a disk through legacy BIOS firmware, with the files that it already holds and without a change to the host, is not known. H-006-02 determines it first. If it does not, the row of VT-033 on that interface is "not observable in the rig".

An item of this section is not replaced by an argument from sources. It stays open, and the record names what would answer it.

### 5.5 Inputs

1. Every file of OpenBSD is verified as before, in a guest, by the tools of OpenBSD, before it enters an image or an installation.
2. The file tree for VT-001 is extracted from the `bsd.rd` whose checksum equals the entry of the signed checksum list. The files that the prototype adds are listed in the record.
3. Crates: section 5.5 of RFC 003 applies. No new program in Rust is planned.

### 5.6 Test images, test keys, and disks

1. Section 5.6 of RFC 005 applies to every key: generated in a guest, named with the word `test`, the private key never outside its guest, no key and no checksum of a key committed.
2. An image of a task is a test image. Its name contains the word `test`. It is signed with test keys only, is kept in the work area, and is never offered outside the rig. No image is committed.
3. The prototype of VT-001 writes to a virtual disk of a guest and to nothing else. It is never run on the host.
4. A disk or a medium that a row requires to stay unchanged is compared bit for bit before and after the run.

### 5.7 Measurements

Section 5.7 of RFC 005 applies. In addition:

1. Disk use is read for each filesystem after the installation and after the initial update, and the record states the working set that it belongs to.
2. Memory use is measured in the default session with the reference workload that the record of VT-014 defines in its section 5 (RFC 003, section 5.6), and with the way of reading that the record states.
3. A minimum size is proposed with the measurement that it rests on and with the margin that was added, and the record states the margin.

### 5.8 The conditions of an invocation

Section 5.8 of RFC 005 applies to every row that runs a tool: the installation script as the back end runs it, `bioctl(8)` with its input on standard input, and the tools of the assembly. The record states the exit status and the output of each outcome, and whether they tell apart the outcomes that a user must not confuse.

## 6. Compatibility and migration

Not applicable. No product and no installation exists.

## 7. Security

Section 7 of RFC 001 applies completely, section 7 of RFC 002 applies to keys and password files of a guest, and items 1 to 3 of section 7 of RFC 003 apply. In addition:

1. **Passphrases and passwords are test data.** The rows that search for a secret use marker values, and the record states them. No passphrase and no password of a person is used.
2. **A copy of the memory or of a disk of a guest** is made only where a row needs it, holds test data only, stays in the work area, is not committed, and is deleted with the guest.
3. **A guest that starts from a test image is isolated** like every guest. It has no route.
4. **A refused verification is observed on a copy** in the work area. The local copy itself is not changed.
5. **A finding in a tool of OpenBSD is reported by the project owner.** A finding that looks like a vulnerability is handled under KOS-OPS-05, section 5.6, before anything is committed.

The threat model of the product does not change. The tasks test five of its controls: the verification of every installed file, the handling of the passphrase and the password during an installation, the unchanged installation medium, the default configuration after an installation without a network, and the defined outcome of a passphrase change.

## 8. Operation

No effect. The work area stays temporary.

## 9. Verification

The evidence is the records. The architecture role reviews each one against its coverage table, with checks of its own: values recomputed from the evidence, at least one observation repeated from the recorded disk state, and for every sentence that it adds to a record a reading of the source or the evidence line that the sentence rests on. Before a record is accepted, readers who did not write it compare its statements with the evidence.

## 10. Alternatives

| Alternative | Why not |
|---|---|
| Wait with VT-002 until physical computers exist. | The virtual machine shows whether the image can be assembled and started at all. The two items on physical computers are stated as open. |
| Assemble the image on the host. | The tools that write a disklabel, a filesystem, and a boot loader of OpenBSD exist in OpenBSD. On the host the task would need other tools and administrator rights. |
| Drive the script through a graphical prototype in VT-001. | The question is how the script behaves in a changed root. A user interface adds a second unknown. |
| Change the installation script where it assumes its own environment. | ADR-0001 and ADR-0012 exclude it. A point at which the script cannot be used unchanged is a result of VT-001. |
| Take VT-006 into this RFC. | It is of priority B and not part of Phase 1. |
| One RFC for each task. | The tasks share the image, the prototypes, and the rules. |

## 11. Risks and open questions

| No. | Risk or question | Effect | Handling |
|---|---|---|---|
| 1 | The installation script may not run in a changed root without a change. | The graphical path is not confirmed | That is a result. ADR-0012, section 6, item 12, states what follows. The other tasks go on for the text installer. |
| 2 | The standard kernel may not start from a medium that is not written to with a start configuration alone. | VT-002 without an image that starts | The record lists what was needed. Nothing of OpenBSD is built. |
| 3 | The installation of packages under the RAM disk kernel may not complete. | One row of VT-003 | ADR-0012, section 8, item 16, names the row that stands in its place. |
| 4 | The image may exceed 7,000 MiB, or the measured minimum sizes may exceed 32 GB and 4 GB. | A limit of a requirement is not met | Reported to the project owner with the figures. ADR-0013, section 8, item 1, names the two ways out; the choice is the owner's. |
| 5 | The default application set is not decided. | Sizes of a working set, not of the product | Section 5.3, rule 2. The measurement is repeated when the set is decided. |
| 6 | KOS-ARC-08, section 6.4, and KOS-ARC-05, section 3.5, name different scripts for the root password and the interface files. | The site set of VT-003 cannot follow both | Settled with version 0.20.0 of the project, on the results of VT-008: the apply script does both, and the site script runs it in its step 4 (KOS-ARC-05, section 3.5). VT-003 runs the site script so, and the table of that section is written anew on its result. |
| 7 | A guest of the rig suspends and hibernates only with the additions that VT-013 found. Whether the key of the volume can be looked for in the memory of a suspended guest is not known. | Rows of VT-005 may be "not observable in the rig" or "not determined" | H-006-06 determines it first and reports before other work on those rows. |
| 8 | A pause of the heat guard falls into a step that is timed or that waits for input. | A run that is not valid, or a duration that is wrong | The jobs fail when a step did not take place, and a run is judged from its output, not from its exit status. A timed step that a pause touched is taken again. |
| 9 | The amount of work is not estimated. | The end of the group is not known | The architecture role reports after each Handoff. |

## 12. Acceptance criteria

1. The six records exist in the form of RFC 001, section 5.1, each with the state Complete.
2. Every coverage table has a result in every row, and every row that is not "Shown" names what is missing or what was tried.
3. Every proposed consequence of the records is decided: the document is corrected, or the reason for no change is recorded.
4. The evidence of the earlier tasks is unchanged when their own checks are run again.
5. The committed files contain no private information of the host, no OpenBSD artifact, no image, no package, no key, and nothing that section 7 excludes.

## 13. Work breakdown

The Handoffs of section 5.1, in `handoffs/006-installation-and-storage/`. After the review of each record, the architecture role updates the documents of section 14. When the criteria of section 12 are met, it moves the RFC to `done/`.

## 14. Effect on documents and releases

| Document | Change |
|---|---|
| ADR-0012, ADR-0013, ADR-0028 | The results that they ask of these tasks |
| ADR-0007, ADR-0017 | Statements that an observation confirms or contradicts. Both are Proposed. No Accepted ADR is changed |
| KOS-ARC-05, KOS-ARC-02, KOS-ARC-08 | Statements on the installation script, the installation environment, the site script, the layout, and the encrypted disk that an observation confirms or contradicts. The size table of KOS-ARC-05, section 4.4 |
| KOS-SEC-02, KOS-SEC-03, KOS-SEC-04, KOS-SEC-05 | The assumptions of the workflows WF-01 and WF-02 that the tasks observe, and the handling of secrets during an installation |
| KOS-OPS-01 | The invocations of the assembly |
| KOS-REQ-02 | The values that NFR-PRF-001 and NFR-PRF-003 take from a measurement, by the RFC on requirements that precedes gate G1 |
| `rfcs/README.md`, `ROADMAP.md` | The state of this RFC and of the group |

A change to an Approved document is shown to the project owner before it is made. Each reviewed record is one version of the project. No release is affected.

## History

| Date | Change |
|---|---|
| 2026-12-30 | Proposed. |
| 2026-12-30 | Accepted by the project owner, with the retrieval of section 4.3. Before the move the architecture role drafted the first Handoff and added from it: the source of the sets among the disks of H-006-01 (section 5.1); the read-back, the volume of an earlier installation, and the entries UI-01 to UI-04 among the places of section 5.2. Risk 6 states what version 0.20.0 has settled. Moved to `accepted/`. |
| 2027-01-01 | VT-001 is reviewed and recorded, with version 0.21.0 of the project. The installation script does not complete unchanged in a changed root, and it completes with one program of its file tree replaced, which the project owner had decided to try (record of VT-001). Section 5.1 and risk 1 say for a script that cannot be run without a change that the graphical path falls away. The project owner decided with the trial, on 2026-12-30, that the rows of VT-002 stay if the script completes with the replacement. It did, and the later tasks keep their rows for the graphical path. Whether that path is built is matter 15 of KOS-PMG-02, section 7. Two questions pass to later tasks of this RFC, and their Handoffs hold the rows: whether the response file passes a blank inside an answer (VT-005), and at which securelevel the installation environment runs (VT-002). Not examined by VT-001, and open for the graphical path: the installation of packages from the site script under the standard kernel. |
| 2027-01-02 | VT-033 is reviewed and recorded, with version 0.22.0 of the project. A test image of the form of KOS-ARC-05, section 2.1, is assembled from verified inputs with the tools of the base system, and it starts the installer of the release through UEFI and through legacy BIOS firmware in the test rig (record of VT-033). The retrieval of section 4.3 was made on 2027-01-01, once for each of the two files; the kernel was not started, and nothing of it was installed. The Handoff named one file too many for the set directory, the installation image of the release; its section 14 holds the correction. What the task leaves open for the assembly is matter 17 of KOS-PMG-02, section 7. The test image holds no installation environment, which is the subject of VT-002. |
