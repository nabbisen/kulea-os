# Acceptance Criteria

| Field | Value |
|---|---|
| Document ID | KOS-REQ-05 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document specifies how the requirements of kulea OS are verified. It defines the acceptance model, the test environments, the acceptance test cases for the use cases of [KOS-FND-03](../foundation/users.md), the verification items for the non-functional, accessibility, and localization requirements, and the traceability matrix that assigns at least one item to every requirement of [KOS-REQ-01](functional.md), [KOS-REQ-02](non-functional.md), [KOS-REQ-03](hardware.md), and [KOS-REQ-04](accessibility-localization.md).

The document specifies tests. It reports no result. No kulea OS component exists at the date of this document, and no item of this document has been executed.

The verification methods and the test classes are defined in [KOS-SEC-05](../security/verification-testing.md). The qualification items for hardware are defined in [KOS-OPS-03](../operations/hardware-qualification.md). The criteria for a release are defined in [KOS-PMG-05](../project/release-readiness.md).

## 2. Acceptance model

### 2.1 Items

Three kinds of items verify the requirements.

| Kind | Identifier | Defined in | Verifies |
|---|---|---|---|
| Acceptance test case | `AT-<AREA>-NN`, in thirteen groups | Section 4 | The functional requirements, by use case |
| Verification item | `AT-NFR-NN`, `AT-AX-NN`, `AT-LN-NN` | Section 5 | The non-functional, accessibility, and localization requirements, and HW-015 |
| Qualification item | `Q-<NAME>` | [KOS-OPS-03](../operations/hardware-qualification.md), section 4 | The hardware requirements |

Each item of this document has six fields.

| Field | Content |
|---|---|
| Objective | What the item establishes. |
| Requirements | The requirements that the item verifies, by identifier. |
| Environment | The environments of section 3 in which the item is executed. |
| Procedure | A summary of the steps. The complete steps are part of the test suite (KC-19) and are derived from the component specifications. |
| Expected result | The observations that constitute a pass. |
| Method | The verification methods that the item applies, by the codes of [KOS-REF-03](../reference/conventions.md), section 5.4. |

Rules:

1. The acceptance criterion in a requirement record defines when the requirement is met. An item states how the criterion is evaluated. Where an item and a criterion differ, the criterion governs and the item is corrected.
2. An item passes when every statement of its expected result is observed in each environment that it names.
3. A requirement is verified for a release when every item that the traceability matrix lists for it has passed for that release. The matrix shows that the methods of these items include the methods that the requirement record names.

### 2.2 Operator, verifier, and test harness

1. **Operator.** In the groups AT-INS to AT-TRB the procedure of a case is performed through the graphical interface. The operator enters no command and opens no terminal (NFR-USA-001). The cases AT-APP-06 and AT-TRB-04 are exceptions, because their subject is a command-line function, and each states this.
2. **Verifier.** Statements of an expected result that concern the state of the system, such as files, services, sockets, and the package database, are checked by a verifier after the steps of the operator. On the virtual reference machine the verifier is the test harness. On a reference machine the verifier is a person who reads the state in a terminal of an administrator session or at a text console. The commands of the verifier read state. Where a procedure requires that a state is prepared with command-line tools, the step is attributed to the verifier or to the test rig.
3. **Test harness.** On the virtual reference machine the cases are executed by the automated acceptance suite. The suite operates the graphical interfaces through the accessibility interface of the desktop, which is the interface that AX-002 requires (ADR-0007, ADR-0019), and it uses key input only where the keyboard is the subject of the item ([KOS-SEC-05](../security/verification-testing.md), section 2.4). The test rig supplies what the product does not contain: ending a guest without shutdown, comparing disk images, attaching and removing virtual devices, altering artifacts, and capturing the network traffic of the guest (KOS-SEC-05, section 6).
4. **Reference machines.** On a reference machine a case is executed by a person, or by the suite under observation, with the same procedure and the same expected result.

### 2.3 Methods

1. **T, Test.** The item has a pass or fail result in each environment that it names.
2. **D, Demonstration.** The function is operated on each Tier 1 reference machine and observed. An item with this code names the environment E-REF.
3. **I, Inspection.** The item names the artifact and the criterion. The record names the reviewer, who did not produce the artifact.
4. **A, Analysis.** The item refers to a written analysis. The record names its location and its date.
5. **R, M, and B.** Randomized tests, model-checking runs, and bounded verification runs are produced by the verification activities of KOS-SEC-05 and [KOS-SEC-04](../security/formal-methods.md). An item with one of these codes passes when the verification record exists for the source revision of the release candidate, states its number of executions, its configuration, or its bounds, and reports no violation. The result is reported with the vocabulary of KOS-SEC-04, section 3, and with nothing stronger.
6. No item uses the code P. No requirement of the four requirement documents names a proof as its method.

### 2.4 Results

| Result | Meaning |
|---|---|
| pass | Every statement of the expected result was observed. |
| fail | At least one statement was not observed. A defect record is opened ([KOS-OPS-04](../operations/quality-assurance.md), section 5). |
| blocked | A precondition of the item could not be established. The record names the cause, and the item is executed again when the cause is removed. |
| not applicable | The environment lacks the subject of the item, for example a machine without a camera, or the release does not schedule the function (section 2.6). The record states the reason. |
| not executed | The item was not run. |

For a general release, every item that the release schedules has the result "pass" or "not applicable". A result "fail" is handled as a defect and, where the project owner approves it, as a waiver ([KOS-PMG-05](../project/release-readiness.md), section 5). The results "blocked" and "not executed" are not accepted for a general release (NFR-MNT-007).

### 2.5 Execution on machines

1. **Virtual reference machine.** Every item that names E-VM is executed for every release candidate (HW-015). The continuous integration pipeline executes the automated items for changes on the development line ([KOS-OPS-02](../operations/ci.md)).
2. **Tier 1 reference machines.** Every item that names E-REF is executed on every Tier 1 reference machine for the release candidate proposed for approval.
3. **Items that name only E-VM.** These items need a fault, a hardware configuration, or a comparison of disk contents that only the virtual reference machine provides. They are not repeated on physical machines.
4. **A group on a model.** A group passes on a model when every case of the group that verifies a requirement of priority P1 and names E-REF passes on that model. This is the meaning of "pass on the model" in the tier criteria of [KOS-REQ-03](hardware.md), section 3.2, which require all groups for Tier 1 and the groups AT-INS, AT-FBS, AT-ACC, AT-SWM, and AT-UPD for Tier 2.
5. **Records submitted by a third party.** For a qualification record that a third party submits (KOS-OPS-03, section 6), the cases are executed with the public software sources in place of the test network. A step that requires a state that only the test network provides is recorded as "not executed" with this reason and does not fail the group.

### 2.6 Priorities and scheduling

1. **P1.** An item that verifies a requirement of priority P1 is executed for every general release.
2. **P2.** An item that verifies only requirements of priority P2 is executed for a release that includes the function. For a release that does not include it, the result is "not applicable", and the item establishes by inspection that the interface, the user guide, and the release notes do not present the function as available.
3. **P3.** A requirement of priority P3 is a candidate. Six functional requirements of this priority have no acceptance criterion until they are scheduled. Each group concerned ends with an inspection case which establishes that the release does not present the unscheduled function as available. When such a requirement is scheduled, its record is completed first, and a case that verifies its criterion replaces the inspection for that requirement. AX-019 and LN-012 have criteria. Their items are specified in section 5 and are executed for a release that schedules them.

### 2.7 Items that depend on artifacts signed by OpenBSD

Several cases need a pending base patch, a pending update of the system databases, a pending updated package, or a pending firmware update. These artifacts are signed by OpenBSD only. The test network produces a pending item by serving an earlier and a later published state of the OpenBSD directories (section 3.2). It serves no file that the project produced under the name of an OpenBSD artifact.

When OpenBSD has published no item of a category for the baseline release on the day of the test, the steps that need the item receive the result "not applicable" with this reason. They are executed when the first item is published, within the period that [KOS-OPS-05](../operations/maintenance-support.md), section 3, sets for the test of a base patch, and the result is added to the release readiness record. For OpenBSD 8.0, four base patches carry the date of the release ([S-OB-80-ERRATA]).

### 2.8 Release upgrade cases

A case that performs a release upgrade starts from an installation of the last release of the preceding release series and upgrades it to the release candidate (RRC-09). For the first general release of the product, the starting installation is the one that KOS-PMG-05, section 4.2, defines. Case AT-UPD-14 needs a starting installation that is two baseline releases behind. For the first two general releases of the product it is built in the same way on the corresponding OpenBSD release.

### 2.9 Records

The record of an execution states the item, the version of the release candidate, the environment with the machine model or the variant of the virtual reference machine, the date, the person or the pipeline run that executed it, the result, the evidence, and the defect records opened. Evidence is, in this order of preference, the result of a machine comparison, a recorded state of the interface or of the system, such as a log, saved command output, or a network capture, and a capture of the screen. A capture of the screen is evidence only for a property that a person has to judge (KOS-SEC-05, section 2.5). The records are part of the release readiness record (KOS-PMG-05, section 6).

## 3. Environments

### 3.1 Environment codes

| Code | Environment | Definition |
|---|---|---|
| E-VM | Virtual reference machine | The QEMU virtual machine of [KOS-OPS-03](../operations/hardware-qualification.md), section 3.1, in its standard variant. An item that needs another variant names it: minimum resources, two disks, or unknown devices. The display of this machine has 1360 by 768 pixels, because QEMU cannot show a width of 1366 pixels (KOS-OPS-03, section 3.1). An item for a display or a window of 1366 by 768 pixels states in its environment that it runs at 1360 by 768 pixels on this machine. For a screen that keeps its arrangement between the two widths, the smaller width is the stricter case. This is an assumption of the test design and has not been measured. |
| E-REF | Tier 1 reference machine | Each reference machine of [KOS-REQ-03](hardware.md), section 6, with the peripherals of KOS-OPS-03, section 3.4, in the machine state of KOS-OPS-03, section 3.5, unless the item states another state. |
| E-NET | Test network | The reference network of KOS-OPS-03, sections 3.2 and 3.3, with the additions of section 3.2 of this document. An item names E-NET together with E-VM or E-REF. |
| E-OBSD | Reference installation of the baseline release | An installation of the baseline release from the installation media that OpenBSD publishes, with the default answers of its installer, on the standard variant of the virtual reference machine, without kulea packages. An item names the official packages that it adds. |
| E-REC | Release artifacts and records | The artifacts of the release candidate as they are to be published, which are the installation image with its signature and checksum, the kulea package repository, the release descriptor, the release notes, the user guide, the inventory, and the qualified hardware list, together with the source repositories at the revision of the candidate and the records of the release. |

### 3.2 Test network

| Part | Specification |
|---|---|
| Address service | DHCP for IPv4, router advertisements for IPv6, and a name server that both announce. The name server answers for the names of the test network and records every query. |
| Second host | The reference host of KOS-OPS-03, section 3.3. It runs the baseline release. It routes the traffic of the system under test, captures it, connects to the system under test, and scans its ports. |
| Test mirror | Copies of the directories that OpenBSD publishes for the baseline release and for the release that follows it in an upgrade case: the release directory, the base patch directory, the package directories, and the firmware directory. |
| Test kulea repository | The kulea package repository of the release candidate, to which a case adds test packages and test release descriptors (section 3.3). |
| Sign-in network | A network whose router answers every web request with a sign-in page until the sign-in is completed (FR-NET-011). |
| Access points | The reference access point with its WPA2 passphrase network, an access point with a network without encryption, and an access point configured for a security mode that the baseline release does not support. The supported modes are recorded in [KOS-ARC-07](../architecture/network-services.md), section 6. |
| Network printer | A printer that offers driverless printing, for the P2 case AT-DSK-13. |

The test mirror serves one of three states, which a case selects.

| State | Content |
|---|---|
| Earlier state | The OpenBSD directories as they were at an earlier date that the case names, for example the date on which the installation image was built. |
| Current state | The OpenBSD directories as OpenBSD publishes them on the day of the test. |
| Altered state | The current state in which one named file is altered by one byte, or in which a signed checksum list is replaced as the case states. |

A system that was installed or updated against the earlier state has pending items when the mirror serves the current state. Every file of the earlier and of the current state is a file that OpenBSD signed.

### 3.3 Test keys

| Key | Use | Rule |
|---|---|---|
| Foreign key | Signs artifacts that the system under test is expected to reject: a checksum list, a package, or a release descriptor signed by a key outside the trust anchors. | Its public part is installed on no system. |
| Test trust anchor | Signs artifacts of the project in a state that no release contains: a kulea package of a higher version, and a release descriptor that names a following series or the end of maintenance. | The test rig installs its public part on the system under test before the case, under the file name that the tools expect, and the record of the case states this preparation. |

Test keys are generated for the test environment. They are not release keys. No release artifact and no published repository contains a test key or an artifact signed with one. Item AT-NFR-12 compares the keys on the installation image with the records of the key procedure. Test descriptors and test packages are not signed with a release key, so that no artifact with a release signature states something untrue about a release.

### 3.4 Test data

| Data set | Content | Used by |
|---|---|---|
| Marker secrets | Strings that occur nowhere else on the system, generated for each run and used as disk passphrase, account password, backup passphrase, and network passphrase. | AT-INS-17, AT-NET-08, AT-SEC-08, AT-NFR-07 |
| Invalid-name set | For each rule of the account name specification at least one name that violates it, the name of every account that exists after a default installation, and every reserved name. | AT-INS-10, AT-ACC-04 |
| Layout set | For each selectable keyboard layout, a list of key positions with the characters that the layout assigns to them. This list is the reference character set of LN-004. | AT-INS-02, AT-LN-04 |
| Reference texts | For each supported language a text that uses the scripts of the language. The reference Japanese text contains hiragana, katakana, and kanji and is entered by conversion. | AT-DSK-07, AT-LN-03, AT-LN-05, AT-LN-06 |
| File-type set | One file of each type for which the default desktop profile defines an association ([KOS-ARC-04](../architecture/desktop.md), section 3.3), with the application expected for it. | AT-APP-03 |
| Test home directory | Files of sizes from zero to several gigabytes, names with spaces and with characters of every supported language, names that are not valid UTF-8, a deep directory tree, symbolic links, files without read permission for other accounts, and one file in every location of the exclusion list. | AT-BKP-01 to AT-BKP-07 |
| Removable storage set | A FAT drive with the reference data file, a drive that holds a set-user-ID program and a device file, a drive with a filesystem that cannot be mounted, a drive that is mounted read-only, and one drive for each row of the filesystem table of the release. | AT-FIL-02 to AT-FIL-05 |
| Archive set | A directory tree for the creation of archives, and reference archives of the ZIP and the compressed tar type that were created on another system, each with a list of the checksums of its files. | AT-FIL-06 |
| Seeded identifiers | Known values for the hardware addresses, the serial numbers, the computer name, the account names, and the wireless network names of a test machine, and marker secrets in its configuration. | AT-TRB-02 |
| Interruption points | For each workflow of [KOS-SEC-04](../security/formal-methods.md), section 5, the step boundaries that its specification names. | AT-INS-16, AT-SWM-06, AT-UPD-12, AT-BKP-04, AT-NFR-19 |
| Installation failure set | The failures that the specification of the installation workflow names for each step, each with the way in which the test rig injects it. | AT-INS-15 |

### 3.5 Tools of the base system used by the verifier

The verifier reads the state of the system with the tools of the baseline release. The table lists the tools that the items name and the source in which the stated behavior was verified.

| Reading | Tool | Source |
|---|---|---|
| Listening sockets | `netstat -ln` with `-f inet` and `-f inet6` | [S-MAN-NETSTAT] |
| Open ports, from the second host | `nc -z` for TCP and `nc -zu` for UDP, with a port range | [S-MAN-NC] |
| State of a service | `rcctl get` with the service name and `status`, which exits with 0 for an enabled and with 1 for a disabled service | [S-MAN-RCCTL] |
| Packet filter | `pfctl -s rules` for the loaded rules and `pfctl -s info` for the running state | [S-MAN-PFCTL] |
| Processes | `ps -A -o` with the keywords `uid`, `user`, `pid`, `pledge`, and `command` | [S-SRC-PS] |
| Base patches | `syspatch -l` for installed and `syspatch -c` for available patches | [S-MAN-SYSPATCH] |
| Package database | `pkg_info(1)` for the installed packages and `pkg_check(8)` for the consistency of the database | [S-MAN-PKG-INFO], [S-MAN-PKG-CHECK] |
| Recording controls | `sysctl kern.audio.record` and `sysctl kern.video.record` | [S-MAN-AUDIO-VIDEO] |
| Time synchronization | `ntpctl -s status` | [S-MAN-NTPCTL] |
| Traffic | `tcpdump -w` on the second host or on the test rig | [S-MAN-TCPDUMP] |
| System calls, argument vectors, and environments of processes | `ktrace(1)` with the trace points `c`, `x`, and `X`, and `kdump -T` | [S-MAN-KTRACE] |
| Manual pages | `man -w` | [S-MAN-MAN] |
| Signatures and checksums | `signify(1)` and `sha256(1)` | [S-MAN-SIGNIFY], [S-MAN-SHA256] |

How the tools behave on a running system under the conditions of each item is established when the suite is built. The formats on which the suite depends are part of the upstream interface inventory ([KOS-ARC-02](../architecture/openbsd-integration.md), section 7) and are re-verified for every baseline release by the baseline conformance suite (AT-NFR-44).

## 4. Acceptance test groups

The thirteen groups follow the use cases of [KOS-FND-03](../foundation/users.md), section 5.

| Group | Use case | Requirement area | Cases |
|---|---|---|---|
| AT-INS | UC-01 Installation | FR-INS | AT-INS-01 to AT-INS-22 |
| AT-FBS | UC-02 First startup | FR-FBS | AT-FBS-01 to AT-FBS-07 |
| AT-ACC | UC-03 User creation | FR-ACC | AT-ACC-01 to AT-ACC-06 |
| AT-NET | UC-04 Network configuration | FR-NET | AT-NET-01 to AT-NET-12 |
| AT-DSK | UC-05 Desktop usage | FR-DSK | AT-DSK-01 to AT-DSK-15 |
| AT-APP | UC-05 Desktop usage | FR-APP | AT-APP-01 to AT-APP-07 |
| AT-SWM | UC-06 Software installation | FR-SWM | AT-SWM-01 to AT-SWM-07 |
| AT-UPD | UC-07 Software updates | FR-UPD | AT-UPD-01 to AT-UPD-18 |
| AT-SEC | UC-08 Security configuration | FR-SEC | AT-SEC-01 to AT-SEC-08 |
| AT-FIL | UC-09 File management | FR-FIL | AT-FIL-01 to AT-FIL-07 |
| AT-BKP | UC-10 Backup and recovery | FR-BKP | AT-BKP-01 to AT-BKP-10 |
| AT-TRB | UC-11 Troubleshooting | FR-TRB | AT-TRB-01 to AT-TRB-05 |
| AT-DOC | UC-11 Troubleshooting | FR-DOC | AT-DOC-01 to AT-DOC-06 |

Conditions that apply to every case unless the case states otherwise:

1. The system under test was installed from the installation image of the release candidate by the default installation with disk encryption, the Setup Assistant was completed, and the account created by the Installer is an administrator. A second account with the standard role exists.
2. "Default installation" means the installation with the preselected value of every choice of the Installer.
3. A case that names E-NET states which state the test mirror serves when the state matters.
4. A statement of the form "the verifier finds" is checked as section 2.2 describes.

### 4.1 AT-INS: Installation (UC-01)

The cases start from the installation image of the release candidate, written to a USB storage device on a reference machine and attached as a virtual USB storage device on the virtual reference machine.

The **post-installation checks** to which FR-INS-020 refers are the statements about the installed system in the expected results of AT-INS-08 (when disk encryption was selected), AT-INS-10, and AT-INS-18, together with the items AT-NFR-01, AT-NFR-02, AT-NFR-09, and AT-NFR-37 applied to the installed system. The storage layout of AT-INS-20 is not among them: the standard installer path uses the automatic layout of the baseline release, and FR-INS-021 applies to the graphical Installer (KOS-ARC-05, section 10.3).

#### AT-INS-01 Start from the installation media

- **Objective:** The installation media start the Installer without a command.
- **Requirements:** FR-INS-001
- **Environment:** E-REF, E-VM
- **Procedure:** Start the computer from the installation media. Select the boot device in the firmware where the firmware requires it. Give no other input.
- **Expected result:** The first screen of the Installer appears. No prompt of the boot loader and no shell prompt required input.
- **Method:** T, D

#### AT-INS-02 Language and keyboard layout

- **Objective:** The language and the keyboard layout selected first apply to the Installer and to the installed system.
- **Requirements:** FR-INS-002
- **Environment:** E-VM for every supported language and every layout of the layout set. E-REF for one language other than English and the layout of the built-in keyboard.
- **Procedure:** Select the language and the layout on the first screen. Type the characters of the layout set into a text field of the Installer. Complete the installation and sign in.
- **Expected result:** No input is requested before the language and the layout. Every later screen of the Installer uses the selected language. The text field shows the characters of the selected layout. The first session of the installed system uses the same language and layout.
- **Method:** T

#### AT-INS-03 Hardware summary

- **Objective:** The Installer states the hardware support of the computer before a disk is selected.
- **Requirements:** FR-INS-003, HW-013, HW-017
- **Environment:** E-VM (unknown devices), E-REF
- **Procedure:** Start the Installer and advance to the hardware summary. On a reference machine, compare the summary with the record of qualification item Q-LIMITS for the machine.
- **Expected result:** The summary appears before the disk selection. It states for graphics, storage controllers, wired network adapters, wireless network adapters, and audio devices whether a driver of the baseline release is attached. On the virtual reference machine, each device that the kernel reports as not configured is listed with its bus identifiers. On a reference machine, the summary lists each device of the classes of [KOS-REQ-03](hardware.md), section 5, that the machine contains, a wireless adapter without a driver is listed as unsupported, and an adapter whose firmware is not on the media is listed as requiring firmware. The virtual reference machine cannot present these two adapters (KOS-OPS-03, section 3.1).
- **Method:** T, I

#### AT-INS-04 Target disk list

- **Objective:** The Installer lists the candidate disks correctly and does not offer its own media.
- **Requirements:** FR-INS-004
- **Environment:** E-VM (two disks)
- **Procedure:** Advance to the disk selection. The two virtual disks have different model names and capacities, and one of them carries partitions of an earlier installation.
- **Expected result:** Exactly the two disks are listed, each with its device name, model, capacity, and a description of its current partitions. The installation media are not listed.
- **Method:** T

#### AT-INS-05 No write before confirmation

- **Objective:** No disk is modified before the installation summary is confirmed, and the workflow can be left at every earlier step.
- **Requirements:** FR-INS-005, NFR-USA-005
- **Environment:** E-VM (two disks)
- **Procedure:** The test rig records a checksum of each virtual disk. Operate the Installer to the summary screen with every value entered, including a disk passphrase. Return to the first screen with the control that leads back, advance again, and cancel at the summary. Repeat with a cancellation at each earlier screen. The test rig compares the disk images after each run.
- **Expected result:** After every run each disk image is identical to its state before the Installer started. The Installer identifies the summary screen as the step at which changes are applied. The model-checking record of workflow WF-01 exists for the release candidate and reports that no transition writes to a target disk from a state that precedes the confirmation.
- **Method:** T, M

