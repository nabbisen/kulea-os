# Changelog

This file records the changes of the kulea OS project, version by version. A version identifies one published state of the project: the documents in `docs/src`, the validation records and, later, the software. [`ROADMAP.md`](ROADMAP.md), section 2, defines the versions.

No kulea OS software has been released.

The versions 0.2.0 to 0.8.0 were published under the numbers 1.0.0 to 1.0.6 of the documentation baseline. Their headings name both numbers. A number in parentheses after the identifier of a document, as in "KOS-ARC-04 (1.0.4)", is the version of that document and not a version of the project.

## Versions

### 0.22.0 (2027-01-02)

Changes after validation task VT-033, the assembly of the installation image (`validation/vt-033/record.md`), made under RFC 006 and with the approval of the project owner. No requirement, no acceptance criterion, and no Accepted ADR is changed. No decision on the design of the product is taken (RFC 006, section 3).

The result of VT-033 in one paragraph: a prototype assembled a test installation image of 2,624.5 MiB on OpenBSD 8.0 with the tools of the base system alone, without compiling anything, from file sets, official packages, and firmware that it verified against the keys of the assembly machine, and from test packages and test content. Each wrong input that was tried, a missing package, a file of a snapshot directory, and too little space stopped the assembly before an image had its name, and every check on the finished image but one was seen to fail on a change made for it; the rule of that one, on the version string of a kernel, refused a kernel file. The image starts the installer of the release through UEFI and through legacy BIOS firmware in the test rig. It is a test image: it holds a working set of packages and test keys, and no installation environment.

- KOS-OPS-01 (1.0.7), section 6: the results of VT-033. Section 6.5 records the invocations of steps 1 and 6 as the prototype ran them. Section 6.3 says what each of the two parts of an assembly verifies. Section 6.6 says how far each check was made and how the version string of a kernel is read without starting it. Sections 6.4, 6.5, and 7.1 state two findings and leave them open: the checksum list of the project content is signed between two parts of an assembly, for which the signing sessions have no place, and nothing but the name binds a file of OpenBSD in an assembly to the file of its acquisition.
- KOS-ARC-05 (1.0.9), section 2.1: the letters that the two filesystems had in the disklabel of the test image, which the document does not name for the product, and the sizes of the test image. Section 6.1: the start of the test image through legacy BIOS firmware in the test rig.
- ADR-0012: the header records the result of VT-033 for the sentence on legacy BIOS firmware. The ADR stays Proposed, and its text is as it was proposed.
- KOS-PMG-02 (1.0.4), section 7: a new matter 17, the assembly of an installation image as VT-033 left it.
- `validation/vt-033/record.md`: section 12 holds what was done with each proposed consequence. RFC 006: its history records the result and the one retrieval from the snapshot directory that the RFC authorized.

Not decided with this version: the matters 15, 16, and 17 of KOS-PMG-02, section 7.

### 0.21.0 (2027-01-01)

Changes after validation task VT-001, the installer prototype (`validation/vt-001/record.md`), made under RFC 006 and with the approval of the project owner. No requirement, no acceptance criterion, and no Accepted ADR is changed. No decision on the design of the product is taken (RFC 006, section 3).

The result of VT-001 in one paragraph: the installation script of OpenBSD 8.0, unmodified, does not complete in a changed root under the standard kernel, because the kernel refuses a device node to a process whose root directory was changed. With one program of the installer file tree replaced, so that the prototype makes the device nodes outside the changed root, it installs a disk without and with disk encryption, the installed systems start, and they differ from a system of the standard installer only by identifiers, random data, and the relinked kernel. The graphical installation path is therefore not confirmed as ADR-0012 words it, and whether the design takes the replacement over is a new matter for gate G2.

- ADR-0012 and ADR-0013: the headers record the results of VT-001. Both stay Proposed, and their text is as it was proposed.
- KOS-ARC-05 (1.0.8), section 3.3: after a completed installation the volume of the installed system stays assembled until the restart. The document had it detached, and the run showed that an encrypted system then does not start by itself. After a failure the release also unmounts what else the script has left mounted.
- KOS-ARC-05, section 3.4: what VT-001 observed of the questions, the durations of the steps, the files with answers, which are five and not two, and the assumptions of the script; and a new item 10 on the device nodes, which states the finding and the replacement of the prototype as an open point.
- KOS-ARC-05, sections 5.5, 6.1, 7.4, 10.2, and 11: what the script does when a `softraid(4)` volume is assembled, and what follows for the text installer, which by the source of the script then does not ask about encryption; and that `installboot(8)` writes no boot entry to the firmware at the securelevel of a running system.
- KOS-ARC-05, sections 1, 3.5, and 5.3: the state of the graphical path after VT-001; that VT-001 installed no package from its site script, which VT-003 examines; and that the question of a blank inside a passphrase passes to VT-005.
- KOS-SEC-04 (1.0.6), section 6.2: the model of the installation workflow keeps the volume assembled in the state Complete, and its postcondition names the response file and the passphrase, because the kernel holds the key of the volume until the restart. The assumptions name what VT-001 observed, and a new assumption A6, on the device nodes, is stated as one that does not hold in a changed root.
- KOS-ARC-02 (1.0.7), entries UI-02, UI-03, and UI-09; KOS-SEC-02 (1.0.5); KOS-SEC-03 (1.0.8); KOS-PMG-03 (1.0.5, RSK-10): the same results where these documents named the task. KOS-SEC-02, sections 6.2 and 6.3, said that the response file exists until the installation environment ends; it exists until the script has ended, as KOS-ARC-05 specifies and VT-001 observed.
- KOS-PMG-02 (1.0.3), section 7: two new matters. Matter 15: whether the graphical installation path is built with one program of the installer file tree replaced. Matter 16: whether an installed disk starts on a real computer without a boot entry in the firmware. The rationale of FR-INS-007 says that the script records such an entry; the requirement is not changed, and the matter names it.
- ADR-0032 (Proposed): two sentences name the second part of VT-007 by what it is.
- `validation/vt-001/record.md`: section 10 holds what was done with each proposed consequence, and the row of the dates includes the day of the last run. RFC 006: its history records the result, that the later tasks keep their rows for the graphical path, and the questions that pass to later tasks.