#### AT-INS-06 Confirmation of erasure

- **Objective:** The erasure of a disk requires a confirming action that differs from the action that advances the earlier screens.
- **Requirements:** FR-INS-006, NFR-USA-003
- **Environment:** E-VM, E-REF
- **Procedure:** Advance to the summary with the action that advances a screen. At the summary repeat this action ten times, and press the Enter key ten times. Then perform the confirming action.
- **Expected result:** The summary names the disk to be erased by model and capacity. The repeated action and the Enter key do not start the installation, and the confirming control is not the default control of the screen. The installation starts after the confirming action. The specification of the Installer names the two actions and states how they differ.
- **Method:** T, I

#### AT-INS-07 Single-disk scope

- **Objective:** The installation modifies only the confirmed disk.
- **Requirements:** FR-INS-007
- **Environment:** E-VM (two disks)
- **Procedure:** The test rig fills the second disk with a known pattern and records its checksum, and records the boot entries and the boot order of the firmware. Install on the first disk, once with and once without disk encryption. Repeat with the roles of the disks exchanged.
- **Expected result:** After each installation the image of the disk that was not selected is identical to its state before, and the boot entries of the firmware differ from the recorded state only by the entry for the installed system and its place in the boot order. The model-checking record of workflow WF-01 reports that only the confirmed disk is written in every reachable state of the stated configuration.
- **Method:** T, M

#### AT-INS-08 Installation with disk encryption

- **Objective:** The Installer encrypts the installed system with a passphrase, and every partition other than the one that the firmware reads lies inside the encrypted volume.
- **Requirements:** FR-INS-008, NFR-SEC-008
- **Environment:** E-VM, E-REF
- **Procedure:** With disk encryption selected, enter an empty passphrase, then a passphrase of 7 characters, then two different passphrases, then, for each selectable keyboard layout, a passphrase that contains a character outside the set which VT-005 records for the passphrase prompt of the boot loader, then the same valid passphrase twice. Complete the installation and restart. At the passphrase prompt enter a wrong passphrase, then the correct one.
- **Expected result:** The empty passphrase, the passphrase of 7 characters, the mismatch, and each passphrase with a character outside the recorded set are rejected with their reason. The installed system requests the passphrase at startup, does not start with the wrong passphrase, and starts with the correct one. The verifier finds that the disklabel of the physical disk contains only the boot partition and the RAID partition, that the root, home, and swap areas and every other installed filesystem are on the CRYPTO volume, and that `sysctl vm.swapencrypt.enable` returns 1. The same value is returned on an installation without disk encryption.
- **Method:** T, I

#### AT-INS-09 Passphrase guidance

- **Objective:** The passphrase screen states that data cannot be recovered without the passphrase and lets the user see what was typed.
- **Requirements:** FR-INS-009
- **Environment:** E-VM
- **Procedure:** Open the passphrase screen in every supported language. Type a passphrase and operate the control that displays it.
- **Expected result:** In every language the screen states that the data cannot be recovered without the passphrase. The control shows the typed text and hides it again.
- **Method:** I, T

#### AT-INS-10 Account and system identity

- **Objective:** The Installer validates the identity data before the confirmation and creates the account as an administrator.
- **Requirements:** FR-INS-010, FR-ACC-004, NFR-SEC-016
- **Environment:** E-VM, E-REF
- **Procedure:** On the virtual reference machine, enter each name of the invalid-name set as account name, an invalid computer name, a password of 7 characters, and two different passwords. Enter an account name and a full name and read the proposed computer name and the statement about it. Then enter valid values and select a time zone other than the preselected one. Complete the installation and sign in.
- **Expected result:** Each invalid value is rejected with its reason before the summary is reached. The proposed computer name contains no part of the entered account name or full name, and the screen states that the networks which the computer joins receive the computer name. After the installation the account exists, has the group membership that [KOS-SEC-03](../security/privilege-trust.md), section 2.2, specifies for an administrator, and signs in with the chosen password. Its home directory has mode 0700 and is owned by the account. The computer name and the time zone are in effect.
- **Method:** T

#### AT-INS-11 Installation without network access

- **Objective:** The installation completes without a network connection and results in a usable desktop.
- **Requirements:** FR-INS-011, NFR-PRF-003
- **Environment:** E-VM with the network adapter disconnected, E-REF with no cable attached and no wireless network joined
- **Procedure:** Perform the default installation. Restart, sign in, and start each application of the default application set.
- **Expected result:** The installation completes. The system reaches the desktop. Each default application starts.
- **Method:** T

#### AT-INS-12 Verification of the file sets

- **Objective:** The Installer installs the file sets as OpenBSD published them and extracts a set only after its verification.
- **Requirements:** FR-INS-012, NFR-SEC-004
- **Environment:** E-VM, E-REC
- **Procedure:** The test rig prepares three copies of the installation image: one in which one file set is altered by one byte, one in which the signed checksum list is replaced by a list signed with the foreign key, and one in which the signature is removed from the checksum list. Start an installation from each copy. Inspect the unaltered image.
- **Expected result:** Each installation stops before the affected file set is extracted, reports a verification failure, and does not display the completion screen. On the unaltered image, the checksum of every file set equals its entry in the checksum list that OpenBSD signed with the base key of the baseline release.
- **Method:** T, I

#### AT-INS-13 Verification of packages at installation

- **Objective:** The Installer installs only packages whose signature verifies against the OpenBSD package key of the baseline release or the kulea package key of the release.
- **Requirements:** FR-INS-013, NFR-SEC-004
- **Environment:** E-VM
- **Procedure:** The test rig prepares four copies of the installation image: one official package altered by one byte, one kulea package altered by one byte, one package replaced by a package of the same name signed with the foreign key, and one package replaced by an unsigned package. Start an installation from each copy.
- **Expected result:** Each installation reports a verification failure that names the package, installs no file of that package, and does not report success.
- **Method:** T

#### AT-INS-14 Firmware from the installation media

- **Objective:** Devices whose firmware is on the installation media operate in the first session after an installation without network access.
- **Requirements:** FR-INS-014, HW-014
- **Environment:** E-REF, for each reference machine whose qualification record lists a firmware package
- **Procedure:** Install without network access. Sign in. Open the network panel.
- **Expected result:** The firmware packages on the media that match the detected devices are installed. On a machine whose wireless adapter requires such a package, the network panel lists the wireless networks in range in the first session.
- **Method:** T, D

#### AT-INS-15 Progress, completion, and failure reporting

- **Objective:** The Installer shows its current step, reports completion only after every step is checked, and reports a failure with the failed step and the state of the disk.
- **Requirements:** FR-INS-015, FR-INS-016
- **Environment:** E-VM
- **Procedure:** For each entry of the installation failure set, the test rig injects the failure during an installation. On the failure screen, request that the log is saved to an attached removable storage device.
- **Expected result:** During an installation the current step is displayed. For each injected failure the completion screen is not displayed, and the failure screen names the failed step and states whether the target disk was modified. The log file is written to the removable storage. The model-checking record of workflow WF-01 reports that the state "completed" is reached only after every step has been checked.
- **Method:** T, M

#### AT-INS-16 Repeatable installation

- **Objective:** After a failed or interrupted installation, a new installation on the same disk needs no manual cleanup.
- **Requirements:** FR-INS-017, NFR-REL-001
- **Environment:** E-VM
- **Procedure:** For each interruption point of workflow WF-01, the test rig ends the guest without shutdown at that point during an installation with disk encryption and during one without. Start from the installation media again and perform a new default installation on the same disk.
- **Expected result:** Each new installation completes, and the installed system passes the post-installation checks.
- **Method:** T

#### AT-INS-17 Secrets during installation

- **Objective:** The disk passphrase and the account password are not written in clear text to persistent storage, to a log, to an argument list, or to an environment.
- **Requirements:** FR-INS-018, NFR-SEC-007
- **Environment:** E-VM, E-REC
- **Procedure:** Install with marker secrets as disk passphrase and account password, once with and once without disk encryption, and once with an injected failure after which the log is saved. The test rig searches the raw image of the target disk, the content of the unlocked volume, the image of the installation media, and the saved log for both markers. Inspect the design and the source code of the Installer and of the installation back end.
- **Expected result:** No search finds a marker. The image of the installation media is unchanged. The inspection finds that both values are held only in memory-backed storage and are passed to no argument list and no environment. The written analysis of the installation workflow names every location that holds the two values and the point at which each is released.
- **Method:** T, I, A

#### AT-INS-18 Remote login disabled at installation

- **Objective:** A default installation does not start the secure shell daemon.
- **Requirements:** FR-INS-019, NFR-SEC-003
- **Environment:** E-VM, E-REF
- **Procedure:** Perform the default installation and start the installed system.
- **Expected result:** The verifier finds that `rcctl get sshd status` reports the daemon as disabled, that no `sshd` process exists, and that no socket listens on TCP port 22.
- **Method:** T

#### AT-INS-19 Standard installer path

- **Objective:** An installation with the installer program of the baseline release, by the documented procedure, produces a kulea OS system.
- **Requirements:** FR-INS-020
- **Environment:** E-VM without and with disk encryption, E-REF
- **Procedure:** Start the installation media and make the documented boot selection. Follow the documented procedure with the documented answers.
- **Expected result:** The installer program of the baseline release starts. The installed system passes the post-installation checks.
- **Method:** T

#### AT-INS-20 Default storage layout

- **Objective:** The Installer creates the specified storage layout without partitioning questions.
- **Requirements:** FR-INS-021
- **Environment:** E-VM with one run for each disk size class of [KOS-ARC-05](../architecture/install-boot-storage.md), section 4, E-REF
- **Procedure:** Perform the default installation, once with and once without disk encryption.
- **Expected result:** The Installer asks no partitioning question. The verifier finds that the partitions, the filesystems, and the mount options equal the layout that KOS-ARC-05, section 4, specifies for the disk size class.
- **Method:** T, I

#### AT-INS-21 Minimum resource check

- **Objective:** The Installer refuses a disk below the minimum size and warns about memory below the minimum size.
- **Requirements:** FR-INS-022
- **Environment:** E-VM (minimum resources), and two modifications of this variant
- **Procedure:** Start the Installer on a machine whose disk is smaller than the published minimum disk size, on a machine whose memory is below the published minimum memory size, and on a machine with exactly the published minimums.
- **Expected result:** The disk below the minimum is shown as not selectable, with the reason. The machine below the minimum memory size produces the warning before the disk selection. The machine with exactly the minimums produces neither.
- **Method:** T

#### AT-INS-22 Installer functions that are not scheduled

- **Objective:** The release does not present manual partitioning or installation beside another operating system as available. The requirements have priority P3.
- **Requirements:** FR-INS-023, FR-INS-024
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect every screen of the Installer, the user guide, and the release notes.
- **Expected result:** The Installer offers neither function, and the user guide states that the Installer uses a whole disk. When one of the functions is scheduled for a release, its requirement record is completed and a case that verifies it replaces this inspection for that requirement.
- **Method:** I

### 4.2 AT-FBS: First startup (UC-02)

The cases start after a default installation, before the first sign-in.

#### AT-FBS-01 Start of the Setup Assistant

- **Objective:** The Setup Assistant starts in the first session, starts again after an interrupted first session, and does not start again after it was completed.
- **Requirements:** FR-FBS-001
- **Environment:** E-VM, E-REF
- **Procedure:** Sign in with the account created by the Installer. Sign out before the last step of the Setup Assistant. Sign in again and complete it. Sign out and sign in a third time.
- **Expected result:** The Setup Assistant appears at the first and at the second sign-in and does not appear at the third.
- **Method:** T

#### AT-FBS-02 Network connection step

- **Objective:** The Setup Assistant connects to a network with the workflow of the network panel and allows the step to be skipped.
- **Requirements:** FR-FBS-002
- **Environment:** E-REF with E-NET, E-VM with the network adapter disconnected
- **Procedure:** On a reference machine with no network connected, open the network step, select the reference network, and enter its passphrase. On the virtual reference machine, skip the step.
- **Expected result:** The step lists the wireless networks in range and connects to the selected network. Skipping the step leads to the next step.
- **Method:** T

#### AT-FBS-03 Firmware completion

- **Objective:** The Setup Assistant offers to install firmware that a detected device requires and that is not installed.
- **Requirements:** FR-FBS-003, HW-014
- **Environment:** E-REF with E-NET for each reference machine whose qualification record lists a firmware package that is not on the installation media. The virtual reference machine cannot present such a device (KOS-OPS-03, section 3.1).
- **Procedure:** Install without network access. In the first session connect a network, reach the firmware step, and accept the offer.
- **Expected result:** The step names the device. After acceptance the firmware tool of the baseline release has installed the firmware package, and the Setup Assistant states whether a restart is required before the device is usable. After the stated restart the device operates. On a reference machine without such a device the result is "not applicable".
- **Method:** T, D

#### AT-FBS-04 Initial update

- **Objective:** The Setup Assistant lists the available updates and installs them through the Update Manager.
- **Requirements:** FR-FBS-004
- **Environment:** E-VM and E-REF, with E-NET. The test mirror serves the current state, and the installation image is older than the latest published patches.
- **Procedure:** With a network connected, reach the update step. Accept the offer and authenticate as the administrator.
- **Expected result:** The step lists the available updates. After acceptance the updates are installed through the Update Manager, and the result is shown.
- **Method:** T

#### AT-FBS-05 Privacy and security defaults

- **Objective:** The Setup Assistant presents the actual state of automatic update checks, audio capture, and video capture, and names where each is changed.
- **Requirements:** FR-FBS-005
- **Environment:** E-VM
- **Procedure:** Reach the step in the default state. The verifier then turns the two recording controls on with `sysctl(8)`, and the scheduled update check is turned off in Settings. Start the Setup Assistant from Settings and reach the step again.
- **Expected result:** In both runs the step shows the state of the three settings as the system reports it. The text names the Settings panel for each setting.
- **Method:** T, I

#### AT-FBS-06 Completion and later access

- **Objective:** The Setup Assistant ends with a pointer to the built-in documentation and can be started from Settings.
- **Requirements:** FR-FBS-006
- **Environment:** E-VM, E-REF
- **Procedure:** On the final screen, request the documentation. Complete the Setup Assistant. Open Settings and operate the entry for the Setup Assistant.
- **Expected result:** The built-in documentation opens without a network connection. Settings contains the entry, and the entry starts the Setup Assistant.
- **Method:** T

#### AT-FBS-07 Every step skipped

- **Objective:** A system on which every step of the Setup Assistant was skipped is fully usable.
- **Requirements:** FR-FBS-007
- **Environment:** E-VM
- **Procedure:** Skip every step of the Setup Assistant. Execute the group AT-DSK.
- **Expected result:** Every step offers a control that skips it. Every case of AT-DSK that names E-VM passes.
- **Method:** T

### 4.3 AT-ACC: User creation (UC-03)

#### AT-ACC-01 Create accounts

- **Objective:** An administrator creates accounts with a name, a full name, a role, and an initial password.
- **Requirements:** FR-ACC-001, NFR-SEC-016
- **Environment:** E-VM, E-REF
- **Procedure:** As an administrator, open the account settings and authenticate. Attempt to create an account with an initial password of 7 characters. Then create one account with the standard role and one with the administrator role, each with a valid initial password. Sign out and sign in with each new account.
- **Expected result:** The password of 7 characters is rejected, and no account is created with it. Each account signs in at the sign-in screen. The verifier finds each account in the account database with the group membership of its role, and a home directory that contains the default session configuration, has mode 0700, and is owned by the account.
- **Method:** T

#### AT-ACC-02 Change own password

- **Objective:** A user changes the password of their own account after entering the current password.
- **Requirements:** FR-ACC-002
- **Environment:** E-VM, E-REF
- **Procedure:** As a standard user, open the password change. Enter a wrong current password and a new password. Sign out and sign in with the old password. Open the password change again, enter the correct current password and a new password of 7 characters, then the correct current password and a valid new password. Sign out. Attempt to sign in with the old password, then with the new one.
- **Expected result:** The wrong current password and the new password of 7 characters each leave the password unchanged. After the change, the sign-in fails with the old password and succeeds with the new one. No administrator authentication is requested.
- **Method:** T

#### AT-ACC-03 Remove accounts

- **Objective:** An administrator removes an account with the home directory kept or deleted, and the last administrator account cannot be removed.
- **Requirements:** FR-ACC-003
- **Environment:** E-VM
- **Procedure:** Remove one test account and select "keep". Remove a second test account and select "delete". With one administrator account on the system, open the account settings for that account. The test harness sends a removal request for that account to the Privileged Helper.
- **Expected result:** Each removal asks whether the home directory is kept or deleted and names the account. After "keep" the home directory is in place, and after "delete" it is absent. The removal control for the last administrator account is unavailable, and the direct request is refused and recorded in the system log. The model-checking record that [KOS-SEC-04](../security/formal-methods.md) assigns to the account operations reports no reachable state without an administrator account.
- **Method:** T, M

#### AT-ACC-04 Validation of account names

- **Objective:** Account names that are in use, reserved, or invalid are rejected before any change.
- **Requirements:** FR-ACC-004
- **Environment:** E-VM
- **Procedure:** In the account settings, attempt to create an account with each name of the invalid-name set. The test rig compares the account database before and after. The property-based tests of the name validation run with generated names.
- **Expected result:** Each name is rejected with a reason, and the account database is unchanged. The record of the property-based tests exists for the release candidate and reports no generated name that the validation accepts against the account rules.
- **Method:** T, R

#### AT-ACC-05 Change the role of an account

- **Objective:** An administrator changes the role of an account, and the change takes effect at the next sign-in of that account.
- **Requirements:** FR-ACC-005
- **Environment:** E-VM, E-REF
- **Procedure:** Change a standard account to the administrator role. Sign in with that account and authorize an administrative operation. Change the account back to the standard role, sign in with it, and request the same operation. With one administrator account on the system, attempt to change its role to standard.
- **Expected result:** After each change the group membership of the account matches the role. The account authorizes the operation as an administrator and is refused as a standard account. The change of the last administrator account is refused.
- **Method:** T

#### AT-ACC-06 No automatic sign-in by default

- **Objective:** A default installation does not sign a user in automatically.
- **Requirements:** FR-ACC-006
- **Environment:** E-VM, E-REF
- **Procedure:** Start the computer after a default installation.
- **Expected result:** The sign-in screen appears and requires a password. No session starts without it.
- **Method:** T

### 4.4 AT-NET: Network configuration (UC-04)

The virtual reference machine has no wireless adapter. The cases for wireless networks are executed on the reference machines.

#### AT-NET-01 Automatic wired configuration

- **Objective:** A wired adapter is configured for IPv4 and IPv6 without user action when a cable is attached.
- **Requirements:** FR-NET-001
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** In a session without a network connection, attach the cable. On the virtual reference machine the test rig connects the virtual link. Open a page of the second host by its name in the default browser.
- **Expected result:** Without user action, the adapter obtains an IPv4 address by DHCP and an IPv6 address by autoconfiguration, and the network indicator shows the connection. The page loads, which shows that name resolution works.
- **Method:** T

#### AT-NET-02 List of wireless networks

- **Objective:** The network panel lists the networks in range with name, signal strength, and security type.
- **Requirements:** FR-NET-002
- **Environment:** E-REF with E-NET and its three access points
- **Procedure:** Open the network panel. Switch one access point off and request a refresh. Switch it on and request a refresh.
- **Expected result:** The panel lists the three networks, each with its name, a signal strength, and the correct security type. After the first refresh the network that was switched off is absent, and after the second it is listed again.
- **Method:** T

#### AT-NET-03 Join a wireless network

- **Objective:** A user joins a wireless network with a supported security mode.
- **Requirements:** FR-NET-003
- **Environment:** E-REF with E-NET
- **Procedure:** Select the WPA2 passphrase network of the reference access point and enter its passphrase. Open a page of the second host in the default browser.
- **Expected result:** The panel shows the connected state. The page loads.
- **Method:** T, D

#### AT-NET-04 Remembered networks

- **Objective:** Remembered networks are rejoined without user action after startup, after resume, and after loss of signal.
- **Requirements:** FR-NET-004
- **Environment:** E-REF with E-NET and two networks A and B on separate access points
- **Procedure:** Join A and B. Switch B off and restart the computer. Suspend and resume. Switch B on and A off. Switch A on and B off, suspend, and resume.
- **Expected result:** After the restart and after each resume, the computer is connected to the network that is in range, without user action. When the connected network becomes unavailable and the other is in range, the computer connects to the other.
- **Method:** T, D

#### AT-NET-05 Forget a network

- **Objective:** A remembered network is removed together with its stored network key.
- **Requirements:** FR-NET-005
- **Environment:** E-REF with E-NET
- **Procedure:** With A and B remembered, remove B in the network panel. Switch A off and restart.
- **Expected result:** The computer does not join B. The verifier finds neither the name nor the network key of B in the network configuration files of the baseline release or in the files of a kulea OS component.
- **Method:** T, I

#### AT-NET-06 Connection state and failed join

- **Objective:** The panel shows the state of each adapter, reports a failed join, and leaves the remembered networks unchanged.
- **Requirements:** FR-NET-006
- **Environment:** E-REF with E-NET
- **Procedure:** With A remembered, select B and enter a wrong passphrase. Then observe the connection to A.
- **Expected result:** The panel shows the state of the wired and of the wireless adapter. After the wrong passphrase it reports that no connection was established. The list of remembered networks is unchanged, and the computer connects to A.
- **Method:** T

#### AT-NET-07 Unsupported security mode

- **Objective:** A network with a security mode that the baseline release does not support is shown as unavailable with the reason.
- **Requirements:** FR-NET-007
- **Environment:** E-REF with E-NET and the access point configured for an unsupported mode
- **Procedure:** Open the network panel and select the network.
- **Expected result:** The network is listed, cannot be selected for joining, and shows the reason.
- **Method:** T

#### AT-NET-08 Stored network credentials

- **Objective:** The key of a wireless network is stored only in the network configuration file of the baseline release, readable by root only, and the passphrase from which it is derived is stored nowhere.
- **Requirements:** FR-NET-008, NFR-SEC-007
- **Environment:** E-REF with E-NET
- **Procedure:** Join a network whose passphrase is a marker secret. The verifier computes the network key from the marker and the network name, searches the filesystems for the marker and for the key, and reads the owner and the mode of the file that contains the key.
- **Expected result:** The key is present only in the interface configuration file, which has the owner root and the mode 0600. The marker is present in no file. No file of a kulea OS component and no log contains the marker or the key.
- **Method:** T, I

#### AT-NET-09 Joining without administrator authentication

- **Objective:** The local session user joins and forgets networks without administrator authentication, and a request from another account or without a session on the console is refused.
- **Requirements:** FR-NET-009
- **Environment:** E-REF with E-NET
- **Procedure:** As a standard user in the graphical session on the console, join a network and forget it. The verifier then sends the same join request to the Privileged Helper from a second account while the first account holds the console session, and from the first account at a text console while no graphical session exists.
- **Expected result:** Joining and forgetting complete without a prompt for an administrator password. Both requests of the verifier are refused. The limit of this requirement for processes of the account that holds the console session is stated in [KOS-SEC-03](../security/privilege-trust.md), section 6.3.
- **Method:** T

#### AT-NET-10 Manual address configuration

- **Objective:** An administrator configures a static address, a gateway, and name servers for an adapter. The requirement has priority P2.
- **Requirements:** FR-NET-010
- **Environment:** E-VM with E-NET
- **Procedure:** In Settings, enter a static IPv4 configuration for the adapter and authenticate. Open a page of the second host. Restart and open the page again. Repeat with an IPv6 configuration.
- **Expected result:** The configuration is written to the interface configuration file, takes effect, and persists across the restart.
- **Method:** T

#### AT-NET-11 Network that requires sign-in through a web page

- **Objective:** The default configuration does not prevent the sign-in to such a network.
- **Requirements:** FR-NET-011
- **Environment:** E-VM and E-REF, with the sign-in network of E-NET
- **Procedure:** Connect to the sign-in network with the default configuration. Request a page of the second host in the default browser. Complete the sign-in. Request the page again.
- **Expected result:** The browser shows the sign-in page. After the sign-in the requested page loads.
- **Method:** T

#### AT-NET-12 Network functions that are not scheduled

- **Objective:** The release does not present a graphical configuration of virtual private networks as available. The requirement has priority P3.
- **Requirements:** FR-NET-012
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect the network panel, Settings, the user guide, and the release notes.
- **Expected result:** No interface of a kulea OS component offers the function, and the documentation does not describe it as available. When the function is scheduled for a release, its requirement record is completed and a case that verifies it replaces this inspection.
- **Method:** I

### 4.5 AT-DSK: Desktop usage (UC-05)

The cases are executed in the default desktop profile.

#### AT-DSK-01 Graphical sign-in

- **Objective:** The sign-in screen appears after startup, and a valid account name and password start the desktop session.
- **Requirements:** FR-DSK-001
- **Environment:** E-VM, E-REF
- **Procedure:** Start the computer. At the sign-in screen enter a valid account name with a wrong password, then with the correct password. Sign out, and enter the name `root`. Then the verifier sets a password for the root account with `passwd(1)`, and the name `root` is entered with that password.
- **Expected result:** The sign-in screen appears after startup. The wrong password is refused with a message. The correct password starts the desktop session. Both sign-ins as `root` are refused, and no session starts: the first because the root password is disabled, the second by the setting of the sign-in screen ([KOS-ARC-04](../architecture/desktop.md), section 4.2).
- **Method:** T, D

#### AT-DSK-02 Screen lock

- **Objective:** The session locks on request, after the configured idle period, and before the computer suspends, and it unlocks only with the password of the user.
- **Requirements:** FR-DSK-002
- **Environment:** E-VM for the lock on request and after the idle period, E-REF for all three
- **Procedure:** Lock the session from the session menu. Enter a wrong password, then the correct one. Set the idle period to one minute in Settings and give no input. On a reference machine, suspend from the session menu and resume.
- **Expected result:** The lock engages in each of the three situations. The wrong password does not unlock, and the correct password does. After the resume no content of the session is visible before the password is entered.
- **Method:** T

#### AT-DSK-03 Session and power actions

- **Objective:** The session menu offers lock, sign out, suspend, restart, and shut down, and the local session user performs them without administrator authentication.
- **Requirements:** FR-DSK-003
- **Environment:** E-VM for lock, sign out, restart, and shut down, E-REF for all five actions
- **Procedure:** As a standard user in the graphical session on the console, select each action in the session menu.
- **Expected result:** The menu offers the five actions. Each action takes effect without a prompt for an administrator password.
- **Method:** T, D

#### AT-DSK-04 Desktop elements

- **Objective:** The default desktop profile provides the specified elements, and each indicator reflects the state of the system.
- **Requirements:** FR-DSK-004
- **Environment:** E-VM, E-REF
- **Procedure:** After the first sign-in, inspect the desktop. Disconnect and connect the network. Change the volume and mute. On a battery-powered machine, disconnect the external power. Raise a test notification.
- **Expected result:** An application menu, a window list, at least two workspaces, a clock, and indicators for the network state, the audio volume, the battery charge on a battery-powered machine, and notifications are present. Each indicator follows the change that the procedure makes.
- **Method:** T, I

#### AT-DSK-05 Audio output control

- **Objective:** The user changes the volume, mutes, and selects the output device.
- **Requirements:** FR-DSK-005
- **Environment:** E-REF with the reference sound file, headphones, and a USB audio device. E-VM for the control of the level.
- **Procedure:** Play the reference sound file. Lower and raise the volume with the volume control, and mute. Attach the USB audio device and select it as the output device.
- **Expected result:** The audible level follows the control, and muting silences the output. After the selection the playback is heard on the USB audio device. On the virtual reference machine the verifier reads the changed level from the audio system.
- **Method:** T, D

#### AT-DSK-06 Display configuration

- **Objective:** The user configures the attached displays and adjusts the backlight.
- **Requirements:** FR-DSK-006
- **Environment:** E-REF, for each reference machine with a built-in display, with the external display
- **Procedure:** Connect the external display. Set its resolution, its position relative to the built-in display, and the primary display. Sign out and sign in. Change the brightness with the brightness control of the session.
- **Expected result:** The external display is detected and can be configured. The configuration is in effect after the new sign-in. The brightness control changes the backlight on a machine whose backlight the baseline release controls, as the record of Q-DISP states for the machine.
- **Method:** T, D

#### AT-DSK-07 Keyboard layout and input method switching

- **Objective:** The user switches between the configured layouts and input methods with the documented key combination and sees the active one.
- **Requirements:** FR-DSK-007
- **Environment:** E-VM, E-REF
- **Procedure:** Configure English and Japanese. Press the documented key combination. Enter the reference Japanese text in the default browser, in the office suite, and in the text editor.
- **Expected result:** The key combination switches the input method, and the indicator shows the active method. The reference text is entered correctly in the three applications.
- **Method:** T

#### AT-DSK-08 Suspend and resume

- **Objective:** The computer suspends on request and when the lid is closed, and the session is usable after the resume.
- **Requirements:** FR-DSK-008
- **Environment:** E-REF, for each reference machine that is qualified for suspend
- **Procedure:** Perform the 20 cycles of qualification item Q-POWER, part C: ten from the session menu and ten by closing the lid.
- **Expected result:** The 20 consecutive cycles complete. After each resume the session is locked, the display is restored after the password is entered, the remembered wireless network is rejoined, and the reference sound file plays. The record of Q-POWER for the machine and the release candidate is the record of this case.
- **Method:** T, D

#### AT-DSK-09 Battery state and critical charge

- **Objective:** On battery power the session warns at the low charge level, and the system performs the specified action at the critical level.
- **Requirements:** FR-DSK-009
- **Environment:** E-REF, for each battery-powered reference machine
- **Procedure:** Save a test document. Disconnect the external power and let the battery discharge under a constant load until the critical level is passed. Connect the power and start or resume the computer.
- **Expected result:** The warning appears at the low level that [KOS-ARC-04](../architecture/desktop.md), section 5.1, specifies. At the critical level the action specified there for the computer is taken. Afterward the system starts or resumes, and the test document is intact.
- **Method:** T

#### AT-DSK-10 Fallback session

- **Objective:** After a failed start of the default session the sign-in screen returns, and a fallback session with a terminal can be selected.
- **Requirements:** FR-DSK-010
- **Environment:** E-VM
- **Procedure:** The verifier damages the session configuration of the test account in the way that the test procedure defines. Sign in. When the sign-in screen has returned, select the fallback session by the documented method and sign in.
- **Expected result:** The sign-in screen returns after the failed start. The fallback session starts and provides a terminal.
- **Method:** T

#### AT-DSK-11 Notifications

- **Objective:** Notifications from applications and from the Update Manager are displayed and remain retrievable until they are dismissed.
- **Requirements:** FR-DSK-011
- **Environment:** E-VM with E-NET
- **Procedure:** Raise a test notification from an application. Make an update pending on the test mirror and let the scheduled check run. Open the notification list. Dismiss both notifications.
- **Expected result:** Both notifications are displayed. Both remain in the list until they are dismissed, and neither is listed afterward.
- **Method:** T

#### AT-DSK-12 Printing to a PDF file

- **Objective:** The default browser, the office suite, and the document viewer print to a PDF file.
- **Requirements:** FR-DSK-012
- **Environment:** E-VM
- **Procedure:** In each of the three applications, print a test document to a PDF file. Open each file in the default document viewer.
- **Expected result:** Each application writes a PDF file, and the document viewer opens it and shows the content of the test document.
- **Method:** T

#### AT-DSK-13 Printing to a network printer

- **Objective:** A print service that is not installed by default is added through Settings and prints to a network printer. The requirement has priority P2.
- **Requirements:** FR-DSK-013
- **Environment:** E-VM for the default state, E-REF with the network printer of E-NET
- **Procedure:** On a default installation, read the listening sockets. Add the print service through Settings, configure the network printer, and print a test page.
- **Expected result:** The default installation has no listener that belongs to a print service. After the service is added, the test page is printed.
- **Method:** T, D

#### AT-DSK-14 Alternative desktop profile

- **Objective:** An alternative desktop profile is added through Settings, selected at sign-in, and removed again. The requirement has priority P2.
- **Requirements:** FR-DSK-014
- **Environment:** E-VM
- **Procedure:** The test rig records the list of installed packages. Add the alternative profile through Settings. Sign out and sign in once with each profile. Remove the alternative profile.
- **Expected result:** Both profiles can be selected at sign-in, and each starts its session. After the removal only the default profile is offered, and the list of installed packages equals the recorded list.
- **Method:** T

#### AT-DSK-15 Time zone and clock

- **Objective:** An administrator changes the time zone, and the clock is synchronized by the time daemon of the baseline release in its default configuration.
- **Requirements:** FR-DSK-015
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** As an administrator, change the time zone in Settings and authenticate. Sign out and sign in. With a network connected, wait until the time daemon reports its state.
- **Expected result:** The new session shows the time of the new zone. The verifier finds that `ntpctl -s status` reports the clock as synchronized and that the configuration file of the time daemon is the one that the baseline release installs.
- **Method:** T

### 4.6 AT-APP: Default applications (UC-05)

#### AT-APP-01 Default application set

- **Objective:** A default installation provides one application for each of the twelve functions.
- **Requirements:** FR-APP-001
- **Environment:** E-VM, E-REF
- **Procedure:** After a default installation, open the application menu and start the application for each function: web browser, email client, office suite, PDF viewer, image viewer, audio and video player, text editor, file manager, archive manager, terminal emulator, calculator, and screenshot tool. Compare the menu with the default application set in the inventory of the release.
- **Expected result:** The menu contains exactly one application for each function, and each application starts. The applications are those that the inventory names.
- **Method:** T, I

#### AT-APP-02 Applications from official packages

- **Objective:** Every default application is installed from an unmodified official package of the baseline release.
- **Requirements:** FR-APP-002
- **Environment:** E-VM, E-REC
- **Procedure:** For each default application, identify the installed package. Compare its name and version with the package index of the baseline release. Read the signer that the package tools recorded for it. Apply the package conformance test (AT-NFR-40) to it.
- **Expected result:** Each package appears in the package index of the baseline release. The recorded signer is the OpenBSD package key of the baseline release. The package conformance test reports no difference between the installed files and the published package.
- **Method:** I, T

#### AT-APP-03 File type associations

- **Objective:** Common file types open in the corresponding default application.
- **Requirements:** FR-APP-003
- **Environment:** E-VM
- **Procedure:** Open each file of the file-type set from the file manager.
- **Expected result:** Each file opens in the application that the file-type set names for it.
- **Method:** T

#### AT-APP-04 Browser confinement preserved

- **Objective:** The `pledge(2)` and `unveil(2)` configuration with which the default browser is packaged is unchanged.
- **Requirements:** FR-APP-004, NFR-SEC-010
- **Environment:** E-VM, E-OBSD, E-REC
- **Procedure:** Compare the confinement configuration files of the browser on a default installation with the files in the official package. Execute the groups of section 4 and compare again. Inspect the packing lists of the kulea packages and the source code of the kulea OS components for these paths.
- **Expected result:** The files are identical before and after the execution of the groups. No kulea package installs a file at these paths, and no kulea OS component writes to them.
- **Method:** I, T

#### AT-APP-05 Browser file access documented in place

- **Objective:** The documentation and the Setup Assistant state which directories the default browser can read and write.
- **Requirements:** FR-APP-005
- **Environment:** E-VM, E-REC
- **Procedure:** Read the statement in the built-in documentation and in the Setup Assistant. Compare both with the packaged configuration of the browser in the baseline release.
- **Expected result:** The statement is present in both places, names the directories of the packaged configuration, and says that files outside these directories cannot be uploaded or saved directly.
- **Method:** I

#### AT-APP-06 Development tools

- **Objective:** A default installation contains the compiler file set, and the software tool offers a version control client and a scripting language interpreter.
- **Requirements:** FR-APP-006
- **Environment:** E-VM with E-NET
- **Procedure:** This case uses the terminal emulator, because its subject is a command-line function. Compile the reference C program with the compiler of the base system and run it. In the software tool, search for the version control client and the scripting language interpreter that the user guide names, and install them.
- **Expected result:** The program compiles and runs with the expected output. Both packages are found and installed.
- **Method:** T

#### AT-APP-07 Removal of default applications

- **Objective:** A default application that nothing requires can be removed and is not installed again by an update or an upgrade.
- **Requirements:** FR-APP-007
- **Environment:** E-VM with E-NET
- **Procedure:** Remove the office suite with the software tool. Install the pending routine updates while an update of the office suite package is available. Perform the release upgrade of AT-UPD-11 from a system on which the office suite was removed.
- **Expected result:** The office suite is removed. It is not installed after the routine update and not after the release upgrade.
- **Method:** T

### 4.7 AT-SWM: Software installation (UC-06)

The software tool of the FR-SWM requirements is a view of the Update Manager ([KOS-ARC-06](../architecture/packages-updates.md), section 9).

#### AT-SWM-01 Search for packages

- **Objective:** The software tool searches the configured repositories by name and by description.
- **Requirements:** FR-SWM-001
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** Search for a term that occurs in the description of a known package and not in its name. Search for the name of a known package.
- **Expected result:** Each search returns the package. Each result shows the name, the version, and the description.
- **Method:** T

#### AT-SWM-02 Install a package

- **Objective:** The software tool installs a package with the package tools of the baseline release after it showed the consequences and after the authorization of an administrator.
- **Requirements:** FR-SWM-002
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** Select a package that has dependencies which are not installed. Read the list of additional packages and the disk space required. Authenticate as an administrator. Start the installed application.
- **Expected result:** Before the authorization the tool shows the additional packages and the disk space required. Afterward the verifier finds the package and its dependencies in the output of `pkg_info(1)`, and the application starts.
- **Method:** T

#### AT-SWM-03 Remove a package

- **Objective:** The software tool removes an ordinary package and refuses to remove a required one.
- **Requirements:** FR-SWM-003
- **Environment:** E-VM, E-REF
- **Procedure:** Remove the package of AT-SWM-02 and authenticate. Attempt to remove a package that the desktop profile requires and a package that a kulea OS component requires.
- **Expected result:** The ordinary package is removed. Each of the two other attempts is refused, and the tool states which component requires the package.
- **Method:** T

#### AT-SWM-04 Mandatory signature verification

- **Objective:** A package whose signature does not verify against a trusted package key is not installed, and no interface bypasses the verification.
- **Requirements:** FR-SWM-004, NFR-SEC-004
- **Environment:** E-VM with E-NET in the altered state, E-REC
- **Procedure:** The test repository serves one package altered by one byte, one package signed with the foreign key, and one unsigned package. Attempt to install each with the software tool. Inspect the request grammar of the Privileged Helper and the interface of the tool.
- **Expected result:** No package of the three is installed, and the tool reports the failure for each. The request grammar contains no request and no parameter that installs a package without verification, and the tool has no control that bypasses it.
- **Method:** T, I

#### AT-SWM-05 Repository scope

- **Objective:** The software tool uses only the OpenBSD package repository of the baseline release and the kulea package repository.
- **Requirements:** FR-SWM-005
- **Environment:** E-VM with E-NET, E-REC
- **Procedure:** Inspect the specification and the interface of the tool. Capture the traffic of a search and of an installation.
- **Expected result:** The package path consists of the OpenBSD repository that the installation URL of the system selects and of the kulea package repository. The tool has no control that adds a source. The capture contains connections to these two sources only.
- **Method:** I, T

#### AT-SWM-06 Interrupted package operation

- **Objective:** After an interrupted package operation the software tool detects the state and offers the repair with the package tools of the baseline release.
- **Requirements:** FR-SWM-006
- **Environment:** E-VM with E-NET
- **Procedure:** For each interruption point of workflow WF-04, the test rig ends the guest without shutdown during a package installation. Start the system and the software tool. Accept the offered repair.
- **Expected result:** At its next start the tool reports the inconsistent state and offers the repair. After the repair the verifier finds that `pkg_check(8)` reports a consistent package database.
- **Method:** T

#### AT-SWM-07 Mirror selection

- **Objective:** An administrator selects the OpenBSD mirror for packages, patches, and upgrades. The requirement has priority P2.
- **Requirements:** FR-SWM-007
- **Environment:** E-VM with E-NET
- **Procedure:** In Settings, select another mirror from the list and authenticate. The list of the test contains the test mirror under a second name. Request an update check.
- **Expected result:** The installation URL file contains the selected mirror. The capture shows that the update check contacts it.
- **Method:** T

### 4.8 AT-UPD: Software updates (UC-07)

The cases use the test mirror and the test kulea repository of section 3.2. Pending items of the categories base patch, official package, and firmware are produced as section 2.7 describes. A pending kulea package and the test release descriptors are signed with the test trust anchor (section 3.3). The release upgrade cases follow section 2.8.

#### AT-UPD-01 Unified update check

- **Objective:** One check finds base patches, updates of the system databases, updated official packages, updated kulea packages, and firmware updates.
- **Requirements:** FR-UPD-001
- **Environment:** E-VM and E-REF, with E-NET and one pending item in each of the five categories
- **Procedure:** Open the Update Manager and request a check.
- **Expected result:** The result of the one check lists the five pending items, each in its category.
- **Method:** T

#### AT-UPD-02 Scheduled check and notification

- **Objective:** The system checks once per day, notifies the signed-in administrator, and makes no connection to the update sources when the scheduled check is turned off.
- **Requirements:** FR-UPD-002
- **Environment:** E-VM with E-NET
- **Procedure:** With a pending patch on the test mirror and an administrator signed in, connect the network and leave the system for 24 hours. Turn the scheduled check off in Settings and confirm. Capture the traffic of the system for a further 48 hours.
- **Expected result:** A notification about the available update appears within 24 hours after the network became available. The capture of the 48 hours contains no connection to the test mirror or to the test kulea repository.
- **Method:** T

#### AT-UPD-03 Update listing

- **Objective:** Each available update is listed with its category, its identifier or name, its versions, and its published description.
- **Requirements:** FR-UPD-003
- **Environment:** E-VM and E-REF, with E-NET and the pending items of AT-UPD-01
- **Procedure:** Open the list of available updates.
- **Expected result:** The base patch is listed with its identifier and with the description that OpenBSD published for it. Each package is listed with its name, its installed version, its available version, and its description. Every item shows its category.
- **Method:** T

#### AT-UPD-04 Verified updates only

- **Objective:** An update that fails the verification of the tools of the baseline release is not installed, and the failure is reported.
- **Requirements:** FR-UPD-004, NFR-SEC-004
- **Environment:** E-VM with E-NET in the altered state
- **Procedure:** For each of the categories base patch, system database archive, package, and firmware, run the update three times: with the file of one pending item altered by one byte, with the signed checksum list or the package signed with the foreign key, and with the signature removed. Other items are pending and unaltered.
- **Expected result:** In every run the affected item is not installed, no file of it reaches the system, and the Update Manager reports a verification failure for it. The unaffected items are installed or reported as AT-UPD-16 specifies.
- **Method:** T

#### AT-UPD-05 Administrator authorization

- **Objective:** Updates are installed only after the authentication of an administrator.
- **Requirements:** FR-UPD-005
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** As a standard user, open the Update Manager with pending updates and attempt to install them. As an administrator, start the installation, enter a wrong password, then the correct one.
- **Expected result:** The standard user sees the available updates and cannot install them. The wrong password is refused. After the correct password the updates are installed.
- **Method:** T

#### AT-UPD-06 Update result

- **Objective:** After a run the Update Manager reports each item, the need for a restart, and the running applications that need a restart.
- **Requirements:** FR-UPD-006
- **Environment:** E-VM and E-REF, with E-NET, a pending kernel patch, and a pending update of the default browser
- **Procedure:** Start the default browser. Install the updates. Sign out and sign in. Restart the computer.
- **Expected result:** The report states for each item whether it was installed. The restart indication is shown after the run, remains after the new sign-in, and is absent after the restart. The report names the browser as an application that needs to be restarted.
- **Method:** T

#### AT-UPD-07 Update history

- **Objective:** The Update Manager keeps and displays the history of the update runs.
- **Requirements:** FR-UPD-007
- **Environment:** E-VM with E-NET
- **Procedure:** Perform one run in which one item fails its verification and one run that succeeds. Open the history. Restart the computer and open the history again.
- **Expected result:** Both runs are listed with date, items, and result, before and after the restart.
- **Method:** T

#### AT-UPD-08 Offer of a release upgrade

- **Objective:** The upgrade is offered when, and only when, a kulea OS release for the following OpenBSD release is published.
- **Requirements:** FR-UPD-008
- **Environment:** E-VM with E-NET
- **Procedure:** With the following OpenBSD release on the test mirror and no upgrade metadata on the test kulea repository, request a check. Publish a test release descriptor that names the following series and its release notes, and request a check.
- **Expected result:** After the first check no upgrade is offered. After the second check the upgrade is offered with a link to the release notes.
- **Method:** T

#### AT-UPD-09 Upgrade prerequisites

- **Objective:** The upgrade does not start while a prerequisite is unmet, and the unmet prerequisite is shown with its remedy.
- **Requirements:** FR-UPD-009, NFR-REL-005
- **Environment:** E-VM with E-NET. E-REF, for a battery-powered reference machine, for the power prerequisite.
- **Procedure:** Request the upgrade on a system with pending routine updates, on a system whose free space is below the amount that the upgrade requires, and on a battery-powered machine without external power.
- **Expected result:** In each situation the Update Manager shows the unmet prerequisite with its remedy and names the filesystem and the missing amount where space is concerned. The upgrade does not start, and the verifier finds no change to the system. The model-checking record of workflow WF-06 reports that the upgrade starts only from states in which every prerequisite holds.
- **Method:** T, M

#### AT-UPD-10 Backup advice before an upgrade

- **Objective:** Before an upgrade the Update Manager shows the date of the last completed backup and offers to start Backup.
- **Requirements:** FR-UPD-010
- **Environment:** E-VM with E-NET
- **Procedure:** Open the upgrade confirmation on a system without a backup. Complete a backup and open the confirmation again. Accept the offer.
- **Expected result:** The first confirmation states that no backup exists. The second shows the date of the completed backup. The offer starts Backup.
- **Method:** T

#### AT-UPD-11 Release upgrade