Not decided with this version: the matters 15 and 16 of KOS-PMG-02, section 7.

### 0.20.0 (2026-12-30)

Changes after validation task VT-008, the rehearsal of a release upgrade from OpenBSD 7.9 to OpenBSD 8.0 (`validation/vt-008/record.md`), made under RFC 005, and changes that the project owner agreed after the audit of version 0.19.0. All are made with the approval of the project owner. No requirement is changed, and no decision on the design of the product is taken: RFC 005 leaves the decisions to gate G1.

The result of VT-008 in one paragraph: the upgrade with the unmodified `sysupgrade(8)` completes with no input other than the disk passphrase, which the boot loader asks twice on an encrypted system, and a script of the project completes it at the first start. Four findings go against the design or its checks. After a loss of power while the official packages are replaced, the completion did not reach its end in the two starts observed, so the design does not meet the acceptance criterion of FR-UPD-013 in that state. The check of step U9 by signer cannot pass after an upgrade from 7.9. One missing file of the package path left 108 packages at the previous release. The base conformance test does not pass on the upgraded systems.

- KOS-ARC-06 (1.0.7): the figures and refusals of the prerequisites (section 5.2); what the steps need and do not verify a second time (5.3); the results for the completion at the first start (5.4), for the configuration merge (5.5), and for interruptions (5.6); the state of the fault injection and of the open questions after a loss of power (10.2, 10.5); limitation 1 (11).
- KOS-ARC-02 (1.0.6): the result of step 8 of the baseline adoption procedure (section 5); the entries DEV-05 and DEV-09 (6.2, 6.3). The verifying test of DEV-09 no longer says that `sysmerge(8)` reports no pending file at all; it says that the ruleset is not reported. The entry stays in the register, and gate G1 decides it with ADR-0017.
- KOS-ARC-08 (1.0.4), sections 6.4 and 6.6, and KOS-ARC-05 (1.0.7), section 3.5: the two documents named different scripts for the interface files and for the password of `root` at installation. KOS-ARC-05 now says that the apply script, which the site script runs in its step 4, does both, as KOS-ARC-08 specifies. KOS-ARC-05, section 4.4: what VT-008 measured of the space of an upgrade.
- KOS-OPS-01 (1.0.6), KOS-SEC-02 (1.0.4), KOS-SEC-04 (1.0.5), KOS-SEC-06 (1.0.3): the state of the rehearsal, the interruption of step U6, and the keys of the project through an upgrade.
- KOS-SEC-01 (1.0.2): two residual risks that the records of VT-007 and VT-017 had shown and the list did not hold. KOS-SEC-02: the wording for a loss of power during an update or a release upgrade.
- ADR-0001, ADR-0002, ADR-0013, ADR-0017: the headers record the results of VT-008. ADR-0009 and ADR-0016: the headers record a condition that is met and a result of VT-010. The text of an Accepted ADR is not changed.
- KOS-PMG-02 (1.0.2): an evident error of a reference or of spelling in an Accepted ADR is corrected with the approval of the project owner (section 2), and one such reference is corrected in ADR-0002. Section 7: the matters 8, 9, and 10 name what VT-008 added to them, and two matters are new: how hardware support is stated and tested while the project holds no physical computer (13), and the completion of a release upgrade (14).
- **No computer is bought for Phase 1.** The project owner decided it on 2026-12-30. KOS-PMG-03 (1.0.4, RSK-43) and KOS-OPS-02 (1.0.5) no longer say that a budget is decided at gate G0. No general release is published while no reviewed test record from a physical computer exists; the decision record follows with gate G1.
- **The schedule has no calendar windows.** `ROADMAP.md`, KOS-PMG-01 (1.0.3), and `rfcs/README.md` state the order of the work and what each thing must come before.
- `validation/vt-008/record.md`: accepted; section 11 holds what was done with each proposed consequence. Section 2.3: the mode that the prototype gave an interface file is not the specified one.

Of the matters that this version touches, none is decided: the matters 8 to 10, 13, and 14 of KOS-PMG-02, section 7.

### 0.19.0 (2026-12-29)

Corrections after an audit of the documents against the records of the twelve finished validation tasks, made on the request of the project owner and with the owner's approval. The audit looked for statements that are old, wrong, misleading, or untidy. No requirement, no acceptance criterion, and no decision is changed. No validation task was run for this version. The changes are corrections in the sense of convention 3 of `rfcs/README.md` and are made under no RFC.