- **Objective:** The Update Manager upgrades the base system with the upgrade tool of the baseline release, brings the packages and the configuration to the target release, and reports completion only when each step is checked.
- **Requirements:** FR-UPD-011, FR-UPD-012
- **Environment:** E-VM without and with disk encryption, and E-REF, with E-NET
- **Procedure:** On the starting installation of section 2.8, with test files in the home directory and all routine updates installed, accept the upgrade offer, authenticate, and confirm. Let the computer restart twice. Sign in. Request a check for updates. Execute the group AT-DSK.
- **Expected result:** The kernel and the base system are those of the target OpenBSD release. The binary patch tool of the target release lists the patches of that release and installs them. All official packages and kulea packages are at the versions of the target release, and the configuration changes of the kulea OS release are applied. The Update Manager reports completion. The cases of AT-DSK pass, and the test files are intact.
- **Method:** T, D

#### AT-UPD-12 Resumable upgrade

- **Objective:** An upgrade that is interrupted after the base system upgrade continues from the interrupted step.
- **Requirements:** FR-UPD-013, NFR-REL-001
- **Environment:** E-VM with E-NET
- **Procedure:** For each interruption point of workflow WF-06 that follows the base system upgrade, the test rig ends the guest without shutdown at that point. Start the system. Start the Update Manager where the specification of the workflow requires it.
- **Expected result:** In every run the upgrade continues from the interrupted step and completes without manual repair. The model-checking record of workflow WF-06 reports no reachable state without a transition toward completion or toward a documented recovery procedure.
- **Method:** T, M

#### AT-UPD-13 Configuration merge after an upgrade

- **Objective:** After an upgrade, configuration files that could not be merged automatically are merged when kulea OS manages them and listed otherwise.
- **Requirements:** FR-UPD-014
- **Environment:** E-VM with E-NET
- **Procedure:** Before the upgrade, the verifier changes one file that kulea OS manages and one base configuration file that kulea OS does not manage. The target release changes both files. Perform the upgrade.
- **Expected result:** The managed file is merged automatically. The other file is listed for the administrator together with the documented merge procedure, and its content is not replaced.
- **Method:** T

#### AT-UPD-14 No skipped releases

- **Objective:** An upgrade is offered only to the release that immediately follows the installed baseline.
- **Requirements:** FR-UPD-015
- **Environment:** E-VM with E-NET, with a starting installation that is two releases behind
- **Procedure:** Request a check. Perform the offered upgrade. Request a check again.
- **Expected result:** The first offer targets the release that follows the installed one, although a later release is on the test mirror. After the first upgrade is completed, an upgrade to the next release is offered.
- **Method:** T

#### AT-UPD-15 End of maintenance notice

- **Objective:** The Update Manager states the end of maintenance of the installed release, together with the available upgrade.
- **Requirements:** FR-UPD-016
- **Environment:** E-VM with E-NET
- **Procedure:** Publish a test release descriptor that marks the installed series as past its maintenance and names the following series. Request a check.
- **Expected result:** The main view of the Update Manager shows the statement together with the available upgrade, and a notification with the same statement is raised.
- **Method:** T

#### AT-UPD-16 Failure isolation in routine updates

- **Objective:** A failure of one item leaves the system consistent, and the report distinguishes installed from pending items.
- **Requirements:** FR-UPD-017
- **Environment:** E-VM with E-NET and several pending packages
- **Procedure:** Start the installation of the updates. The test rig disconnects the network during the package phase. Read the report. Connect the network and run the update again.
- **Expected result:** The report names the items that were installed and those that were not. The verifier finds that `pkg_check(8)` reports a consistent package database and that the installed patches and packages, as `syspatch -l` and `pkg_info(1)` list them, are the items that the report names as installed. The second run completes the update.
- **Method:** T

#### AT-UPD-17 Reverting a base patch

- **Objective:** An administrator reverts the most recently installed base patch with the binary patch tool of the baseline release. The requirement has priority P2.
- **Requirements:** FR-UPD-018
- **Environment:** E-VM with E-NET
- **Procedure:** The test rig records the checksums of the files that the last pending patch replaces. Install the patch. Revert it in the Update Manager, authenticate, and confirm. Request a check.
- **Expected result:** The check lists the patch as available again. The checksums of the files equal the recorded values.
- **Method:** T

#### AT-UPD-18 Update functions that are not scheduled

- **Objective:** The release does not present the automatic installation of updates as available. The requirement has priority P3.
- **Requirements:** FR-UPD-019
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect the Update Manager, Settings, the user guide, and the release notes.
- **Expected result:** No interface of a kulea OS component offers the function, and the documentation does not describe it as available. When the function is scheduled for a release, its requirement record is completed and a case that verifies it replaces this inspection.
- **Method:** I

### 4.9 AT-SEC: Security configuration (UC-08)

#### AT-SEC-01 Security overview

- **Objective:** One view shows the state of disk encryption, updates and the scheduled update check, the host firewall, the remote login service, audio capture, video capture, automatic sign-in, and the idle screen lock of the signed-in user, each read from the system when the view is opened.
- **Requirements:** FR-SEC-001
- **Environment:** E-VM with E-NET, on an installation with and on one without disk encryption
- **Procedure:** Open the Security overview. The verifier changes each state outside Settings: a pending patch on the test mirror, the packet filter disabled with `pfctl(8)`, the secure shell daemon enabled and started with `rcctl(8)`, the two recording controls set with `sysctl(8)`, the switch file of the scheduled update check, the entry for automatic sign-in in the configuration of the display manager, and the idle lock setting of the test account, the last three by the means that [KOS-ARC-08](../architecture/configuration.md), section 7.1, names as their source. Reopen the view after each change.
- **Expected result:** The view shows the state of every item of the requirement. After each change the reopened view shows the changed state. The two installations show the two states of disk encryption.
- **Method:** T

#### AT-SEC-02 Change the disk passphrase

- **Objective:** An administrator changes the passphrase of the encrypted system disk after entering the current passphrase.
- **Requirements:** FR-SEC-002
- **Environment:** E-VM, E-REF
- **Procedure:** In Settings, enter a wrong current passphrase and a new passphrase. Restart and enter the old passphrase. In Settings, enter the correct current passphrase and a new passphrase of 7 characters, then one with a character outside the set which VT-005 records for the passphrase prompt of the boot loader. Then enter the correct current passphrase and a valid new passphrase, authenticate, and confirm. Restart, enter the old passphrase, then the new one.
- **Expected result:** After the wrong current passphrase the volume is unchanged, and the system starts with the old passphrase. The two new passphrases that violate the rules of FR-INS-008 are rejected before any change. After the change the system does not start with the old passphrase and starts with the new one.
- **Method:** T

#### AT-SEC-03 Screen lock delay

- **Objective:** A user sets the idle period after which the screen locks, within the limits of NFR-SEC-009.
- **Requirements:** FR-SEC-003
- **Environment:** E-VM
- **Procedure:** As a standard user, read the preselected period. Set the period to 1 minute, to 10 minutes, and to 60 minutes, and give no input after each setting. Attempt to enter a value below 1 minute and a value above 60 minutes.
- **Expected result:** The preselected period is 10 minutes. The screen locks after each configured period. Settings accepts no value outside the range from 1 minute to 60 minutes. No administrator authentication is requested.
- **Method:** T

#### AT-SEC-04 Audio and video capture

- **Objective:** Audio capture and video capture are disabled after a default installation and are enabled and disabled by an administrator with the system controls of the baseline release.
- **Requirements:** FR-SEC-004, NFR-PRV-003
- **Environment:** E-VM for the controls, E-REF with a microphone and a camera for the capture
- **Procedure:** After a default installation, the verifier reads both controls. Open the capture test page in the default browser and record audio and video. In Settings, enable audio capture, authenticate, and confirm. Record again. Enable video capture in the same way and record again. Restart and read both controls. Open the Security overview. Disable both.
- **Expected result:** After the default installation both controls return 0, the audio recording contains silence, and the video recording contains no image. After each change in Settings the corresponding control returns 1, keeps this value across the restart, and the corresponding capture works in the default browser. The Security overview shows the state of both. After disabling, both controls return 0.
- **Method:** T, D

#### AT-SEC-05 Remote login service

- **Objective:** An administrator enables and disables the secure shell daemon, with a statement of the consequence and with the firewall rule adjusted together with the service.
- **Requirements:** FR-SEC-005
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** In Settings, start to enable remote login and read the statement. Authenticate and confirm. Connect to the service from the second host. Disable remote login. Scan TCP port 22 from the second host. Then the verifier adds a rule to `/etc/pf.conf`, loads it, and records the checksum of the file. Enable and disable remote login again.
- **Expected result:** Before the confirmation Settings states that the computer will accept connections from the network. After enabling, the daemon accepts the connection from the second host. After disabling, no process listens on the port, the scan finds it closed, and the loaded ruleset equals the default ruleset. With the custom ruleset, the service state changes both times, the checksum of the file stays the same, and Settings states both times that the ruleset is custom and was not changed.
- **Method:** T

#### AT-SEC-06 Firewall state

- **Objective:** The packet filter is enabled with the default ruleset, and Settings shows whether it is enabled and whether the loaded ruleset is the default one.
- **Requirements:** FR-SEC-006
- **Environment:** E-VM
- **Procedure:** After a default installation, open the firewall view. The verifier adds a rule with `pfctl(8)`. Reopen the view. The verifier disables the packet filter. Reopen the view. Restore the default ruleset in Settings and authenticate.
- **Expected result:** The first view reports the packet filter as enabled with the default ruleset. After the added rule the view reports that the ruleset differs. After disabling it reports the packet filter as disabled. After the restoration it reports enabled and default, and `pfctl -s rules` shows the ruleset of [KOS-ARC-07](../architecture/network-services.md), section 5.
- **Method:** T

#### AT-SEC-07 Confirmation of changes that reduce protection

- **Objective:** A change that reduces protection states its effect and requires a confirmation.
- **Requirements:** FR-SEC-007
- **Environment:** E-VM, E-REC
- **Procedure:** In Settings, start each of the following changes: turning off the firewall, enabling remote login, enabling audio capture, enabling video capture, turning off the idle screen lock, and turning off the scheduled update check. At the confirmation, press the Enter key ten times. Then confirm. Inspect the specification of Settings for the statement of each change.
- **Expected result:** Each change shows a statement of its effect and requires a confirmation. Where the operation catalog requires the authentication of an administrator, the confirmation is requested separately from it. The Enter key alone applies no change. The specification contains the statement for each change.
- **Method:** T, I

#### AT-SEC-08 Record of security-relevant changes

- **Objective:** The Privileged Helper records every operation in the system log and records no secret.
- **Requirements:** FR-SEC-008, NFR-REL-008
- **Environment:** E-VM
- **Procedure:** Execute the test suite of the Privileged Helper, which requests every operation of the operation catalog ([KOS-SEC-03](../security/privilege-trust.md), section 4), each once with success and once with a refusal, with marker secrets as passwords and passphrases. The verifier reads the system log at a text console with `less(1)`.
- **Expected result:** For every request the system log contains a record under the documented program name with the time, the requesting account, the operation, and the result. A search of the log files for the marker secrets finds none.
- **Method:** T

### 4.10 AT-FIL: File management (UC-09)

#### AT-FIL-01 File operations and trash

- **Objective:** A user browses, creates, renames, copies, moves, and deletes files and folders, and restores a deleted item from the trash.
- **Requirements:** FR-FIL-001
- **Environment:** E-VM, E-REF
- **Procedure:** As a standard user, in the home directory, create a folder and a file in the file manager. Rename, copy, and move the file. Delete it. Open the trash and restore it.
- **Expected result:** Each operation succeeds. The deleted file is in the trash and, after the restoration, at its former location with unchanged content.
- **Method:** T

#### AT-FIL-02 Attach and detach removable storage

- **Objective:** The local session user attaches removable storage, uses it, and detaches it so that all data are written, without administrator authentication.
- **Requirements:** FR-FIL-002
- **Environment:** E-REF, and E-VM with a virtual USB storage device
- **Procedure:** As a standard user in the graphical session on the console, attach the FAT drive of the removable storage set. Copy the reference data file to it in the file manager. Detach the drive in the desktop and wait for the indication that it can be removed. Remove it and compute the checksum of the file on the second host.
- **Expected result:** No prompt for an administrator password appears. The drive is accessible in the file manager after it is attached. The indication appears after the detach request. The checksum equals the recorded checksum of the reference data file.
- **Method:** T, D

#### AT-FIL-03 Mount restrictions for removable storage

- **Objective:** Device files and set-user-ID programs on removable storage take no effect.
- **Requirements:** FR-FIL-003
- **Environment:** E-VM
- **Procedure:** Attach the drive that holds a set-user-ID program owned by root and a device file. As a standard user, run the program, which prints its effective user ID, and open the device file.
- **Expected result:** The program prints the user ID of the standard user. The device file cannot be opened as a device. The verifier finds the mount options `nodev` and `nosuid` on the mounted filesystem.
- **Method:** T

#### AT-FIL-04 Supported filesystems on removable storage

- **Objective:** FAT filesystems are read and written, and the documented support of every other filesystem type matches the behavior.
- **Requirements:** FR-FIL-004
- **Environment:** E-VM, E-REF, E-REC
- **Procedure:** Execute the removable storage tests, which attach a drive, read a file, write a file, detach, and read back on the second host, with the FAT drive and with the drive for each row of the filesystem table. Compare each result with the row of the table in the user guide.
- **Expected result:** Reading and writing pass for FAT. The user guide contains the filesystem table of the release. For each row, the observed behavior equals the documented support: reading, reading and writing, or none.
- **Method:** T, I

#### AT-FIL-05 Unsupported or read-only storage

- **Objective:** Storage that cannot be mounted is reported as not readable, and a filesystem that is mounted read-only is identified as such.
- **Requirements:** FR-FIL-005
- **Environment:** E-VM
- **Procedure:** Attach the drive with a filesystem that cannot be mounted. Attach the drive that is mounted read-only and attempt to create a file on it in the file manager.
- **Expected result:** For the first drive the desktop reports that the storage is not readable. The second drive is marked as read-only in the file manager, and the attempt produces a message which states that the storage cannot be written.
- **Method:** T

#### AT-FIL-06 Archives

- **Objective:** The default archive manager creates and extracts ZIP archives and compressed tar archives.
- **Requirements:** FR-FIL-006
- **Environment:** E-VM
- **Procedure:** Create an archive of each type from the directory tree of the archive set. Extract both archives into empty folders. Extract the reference archives of both types.
- **Expected result:** Each extracted tree equals the source tree in names and content. The checksums of the files extracted from the reference archives equal the lists of the archive set.
- **Method:** T

#### AT-FIL-07 File functions that are not scheduled

- **Objective:** The release does not present access to remote file shares as available. The requirement has priority P3.
- **Requirements:** FR-FIL-007
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect the default configuration of the file manager, the user guide, and the release notes.
- **Expected result:** The project documentation does not describe the function as available, and the default configuration of the file manager adds no entry for remote shares. When the function is scheduled for a release, its requirement record is completed and a case that verifies it replaces this inspection.
- **Method:** I

### 4.11 AT-BKP: Backup and recovery (UC-10)

The cases use the test home directory of section 3.4 and a removable storage device as the backup storage.

#### AT-BKP-01 Backup of user data

- **Objective:** Backup copies the files of the home directory of the signed-in user, except the documented exclusions, to the selected removable storage.
- **Requirements:** FR-BKP-001
- **Environment:** E-VM, E-REF
- **Procedure:** Sign in with the account that owns the test home directory. Open Backup, select the removable storage, set a backup passphrase, and run the backup. Restore the backup into the empty home directory of a second account (AT-BKP-05). The test rig compares the restored tree with the source.
- **Expected result:** Backup reports completion. Every file that no exclusion covers is present in the restored tree with identical content.
- **Method:** T

#### AT-BKP-02 Encrypted backups

- **Objective:** A backup cannot be read without its passphrase, and the user is told so, and told what stays readable, when the passphrase is set.
- **Requirements:** FR-BKP-002
- **Environment:** E-VM, E-REC
- **Procedure:** Set the backup passphrase and read the two statements on that screen. After the backup of AT-BKP-01, the test rig searches the raw content of the backup storage for the file names and for marker contents of the test home directory. Attempt a restore with a wrong passphrase. Inspect the specification of the backup format and the written analysis of what the storage reveals without the passphrase.
- **Expected result:** The screen states that the backup cannot be read without the passphrase, and names the information that stays readable for a holder of the storage. The search finds no file name and no marker content. The wrong passphrase gives no access to the backup. The specification states how the key is derived from the passphrase, and the analysis names the information that remains visible on the storage. Every item of the analysis is named on the screen.
- **Method:** T, I, A

#### AT-BKP-03 Verified completion

- **Objective:** Backup reports completion only after it has verified the written backup, and it reports the date and the size.
- **Requirements:** FR-BKP-003
- **Environment:** E-VM, with a virtual storage device on which the test rig corrupts one written block
- **Procedure:** Run a backup to the faulty device. Run a backup to an intact device.
- **Expected result:** On the faulty device Backup reports a verification failure and does not report completion. On the intact device it reports completion with the date and the size of the backup.
- **Method:** T

#### AT-BKP-04 Previous backup preserved on interruption

- **Objective:** An interrupted run leaves the most recent completed backup restorable and is not presented as a completed backup.
- **Requirements:** FR-BKP-004
- **Environment:** E-VM
- **Procedure:** Complete a first run. Change files in the test home directory. For each interruption point of workflow WF-09, start a second run and let the test rig remove the storage, and in a further run end the guest without shutdown, at that point. Open the list of backups. Restore.
- **Expected result:** After every interruption the list shows only the first run as complete, and the restore returns the complete data of the first run. The model-checking record of workflow WF-09 reports that the most recent completed backup is restorable in every reachable state of the stated configuration.
- **Method:** T, M

#### AT-BKP-05 Restore

- **Objective:** Backup restores a complete backup or a selection after the passphrase is entered, and asks before it overwrites a file.
- **Requirements:** FR-BKP-005
- **Environment:** E-VM, E-REF
- **Procedure:** Enter the backup passphrase and restore the complete backup into an empty home directory. Restore one folder and one file into a second empty home directory. Restore a file over an existing file with different content, once answering that the file is kept and once that it is replaced.
- **Expected result:** The complete restore reproduces the files of the backup with identical content. The selective restore reproduces the selection and nothing else. The conflict produces a question that names the file, and each answer has the stated effect.
- **Method:** T

#### AT-BKP-06 Restore without kulea OS tools

- **Objective:** A backup is restored on an OpenBSD system of the baseline release with official packages only, by the documented procedure.
- **Requirements:** FR-BKP-006
- **Environment:** E-OBSD with the official packages that the documented procedure names
- **Procedure:** Follow the procedure of the user guide with the backup storage of AT-BKP-01.
- **Expected result:** The test data are restored with identical content. No kulea package is installed on the system.
- **Method:** T

#### AT-BKP-07 Documented exclusions

- **Objective:** The exclusions are a fixed list that is limited to caches, temporary files, and trash, and the list shown, the list documented, and the behavior agree.
- **Requirements:** FR-BKP-007
- **Environment:** E-VM, E-REC
- **Procedure:** Read the exclusion list in the interface of Backup and in the user guide. Determine the paths that the backup of AT-BKP-01 skipped by comparing the restored tree with the source, which contains one file in every excluded location.
- **Expected result:** The three lists are identical. Every entry is a cache location, a location of temporary files, or the trash. The interface offers no control that changes the list.
- **Method:** T, I

#### AT-BKP-08 Recovery from the installation media

- **Objective:** The installation media provide a recovery workflow that repeats an interrupted base system upgrade, reinstalls the system, and gives an administrator a shell of the baseline installer environment.
- **Requirements:** FR-BKP-008
- **Environment:** E-VM with E-NET for the interrupted upgrade, E-REF for the reachability of the three functions
- **Procedure:** On the virtual reference machine, the test rig ends the guest without shutdown during the base phase of a release upgrade. Start from the installation media, select the recovery workflow, and repeat the upgrade. On every machine, open the reinstallation path up to its confirmation, cancel, and open the shell.
- **Expected result:** The recovery workflow completes the upgrade, and the system starts with the target release. The reinstallation path and the shell are reachable from the recovery workflow.
- **Method:** T

#### AT-BKP-09 Backup age reminder

- **Objective:** Backup notifies the user when the last completed backup is older than the period that the user set. The requirement has priority P2.
- **Requirements:** FR-BKP-009
- **Environment:** E-VM
- **Procedure:** Set the period to one day and complete a backup. Leave the system running for two days with the user signed in.
- **Expected result:** The notification appears after the backup is older than one day and names the date of the last completed backup.
- **Method:** T

#### AT-BKP-10 Recovery functions that are not scheduled

- **Objective:** The release does not present a reinstallation that keeps the home filesystem as available. The requirement has priority P3.
- **Requirements:** FR-BKP-010
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect the Installer, the recovery workflow, the user guide, and the release notes.
- **Expected result:** No interface offers the function. The user guide states that a reinstallation erases the disk and that user data are restored from a backup. When the function is scheduled for a release, its requirement record is completed and a case that verifies it replaces this inspection.
- **Method:** I

### 4.12 AT-TRB: Troubleshooting (UC-11)

#### AT-TRB-01 Hardware and system report

- **Objective:** The Hardware Report tool generates a text report with the specified content.
- **Requirements:** FR-TRB-001, HW-017
- **Environment:** E-REF, E-VM (unknown devices)
- **Procedure:** Generate the report with the Hardware Report tool. At the same time the verifier saves the output of the commands of the base system that the specification of the tool names for each section.
- **Expected result:** The report contains the kernel message buffer, the attached devices with their drivers, the devices without a driver, the firmware status, the installed release with its patch level, and the graphics driver in use. The content of each section matches the saved command output, apart from the redaction of AT-TRB-02. On the virtual reference machine, each device that the kernel reports as not configured is listed with its bus identifiers.
- **Method:** T

#### AT-TRB-02 Review and redaction of the report

- **Objective:** The report contains no identifier by default, is displayed before it is saved, is written only where the user chooses, and is not transmitted.
- **Requirements:** FR-TRB-002, NFR-PRV-004
- **Environment:** E-VM with the seeded identifiers, E-REC
- **Procedure:** Generate the report in the default mode, review it on the screen, and save it to a chosen location. Generate it again and select two identifier classes in the review step. The test rig captures the traffic of the system and traces the system calls of the tool during both runs. Inspect the record of the property-based tests of the redaction function and the specification of the tool.
- **Expected result:** The report is displayed before it is saved, and it is written only to the chosen location. In the default mode it contains none of the seeded hardware addresses, serial numbers, computer names, account names, and wireless network names, no seeded secret, and no file content from a home directory. In the second run it contains exactly the selected identifier classes. The capture and the trace show no network connection of the tool. The record of the property-based tests reports no generated input in which a seeded identifier remains after redaction. The specification contains no function that transmits a report.
- **Method:** T, R, I

#### AT-TRB-03 Status of the last update and the last backup

- **Objective:** The Update Manager and Backup each show the date and the result of their last run.
- **Requirements:** FR-TRB-003
- **Environment:** E-VM with E-NET
- **Procedure:** Produce a failed run and then a successful run of the Update Manager, and read its status after each. Do the same with Backup.
- **Expected result:** After each run the status shows the date and the result of that run.
- **Method:** T

#### AT-TRB-04 Report without a graphical session

- **Objective:** The Hardware Report tool is usable from a text console with the same report content.
- **Requirements:** FR-TRB-004
- **Environment:** E-VM, E-REF
- **Procedure:** This case uses a text console, because its subject is a command-line function. Reach a text console by the documented procedure and sign in. Run the documented command of the Hardware Report tool so that it writes the report to a file.
- **Expected result:** The tool writes a report whose sections are those of the report of AT-TRB-01.
- **Method:** T

#### AT-TRB-05 Problem reporting guidance

- **Objective:** The built-in documentation states where problems are reported.
- **Requirements:** FR-TRB-005
- **Environment:** E-REC
- **Procedure:** Inspect the built-in documentation.
- **Expected result:** The documentation states where problems in kulea OS components are reported, and how problems in the baseline release and in packaged software are reported to their own projects.
- **Method:** I

### 4.13 AT-DOC: Documentation (UC-11)

#### AT-DOC-01 Built-in user guide

- **Objective:** The user guide is readable without network access, covers every use case, and is reachable from the application menu and from the Setup Assistant.
- **Requirements:** FR-DOC-001
- **Environment:** E-VM, E-REF, E-REC
- **Procedure:** With the network disconnected, open the guide from the application menu and from the Setup Assistant. Compare its chapters with the use cases UC-01 to UC-11.
- **Expected result:** The guide opens from both places. It contains a chapter for each use case.
- **Method:** T, I

#### AT-DOC-02 Mechanism disclosed for each tool

- **Objective:** The documentation of each kulea OS tool names the commands of the base system that the tool runs and the files that it reads and writes.
- **Requirements:** FR-DOC-002
- **Environment:** E-REC
- **Procedure:** For each operation of the operation catalog, compare the commands and files that the documentation names with the specification of the operation and with the trace that the test suite of the Privileged Helper recorded for it.
- **Expected result:** The documentation names commands and files for every operation, and they are those of the specification and of the trace.
- **Method:** I

#### AT-DOC-03 Release notes

- **Objective:** The release is published with release notes that have the required content and are readable before and after an upgrade.
- **Requirements:** FR-DOC-003
- **Environment:** E-REC, and E-VM with E-NET during the release upgrade of AT-UPD-11
- **Procedure:** Inspect the release notes of the release candidate. Open the release notes from the upgrade offer of the Update Manager before the upgrade, and from the built-in documentation after it.
- **Expected result:** The release notes state the baseline release, the changes in behavior, the known limitations, and the upgrade procedure. They open in both places.
- **Method:** I, T

#### AT-DOC-04 Stated limitations and qualified hardware

- **Objective:** The user guide contains the limitations of the release, the filesystem support table, and the qualified hardware list or a reference to it, and the published list has the required content.
- **Requirements:** FR-DOC-004, HW-016, HW-013
- **Environment:** E-REC
- **Procedure:** Inspect the user guide. Compare the limitations with the release notes and the defect list, the filesystem table with the results of AT-FIL-04, and the qualified hardware list with the qualification records of the release series.
- **Expected result:** The three items are present and agree with the records. The qualified hardware list states for every model its identification, its tier, its limitations, the date of its qualification record, and the baseline release. Every entry of Tier 1 and Tier 2 refers to a qualification record of the current release series. Each entry repeats the functions that the model offers and that the baseline release does not provide, as item Q-LIMITS recorded them.
- **Method:** I

#### AT-DOC-05 Manual pages

- **Objective:** Every command and every configuration file that a kulea package installs has a manual page.
- **Requirements:** FR-DOC-005
- **Environment:** E-VM, E-REC
- **Procedure:** From the packing lists of the kulea packages, list every executable and every configuration file. The verifier runs `man -w` for each. Inspect each page that was found.
- **Expected result:** A page is found for every entry. Each page describes the command or the file that it names.
- **Method:** T, I

#### AT-DOC-06 Text console access

- **Objective:** The user guide describes how to reach a text console and which commands perform the update, report, and recovery functions.
- **Requirements:** FR-DOC-006
- **Environment:** E-REF, E-REC
- **Procedure:** Follow the procedure of the user guide to reach a text console from the sign-in screen. Sign in as an administrator and run each command that the guide lists for the three functions.
- **Expected result:** The procedure reaches a text console on every reference machine. Each listed command works as the guide describes.
- **Method:** T, I

## 5. Non-functional, accessibility, and localization verification items

The items of this section verify the requirements of [KOS-REQ-02](non-functional.md) and [KOS-REQ-04](accessibility-localization.md), and HW-015. A requirement of KOS-REQ-02 whose criterion is evaluated completely by a case of section 4 is traced to that case in section 6 and has no item here. Several items are the conformance suites and test classes that [KOS-SEC-05](../security/verification-testing.md), sections 5 and 6, define. For these the item states the objective and the condition of a pass, and KOS-SEC-05 defines the content of the suite.

### 5.1 Security

#### AT-NFR-01 Socket inventory and port scan

- **Objective:** A system in the default configuration offers no network service on an address other than a loopback address.
- **Requirements:** NFR-SEC-001
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** On a newly installed system with a user signed in, the verifier lists the open sockets of both address families with `netstat -ln`. The second host, on the same network segment, scans all TCP ports and the UDP ports that the test procedure lists, over IPv4 and IPv6. Compare the socket list with the socket inventory of [KOS-ARC-07](../architecture/network-services.md), section 3.
- **Expected result:** The list of open sockets equals the socket inventory. The inventory contains only loopback listeners and client sockets. The scan finds no open port.
- **Method:** T, I

#### AT-NFR-02 Default packet filter ruleset

- **Objective:** The default ruleset blocks every inbound packet that does not belong to a connection which the system initiated, with the listed exceptions for address configuration.
- **Requirements:** NFR-SEC-002
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** On a newly installed system, the verifier reads the loaded ruleset with `pfctl -s rules` and the running state with `pfctl -s info`, and starts a listener on a test port. The second host connects to the port over IPv4 and IPv6. An administrator turns the firewall off in Settings, and the second host connects again. Restore the default state. Compare the loaded ruleset with the ruleset of KOS-ARC-07, section 5.
- **Expected result:** The packet filter is enabled, and the loaded ruleset equals the published ruleset. The listener is unreachable from the second host until the firewall state is changed through Settings, and reachable afterward. The address configuration of AT-NET-01 works with the default ruleset.
- **Method:** T, I

#### AT-NFR-03 Remote login remains disabled

- **Objective:** The secure shell daemon stays disabled until an administrator enables it.
- **Requirements:** NFR-SEC-003
- **Environment:** E-VM with E-NET, E-REC
- **Procedure:** The verifier reads the state of the service on a newly installed system, after the installation of routine updates, and after the release upgrade of AT-UPD-11. Inspect the default configuration and the scripts of the kulea packages.
- **Expected result:** In each of the three states `rcctl get sshd status` reports the service as disabled, and no `sshd` process runs. The inspection finds no part of the distribution layer that enables the service, other than the operation that an administrator requests in Settings.
- **Method:** T, I

#### AT-NFR-04 Verification of installed software

- **Objective:** Every file set, package, firmware file, base patch, and system database archive is verified before any part of it is installed or executed, and no kulea OS component offers a way to disable the verification.
- **Requirements:** NFR-SEC-004
- **Environment:** E-VM with E-NET in the altered state, E-REC
- **Procedure:** Collect the results of AT-INS-12 for file sets, of AT-INS-13 and AT-SWM-04 for packages, and of AT-UPD-04 for base patches, system database archives, packages, and firmware files. Start an installation from a copy of the installation image in which the site set is altered by one byte. In addition, request a release upgrade while the test mirror serves a file set of the target release that is altered by one bit, then a checksum list signed with the foreign key, then an unsigned checksum list. Inspect every interface, every option, and every configuration key of the kulea OS components, and the request grammar of the Privileged Helper.
- **Expected result:** For each of the five artifact classes, the altered artifact, the artifact signed with a key outside the trust anchors, and the unsigned artifact are rejected before any part is installed. The installation from the image with the altered site set stops before the installation script runs. The base system upgrade does not start in any of the three runs. The inspection finds no interface element, option, or configuration key that bypasses the verification.
- **Method:** T, I

#### AT-NFR-05 Privileged processes

- **Objective:** Code authored by the project runs as root only in the places that KOS-SEC-03, section 8, lists, and no process of a kulea OS component with a graphical interface runs as root.
- **Requirements:** NFR-SEC-005
- **Environment:** E-VM, E-REC
- **Procedure:** During the execution of every group of section 4, the test harness records the process table with the effective user ID of each process, at fixed intervals and at every privileged operation, and determines the processes that are connected to the display server. Inspect the packing lists and the scripts of the kulea packages.
- **Expected result:** No process of a project-authored program has the effective user ID 0, other than the programs and scripts that [KOS-SEC-03](../security/privilege-trust.md), section 8, lists. No process of a kulea OS component that is connected to the display server has the effective user ID 0. The display manager of the base system is outside this result. The kulea packages install no file with the set-user-ID or the set-group-ID bit.
- **Method:** T, I

#### AT-NFR-06 Self-restriction of privileged and background programs

- **Objective:** The Privileged Helper and the components without a graphical interface restrict themselves with `pledge(2)` and `unveil(2)`, and the graphical components restrict their filesystem view, before they read external input.
- **Requirements:** NFR-SEC-006
- **Environment:** E-VM, E-REC
- **Procedure:** For each component, compare the promises and the unveiled paths in the source code with those in its specification, and inspect the order of the restriction and the first read of a request, a user file, or network data. Execute the regression test of each component, in which a test build attempts an operation outside the recorded set. During the groups of section 4, the test harness records the pledge state of the processes of the components.
- **Expected result:** The promises and paths in the source code equal those of the specification, and the restriction precedes the first read. In each regression test the operation ends or fails the process as the specification states. The groups of section 4 pass with the restrictions in effect, and the recorded pledge state of each process of the Privileged Helper and of each background component equals its specification.
- **Method:** T, I

#### AT-NFR-07 Search for secrets

- **Objective:** No password, passphrase, or network key is written to a log, an argument list, an environment, a temporary file, or persistent storage other than the destination that the baseline release defines.
- **Requirements:** NFR-SEC-007
- **Environment:** E-VM, E-REC
- **Procedure:** Execute every case of section 4 that handles a secret with marker secrets. The test rig traces the argument vectors and the environments of the processes that the kulea OS components start, and keeps all logs. After each case, search the logs, the trace output, and every filesystem and swap area of the test disk for the markers. Compare the destinations found with [KOS-SEC-02](../security/security-architecture.md), section 6. The case AT-NET-08 performs the search for the wireless passphrase on a reference machine.
- **Expected result:** Each marker is found only in the destinations that KOS-SEC-02, section 6, lists for that secret, and in the exposures that the same section lists by name for tools of the baseline release. Every secret that a component handles has an entry in that list.
- **Method:** T, I

#### AT-NFR-08 Screen lock on every suspend path and after the idle period

- **Objective:** A graphical session locks before the system suspends or hibernates and after the idle period, and it unlocks only with the password of the session user.
- **Requirements:** NFR-SEC-009
- **Environment:** E-REF
- **Procedure:** On each reference machine, suspend by closing the lid, from the session menu, with the power button, and with `zzz(8)` in a terminal, and resume after each. For the power button, the verifier first sets `machdep.pwraction` to 2, because the kernel default for the button is a shutdown ([S-MAN-ACPIBTN]). On a machine that is qualified for hibernation, repeat with the hibernation paths. Set the idle period to 10 minutes, to 1 minute, and to 60 minutes, and give no input.
- **Expected result:** After every resume the session is locked, and the screen shows no content of the session before the password is entered. A wrong password does not unlock. The session locks after the idle period at each of the three settings.
- **Method:** T

#### AT-NFR-09 Protection inventory

- **Objective:** The default configuration and the kulea OS components do not disable or weaken a protection that the baseline release enables by default.
- **Requirements:** NFR-SEC-010
- **Environment:** E-VM, E-OBSD, E-REC
- **Procedure:** The protection inventory test reads, on a newly installed kulea OS system and on the reference installation of the baseline release at the same patch level, the mount options of every filesystem, the system control values of the inventory, the state of the relinking of kernel and libraries at startup, and the unveil files of the default browser. Compare the two systems. Inspect each difference against the deviation register ([KOS-ARC-02](../architecture/openbsd-integration.md), section 6).
- **Expected result:** The test reports no difference other than entries of the deviation register. No entry of the register removes the `nodev` or `nosuid` option, widens the scope of `wxallowed`, lowers the security level, turns off relinking or swap encryption, or changes the default value of `hw.blockcpu`.
- **Method:** T, I

#### AT-NFR-10 Authentication for administrative operations

- **Objective:** Every operation of class C requires the authentication of an administrator for that request, every operation of class B requires it for the request or within the authorization period of 5 minutes, and no default rule lets an interactive user execute arbitrary commands as root without authentication.
- **Requirements:** NFR-SEC-011
- **Environment:** E-VM, E-REC
- **Procedure:** For each class B and class C operation of the operation catalog ([KOS-SEC-03](../security/privilege-trust.md), section 4), send the request without authentication, with a wrong password, and from the console session of an account that is not an administrator. Authenticate for one class B operation and then send a class C request without authentication, a class B request after 4 minutes, a class B request after 6 minutes, a class B request after a suspend and resume, and a class B request from a new session of the same administrator. Inspect `doas.conf(5)` and every authorization rule that a default installation contains.
- **Expected result:** Every request of the first group is refused, is recorded in the system log, and changes nothing. Of the second group, only the class B request after 4 minutes is performed without a new authentication. The inspection finds no rule that lets an interactive user execute arbitrary commands as root without authentication.
- **Method:** T, I

#### AT-NFR-11 Validation at the privilege boundary

- **Objective:** The Privileged Helper accepts only requests that conform to its published request grammar and passes no part of a request to a command interpreter.
- **Requirements:** NFR-SEC-012
- **Environment:** E-VM, E-REC
- **Procedure:** Send the non-conforming requests of the test suite to the running helper. Read the records of the property-based tests and of the fuzzing campaign of the request parser, and the record of its bounded verification harness. Inspect the source code of the helper for every start of a program.
- **Expected result:** The running helper rejects every non-conforming request, and the system log shows no privileged action for it. The records exist for the source revision of the release candidate. The record of the randomized tests states the number of executions and reports no accepted non-conforming input and no abnormal termination. The record of the bounded verification states the bounds and reports no failing assertion within them. The inspection finds no invocation of `sh`, `ksh`, or `system(3)` with request data.
- **Method:** T, R, B, I

#### AT-NFR-12 Signing keys and trust anchors

- **Objective:** The signing keys of a release series are generated and used offline, belong to one series, and the public keys of the following series are distributed in the preceding release.
- **Requirements:** NFR-SEC-013
- **Environment:** E-REC, E-VM
- **Procedure:** Inspect the key ceremony record of the release series and the written analysis of the key procedure ([KOS-SEC-06](../security/supply-chain.md), section 4). Compare the public keys of the project in `/etc/signify` of a newly installed system with the public keys in the ceremony records of the current and of the following series, and with the keys of the preceding series.
- **Expected result:** The record shows generation and use on equipment without a network connection under the two-person procedure. The analysis states, for each step of the procedure, what prevents the use of a key by one person and the exposure of a key to a network, and it was reviewed for the series. The keys of two consecutive series differ. The installed system contains the public keys of the current and of the following series and no other key of the project, in particular no test key.
- **Method:** I, A

#### AT-NFR-13 Vulnerability contact and advisories

- **Objective:** The project publishes a contact for vulnerability reports and an advisory for every vulnerability corrected in a kulea OS component.
- **Requirements:** NFR-SEC-014
- **Environment:** E-REC
- **Procedure:** Inspect the project site and the user guide. For each security correction in the change history of the release, find the advisory.
- **Expected result:** The contact is published in both places. For each correction an advisory exists that states the affected releases, the corrected version, and the action required of the user.
- **Method:** I

#### AT-NFR-14 Control of unsafe code

- **Objective:** The components are written in the permitted languages, and every Rust `unsafe` block lies in a listed module and carries a justification.
- **Requirements:** NFR-SEC-015
- **Environment:** E-REC
- **Procedure:** Run the build check in which an `unsafe` block is added to a crate that the unsafe-code inventory does not list. Inspect the build configuration of every crate, every `unsafe` block of the listed modules, and the languages of the source tree against ADR-0006.
- **Expected result:** The build with the added block fails. The build configuration denies `unsafe` code in every crate that the inventory does not list. Every `unsafe` block of the listed modules carries a comment that states the conditions under which it is sound. Every source file is written in a language that ADR-0006 permits.
- **Method:** T, I

#### AT-NFR-15 Verification of the published installation image

- **Objective:** The installation image is published with a `signify(1)` signature of the media key and with its SHA-256 checksum, and a person outside the release work can verify it by the published instructions.
- **Requirements:** NFR-SEC-017
- **Environment:** E-REC, E-OBSD, and a computer with one other operating system that the published instructions name
- **Procedure:** A person who did not take part in building, signing, or publishing the release obtains the image, its signature, and its checksum from the publication location of the release candidate. This person follows the instructions of the download page and of the user guide on OpenBSD and on the other operating system, with no further help. The person repeats both verifications with a copy of the image in which one byte is altered. Inspect the signature against the public media key in the key ceremony record of the release series, and inspect the two instructions.
- **Expected result:** The published image passes the verification on both operating systems. The altered image fails the verification on both. The signature was made with the media key of the release series, and the published checksum equals the SHA-256 checksum of the image. Both instructions describe the verification as a step before the image is written to a storage device. The record names the person, their relation to the release, the two operating systems with their versions, and the results, and it is part of the release readiness record.
- **Method:** T, I

### 5.2 Privacy

#### AT-NFR-16 Network capture over 24 hours

- **Objective:** A system in the default configuration transmits no usage data, diagnostic data, or hardware information, and every connection that it opens without a user action is documented.
- **Requirements:** NFR-PRV-001, NFR-PRV-002
- **Environment:** E-VM and E-REF, with E-NET
- **Procedure:** Install the system, complete the Setup Assistant with the preselected values, connect the network, sign in, and give no input for 24 hours. The second host captures all traffic of the system with `tcpdump -w`, and the name server records the queries. Capture the traffic of every group of section 4 in the same way. Compare the destinations with the connection list of the user guide, and inspect the list.
- **Expected result:** The capture of the idle system contains only connections of the documented list, and the destinations observed in it equal the list. The captures of the groups contain only connections of the list and connections that the operator initiated. Each entry of the list states the destination, the purpose, the data carried, and the setting that controls the connection.
- **Method:** T, I

#### AT-NFR-17 No installation identifier

- **Objective:** No kulea OS component creates or transmits an identifier that is unique to the installation or to the user.
- **Requirements:** NFR-PRV-005
- **Environment:** E-VM with E-NET, E-REC
- **Procedure:** Install two systems separately from the same image. On each, request update checks against the test mirror and the test kulea repository, whose servers record the complete requests. Compare the requests of the two systems. Inspect the source code and the stored state of every component.
- **Expected result:** The requests of the two systems differ only in fields that the time, the network address, and the installed package versions determine. The inspection finds no generated or stored identifier in any component.
- **Method:** T, I

#### AT-NFR-18 Name resolution follows the connected network

- **Objective:** The default configuration uses the name servers of the connected network and directs name resolution to no resolver that the project selected.
- **Requirements:** NFR-PRV-006
- **Environment:** E-VM with E-NET, E-REC
- **Procedure:** Connect a newly installed system to the test network, which supplies a name server by DHCP. Request an update check, and open pages by name in the default browser. The second host captures the traffic, and the name server records the queries. The verifier reads `resolv.conf(5)`. Inspect the default configuration of the release.
- **Expected result:** Every name that the procedure requests appears in the query record of the name server of the test network. The capture contains no name query to another address. `resolv.conf(5)` contains no other name server. The default configuration names no resolver.
- **Method:** T, I

### 5.3 Reliability

#### AT-NFR-19 Fault injection for each workflow

- **Objective:** A workflow that is interrupted by loss of power leaves the system in its previous state or in a state from which the documented recovery procedure reaches a consistent state, without loss of user data outside the target of the workflow.
- **Requirements:** NFR-REL-001
- **Environment:** E-VM with E-NET, E-REC
- **Procedure:** For each workflow WF-01 to WF-10 of [KOS-SEC-04](../security/formal-methods.md), section 5, read the model-checking record. For each interruption point of the implemented workflow, the test rig ends the guest without shutdown at that step boundary. Perform the documented recovery procedure of the workflow and run its consistency check. The cases AT-INS-16, AT-SWM-06, AT-UPD-12, and AT-BKP-04 are the tests for WF-01, WF-04, WF-06, and WF-09. This item adds the tests for the other workflows.
- **Expected result:** For every workflow a model-checking record exists for the release candidate, states the configuration that was checked, and reports that the recovery invariant holds in every reachable state of that configuration. After every interruption and the recovery procedure, the system starts and passes the consistency check of the workflow, and the checksums of the test home directory are unchanged where the home directory is outside the target of the workflow.
- **Method:** M, T

#### AT-NFR-20 Atomic configuration changes

- **Objective:** A change of a system configuration file is validated and applied by replacement, and the previous content is restored when the new configuration cannot be activated.
- **Requirements:** NFR-REL-002
- **Environment:** E-VM, E-REC
- **Procedure:** For each configuration file of [KOS-ARC-08](../architecture/configuration.md), section 4, the test interrupts the write at each step: validation, writing of the new file, synchronization, and replacement. A second test supplies content that the consuming program rejects. Read the record of the property-based tests of the replacement function.
- **Expected result:** After every interruption the file has the old or the new content and is never partial. After the rejected content the previous content is restored, and the previous configuration is active. The record of the property-based tests exists for the release candidate and reports no violation.
- **Method:** T, R

#### AT-NFR-21 Startup independent of kulea OS services

- **Objective:** The system starts to the sign-in screen and a user starts a session when every daemon of the project is disabled or fails to start.
- **Requirements:** NFR-REL-003
- **Environment:** E-VM
- **Procedure:** The verifier disables each project-authored daemon in turn, then all of them, and restarts each time. In a further series the test rig replaces the program of each daemon by one that fails at start. After each restart sign in and start the file manager and the default browser.
- **Expected result:** In every run the system reaches the sign-in screen, the user signs in, and the desktop, the file manager, and the default browser start.
- **Method:** T

#### AT-NFR-22 Idempotent steps

- **Objective:** A step of the Setup Assistant, of the Update Manager, or of an installation script of a kulea package produces the same state when it is executed again.
- **Requirements:** NFR-REL-004
- **Environment:** E-VM, E-REC
- **Procedure:** For each step, the test records the state after one uninterrupted execution, executes the step a second time, and in a further run interrupts the step and repeats it. Read the record of the property-based tests of the step functions.
- **Expected result:** The state after the second execution, and the state after the interrupted and repeated execution, equal the recorded state. The record of the property-based tests exists for the release candidate and reports no violation.
- **Method:** T, R

#### AT-NFR-23 Space check before writing

- **Objective:** An operation does not start when the free space that it requires is not available.
- **Requirements:** NFR-REL-005
- **Environment:** E-VM with E-NET
- **Procedure:** For the installation of a package, a routine update, a release upgrade, and a backup, the verifier fills the affected filesystem until the free space is below the computed requirement. Request the operation.
- **Expected result:** Each operation is refused before any change, with a message that names the filesystem and the missing amount. The verifier finds the system and the backup storage unchanged.
- **Method:** T