What was corrected, by kind:

- **Statements on the state of the work.** Fifteen documents named validation tasks in their first section as still to establish what the tasks have since established, or named VT-039 as still to come. They now say where the results are. The same holds for single sentences on VT-007, VT-009, VT-010, VT-012, VT-013, VT-015, VT-017, VT-027, VT-032, VT-039, and VT-044 in the documents listed below.
- **Statements that a recorded result contradicts or narrows.** They are worded as the records state the result, with the record named. Examples: the signer check reads every installed package and not only the packages of the request; the first repository wins for a request by name and not for a dependency on a higher version; the ports framework wrote no list of checksums; a changed package can be unpacked in part before it is refused.
- **Places in which `dbupdate(8)` and its host were missing** from lists of the update tools and of the network connections.
- **Wrong references and counts**, and paragraphs that had grown by additions. One count concerns the design: the Hardware Report obtains one item through the Privileged Helper, as KOS-ARC-08, section 7.2, specifies, and not two.
- **Headers of decision records.** The headers of ADR-0009, ADR-0011, ADR-0012, ADR-0016, ADR-0017, ADR-0024, ADR-0026, ADR-0027, and ADR-0031 record results of finished tasks that they did not record. Rows of the headers of ADR-0001, ADR-0008, ADR-0009, ADR-0012, ADR-0013, ADR-0019, and ADR-0030 are corrected in a reference, a date, or a sentence. The text of an Accepted ADR is not changed.
- **Text of Proposed decision records.** ADR-0005, ADR-0007, ADR-0008, ADR-0010, ADR-0011, ADR-0014, ADR-0015, ADR-0016, ADR-0017, ADR-0019, ADR-0021, ADR-0024, ADR-0026, ADR-0031, and ADR-0032: sentences that named a finished task as to come, that a header of the same ADR contradicts, or that held a wrong reference or count. In section 6 of ADR-0008 and of ADR-0031 the place of the choice of the session variant is named as gate G1, where the text named VT-013, which examined both variants and chose none. The table of the network requests in ADR-0032 is again the table of KOS-ARC-06, section 4.3. No recommendation is changed, and each status stays Proposed.

The documents:

- KOS-ARC-01 (1.0.1), KOS-ARC-02 (1.0.5), KOS-ARC-03 (1.0.3), KOS-ARC-04 (1.0.10), KOS-ARC-05 (1.0.6), KOS-ARC-06 (1.0.6), KOS-ARC-07 (1.0.3), KOS-ARC-08 (1.0.3).
- KOS-SEC-01 (1.0.1), KOS-SEC-02 (1.0.3), KOS-SEC-03 (1.0.7), KOS-SEC-04 (1.0.4), KOS-SEC-05 (1.0.6), KOS-SEC-06 (1.0.2).
- KOS-OPS-01 (1.0.5), KOS-OPS-02 (1.0.4), KOS-OPS-03 (1.0.2), KOS-OPS-04 (1.0.2), KOS-OPS-05 (1.0.2), KOS-OPS-06 (1.0.2).
- KOS-REQ-02 (1.0.1), KOS-REQ-03 (1.0.3), KOS-REQ-05 (1.0.2): a rationale, one table row, and two sentences on the test environment. No statement and no criterion.
- KOS-FND-01 (1.0.1), KOS-PMG-01 (1.0.2), KOS-PMG-03 (1.0.3), KOS-PMG-04 (1.0.5): the documentation baseline is approved and no proposal; the risks and dependencies that named finished tasks.
- KOS-PMG-02 (1.0.1): what the evidence class "Validation pending" means for an ADR whose tasks are complete, and a note on the conditions. Section 7 lists five matters without a decision record that arose from the validation tasks. Four of them were stated as open in the documents before; the fifth, on the standard installer path, is noted with this version (KOS-ARC-05, section 10.3).
- KOS-REF-01 (1.0.1): the entries "Routine update" and "Signer check"; a new entry "Validation record".
- KOS-REF-03 (1.0.3): three rules are written as the project applies them. Section 2.2: the result of a validation task, and a rule added to a design description, raise PATCH of a document, when no requirement, decision, or specified interface changes. Section 7, item 6: how a record of a validation task is cited. Section 11, item 3: the change history is `CHANGELOG.md`.
- `ROADMAP.md`: this version, and the next; the open questions of design are named in KOS-PMG-02, section 7.
- `docs/src/index.md`: the status table is shortened.
- `rfcs/README.md`: the theme of RFC 005 is no longer listed as work without an RFC.
- `validation/README.md` and `validation/vt-015/record.md`: two cells of the index, and the state of the record, whose sections 6.7 and 6.8 were reviewed on 2026-12-19, with a note after its decisions.

Notes that this version adds where a result leaves the design open, without deciding it: the table of the mechanisms and the base conformance test have no rule for `dbupdate(8)` yet (KOS-ARC-02, section 3.2); the checksum list of the project content of an image has no place in the signing sessions yet (KOS-OPS-01, section 7.1); the sources of three states of the security overview are not in the table yet (KOS-ARC-08, section 7.1); what follows for the standard installer path from the space of `/usr/local` is not decided (KOS-ARC-05, section 10.3).