#### AT-NFR-24 Success reported only after checking

- **Objective:** A component reports success only after it has read back the resulting state and found it equal to the intended state.
- **Requirements:** NFR-REL-006
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect the specification of each operation of the operation catalog for the state that is read back. For each operation, the test rig replaces the underlying tool on the system under test by a program that exits successfully without making the change. Request the operation.
- **Expected result:** The specification names the state for every operation. With the replaced tool, every operation is reported as failed.
- **Method:** T, I

#### AT-NFR-25 Error messages

- **Objective:** Every error that a component presents states what failed, the state of the system, what the user can do next, and where the detailed log is.
- **Requirements:** NFR-REL-007
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect every entry of the error catalog of each component. Collect every error that a component presents during the fault-injection tests of AT-NFR-19, AT-INS-15, and AT-UPD-04, and map it to the catalog.
- **Expected result:** Every entry contains the four elements. Every collected error maps to an entry. No error is presented as an untranslated internal message.
- **Method:** T, I

#### AT-NFR-26 Standard logging

- **Objective:** The components record their operations through `syslog(3)` under a documented program name, and the records are read without a kulea OS tool.
- **Requirements:** NFR-REL-008
- **Environment:** E-VM, E-REC
- **Procedure:** After the groups of section 4, the verifier reads the system log files at a text console with `less(1)`. Compare the program names of the records with the user guide.
- **Expected result:** Each privileged operation that the groups performed has a record in the system log files. The program names are those that the user guide documents, together with the log files in which the records are found.
- **Method:** T, I

### 5.4 Performance

#### AT-NFR-27 Minimum system resources

- **Objective:** The release publishes minimum sizes of disk and memory that were established by measurement and with which it installs and passes the acceptance tests.
- **Requirements:** NFR-PRF-001
- **Environment:** E-VM (minimum resources), E-REC
- **Procedure:** Read the measurement record that establishes the published minimums of the release. Install the release candidate on the virtual reference machine with exactly these sizes. Execute every case of section 4 that names E-VM in the standard variant.
- **Expected result:** The record contains the measurement procedure and the results for this release. The published minimum disk size does not exceed 32 GB, and the published minimum memory size does not exceed 4 GB. The installation completes, and the cases pass.
- **Method:** T

#### AT-NFR-28 Performance indicators and budgets

- **Objective:** The six performance indicators are measured for the release on every Tier 1 reference machine and meet their approved budgets.
- **Requirements:** NFR-PRF-002, NFR-PRF-004
- **Environment:** E-REF
- **Procedure:** Measure each indicator by the procedure and with the number of runs of [KOS-OPS-04](../operations/quality-assurance.md), section 6. Compare the median of each indicator with its budget. Read the record of the approval of the budgets.
- **Expected result:** The measurement record contains each of the six indicators for each Tier 1 reference machine, with the procedure and the number of runs. Each median is at or within its budget, or a waiver approved by the project owner exists. The budgets were approved by the project owner before the first general release on the basis of the measurements of the development previews.
- **Method:** T

#### AT-NFR-29 Size and content of the installation image

- **Objective:** The installation image does not exceed 7,000 MiB and contains everything that an installation without network access requires.
- **Requirements:** NFR-PRF-003
- **Environment:** E-REC, E-VM
- **Procedure:** Read the size of the published image. Execute AT-INS-11 with this image. Inspect the inventory of the image for the file sets, the packages of the default desktop profile and of the default application set, and the packages on which they depend.
- **Expected result:** The size is at or below 7,000 MiB. AT-INS-11 passes. The inventory contains every package that the installed packages name as a dependency.
- **Method:** T, I

#### AT-NFR-30 Background activity of kulea OS components

- **Objective:** A component that runs without a user action is driven by events or by a schedule and does not poll with a period shorter than 60 seconds.
- **Requirements:** NFR-PRF-005
- **Environment:** E-VM, E-REC
- **Procedure:** On a system with a user signed in and no input, the verifier traces the system calls of each background component for one hour with `ktrace(1)` and evaluates the timestamps of `kdump -T`. Inspect the specification of each component for the events and the schedules that start its work.
- **Expected result:** No trace shows a periodic wake-up with a period under 60 seconds. The specification of each component names its events and schedules, and the trace shows no other activity.
- **Method:** T, I

### 5.5 Usability

#### AT-NFR-31 Graphical completion of the use cases

- **Objective:** The main flow of each use case UC-01 to UC-11 is completed on every Tier 1 reference machine through graphical workflows, without a command.
- **Requirements:** NFR-USA-001
- **Environment:** E-REF
- **Procedure:** Execute the groups AT-INS to AT-TRB on each Tier 1 reference machine under the rule of section 2.2: the operator enters no command and opens no terminal. The cases AT-APP-06 and AT-TRB-04 are executed separately, because a command-line function is their subject and they are part of no main flow.
- **Expected result:** Every case of these groups that names E-REF passes on every Tier 1 reference machine. The record of each case states that the steps of the operator were performed in the graphical interface.
- **Method:** T, D

#### AT-NFR-32 Interface text

- **Objective:** The text of every control that changes system state names the object and the consequence, with the terms of the user-interface term list.
- **Requirements:** NFR-USA-002
- **Environment:** E-REC
- **Procedure:** List every state-changing control of every kulea OS component from the interface definitions and the message catalogs. Review each against the term list of [KOS-REF-01](../reference/glossary.md).
- **Expected result:** The review finds no label that names neither the object nor the consequence, and no term that is used with two meanings.
- **Method:** I

#### AT-NFR-33 Confirmation of destructive actions

- **Objective:** An action that erases data, reduces protection, or cannot be undone requires a confirmation that names the object and the consequence and that the Enter key alone does not give.
- **Requirements:** NFR-USA-003
- **Environment:** E-VM, E-REC
- **Procedure:** For each action DA-01 to DA-15 of the destructive-action list ([KOS-ARC-01](../architecture/system.md), section 7), start the workflow and press the Enter key repeatedly from its first step. Read the confirmation text. Inspect the specification of the confirmation.
- **Expected result:** The repeated Enter key performs no action of the list. Each confirmation text contains the name of the affected disk, account, network, or setting and states the consequence. The confirming control is not the default control.
- **Method:** T, I

#### AT-NFR-34 Independent walkthrough

- **Objective:** Before a general release each use case is performed on the release candidate by at least three people who did not take part in developing the workflow.
- **Requirements:** NFR-USA-004
- **Environment:** E-REF, E-REC
- **Procedure:** Perform the usability walkthroughs by the protocol of KOS-OPS-04, section 7, on the release candidate proposed for approval. Classify the findings and record their resolution.
- **Expected result:** Each use case was performed by at least three such people. The walkthrough record contains the relation of each participant to the project, the findings, and their resolution. Every finding that prevented the completion of a main flow is resolved, which the repeated task shows, or is waived by the project owner. The record is part of the release readiness record.
- **Method:** D, A

#### AT-NFR-35 Back and cancel until the point of change

- **Objective:** Every multi-step workflow can be reversed step by step and cancelled without a change to the system until the step at which changes are applied.
- **Requirements:** NFR-USA-005
- **Environment:** E-VM
- **Procedure:** For each multi-step workflow of each component, the test rig records the configuration files and the disk contents that the workflow affects. At every step before the step at which changes are applied, return to the previous step, advance again, and cancel. Compare the recorded state. The case AT-INS-05 is this test for the Installer.
- **Expected result:** Every such step offers the return and the cancellation. After every cancellation the compared state is unchanged. The interface identifies the step at which changes are applied.
- **Method:** T

#### AT-NFR-36 Stated defaults

- **Objective:** Where a workflow presents a choice with a safe default, the default is preselected and identified.
- **Requirements:** NFR-USA-006
- **Environment:** E-VM, E-REC
- **Procedure:** List every choice of every workflow from the specifications. Inspect the preselection and its label in the interface, and compare it with the documented default.
- **Expected result:** Each choice has a preselected default that is labeled as the default and equals the documented default, or the specification records it as a choice without a safe default.
- **Method:** I

### 5.6 Compatibility with the baseline release

#### AT-NFR-37 Base conformance test

- **Objective:** The files installed from the official file sets are identical to the content of the sets, apart from the permitted classes of difference.
- **Requirements:** NFR-CMP-001
- **Environment:** E-VM, E-REC
- **Procedure:** After a default installation without and with disk encryption, by the Installer and by the standard installer path, the base conformance test compares every file that originates from a file set with the content of the official sets of the baseline release.
- **Expected result:** The test reports no difference outside the three permitted classes: the files that the baseline release relinks, the files that the installer of the baseline release writes, and the entries of the deviation register (KOS-ARC-02, section 6). The report assigns every difference to its class.
- **Method:** T

#### AT-NFR-38 Erratum test

- **Objective:** Every base patch that OpenBSD publishes for the baseline release installs and reverts on a kulea OS system.
- **Requirements:** NFR-CMP-002
- **Environment:** E-VM with E-NET
- **Procedure:** For each erratum of the baseline release, the automated test installs the patch with `syspatch(8)` on a kulea OS virtual machine, reads the list of installed patches, reverts the patch, and reads the list again. The test runs for every erratum within the period of [KOS-OPS-05](../operations/maintenance-support.md), section 3, after its publication. For a release candidate it covers every erratum published up to the day of the review.
- **Expected result:** Every patch installs and reverts without error, and the lists show the patch as installed and as reverted. The record states, for each erratum, the date of its publication and the date of the test.
- **Method:** T

#### AT-NFR-39 Upgrade rehearsal with the upgrade tool of the baseline release

- **Objective:** An installed kulea OS system is upgraded to the next OpenBSD release by the unmodified `sysupgrade(8)` with official file sets.
- **Requirements:** NFR-CMP-003
- **Environment:** E-VM without and with disk encryption, with E-NET
- **Procedure:** On the starting installation of section 2.8, an administrator runs `sysupgrade(8)` at a text console by the procedure that OpenBSD documents, with the official file sets of the test mirror, and afterward updates the packages with the package tools. Compare the checksum of the `sysupgrade(8)` program with the file set of the installed release. Execute every case of section 4 that names E-VM, other than the group AT-INS.
- **Expected result:** The program is the one of the file set. The upgrade completes in both configurations. The cases pass on the upgraded systems.
- **Method:** T

#### AT-NFR-40 Package conformance test

- **Objective:** Official packages are installed as OpenBSD publishes them, and no kulea package has the name or a path of an official package.
- **Requirements:** NFR-CMP-004
- **Environment:** E-VM, E-REC
- **Procedure:** The package conformance test verifies the signature of every official package on the installation image and in the installed system against the OpenBSD package key of the baseline release, and compares the installed files with the packing lists. It compares the name and every packing-list path of every kulea package with the package index of the baseline release. Inspect the content of the kulea package repository.
- **Expected result:** Every signature verifies, and no installed file of an official package differs from its packing list, apart from the targets of `@sample` entries, which the package tools keep when they were changed ([S-SRC-PKG-SAMPLE]). No kulea package name and no packing-list path of a kulea package occurs in the package index. The kulea package repository contains kulea packages only.
- **Method:** T, I

#### AT-NFR-41 Removal of the distribution layer

- **Objective:** The files of the kulea packages reside in the assigned locations, and a system from which every kulea package was removed operates as an OpenBSD installation with the same official packages.
- **Requirements:** NFR-CMP-005
- **Environment:** E-VM with E-NET, E-OBSD with the same official packages
- **Procedure:** Compare the paths of the packing lists of the kulea packages with the locations of KOS-ARC-08, section 3. Remove every kulea package from a test installation with the package tools and restart. Sign in. The verifier runs `syspatch(8)` and `pkg_add(1)`. The test rig compares the filesystem with the reference installation.
- **Expected result:** Every path lies in an assigned location. After the removal the system starts to a sign-in screen, a user signs in to a desktop session, and both tools operate. No file outside the assigned locations and the entries of the deviation register differs from the reference installation, apart from the classes of files that differ between any two installations of the baseline release, which the test lists.
- **Method:** T

#### AT-NFR-42 Standard administration preserved

- **Objective:** A change made with the tools and files that the baseline release documents is shown by the kulea OS tools and is not overwritten without an action of the user.
- **Requirements:** NFR-CMP-006
- **Environment:** E-VM with E-NET
- **Procedure:** For each configuration item that Settings manages, the verifier changes the item with the standard tool or by editing the file. Reopen Settings. Restart, install a routine update, and perform the release upgrade of AT-UPD-11. Read the item after each.
- **Expected result:** Settings displays the changed value after it is reopened. The change is in effect after the restart, after the routine update, and after the release upgrade.
- **Method:** T

### 5.7 Maintainability

#### AT-NFR-43 Component inventory

- **Objective:** Every file that the project adds to a release belongs to a component of the inventory, and every component is described there.
- **Requirements:** NFR-MNT-001
- **Environment:** E-REC
- **Procedure:** The inventory check lists every file that the kulea packages install and every file on the installation media that is not official OpenBSD content, and maps each to an entry of the component inventory (KOS-ARC-01, section 6). Inspect each entry.
- **Expected result:** The check reports no file without an entry. Every entry states the purpose, the specification, the assurance level, and the privilege of the component.
- **Method:** I, T

#### AT-NFR-44 Baseline conformance suite

- **Objective:** Every platform constraint and every upstream interface on which the design depends is re-verified on the baseline release.
- **Requirements:** NFR-MNT-002
- **Environment:** E-OBSD, E-REC
- **Procedure:** Execute the baseline conformance suite on the baseline release. It has one test for each platform constraint of [KOS-FND-04](../foundation/principles.md), section 3, and for each upstream interface of KOS-ARC-02, section 7.
- **Expected result:** The result of the suite for the baseline release is part of the release readiness record. It contains no unresolved failure: each failure led to a change of a component, of a specification, or of the list concerned before the release.
- **Method:** T

#### AT-NFR-45 Build without network access

- **Objective:** Every component builds on the baseline release with the tools of the base system and of official packages, with no network access.
- **Requirements:** NFR-MNT-003
- **Environment:** E-REC, in the build environment of [KOS-OPS-01](../operations/build-release.md)
- **Procedure:** Run the release build with outbound network access blocked. Compare the checksums of the vendored dependencies with the recorded checksums.
- **Expected result:** The build runs to completion. The build record shows the block and no outbound connection. Every vendored dependency equals its recorded checksum.
- **Method:** T

#### AT-NFR-46 Dependency control

- **Objective:** Every third-party library that is compiled into a component is recorded, reviewed, and available without the network.
- **Requirements:** NFR-MNT-004
- **Environment:** E-REC
- **Procedure:** Generate the dependency list from the lock files of the release and compare it with the reviewed list. Run the build check in which a dependency outside the reviewed list is added. Inspect the review record of each dependency (KOS-SEC-06, section 6).
- **Expected result:** The generated list equals the reviewed list in name, version, license, and checksum. The build with the added dependency fails. Every dependency has a review record and is available as a package of the baseline release or as a vendored source archive.
- **Method:** T, I

#### AT-NFR-47 Static checks

- **Objective:** The source code passes the formatter, the compiler with warnings treated as errors, and the lint configuration before it is merged.
- **Requirements:** NFR-MNT-005
- **Environment:** E-REC
- **Procedure:** Read the pipeline record of every change that was merged for the release. Run the three checks on the source revision of the release candidate.
- **Expected result:** The record of every merged change shows the three checks passing. The three checks pass on the revision of the candidate.
- **Method:** T

#### AT-NFR-48 Specification and implementation change together

- **Objective:** A change of a specified behavior or interface updates the specification and the tests in the same change.
- **Requirements:** NFR-MNT-006
- **Environment:** E-REC
- **Procedure:** Review the change history of the release. For each change of a specified behavior or interface, find the change of the specification and of the tests.
- **Expected result:** The review finds no change of specified behavior without the corresponding change of the specification in the same change.
- **Method:** I

#### AT-NFR-49 Traceability check

- **Objective:** Every requirement of priority P1 is traced to at least one item, and every item is executed for a general release.
- **Requirements:** NFR-MNT-007
- **Environment:** E-REC
- **Procedure:** Run the traceability check on this document and the four requirement documents, with the rules of section 6. Compare the list of the items with the results in the release readiness record. Review the matrix for requirements whose items do not address their criterion.
- **Expected result:** The check reports no requirement without an item, no item that names a requirement which does not exist, no listed item without a definition, and no requirement whose methods the items do not include. The release readiness record contains a result for every item that the release schedules.
- **Method:** I, T

#### AT-NFR-50 Reproducible package builds

- **Objective:** Two builds of a kulea package from the same source revision produce packages with identical contents. The requirement has priority P2.
- **Requirements:** NFR-MNT-008
- **Environment:** E-REC, on two separately installed build hosts
- **Procedure:** Build every kulea package from the source revision of the release on both hosts in the documented build environment. Compare the packing lists and the checksums of the files.
- **Expected result:** The packing lists and the file checksums are equal for every package.
- **Method:** T

### 5.8 Licensing

#### AT-NFR-51 License of project-authored work

- **Objective:** Every source file of the project carries an SPDX license identifier and is licensed under the Apache License 2.0, except contributions prepared for an upstream project.
- **Requirements:** NFR-LIC-001
- **Environment:** E-REC
- **Procedure:** Run the automated license check on every repository of the project at the revision of the release. Inspect the files whose identifier is not `Apache-2.0`.
- **Expected result:** The check finds an SPDX identifier in every source file. Every file with another identifier is a contribution prepared for an upstream project and carries the license which that project requires.
- **Method:** T, I

#### AT-NFR-52 Inventory of redistributed software

- **Objective:** The release includes an inventory of every package and file set on the installation media.
- **Requirements:** NFR-LIC-002
- **Environment:** E-REC
- **Procedure:** Run the automated comparison of the content of the image with the published inventory. Inspect the fields of the inventory.
- **Expected result:** The comparison reports no difference. Every entry states name, version, license, and origin.
- **Method:** T, I

#### AT-NFR-53 Redistributable firmware only

- **Objective:** The installation media contain only firmware files whose license permits redistribution by the project.
- **Requirements:** NFR-LIC-003
- **Environment:** E-REC
- **Procedure:** List the firmware files on the image. Find the entry of each file in the firmware license review of the release ([KOS-OPS-06](../operations/licensing.md), section 6).
- **Expected result:** Every firmware file has an entry with the license text and the conclusion that redistribution is permitted. The review is a written analysis that is dated for the release.
- **Method:** I, A

#### AT-NFR-54 Notices preserved

- **Objective:** The license texts and notices of redistributed software are present, and the notices for software compiled into the components are installed with them.
- **Requirements:** NFR-LIC-004
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect the notice file of each kulea OS component against the notices generated from its reviewed dependency list. Compare the license files of the official packages on a default installation with the packing lists of these packages.
- **Expected result:** Each component has its notice file, and the file equals the generated notices. No license file of an official package is absent.
- **Method:** I

#### AT-NFR-55 Source availability

- **Objective:** For every binary on the media whose license requires that source code is made available, the source is available as the license requires.
- **Requirements:** NFR-LIC-005
- **Environment:** E-REC
- **Procedure:** From the inventory, list the package versions whose license has such a requirement. Inspect the archive of retained sources for each. Perform the retrieval test of KOS-OPS-06, section 5, on the sample defined there, through the published procedure.
- **Expected result:** The source archive of every listed package version is retained. Every archive of the sample is retrieved through the published procedure, and its checksum equals the recorded checksum.
- **Method:** I, T

#### AT-NFR-56 Names and marks of other projects

- **Objective:** The names of other projects are used only to identify their software, and their logos and artwork are used only under a recorded license or permission.
- **Requirements:** NFR-LIC-006
- **Environment:** E-VM, E-REC
- **Procedure:** Inspect the installation media, the default desktop configuration, and the project site for names, logos, and artwork of other projects. Compare each logo and each piece of artwork with the records of KOS-OPS-06, section 8. Read the written analysis of the use of names and marks for the release.
- **Expected result:** Every logo and every piece of artwork of another project is covered by a recorded license or permission. The analysis exists for the release and finds every use of a name limited to the identification of the software.
- **Method:** I, A

#### AT-NFR-57 License compatibility of dependencies

- **Objective:** Third-party code that is compiled into a component is under a license of the approved list.
- **Requirements:** NFR-LIC-007
- **Environment:** E-REC
- **Procedure:** Run the automated license check on the lock files of the release. Inspect the approved list of KOS-OPS-06, section 4, and the configuration of the check.
- **Expected result:** The check reports only licenses of the approved list. The configuration of the check contains exactly the licenses of that list.
- **Method:** T, I

### 5.9 Virtual reference machine

#### AT-NFR-58 Automated acceptance suite on the virtual reference machine

- **Objective:** The release installs and passes the automated acceptance tests on the virtual reference machine.
- **Requirements:** HW-015
- **Environment:** E-VM in every variant, with E-NET
- **Procedure:** Install the release candidate on the virtual reference machine by the automated installation. Execute every item of sections 4 and 5 that names E-VM.
- **Expected result:** The installation completes, and every item passes. The record states the version of QEMU, the firmware image, and the configuration that VT-032 fixed.
- **Method:** T

### 5.10 Accessibility

The items AT-AX-01 to AT-AX-21 verify the requirements AX-001 to AX-021 in this order. "Every screen" means every screen that the specification of a kulea OS component lists, and the items AT-AX-01 to AT-AX-05 include the screens of the Installer (AX-014). The results of these items are the input of the accessibility evaluation of [KOS-OPS-04](../operations/quality-assurance.md), section 8. The virtual reference machine has a display of 1360 by 768 pixels, as section 3.1 states for the environment E-VM (record of VT-032).

The items of this section and of section 5.11 apply the levels of KOS-SEC-05, section 2.3. A property of the layout, of the text, or of the exposure to assistive technology is checked by machine, on the widget tree or through the accessibility interface, for every screen and for every combination of text size, language, theme, and window size that the requirement names. The result of the machine check is the evidence. A capture of the screen is taken only where a person has to judge a property or where the subject is not exposed to assistive technology, and then only for the worst case that KOS-SEC-05, section 2.5, defines: the largest text size, the language with the longest labels, and the narrowest window. VT-017 established the examination of the widget tree without a display for one program in a guest. Until the lanes of the pipeline are set up, the machine checks run in the virtual reference machine, as KOS-SEC-05, section 2.3, provides. Where the criterion of a requirement names a review or a measurement of screen captures, the machine check of every screen together with the review of the worst-case captures evaluates the criterion.

#### AT-AX-01 Keyboard operation

- **Objective:** Every function of a kulea OS component is operable with the keyboard alone, with a visible focus indicator, a focus order that follows the reading order, and no focus trap.
- **Requirements:** AX-001
- **Environment:** E-VM
- **Procedure:** Execute the cases of section 4 that operate a kulea OS component with keyboard input only. Run the automated focus test, which on every screen advances the focus with the keyboard until it returns to the first element, records each focused element, and compares by machine the rendering of each element with and without the focus. No capture is kept.
- **Expected result:** Each case passes. On every screen the focus test visits every interactive element exactly once per cycle, in the reading order of the screen, and the focus leaves every element. The rendering of every element differs between the two states, which shows the focus indicator.
- **Method:** T

#### AT-AX-02 Exposure to assistive technology