Not changed with this version: the text of requirements and of acceptance criteria that a result puts in question. They need a decision of the project owner or an RFC.

### 0.18.0 (2026-12-29)

Changes after validation task VT-010, which computed the packages that a default installation needs, with their number and size, and installed them without a network from directories of a medium (`validation/vt-010/record.md`). They are made under RFC 005 with the approval of the project owner. No requirement is changed. ADR-0012, ADR-0013, and ADR-0030 stay Proposed: gate G2 decides them.

The default application set is not decided, so the task measured a working set: 337 packages, 1,370.6 MiB of package files, 4.46 GiB installed. No figure of this version is the size of the default application set.

The result in one sentence: the set installs from the medium in one run with every signature verified, and three things have to be done by the project because the package tool does not do them: the set is closed by versions and holds what `quirks` needs, the installation is judged by reading back the installed packages and not by the exit status, and `/usr/local` is given more space than the automatic layout of the baseline release gives it.

- KOS-ARC-05 (1.0.5): the size of the package set against the limit of the image (section 2.1); the site script names the directories in `PKG_PATH` and compares the installed packages with the set, and what a changed package leaves (3.5); the space of `/usr/local` (4.3).
- KOS-OPS-01 (1.0.4), section 6.4: the closure by versions, the signed list and the files taken together, `quirks`, and the test of the closure by an installation.
- KOS-ARC-06 (1.0.5): two more cases in which the exit status does not tell the result (section 3.2, rule 6); packages installed from a medium are updated from a repository (6.2).
- ADR-0012, ADR-0013, ADR-0030: the headers record the results.
- `ROADMAP.md`: the position of the project.

Not decided with this version: whether the Installer can tell a changed package from a damaged one (FR-INS-013), and the sizes of the partitions, which VT-004 derives.

### 0.17.0 (2026-12-28)

Changes after validation task VT-009, which built test packages from a project ports directory, signed them with test keys, offered them as a second package repository, and recorded what `pkg_add(1)` and `pkg_delete(1)` do with them (`validation/vt-009/record.md`). They are made under RFC 005 with the approval of the project owner. No requirement is changed. ADR-0005, ADR-0020, and ADR-0021 stay Proposed: their gates decide them.

The result in one sentence: the package tools build, sign, verify, and deliver as the design expects, and four things that the design relied on do not hold by the tools alone: the order of the package path does not protect an installed official package against a dependency, an exit status of 0 does not tell that a package or its account was installed, the public keys of the project are removed with their package and a changed old key stays trusted, and a bulk build does not keep a port from packages that it does not declare.

- KOS-ARC-06 (1.0.4): the signer check reads every installed package (section 3.2, rule 5); the read-back includes the accounts (3.2, rule 6); a daemon of an updated package is not restarted (4.5); what a repository must offer (6.2); the observed behavior with two repositories, and what the order of the path does not protect (6.3); the refusal of a file that exists, and the sources of the comparison at build time (6.4).
- KOS-SEC-06 (1.0.1): what the package tools did with the key files, a comparison of the key files after every package operation, and the protection of the key package from removal (section 3.1); `-D SIGNER` (3.3); the separation of the dependencies in a bulk build is not established (7.2).
- KOS-OPS-01 (1.0.3), section 5.2: the settings of a build from a project ports directory, and what the bulk build tool did not do.
- KOS-SEC-04 (1.0.3), section 6.8: the assumptions A2 and A3 and the test of I7 with the results.
- KOS-SEC-05 (1.0.5), section 6.4: the result of the first run of WF-07.
- ADR-0005, ADR-0020, ADR-0021: the headers record the results of their verification requirements.
- `ROADMAP.md`: the position of the project, and the open questions of design.

Not decided with this version: how a replaced official package is put back, how the keys of the project are put back when they are missing or changed, what removes a changed key of a series that has ended, how a daemon of the project is restarted after an update, and which setting separates the dependencies of the ports in a bulk build.

### 0.16.0 (2026-12-27)

Changes after the second part of validation task VT-007, which removed the power at fixed points of an update, an installation, and a removal of packages and of an installation of firmware, and then applied the repair that the design names (`validation/vt-007/record.md`, sections 12 to 19). They are made under RFC 005 with the approval of the project owner. No requirement and no decision is changed. ADR-0032 stays Proposed: gate G1 decides it.

The result in one sentence: where the tool had replaced nothing yet, and after `sync(8)`, a new run completes the step; at the other points neither a new run nor the repair restored the packages, and while packages were replaced the system did not start without a person. For this case the design does not meet NFR-REL-004 and FR-SWM-006. What the product does then is not decided with this version (KOS-ARC-06, section 10.5).

The results of the rows on `syspatch(8)` are withheld for now under KOS-OPS-05, section 5.6.