- **Objective:** Every interactive element and every status message of a kulea OS component exposes its name, role, state, and value through the accessibility interface (AT-SPI).
- **Requirements:** AX-002
- **Environment:** E-VM, E-REC
- **Procedure:** Run the automated accessibility tree test on every screen of every component. Record the event trace of the accessibility interface during the workflows that show progress and during the fault-injection tests. Inspect the list of the tested screens against the specifications.
- **Expected result:** No interactive element lacks a name or a role, and each element exposes its state and its value where it has them. Every progress message and every error message is announced as a status change in the event trace. The list of the tested screens equals the list of the screens in the specifications.
- **Method:** T, I

#### AT-AX-03 Text enlargement

- **Objective:** A kulea OS component remains fully operable at 200 percent of the default text size.
- **Requirements:** AX-003
- **Environment:** E-VM. Its display has 1360 by 768 pixels, and the item runs at this size in place of 1366 by 768 pixels (section 3).
- **Procedure:** Set the text size of the desktop to 200 percent. Execute the cases of section 4 of each component. The layout check examines every screen of every component at this text size and at a window size of 1366 by 768 pixels, in every supported language, and reports truncated text, overlapping text, content outside the window, and dialogs that scroll horizontally. A person reviews captures of the worst case, which is this text size and this window size in the language with the longest labels.
- **Expected result:** The cases pass. The layout check reports no finding on any screen. The review of the captures finds no truncated text, no overlapping text, and no missing content.
- **Method:** T, I

#### AT-AX-04 Contrast

- **Objective:** The default theme meets the contrast limits, and each component follows a high-contrast theme.
- **Requirements:** AX-004
- **Environment:** E-VM
- **Procedure:** Run the automated contrast measurement for every screen of every component in the default theme, including every element in its focused state. Select the high-contrast theme in the desktop settings and run the measurement again. A person reviews captures of the worst case in the high-contrast theme.
- **Expected result:** In the default theme the measurement reports no text below a contrast ratio of 4.5 to 1 against its background and no interface component or focus indicator below 3 to 1 against adjacent colors. In the high-contrast theme no screen of a component keeps a color of the default theme, and the review finds every captured screen legible.
- **Method:** T, I

#### AT-AX-05 Information not conveyed by color alone

- **Objective:** No state, warning, or required action is conveyed by color alone.
- **Requirements:** AX-005
- **Environment:** E-VM, E-REC
- **Procedure:** For every screen of every component, the reviewer takes from the specification the states, the warnings, and the required actions that the screen presents, views the screen in a grayscale rendering that the test rig produces from the display of the guest, and records for each of them the text or the symbol that conveys it. The record of the review is the evidence, and no capture is kept.
- **Expected result:** Every state, every warning, and every required action is identifiable by text or by a symbol.
- **Method:** I

#### AT-AX-06 Screen-reader walkthrough

- **Objective:** A user who does not see the display operates the kulea OS components, the desktop, and the default browser with the screen reader and speech output in English.
- **Requirements:** AX-006
- **Environment:** E-REF, E-VM
- **Procedure:** On a reference machine the operator does not look at the display, which is turned away or covered, and uses the keyboard and the speech output. An observer records the result of each step. The operator (1) signs in by typing the account name and the password in the documented order, because the sign-in screen has no speech output (KOS-REQ-04, section 6); (2) starts the screen reader with the documented key combination; (3) opens the application menu and starts Settings; (4) opens the security overview of Settings and reports the state of the host firewall and of the remote login service; (5) opens the network panel and reports the connection state; (6) opens the Update Manager, requests a check, and reports the number of available updates; (7) searches in the software tool for a given term and reports the first result; (8) opens Backup and reports the date of the last backup; (9) generates a Hardware Report, reports the heading of its first section, and saves it; (10) opens the test page of the second host in the default browser, reports its heading, follows its link, and reports the heading of the second page; (11) opens the file manager, finds a given file in the home directory, and renames it; (12) opens the user guide and reports the title of its first chapter; (13) locks the session, unlocks it, turns the screen reader off, and signs out. The states and contents that the operator reports are set by the verifier before the walkthrough and are not known to the operator. On the virtual reference machine the suite performs the same steps with the keyboard and records the text that the screen reader sends to the speech service. The way in which the suite records this text is fixed with the result of VT-018.
- **Expected result:** On each Tier 1 reference machine the operator completes every step without looking at the display and without help, and every report is correct. The documented key combination starts the screen reader. On the virtual reference machine the recorded text contains, at each step, the name of the focused element and the reported content.
- **Method:** D, T

#### AT-AX-07 Magnification

- **Objective:** The default desktop profile provides full-screen magnification that is turned on, adjusted, and turned off from the keyboard and with the pointing device.
- **Requirements:** AX-007
- **Environment:** E-REF
- **Procedure:** Turn the magnification on with the documented keyboard control and zoom to at least four times. Move the pointer across the screen. Move the keyboard focus through a dialog of a kulea OS component. Turn the magnification off. Repeat turning on, zooming, and turning off with the documented control of the pointing device.
- **Expected result:** The magnification is turned on, reaches at least four times, follows the pointer and the keyboard focus, and is turned off, by the documented controls of the keyboard and of the pointing device.
- **Method:** D

#### AT-AX-08 Keyboard assistance

- **Objective:** Sticky keys, slow keys, bounce keys, and control of the pointer from the keyboard are turned on by a user without administrator authentication.
- **Requirements:** AX-008
- **Environment:** E-REF, E-VM
- **Procedure:** Signed in with a standard account, turn on each function in turn, in Settings or in the desktop settings as the user guide documents. With sticky keys, enter a key combination by pressing its keys one after another. With slow keys, press a key briefly and then hold it. With bounce keys, press a key twice in quick succession. With pointer control, move the pointer and activate a control with the keys. Sign out and sign in.
- **Expected result:** No administrator authentication is requested. Each function operates in the session as its description states. Each function is still turned on after the new sign-in.
- **Method:** D, T

#### AT-AX-09 Visual alternative to sound

- **Objective:** No kulea OS component uses sound as the only indication of an event, and the desktop provides a visual indication of the system alert sound.
- **Requirements:** AX-009
- **Environment:** E-VM, E-REC
- **Procedure:** List every event of a kulea OS component that produces a sound, from the specifications and from a search of the source code for the use of the sound interface. Trigger each event. Turn on the visual alert setting of the desktop and trigger the system alert sound.
- **Expected result:** Every listed event also produces a visible notification. The list from the specifications equals the list from the source code. With the setting turned on, the alert produces a visual indication.
- **Method:** T, I

#### AT-AX-10 No time limits

- **Objective:** No kulea OS component discards input or ends a workflow because time elapsed, and an expired authentication prompt is repeated without loss of data.
- **Requirements:** AX-010
- **Environment:** E-VM
- **Procedure:** For each workflow of each component, give no input for 30 minutes at each step and then continue. In each workflow with an authentication prompt, leave the prompt open until it expires and authenticate at the repeated prompt.
- **Expected result:** Each workflow continues from the step at which it was left, with the entered data intact. The expired prompt is repeated, and the workflow completes with the data that were entered before.
- **Method:** T

#### AT-AX-11 Flashing and animation

- **Objective:** No content flashes more than three times in one second, and no animation is presented when animations are turned off.
- **Requirements:** AX-011
- **Environment:** E-VM, E-REC
- **Procedure:** Review the design of every screen for flashing content. Turn animations off in the desktop settings. The test records the frames of every screen transition of every component at the frame rate of the display and compares each frame by machine with the screen before and with the screen after the transition. The recordings are not kept.
- **Expected result:** The review finds no content that flashes more than three times in one second. Every recorded frame equals the screen before or the screen after its transition.
- **Method:** I, T

#### AT-AX-12 Pointer target size

- **Objective:** Each pointer target measures at least 24 by 24 logical pixels or is spaced as WCAG 2.2 success criterion 2.5.8 describes.
- **Requirements:** AX-012
- **Environment:** E-VM, E-REC
- **Procedure:** Run the automated measurement of the extents of the interactive elements of every screen. Inspect the recorded justification of each target below the limit.
- **Expected result:** The measurement reports no target below the limit without a recorded justification. Each justification names the spacing or the exception of the success criterion that applies ([S-W3C-WCAG22]).
- **Method:** T, I

#### AT-AX-13 Identification of input errors

- **Objective:** Rejected input is identified at the field, described in text, and exposed to assistive technology.
- **Requirements:** AX-013
- **Environment:** E-VM
- **Procedure:** For every validated field of every component, enter an input that the validation rejects.
- **Expected result:** A text message next to the field describes the error. The message is associated with the field in the accessibility tree. No error is indicated by color alone or by a dialog that does not identify the field.
- **Method:** T

#### AT-AX-14 Installation with keyboard, enlarged text, and high contrast

- **Objective:** The Installer meets AX-001 to AX-005 and offers, on its first screen, controls for 200 percent text size and for a high-contrast theme.
- **Requirements:** AX-014
- **Environment:** E-VM. Its display has 1360 by 768 pixels, and the item runs at this size in place of 1366 by 768 pixels (section 3).
- **Procedure:** On the first screen of the Installer, turn both controls on with the keyboard. Perform the default installation of AT-INS-08 and AT-INS-10 with the keyboard alone. Apply AT-AX-01 to AT-AX-05 to the screens of the Installer.
- **Expected result:** The first screen offers both controls, and both take effect at once. The installation completes with the keyboard alone and with both controls turned on. The screens of the Installer meet the expected results of AT-AX-01 to AT-AX-05.
- **Method:** T

#### AT-AX-15 Screen reader during installation

- **Objective:** The Installer provides the screen reader with speech output in English, started by a documented key combination. The requirement has priority P2.
- **Requirements:** AX-015
- **Environment:** E-REF
- **Procedure:** The operator does not look at the display. Start the installation media and wait for the sound that announces that the Installer is ready. Start the screen reader with the documented key combination and perform a default installation.
- **Expected result:** The sound is played when the Installer is ready. The operator completes the installation with speech output and without help.
- **Method:** D

#### AT-AX-16 Accessibility conformance statement

- **Objective:** The release is published with an accessibility conformance statement that has the required content.
- **Requirements:** AX-016
- **Environment:** E-REC
- **Procedure:** Inspect the statement against KOS-OPS-04, section 8, and against the records of AT-AX-01 to AT-AX-21. Inspect the release notes.
- **Expected result:** For each kulea OS component and for the default desktop profile, the statement contains a result and an evaluation method for every AX requirement and for every Level A and Level AA success criterion of WCAG 2.2 that WCAG2ICT applies to software ([S-W3C-WCAG22], [S-W3C-WCAG2ICT]). It states the known limitations. No result differs from the record of the corresponding item. The release notes refer to the statement.
- **Method:** I

#### AT-AX-17 Labeling of desktop profiles below the baseline

- **Objective:** A desktop profile that does not meet AX-006 to AX-008 is labeled as not meeting the accessibility baseline. The requirement has priority P2.
- **Requirements:** AX-017
- **Environment:** E-VM, E-REC
- **Procedure:** For each desktop profile that the release offers in addition to the default profile, read the accessibility evaluation of the profile. Inspect the interface that offers the profile and the user guide.
- **Expected result:** Every profile whose evaluation records an unmet requirement among AX-006 to AX-008 carries the label in the interface that offers it and in the user guide. For a release that offers no additional profile the result is "not applicable".
- **Method:** I

#### AT-AX-18 On-screen keyboard

- **Objective:** The default desktop profile provides an on-screen keyboard that a user starts in the session. The requirement has priority P2.
- **Requirements:** AX-018
- **Environment:** E-REF
- **Procedure:** A signed-in user starts the on-screen keyboard and performs the steps of AT-AX-06 that enter text, which are the search term of step 7 and the file name of step 11, with the on-screen keyboard and a pointing device only.
- **Expected result:** Both texts are entered correctly, and both steps complete.
- **Method:** D

#### AT-AX-19 Braille output

- **Objective:** The default desktop profile provides braille display output through the screen reader. The requirement has priority P3 and is executed for a release that schedules it.
- **Requirements:** AX-019
- **Environment:** E-REF with a braille display
- **Procedure:** Connect the braille display. Start the screen reader and perform steps 3 to 6 of AT-AX-06.
- **Expected result:** The braille display presents the text that the screen reader speaks at each step. For a release that does not schedule the function the result is "not applicable", and the accessibility conformance statement says that braille output is not provided.
- **Method:** D

#### AT-AX-20 Sign-in screen operation and legibility

- **Objective:** The sign-in screen is operable with the keyboard alone and presents its text with sufficient contrast and size.
- **Requirements:** AX-020
- **Environment:** E-REF, E-VM
- **Procedure:** Sign in with the keyboard alone. The sign-in screen is not exposed to assistive technology ([KOS-ARC-04](../architecture/desktop.md), section 4.5). The test therefore takes one capture of it in the default configuration and measures by machine the contrast ratio of its text and the size of its text, which is computed from the height of the characters in pixels and from the resolution that the display server applies. Inspect the configuration of the sign-in screen that the release installs.
- **Expected result:** A user signs in with the keyboard alone on each Tier 1 reference machine. The measurement reports a contrast ratio of at least 4.5 to 1 and a text size of at least 18 points. The installed configuration names the font and the size that were measured.
- **Method:** T, I

#### AT-AX-21 Speech at the sign-in screen

- **Objective:** The sign-in screen provides speech output for its fields and messages. The requirement has priority P2.
- **Requirements:** AX-021
- **Environment:** E-REF
- **Procedure:** The operator does not look at the display. Enter a wrong password, then the correct one.
- **Expected result:** The fields and the message about the wrong password are spoken. The operator signs in without help.
- **Method:** D

### 5.11 Localization

The items AT-LN-01 to AT-LN-13 verify the requirements LN-001 to LN-013 in this order. The supported languages of a release are English and each additional language that is selected for the release under ADR-0025. The checks of the release build to which the items refer are defined in [KOS-OPS-04](../operations/quality-assurance.md), section 9.

#### AT-LN-01 Interface languages

- **Objective:** The kulea OS components and the default desktop profile are provided in every supported language.
- **Requirements:** LN-001
- **Environment:** E-VM, E-REC
- **Procedure:** For each supported language, install with that language and execute the cases of section 4 that name E-VM. During the cases the test reads the texts of every screen of the kulea OS components through the accessibility interface and compares each text by machine with the catalog of the language. It records the texts of the panel, the menus, and the settings of the default desktop profile in the same way. A reviewer who reads the language inspects the recorded texts of the desktop and the texts that the comparison did not find in a catalog.
- **Expected result:** The cases pass in each language. Every text on a screen of a kulea OS component is an entry of the catalog of the language, a name of software, or a technical identifier. The panel, the menus, and the settings of the default desktop profile are presented in the language.
- **Method:** T, I

#### AT-LN-02 Translatable text

- **Objective:** All text that a component presents is held in message catalogs, with plural forms and with arguments whose order differs between languages.
- **Requirements:** LN-002
- **Environment:** E-VM, E-REC
- **Procedure:** Build the components with the pseudo-localization catalog that replaces every entry by a marked form. The test reads the texts of every screen through the widget tree or the accessibility interface and checks each text for the mark by machine. With a test catalog that has several plural forms and reordered arguments, the test reads in the same way the messages that contain counts and arguments. Inspect the source code for user-visible string literals outside the catalogs and for messages that are assembled by concatenation.
- **Expected result:** No screen contains a text without the mark, other than names of software and technical identifiers. The messages with counts and arguments have the plural form and the argument order of the test catalog. The inspection finds no user-visible string literal outside the catalogs and no concatenated message.
- **Method:** T, I

#### AT-LN-03 Unicode text handling

- **Objective:** The components process text as UTF-8, accept any Unicode text in free-text fields, and display names that are not valid UTF-8 without failure and without altering the bytes.
- **Requirements:** LN-003
- **Environment:** E-VM, E-REC
- **Procedure:** Read the record of the property-based tests that pass arbitrary byte strings as wireless network names and as file names to the components. Execute the cases of section 4 with the reference Japanese text in every free-text field. Back up and restore the test home directory, which contains file names that are not valid UTF-8.
- **Expected result:** The record exists for the release candidate and reports no abnormal termination and no byte string that reached the system changed. The cases pass, and each field displays the text as it was entered. The files with names that are not valid UTF-8 are listed without failure and are restored with identical names.
- **Method:** T, R

#### AT-LN-04 Keyboard layouts

- **Objective:** The selected keyboard layout applies to the text console, the sign-in screen, and the graphical session, and only layouts that all three support can be selected.
- **Requirements:** LN-004
- **Environment:** E-VM
- **Procedure:** For each selectable layout, select the layout at installation and, in a second run, in Settings. The test types the key positions of the layout set on the text console, at the sign-in screen, and in the session. Compare the list of selectable layouts with the layouts that each of the three supports.
- **Expected result:** For each layout the same characters are obtained in all three places, and they are the characters of the layout set. Every selectable layout is supported by all three.
- **Method:** T

#### AT-LN-05 Input methods

- **Objective:** When a supported language requires an input method, a framework and an engine are installed and enabled with the selection of the language, and text entry works in the listed applications.
- **Requirements:** LN-005
- **Environment:** E-REF, E-VM
- **Procedure:** Install with Japanese selected. After the first sign-in, without changing a setting, enter the reference Japanese text in a text field of a kulea OS component, in the default browser, in the office suite, in the terminal, and in the file manager. Switch between direct input and the input method with the documented key.
- **Expected result:** The reference text is entered correctly in each of the five places. The documented key switches between direct input and the input method.
- **Method:** D, T

#### AT-LN-06 Fonts

- **Objective:** The default installation includes fonts for the scripts of every supported language, installed from the installation media.
- **Requirements:** LN-006
- **Environment:** E-VM with the network adapter disconnected
- **Procedure:** After the installation without network access of AT-INS-11, the test determines for each character of the reference text of each supported language whether an installed font provides its glyph. It displays each reference text in a kulea OS component, in the default browser, and in the office suite, takes one capture of each display, and searches the capture by machine for substitute glyphs.
- **Expected result:** Every character of every reference text has a glyph in an installed font. No capture contains a substitute glyph.
- **Method:** T

#### AT-LN-07 Dates, times, and numbers

- **Objective:** Dates and times are displayed in the specified form or by a library that implements the selected language.
- **Requirements:** LN-007
- **Environment:** E-VM, E-REC
- **Procedure:** In each supported language, the test reads through the accessibility interface the texts of every screen that presents a date or a time, collects the log records of the components, and checks the form of every date and time by machine. For a screen whose specification names a formatting library, the reviewer compares the recorded text with the output of that library for the selected language.
- **Expected result:** Every date has the form year-month-day with a four-digit year, and every time is in 24-hour notation, with the time zone stated where it is not the local zone. Every other form is the output of the formatting library for the selected language, as the specification of the screen records.
- **Method:** I, T

#### AT-LN-08 Language selection

- **Objective:** The language selected during installation is the default language of new accounts, and each user changes the language of their own session without administrator authentication.
- **Requirements:** LN-008
- **Environment:** E-VM
- **Procedure:** For each supported language, install with that language, create a new account, and sign in with it. As a standard user, select another supported language in Settings, sign out, and sign in. Sign in with a third account.
- **Expected result:** The new account uses the language of the installation. The standard user sees the selected language in the next session, and no administrator authentication was requested. The session of the third account is unchanged.
- **Method:** T

#### AT-LN-09 Completeness before a language is offered

- **Objective:** A language is offered only when every message of every component is translated into it and reviewed by a second person.
- **Requirements:** LN-009
- **Environment:** E-REC
- **Procedure:** Read the result of the catalog check in the release build. Run the build check twice with a test language: once with one translation removed, and once with one translation whose reviewer is its translator. Inspect the review records of the catalogs of each offered language.
- **Expected result:** The catalog check reports no untranslated and no unreviewed message for an offered language. In both runs of the build check the build excludes the test language. Every message of an offered language has a reviewer who is not its translator.
- **Method:** T, I

#### AT-LN-10 Layout tolerance for translated text

- **Objective:** The screens present text that is 40 percent longer than the English text without truncation, overlap, or loss of a control.
- **Requirements:** LN-010
- **Environment:** E-VM. Its display has 1360 by 768 pixels, and the item runs at this size in place of 1366 by 768 pixels (section 3).
- **Procedure:** Build the components with the pseudo-localization catalog that lengthens every message by 40 percent. The layout check examines every screen of every component at a window size of 1366 by 768 pixels and compares by machine the extent of each text with the extent of its element and the position of each control with the window. A person reviews captures of the worst case of this property, which is the lengthened catalog at this window size.
- **Expected result:** The layout check reports no truncated text, no overlap, and no control that is missing or unreachable on any screen. The review of the captures finds none.
- **Method:** T, I

#### AT-LN-11 Translated user guide

- **Objective:** The user guide is provided in every supported language, or the release notes state the languages in which it is provided.
- **Requirements:** LN-011
- **Environment:** E-REC
- **Procedure:** Inspect the user guide that the release installs, for each supported language, and the release notes.
- **Expected result:** The guide exists in each supported language, or the release notes state the languages in which it is provided.
- **Method:** I

#### AT-LN-12 Right-to-left scripts

- **Objective:** The components support languages written from right to left. The requirement has priority P3 and is executed for a release that schedules it.
- **Requirements:** LN-012
- **Environment:** E-VM, E-REC
- **Procedure:** With a right-to-left language selected, execute the cases of section 4 that name E-VM. The layout check compares by machine, for every screen of every component, the horizontal order of the elements with their order in a left-to-right language. A reviewer who reads the language inspects captures of the worst case.
- **Expected result:** On every screen of every component the order of the elements is mirrored, and the cases pass. The inspection of the captures finds no element that is not mirrored. For a release that does not schedule the function the result is "not applicable", and no right-to-left language is offered for selection.
- **Method:** T, I

#### AT-LN-13 Language of the sign-in screen

- **Objective:** The sign-in screen presents its text in the language selected during installation, or the release notes state that it is presented in English.
- **Requirements:** LN-013
- **Environment:** E-VM, E-REC
- **Procedure:** After an installation in each supported language, the test takes one capture of the sign-in screen, which is not exposed to assistive technology (KOS-ARC-04, section 4.5), and searches it by machine for substitute glyphs. A reviewer who reads the language inspects the capture. Inspect the release notes.
- **Expected result:** The prompts of the sign-in screen are displayed in the language of the installation without substitute glyphs, or the release notes state that the sign-in screen is presented in English.
- **Method:** T, I

## 6. Traceability matrix

The matrix lists every requirement of [KOS-REQ-01](functional.md), [KOS-REQ-02](non-functional.md), [KOS-REQ-03](hardware.md), and [KOS-REQ-04](accessibility-localization.md) with the items that verify it. It is generated from the requirement records and from the fields "Requirements" and "Method" of the items in sections 4 and 5 and of the qualification items in [KOS-OPS-03](../operations/hardware-qualification.md), section 4. It is not edited by hand. The column "Methods required" repeats the field "Verification" of the requirement record. The column "Methods of the items" is the union of the methods of the listed items.

The traceability check of AT-NFR-49 fails when a requirement has no item, when an item names a requirement that does not exist, when a listed item is not defined, or when the methods of the items do not include a method that the requirement record names.

### 6.1 Functional requirements

| Requirement | Priority | Methods required | Items | Methods of the items |
|---|---|---|---|---|
| FR-INS-001 | P1 | T, D | AT-INS-01 | T, D |
| FR-INS-002 | P1 | T | AT-INS-02 | T |
| FR-INS-003 | P1 | T | AT-INS-03 | T, I |
| FR-INS-004 | P1 | T | AT-INS-04 | T |
| FR-INS-005 | P1 | T, M | AT-INS-05 | T, M |
| FR-INS-006 | P1 | T, I | AT-INS-06 | T, I |
| FR-INS-007 | P1 | T, M | AT-INS-07 | T, M |
| FR-INS-008 | P1 | T, I | AT-INS-08 | T, I |
| FR-INS-009 | P1 | I, T | AT-INS-09 | T, I |
| FR-INS-010 | P1 | T | AT-INS-10 | T |
| FR-INS-011 | P1 | T | AT-INS-11 | T |
| FR-INS-012 | P1 | T, I | AT-INS-12 | T, I |
| FR-INS-013 | P1 | T | AT-INS-13 | T |
| FR-INS-014 | P1 | T, D | AT-INS-14 | T, D |
| FR-INS-015 | P1 | T, M | AT-INS-15 | T, M |
| FR-INS-016 | P1 | T | AT-INS-15 | T, M |
| FR-INS-017 | P1 | T | AT-INS-16 | T |
| FR-INS-018 | P1 | T, I, A | AT-INS-17 | T, I, A |
| FR-INS-019 | P1 | T | AT-INS-18 | T |
| FR-INS-020 | P1 | T | AT-INS-19 | T |
| FR-INS-021 | P1 | T, I | AT-INS-20 | T, I |
| FR-INS-022 | P1 | T | AT-INS-21 | T |
| FR-INS-023 | P3 | Not applicable until scheduled | AT-INS-22 | I |
| FR-INS-024 | P3 | Not applicable until scheduled | AT-INS-22 | I |
| FR-FBS-001 | P1 | T | AT-FBS-01 | T |
| FR-FBS-002 | P1 | T | AT-FBS-02 | T |
| FR-FBS-003 | P1 | T, D | AT-FBS-03 | T, D |
| FR-FBS-004 | P1 | T | AT-FBS-04 | T |
| FR-FBS-005 | P1 | T, I | AT-FBS-05 | T, I |
| FR-FBS-006 | P1 | T | AT-FBS-06 | T |
| FR-FBS-007 | P1 | T | AT-FBS-07 | T |
| FR-ACC-001 | P1 | T | AT-ACC-01 | T |
| FR-ACC-002 | P1 | T | AT-ACC-02 | T |
| FR-ACC-003 | P1 | T, M | AT-ACC-03 | T, M |
| FR-ACC-004 | P1 | T, R | AT-INS-10, AT-ACC-04 | T, R |
| FR-ACC-005 | P1 | T | AT-ACC-05 | T |
| FR-ACC-006 | P1 | T | AT-ACC-06 | T |
| FR-NET-001 | P1 | T | AT-NET-01 | T |
| FR-NET-002 | P1 | T | AT-NET-02 | T |
| FR-NET-003 | P1 | T, D | AT-NET-03 | T, D |
| FR-NET-004 | P1 | T, D | AT-NET-04 | T, D |
| FR-NET-005 | P1 | T, I | AT-NET-05 | T, I |
| FR-NET-006 | P1 | T | AT-NET-06 | T |
| FR-NET-007 | P1 | T | AT-NET-07 | T |
| FR-NET-008 | P1 | T, I | AT-NET-08 | T, I |
| FR-NET-009 | P1 | T | AT-NET-09 | T |
| FR-NET-010 | P2 | T | AT-NET-10 | T |
| FR-NET-011 | P1 | T | AT-NET-11 | T |
| FR-NET-012 | P3 | Not applicable until scheduled | AT-NET-12 | I |
| FR-DSK-001 | P1 | T, D | AT-DSK-01 | T, D |
| FR-DSK-002 | P1 | T | AT-DSK-02 | T |
| FR-DSK-003 | P1 | T, D | AT-DSK-03 | T, D |
| FR-DSK-004 | P1 | T, I | AT-DSK-04 | T, I |
| FR-DSK-005 | P1 | T, D | AT-DSK-05 | T, D |
| FR-DSK-006 | P1 | T, D | AT-DSK-06 | T, D |
| FR-DSK-007 | P1 | T | AT-DSK-07 | T |
| FR-DSK-008 | P1 | T, D | AT-DSK-08 | T, D |
| FR-DSK-009 | P1 | T | AT-DSK-09 | T |
| FR-DSK-010 | P1 | T | AT-DSK-10 | T |
| FR-DSK-011 | P1 | T | AT-DSK-11 | T |
| FR-DSK-012 | P1 | T | AT-DSK-12 | T |
| FR-DSK-013 | P2 | T, D | AT-DSK-13 | T, D |
| FR-DSK-014 | P2 | T | AT-DSK-14 | T |
| FR-DSK-015 | P1 | T | AT-DSK-15 | T |
| FR-APP-001 | P1 | T, I | AT-APP-01 | T, I |
| FR-APP-002 | P1 | I, T | AT-APP-02 | T, I |
| FR-APP-003 | P1 | T | AT-APP-03 | T |
| FR-APP-004 | P1 | I, T | AT-APP-04 | T, I |
| FR-APP-005 | P1 | I | AT-APP-05 | I |
| FR-APP-006 | P1 | T | AT-APP-06 | T |
| FR-APP-007 | P1 | T | AT-APP-07 | T |
| FR-SWM-001 | P1 | T | AT-SWM-01 | T |
| FR-SWM-002 | P1 | T | AT-SWM-02 | T |
| FR-SWM-003 | P1 | T | AT-SWM-03 | T |
| FR-SWM-004 | P1 | T, I | AT-SWM-04 | T, I |
| FR-SWM-005 | P1 | I, T | AT-SWM-05 | T, I |
| FR-SWM-006 | P1 | T | AT-SWM-06 | T |
| FR-SWM-007 | P2 | T | AT-SWM-07 | T |
| FR-UPD-001 | P1 | T | AT-UPD-01 | T |
| FR-UPD-002 | P1 | T | AT-UPD-02 | T |
| FR-UPD-003 | P1 | T | AT-UPD-03 | T |
| FR-UPD-004 | P1 | T | AT-UPD-04 | T |
| FR-UPD-005 | P1 | T | AT-UPD-05 | T |
| FR-UPD-006 | P1 | T | AT-UPD-06 | T |
| FR-UPD-007 | P1 | T | AT-UPD-07 | T |
| FR-UPD-008 | P1 | T | AT-UPD-08 | T |
| FR-UPD-009 | P1 | T, M | AT-UPD-09 | T, M |
| FR-UPD-010 | P1 | T | AT-UPD-10 | T |
| FR-UPD-011 | P1 | T | AT-UPD-11 | T, D |
| FR-UPD-012 | P1 | T, D | AT-UPD-11 | T, D |
| FR-UPD-013 | P1 | T, M | AT-UPD-12 | T, M |
| FR-UPD-014 | P1 | T | AT-UPD-13 | T |
| FR-UPD-015 | P1 | T | AT-UPD-14 | T |
| FR-UPD-016 | P1 | T | AT-UPD-15 | T |
| FR-UPD-017 | P1 | T | AT-UPD-16 | T |
| FR-UPD-018 | P2 | T | AT-UPD-17 | T |
| FR-UPD-019 | P3 | Not applicable until scheduled | AT-UPD-18 | I |
| FR-SEC-001 | P1 | T | AT-SEC-01 | T |
| FR-SEC-002 | P1 | T | AT-SEC-02 | T |
| FR-SEC-003 | P1 | T | AT-SEC-03 | T |
| FR-SEC-004 | P1 | T, D | AT-SEC-04 | T, D |
| FR-SEC-005 | P1 | T | AT-SEC-05 | T |
| FR-SEC-006 | P1 | T | AT-SEC-06 | T |
| FR-SEC-007 | P1 | T, I | AT-SEC-07 | T, I |
| FR-SEC-008 | P1 | T | AT-SEC-08 | T |
| FR-FIL-001 | P1 | T | AT-FIL-01 | T |
| FR-FIL-002 | P1 | T, D | AT-FIL-02 | T, D |
| FR-FIL-003 | P1 | T | AT-FIL-03 | T |
| FR-FIL-004 | P1 | T, I | AT-FIL-04 | T, I |
| FR-FIL-005 | P1 | T | AT-FIL-05 | T |
| FR-FIL-006 | P1 | T | AT-FIL-06 | T |
| FR-FIL-007 | P3 | Not applicable until scheduled | AT-FIL-07 | I |
| FR-BKP-001 | P1 | T | AT-BKP-01 | T |
| FR-BKP-002 | P1 | T, I, A | AT-BKP-02 | T, I, A |
| FR-BKP-003 | P1 | T | AT-BKP-03 | T |
| FR-BKP-004 | P1 | T, M | AT-BKP-04 | T, M |
| FR-BKP-005 | P1 | T | AT-BKP-05 | T |
| FR-BKP-006 | P1 | T | AT-BKP-06 | T |
| FR-BKP-007 | P1 | T, I | AT-BKP-07 | T, I |
| FR-BKP-008 | P1 | T | AT-BKP-08 | T |
| FR-BKP-009 | P2 | T | AT-BKP-09 | T |
| FR-BKP-010 | P3 | Not applicable until scheduled | AT-BKP-10 | I |
| FR-TRB-001 | P1 | T | AT-TRB-01 | T |
| FR-TRB-002 | P1 | T, R, I | AT-TRB-02 | T, R, I |
| FR-TRB-003 | P1 | T | AT-TRB-03 | T |
| FR-TRB-004 | P1 | T | AT-TRB-04 | T |
| FR-TRB-005 | P1 | I | AT-TRB-05 | I |
| FR-DOC-001 | P1 | T, I | AT-DOC-01 | T, I |
| FR-DOC-002 | P1 | I | AT-DOC-02 | I |
| FR-DOC-003 | P1 | I, T | AT-DOC-03 | T, I |
| FR-DOC-004 | P1 | I | AT-DOC-04 | I |
| FR-DOC-005 | P1 | T, I | AT-DOC-05 | T, I |
| FR-DOC-006 | P1 | T, I | AT-DOC-06 | T, I |

### 6.2 Non-functional requirements

| Requirement | Priority | Methods required | Items | Methods of the items |
|---|---|---|---|---|
| NFR-SEC-001 | P1 | T, I | AT-NFR-01 | T, I |
| NFR-SEC-002 | P1 | T, I | AT-NFR-02 | T, I |
| NFR-SEC-003 | P1 | T, I | AT-INS-18, AT-NFR-03 | T, I |
| NFR-SEC-004 | P1 | T, I | AT-INS-12, AT-INS-13, AT-SWM-04, AT-UPD-04, AT-NFR-04 | T, I |
| NFR-SEC-005 | P1 | T, I | AT-NFR-05 | T, I |
| NFR-SEC-006 | P1 | T, I | AT-NFR-06 | T, I |
| NFR-SEC-007 | P1 | T, I | AT-INS-17, AT-NET-08, AT-NFR-07 | T, I, A |
| NFR-SEC-008 | P1 | T, I | AT-INS-08 | T, I |
| NFR-SEC-009 | P1 | T | AT-NFR-08, Q-POWER | T, D |
| NFR-SEC-010 | P1 | T, I | AT-APP-04, AT-NFR-09 | T, I |
| NFR-SEC-011 | P1 | T, I | AT-NFR-10 | T, I |
| NFR-SEC-012 | P1 | T, R, B, I | AT-NFR-11 | T, R, I, B |
| NFR-SEC-013 | P1 | I, A | AT-NFR-12 | I, A |
| NFR-SEC-014 | P1 | I | AT-NFR-13 | I |
| NFR-SEC-015 | P1 | T, I | AT-NFR-14 | T, I |
| NFR-SEC-016 | P1 | T | AT-INS-10, AT-ACC-01 | T |
| NFR-SEC-017 | P1 | T, I | AT-NFR-15 | T, I |
| NFR-PRV-001 | P1 | T, I | AT-NFR-16 | T, I |
| NFR-PRV-002 | P1 | T, I | AT-NFR-16 | T, I |
| NFR-PRV-003 | P1 | T | AT-SEC-04 | T, D |
| NFR-PRV-004 | P1 | T, R | AT-TRB-02 | T, R, I |
| NFR-PRV-005 | P1 | T, I | AT-NFR-17 | T, I |
| NFR-PRV-006 | P1 | T, I | AT-NFR-18 | T, I |
| NFR-REL-001 | P1 | M, T | AT-INS-16, AT-UPD-12, AT-NFR-19 | T, M |
| NFR-REL-002 | P1 | T, R | AT-NFR-20 | T, R |
| NFR-REL-003 | P1 | T | AT-NFR-21 | T |
| NFR-REL-004 | P1 | T, R | AT-NFR-22 | T, R |
| NFR-REL-005 | P1 | T | AT-UPD-09, AT-NFR-23 | T, M |
| NFR-REL-006 | P1 | T, I | AT-NFR-24 | T, I |
| NFR-REL-007 | P1 | T, I | AT-NFR-25 | T, I |
| NFR-REL-008 | P1 | T, I | AT-SEC-08, AT-NFR-26 | T, I |
| NFR-PRF-001 | P1 | T | AT-NFR-27 | T |
| NFR-PRF-002 | P1 | T | AT-NFR-28 | T |
| NFR-PRF-003 | P1 | T, I | AT-INS-11, AT-NFR-29 | T, I |
| NFR-PRF-004 | P1 | T | AT-NFR-28 | T |
| NFR-PRF-005 | P1 | T, I | AT-NFR-30 | T, I |
| NFR-USA-001 | P1 | T, D | AT-NFR-31 | T, D |
| NFR-USA-002 | P1 | I | AT-NFR-32 | I |
| NFR-USA-003 | P1 | T, I | AT-INS-06, AT-NFR-33 | T, I |
| NFR-USA-004 | P1 | D, A | AT-NFR-34 | D, A |
| NFR-USA-005 | P1 | T | AT-INS-05, AT-NFR-35 | T, M |
| NFR-USA-006 | P1 | I | AT-NFR-36 | I |
| NFR-CMP-001 | P1 | T | AT-NFR-37 | T |
| NFR-CMP-002 | P1 | T | AT-NFR-38 | T |
| NFR-CMP-003 | P1 | T | AT-NFR-39 | T |
| NFR-CMP-004 | P1 | T, I | AT-NFR-40 | T, I |
| NFR-CMP-005 | P1 | T | AT-NFR-41 | T |
| NFR-CMP-006 | P1 | T | AT-NFR-42 | T |
| NFR-MNT-001 | P1 | I, T | AT-NFR-43 | T, I |
| NFR-MNT-002 | P1 | T | AT-NFR-44 | T |
| NFR-MNT-003 | P1 | T | AT-NFR-45 | T |
| NFR-MNT-004 | P1 | T, I | AT-NFR-46 | T, I |
| NFR-MNT-005 | P1 | T | AT-NFR-47 | T |
| NFR-MNT-006 | P1 | I | AT-NFR-48 | I |
| NFR-MNT-007 | P1 | I, T | AT-NFR-49 | T, I |
| NFR-MNT-008 | P2 | T | AT-NFR-50 | T |
| NFR-LIC-001 | P1 | T, I | AT-NFR-51 | T, I |
| NFR-LIC-002 | P1 | T, I | AT-NFR-52 | T, I |
| NFR-LIC-003 | P1 | I, A | AT-NFR-53 | I, A |
| NFR-LIC-004 | P1 | I | AT-NFR-54 | I |
| NFR-LIC-005 | P1 | I, T | AT-NFR-55 | T, I |
| NFR-LIC-006 | P1 | I, A | AT-NFR-56 | I, A |
| NFR-LIC-007 | P1 | T, I | AT-NFR-57 | T, I |

### 6.3 Hardware requirements

| Requirement | Priority | Methods required | Items | Methods of the items |
|---|---|---|---|---|
| HW-001 | P1 | D, T | Q-BOOT | T, D |
| HW-002 | P1 | D, T | Q-CPU | T, D |
| HW-003 | P1 | D, T | Q-GFX | T, D |
| HW-004 | P1 | D | Q-DISP | D |
| HW-005 | P1 | D, T | Q-WIFI | T, D |
| HW-006 | P1 | D | Q-AUDIO | D |
| HW-007 | P1 | D, T | Q-ETH | T, D |
| HW-008 | P1 | D, T | Q-POWER | T, D |
| HW-009 | P1 | D | Q-HIB | D |
| HW-010 | P1 | D, T | Q-STOR | T, D |
| HW-011 | P1 | D | Q-USB | D |
| HW-012 | P1 | D | Q-CAM | D |
| HW-013 | P1 | T, I | AT-INS-03, AT-DOC-04, Q-LIMITS | T, I |
| HW-014 | P1 | T, I | AT-INS-14, AT-FBS-03, Q-FW | T, D, I |
| HW-015 | P1 | T | AT-NFR-58 | T |
| HW-016 | P1 | I | AT-DOC-04 | I |
| HW-017 | P1 | T | AT-INS-03, AT-TRB-01, Q-LIMITS | T, I |

### 6.4 Accessibility and localization requirements

| Requirement | Priority | Methods required | Items | Methods of the items |
|---|---|---|---|---|
| AX-001 | P1 | T | AT-AX-01 | T |
| AX-002 | P1 | T, I | AT-AX-02 | T, I |
| AX-003 | P1 | T, I | AT-AX-03 | T, I |
| AX-004 | P1 | T, I | AT-AX-04 | T, I |
| AX-005 | P1 | I | AT-AX-05 | I |
| AX-006 | P1 | D, T | AT-AX-06 | T, D |
| AX-007 | P1 | D | AT-AX-07 | D |
| AX-008 | P1 | D, T | AT-AX-08 | T, D |
| AX-009 | P1 | T, I | AT-AX-09 | T, I |
| AX-010 | P1 | T | AT-AX-10 | T |
| AX-011 | P1 | I, T | AT-AX-11 | T, I |
| AX-012 | P1 | T, I | AT-AX-12 | T, I |
| AX-013 | P1 | T | AT-AX-13 | T |
| AX-014 | P1 | T | AT-AX-14 | T |
| AX-015 | P2 | D | AT-AX-15 | D |
| AX-016 | P1 | I | AT-AX-16 | I |
| AX-017 | P2 | I | AT-AX-17 | I |
| AX-018 | P2 | D | AT-AX-18 | D |
| AX-019 | P3 | D | AT-AX-19 | D |
| AX-020 | P1 | T, I | AT-AX-20 | T, I |
| AX-021 | P2 | D | AT-AX-21 | D |
| LN-001 | P1 | T, I | AT-LN-01 | T, I |
| LN-002 | P1 | T, I | AT-LN-02 | T, I |
| LN-003 | P1 | T, R | AT-LN-03 | T, R |
| LN-004 | P1 | T | AT-LN-04 | T |
| LN-005 | P1 | D, T | AT-LN-05 | T, D |
| LN-006 | P1 | T | AT-LN-06 | T |
| LN-007 | P1 | I, T | AT-LN-07 | T, I |
| LN-008 | P1 | T | AT-LN-08 | T |
| LN-009 | P1 | T, I | AT-LN-09 | T, I |
| LN-010 | P1 | T, I | AT-LN-10 | T, I |
| LN-011 | P1 | I | AT-LN-11 | I |
| LN-012 | P3 | T, I | AT-LN-12 | T, I |
| LN-013 | P1 | T, I | AT-LN-13 | T, I |

### 6.5 Summary

| Requirement document | Requirements | Of priority P1 | Requirements with at least one item |
|---|---|---|---|
| KOS-REQ-01 | 133 | 121 | 133 |
| KOS-REQ-02 | 63 | 62 | 63 |
| KOS-REQ-03 | 17 | 17 | 17 |
| KOS-REQ-04 | 34 | 28 | 34 |
| Total | 247 | 228 | 247 |

| Items | Number |
|---|---|
| Acceptance test cases in the thirteen groups of section 4 | 130 |
| Verification items `AT-NFR` | 58 |
| Verification items `AT-AX` | 21 |
| Verification items `AT-LN` | 13 |
| Qualification items of KOS-OPS-03 | 14 |
| Total | 236 |

## 7. Acceptance of a release

This document defines how each requirement is verified. Whether a release is published is decided under [KOS-PMG-05](../project/release-readiness.md), which defines the release readiness criteria, the review, the waivers, and the release readiness record. The relation between the two documents is as follows.

| Subject | Rule | Defined in |
|---|---|---|
| Items executed for a release | Every item of the traceability matrix whose requirement has priority P1, and every item for another requirement that the release includes. | RRC-01; section 2.6 |
| Machines | The virtual reference machine and every Tier 1 reference machine. For the publication of an upgrade path, the group AT-INS is excluded. | RRC-02; section 2.5 |
| Artifacts under test | The release candidate proposed for approval, on the baseline release. Results on development snapshots, earlier candidates, and development previews are not evidence. | KOS-PMG-05, section 3 |
| Failed items | Each failure is a defect with a severity class. A requirement that is not met needs a waiver of the project owner, and the limitation is published. | [KOS-OPS-04](../operations/quality-assurance.md), section 5; KOS-PMG-05, section 5 |
| Order of the work | The release candidate cycle. | KOS-OPS-04, section 10 |
| Records | The record of every item, as section 2.9 specifies, in the release readiness record. | KOS-PMG-05, section 6 |
| Hardware | The qualification records of the reference machines and the qualified hardware list. | [KOS-OPS-03](../operations/hardware-qualification.md) |
| Changes to this document | An item is changed together with the requirement or the specification from which it derives (NFR-MNT-006). The matrix is generated again, and the traceability check of AT-NFR-49 is repeated. | Section 6 |

A passed item shows that the stated behavior was observed in the stated environment, for the cases that were executed. It does not show the behavior for other hardware, other configurations, or other inputs. Statements about a release use the vocabulary of [KOS-SEC-04](../security/formal-methods.md), section 3, for the method that produced the evidence.

<!-- source-links -->
[S-MAN-ACPIBTN]: ../reference/sources.md#s-man-acpibtn
[S-MAN-AUDIO-VIDEO]: ../reference/sources.md#s-man-audio-video
[S-MAN-KTRACE]: ../reference/sources.md#s-man-ktrace
[S-MAN-MAN]: ../reference/sources.md#s-man-man
[S-MAN-NC]: ../reference/sources.md#s-man-nc
[S-MAN-NETSTAT]: ../reference/sources.md#s-man-netstat
[S-MAN-NTPCTL]: ../reference/sources.md#s-man-ntpctl
[S-MAN-PFCTL]: ../reference/sources.md#s-man-pfctl
[S-MAN-PKG-CHECK]: ../reference/sources.md#s-man-pkg-check
[S-MAN-PKG-INFO]: ../reference/sources.md#s-man-pkg-info
[S-MAN-RCCTL]: ../reference/sources.md#s-man-rcctl
[S-MAN-SHA256]: ../reference/sources.md#s-man-sha256
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-TCPDUMP]: ../reference/sources.md#s-man-tcpdump
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-SRC-PKG-SAMPLE]: ../reference/sources.md#s-src-pkg-sample
[S-SRC-PS]: ../reference/sources.md#s-src-ps
[S-W3C-WCAG22]: ../reference/sources.md#s-w3c-wcag22
[S-W3C-WCAG2ICT]: ../reference/sources.md#s-w3c-wcag2ict