- KOS-ARC-06 (1.0.3): after which interruptions a step can be repeated (section 4.4, note 4); the helper runs `sync(8)` when a tool has ended (4.4, note 7); the preview in both modes (9); the journal is on the disk before a tool starts, and no package is recorded as partial after a loss of power (10.1); the consistency check is read from its output, and what the repair did not restore (10.2); a new section 10.5 with what a loss of power left at each point, what a mount with the option `sync` changed, and what is open; limitation 1, and a new limitation 11 on a system that does not start (11).
- KOS-SEC-04 (1.0.2), sections 6.5 and 6.6: the assumptions A3 and A4 of the package workflow and A2 of the routine update do not hold after a loss of power; the recovery guarantee of the two workflows is not established.
- KOS-SEC-05 (1.0.4): the result of the first runs of WF-04 and WF-05 (section 6.4); a reference to the test data corrected (6.3).
- KOS-ARC-05 (1.0.4), section 3.5: what an interrupted firmware installation leaves in the package database.
- ADR-0032: the header records the result of item 8.
- `ROADMAP.md`: the position of the project, and when the open question is decided.

### 0.15.0 (2026-12-26)

Changes after the first part of validation task VT-007, which ran the update tools `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, and `fw_update(8)` in guests of the test rig as a daemon runs them: their check modes, their installation, and their outcomes under failure (`validation/vt-007/record.md`). They are made under RFC 005 with the approval of the project owner. No requirement and no decision is changed. ADR-0032 stays Proposed: gate G1 decides it. The second part of VT-007, the repair after a loss of power, is open.

- KOS-ARC-06 (1.0.2): the commands of the check and what the check writes and transmits (sections 4.2 and 4.3); a category that could not be checked is shown as not checked (4.2); no step takes an exit status for its result (4.4); the restart indication counts a patch by its rollback archive and includes an update of the system databases (4.5); the applications to restart are found through the dependents of dependents (4.5); what a changed package leaves (4.6, 10.1); the mode of the preview, and the search index (9); what the consistency check of the base patches does not find (10.2); a limitation on the list of applications to restart (11).
- ADR-0004, ADR-0032: the header records the result.
- KOS-SEC-03 (1.0.6), section 4.3: OP-01 and OP-10 take no exit status for a result; `dbupdate -n` creates a directory.
- KOS-SEC-04 (1.0.1), section 6: what VT-007 shows of two assumptions of the model.
- KOS-OPS-04 (1.0.1), section 6.3: the commands that indicator 5 times. KOS-ARC-05 (1.0.3): how `fw_update(8)` reports a failed verification.
- `ROADMAP.md`: the position of the project.

Corrections of version 0.14.0, after the developer role read the sentences that the review had added to the record of VT-012. Nothing is added by them.

- KOS-SEC-03 (1.0.6), section 5.7, item 4: VT-012 found no core file after the kernel had ended a process. After a panic the hook of the prototype ends the process by `exit`, so that case shows nothing about core dumps. Version 0.14.0 named both as shown.
- KOS-ARC-04 (1.0.9), section 10, limitation 21: that a restart of the computer brings the sign-in window back was not tried. Version 0.14.0 stated it as observed.
- KOS-SEC-05 (1.0.3), section 6.4: which part of the test of row WF-08 VT-012 ran.
- `validation/vt-012/record.md`, sections 6.2 and 9: the two sentences that the review added, corrected in the same sense.

### 0.14.0 (2026-12-23)

Changes after validation task VT-012, which built a prototype of the Privileged Helper and examined its two processes, its authentication, its operations, and the session record of the display manager in guests of the test rig (`validation/vt-012/record.md`). They are made under RFC 003, section 14, with the approval of the project owner. No requirement and no decision is changed. ADR-0008 and ADR-0028 stay Proposed: gate G1 decides them. VT-012 is the last task of RFC 003.

- ADR-0008, ADR-0028: the header records the result. The three conditions of ADR-0008, section 6, are met. One statement is not shown: a record for every request.
- KOS-SEC-03 (1.0.5): what VT-012 showed of `passwd(1)`, of BSD Authentication, and of the sets (sections 4.4, 4.5, 5.5, 5.6); the encoding of the prototype (5.4); secrets are not in locked memory (5.7); three conditions for the log records (5.8); what `ok` means for a suspend (5.9); the session record with automatic sign-in and after an abnormal end of the display manager (6.2 to 6.4); the class has to set `passwordtries` (2.2).
- KOS-ARC-04 (1.0.8), section 10: two limitations, on automatic sign-in and on an abnormal end of the display manager.
- KOS-ARC-08 (1.0.2), section 4.1: when a change of the automatic sign-in setting takes effect.
- KOS-ARC-03 (1.0.2), section 3.5: the panic hook, shown. KOS-PMG-03 (1.0.2): RSK-11 updated.
- `ROADMAP.md`: the position of the project.

### 0.13.0 (2026-12-23)

Changes after validation task VT-017, which built a prototype with GTK 4 and examined its build, its tests, its accessibility, its input methods, and its confinement in guests of the test rig (`validation/vt-017/record.md`). They are made under RFC 003, section 14, with the approval of the project owner. No requirement and no decision is changed. ADR-0007, ADR-0024, and ADR-0025 stay Proposed: gate G1 decides them.

- ADR-0007, ADR-0024, ADR-0025: the header records the result. One item of ADR-0024 is not shown: with GTK 4.22.5 a hidden password in a field is exposed to programs of the session through the accessibility interface. The defect is reported to the maintainers of the toolkit, and how the content is obtained is not published before they have dealt with it.
- KOS-OPS-05 (1.0.1), section 5.6, new: how the project handles a vulnerability that it finds in software of others.
- KOS-SEC-05 (1.0.2), sections 2.3 and 2.4: the means of test level 2 and what they read; a control without an action in the accessibility interface; a check of the picture of the window.
- KOS-ARC-03 (1.0.1), section 8, and KOS-SEC-02 (1.0.2), section 5.5: the sets of `unveil(2)` and `pledge(2)` of the prototype, and their conditions.
- KOS-ARC-04 (1.0.7), section 10: five limitations, on a hidden password, on locked memory under `pledge(2)`, on a component that the kernel ends, on the keyboard focus under the theme of the session, and on a text size changed while a program runs.
- KOS-SEC-03 (1.0.4), section 2.2: the data size of the class against a build of a GTK 4 program, and the core file.
- KOS-PMG-04 (1.0.4), VT-019: one more item of evidence. KOS-PMG-03 (1.0.1): RSK-12 updated, RSK-53 new.
- `ROADMAP.md`: the position of the project.

### 0.12.0 (2026-12-21)

Changes after validation task VT-014, which examined the login class and the resource limits of a session in a guest of the test rig (`validation/vt-014/record.md`). They are made under RFC 003, section 14, with the approval of the project owner. No requirement and no decision is changed. ADR-0028 stays Proposed: gate G1 decides it.

- KOS-SEC-03 (1.0.3), section 2.2: the limits of the class `kulea`. They are the values of the class `default` for the data size and the open files, and 192 and 384 processes. The number of processes is the limit that a heavier use of the browser approaches first, and its value rests on a factor that is a judgment. The same section no longer says that VT-013 decides between the two variants of the session: that choice is made at gate G1, as version 0.10.0 states elsewhere.
- KOS-ARC-04 (1.0.6), section 4.3: the limits and the file creation mask of the class reach a session of the display manager; the environment of the class does not. Section 10: a resource limit that a program reaches is not reported to the user.
- KOS-ARC-02 (1.0.4), DEV-03, and KOS-SEC-02 (1.0.1), section 4.2: what VT-014 observed of the class file.
- ADR-0011, ADR-0028: the header records the result.
- `ROADMAP.md`: the position of the project.

### 0.11.0 (2026-12-19)

The documentation is published as a book, and its consistency checks are in the repository (RFC 004, backlog item BL-004). No requirement and no decision is changed.

- The book: <https://nabbisen.github.io/kulea-os/>. A workflow, `.github/workflows/docs.yml`, builds it from the trunk after each change of `docs/` and publishes it only when the consistency checks pass. It names every action by a commit identifier and verifies mdBook by a checksum.
- `docs/tools/`: the checks and the generators of the documentation, with one command, `sh docs/tools/check.sh`.
- KOS-REF-03 (1.0.2), new section 12: the checks, and the parts of the documentation that are generated and not edited by hand.
- KOS-OPS-02 (1.0.3), section 3.2: the workflow is not the documentation check of the merge gate.
- KOS-PMG-04 (1.0.3): BL-004 is complete.
- `README.md`: the address of the book.

### 0.10.0 (2026-12-19)

Changes after validation task VT-013, which examined the session power actions and the lock before suspend in guests of the test rig (`validation/vt-013/record.md`). They are made under RFC 003, section 14, with the approval of the project owner. No requirement and no decision is changed. The choice between the two variants of the session integration is not made: it is a decision of gate G1.

- KOS-ARC-04 (1.0.5), section 5.1: with the fixed power button set to suspend, the kernel suspends without `apmd(8)` and its hook scripts, so the default configuration leaves the button at shut down and offers no setting for it. A suspend that the kernel refuses returns no error. The table of the variants states what VT-013 observed for shut down, restart, and suspend, among it that in variant B the session manager of Xfce runs its own helper as root for every active local session, and that in variant A the power manager can neither suspend after an idle period nor run its backlight helper. A default of the profile sets the entries of the session menu. The packaged panel plugins do not present the entries of the profile and of Xfce as one menu, so the layout of variant A is not fixed.
- KOS-ARC-04, section 5.2: what VT-013 observed of the lock on resume, and its limits. A session whose lock request receiver does not act stays unlocked across a suspend; a measure for this case is decided at gate G1.
- KOS-ARC-04, sections 3.3 and 5.3: the profile sets the level of the notification log so that a displayed notification is logged. Section 10 follows.
- ADR-0008, ADR-0009: the header records the result.
- `ROADMAP.md`: the position of the project.

### 0.9.0 (2026-12-15)

The schedule of the project and its version scheme, authorized by the project owner on 2026-12-15. No requirement is changed. The text of one proposed decision, ADR-0026, is changed, and its status stays Proposed.

- [`ROADMAP.md`](ROADMAP.md) is added: the position of the project, the versions and the release units, the release cycle, and target windows for the themes of Phase 1. A target window is a plan and ends no phase.
- The project has one version, with MAJOR 0 during development. The versions that were published as 1.0.0 to 1.0.6 of the documentation baseline are the versions 0.2.0 to 0.8.0. The versions of the single documents are not changed.
- ADR-0026, section 6, rule 6, and section 7, item 6: until the first development preview, a version of MAJOR 0 identifies a published state of the project without software, and MINOR increases by one with each. The first development preview takes the next MINOR number and no longer starts at 0.1.0. From then on the rules of the ADR apply as before.
- KOS-PMG-01 (1.0.1), section 2, rule 1: the schedule is kept in `ROADMAP.md`. The rule no longer states that dates are set only after Phase 1.
- KOS-REF-03 (1.0.1), section 2.2: the version of a document is not the version of the project.
- `docs/src/index.md`: the row of the documentation baseline names the version of the project.
- `README.md` and `rfcs/README.md` point to `ROADMAP.md`.
- The copyright statement of the project names the project owner, by the owner's decision of 2026-12-16: the notice in `LICENSE`, the new file `NOTICE`, and KOS-OPS-06 (1.0.1), section 2.2, where the copyright line of a source file named "The kulea OS contributors" before.

### 0.8.0 (2026-12-15), published as 1.0.6

Changes after validation task VT-015, which ran the Xfce profile of the documents in a guest of the test rig (`validation/vt-015/record.md`). They are made under RFC 003, section 14, with the approval of the project owner. No requirement and no decision is changed. The statements on the session menu and on the log of notifications are not changed yet: they wait for VT-013.

- KOS-ARC-04 (1.0.4): the defaults of the profile are read through the search path, and the settings store merges the files of a channel property by property (section 3.3). The daemons of ConsoleKit2, polkit, and UPower run in a default session that is started without session tracking (section 5.1). The mixer presents no device control, so Settings presents it (section 5.4). Sections 2.4 and 10 name the measured figures as those of one guest, and section 10 states what is observed and what is not.
- KOS-ARC-07 (1.0.2), section 2.3: the same statement on the three daemons.
- KOS-ARC-08 (1.0.1), section 8.1: how the settings store applies the search path.
- KOS-SEC-03 (1.0.2), section 2.3: the programs with the set-user-ID or set-group-ID bit that the packages add, and what the policy and rule files of the packages grant without authentication.
- ADR-0008, ADR-0009, ADR-0011, ADR-0016, ADR-0030: the header records the result. The condition of ADR-0009 stays open for the log of notifications.

### 0.7.0 (2026-12-14), published as 1.0.5

Changes after an addition to validation task VT-032, which observed a `vmd(8)` guest of OpenBSD 8.0 inside a guest of the test rig (`validation/vt-032/record.md`, section 6.24). They are made under RFC 003, section 14, with the approval of the project owner. No requirement and no decision is changed.

- KOS-OPS-01 (1.0.2), section 4.2: a release build host has the file sets `xbase` and `xshare`. The statement on `vmd(8)` rests on observations in place of sources, with four of them that a plan for a build host takes into account. Whether a `vmd(8)` guest is adequate stays not established: no build time was measured, and no physical OpenBSD host was used.
- KOS-OPS-02 (1.0.2), section 2.2: the same statement for the job environment of the lane.
- ADR-0019: the header records the addition.

### 0.6.0 (2026-12-12), published as 1.0.4

Corrections after an addition to validation task VT-039, which searched in OpenBSD 8.0 the 26 absences that the documents take from searches of whole trees (`validation/vt-039/record.md`, section 10). 24 hold, and 2 do not. They are made under RFC 001, section 14, with the approval of the project owner. No requirement and no decision is changed.

- KOS-REQ-03 (1.0.2): the package set of OpenBSD 8.0 contains a library and a sign-in method for fingerprint readers; kulea OS does not provide sign-in with a fingerprint. For a computer whose only graphics device is an NVIDIA device, the X sets contain the X driver `nv`, and what the X server uses there has not been observed.
- ADR-0003 and ADR-0023: the headers record the results. The base system has a union type in the automounter `amd(8)`, which is not a writable layer over a read-only filesystem.
- ADR-0014: no applet in the ports tree selects or configures a network; two packages show the state of a wireless interface.
- KOS-ARC-04 (1.0.3): the number of Cinnamon components that are absent from the ports tree is dropped, because no source names them.
- KOS-REF-02 (1.0.2): the entries S-SRC-TREE and S-PORTS-TREE state the absences that were searched, with the terms.

### 0.5.0 (2026-12-12), published as 1.0.3

Changes after validation tasks VT-032, which established the test rig and a build host on OpenBSD 8.0, and VT-044, which completed the base conformance test (`validation/vt-032/record.md`, sections 9 and 10; `validation/vt-044/record.md`, section 9). They are made under RFC 001, section 14, and RFC 002, section 14, with the approval of the project owner. The statement of no requirement is changed. Six acceptance items change, and one rule for the hosts that build is made stricter.

- KOS-OPS-03 (1.0.1), section 3.1: the configuration of the virtual reference machine as VT-032 established it. The display has 1360 by 768 pixels, because QEMU cannot show 1366 by 768. The audio device is a USB audio device; a High Definition Audio device gave the guest no audio device. The standard variant has two processors, 4,096 MB of memory, and a disk of 40 GB. The unknown devices variant has two devices without a driver. A wireless adapter without a driver and an adapter without its firmware cannot be presented by QEMU and are tested on a reference machine.
- KOS-REQ-05 (1.0.1): the environment E-VM states the display size, and AT-AX-03, AT-AX-14, and AT-LN-10 state that they run at 1360 by 768 pixels on it. AT-INS-03 and AT-FBS-03 follow the change of the unknown devices variant. AT-DSK-01 also tests that a sign-in as root at the sign-in screen is refused, also when the root account has a password.
- KOS-OPS-02 (1.0.1): section 2.2 records what VT-032 showed for the build method, and that the question of `vmd(8)` guests is open. Section 2.4 names the host operating system of the rig, records the mechanisms that were confirmed, and adds two mechanisms and one rule. Section 2.6 numbers the criteria and records the evaluation of five job schedulers, none of which is shown to meet all criteria. Section 6.2, rule 4, states that the packet filter rule of the baseline release for the build account is not sufficient, and what a host that builds needs.
- KOS-OPS-01 (1.0.1), sections 4.2, 5.2, and 5.3: the settings of a build host that VT-032 found necessary, the facts on the bulk build tool, and the setting with which a package build fails on a library that the port does not declare.
- KOS-SEC-05 (1.0.1): the virtual disk of a test that removes power is a raw image. The protection inventory test requires that kernel relinking succeeded.
- KOS-ARC-05 (1.0.2): the `/usr` partition holds the kernel objects that relinking needs. The verification question of the official installation image was observed.
- KOS-ARC-06 (1.0.1), section 10.1: an installation that `pkg_add(1)` refuses can leave a partial package.
- KOS-ARC-04 (1.0.2), section 4.2: the default configuration of OpenBSD 8.0 allows a sign-in as root at the sign-in screen.
- KOS-ARC-02 (1.0.3), sections 3.2, 5, and 6.1: the base conformance test consists of the comparison of VT-027 and the judgment of VT-044, and judges the objects that no file set contains. The table of mechanisms has the additions of VT-044.
- KOS-PMG-04 (1.0.2): the exit evidence of VT-044 names both parts of the test.
- ADR-0001 and ADR-0019: the headers record the results of VT-044 and VT-032.

### 0.4.0 (2026-12-10), published as 1.0.2

Changes after validation task VT-027, which established the base conformance test on OpenBSD 8.0 (`validation/vt-027/record.md`, section 9). They are made under RFC 001, section 14, with the approval of the project owner. The text of no requirement and no decision is changed. The table that NFR-CMP-001 refers to for its exception has two more rows.

- KOS-ARC-02 (1.0.2), section 3.2: the table of the mechanisms of the baseline release that change installed files is completed. The start script relinks 12 programs besides the libraries. Two mechanisms are added: the start script, and programs that write at run time. The rows of kernel relinking, installer output, and base patches state what VT-027 observed. The section states three properties of the test, among them that it does not yet judge objects that no file set contains.
- KOS-PMG-04 (1.0.1): validation task VT-044 is added, the classification of the installed objects that no file set contains. It joins the first group of Phase 1.
- ADR-0001: the header records the result of VT-027.

### 0.3.0 (2026-12-09), published as 1.0.1

Corrections of facts after validation task VT-039, which checked the facts taken from OpenBSD development trees against the OpenBSD 8.0 release (`validation/vt-039/record.md`, section 9). They are made under RFC 001, section 14. No requirement and no decision is changed.

- KOS-REF-02 (1.0.1): each of the 254 entries that were read from development trees states the result of the check against OpenBSD 8.0. The claims of 20 entries are corrected or completed. Section 3 states that the verification was made.
- KOS-REQ-03 (1.0.1), ADR-0031: the amd64 and i386 kernels of OpenBSD 8.0 contain read-only NTFS code. Whether the default configuration then mounts NTFS storage is left to VT-021.
- KOS-ARC-07 (1.0.1): `ifconfig(8)` of OpenBSD 8.0 accepts three key management values.
- KOS-ARC-04 (1.0.1), ADR-0024: the Orca port of OpenBSD 8.0 builds no component with the Rust toolchain.
- KOS-ARC-05 (1.0.1), KOS-ARC-02 (1.0.1), ADR-0012: the installation script of the release is revision 1.1292, with the same question texts.
- ADR-0006, ADR-0007, ADR-0021: versions and counts of the ports tree of the release (Go 1.27.1, GTK 4.22.5, 125 ports that use the cargo module, 370 registry entries, base identifiers 0 to 121).
- ADR-0008: the patches of the polkit port and the file modes of the authentication programs.
- ADR-0010, ADR-0011: one packaged greeter is described as listing X11 and Wayland sessions; no port documents the configuration.
- ADR-0016, KOS-SEC-03 (1.0.1): the sound servers in the ports tree of OpenBSD 8.0, and the result of VT-039 for the video device nodes: only root can open them.

### 0.2.0 (2026-12-08), published as 1.0.0

- The project owner approved the documentation baseline: 37 documents and 32 Architecture Decision Records.
- The project owner accepted the eight decisions of gate G0: ADR-0001, ADR-0002, ADR-0003, ADR-0004, ADR-0009 (on condition of validation task VT-015), ADR-0022, ADR-0023, and ADR-0027. The other 24 decisions have the status Proposed. KOS-PMG-02, section 5.5, lists the decisions with their conditions.
- KOS-PMG-02, section 2: the header of an Accepted ADR records the result of a condition or of a validation task that the ADR names.
- The RFC process is established: `rfcs/done/000-rfc-lifecycle-policy.md`, with the conventions of the project in `rfcs/README.md`.

### 0.1.0 (2026-12-08)

- Proposed documentation baseline.
