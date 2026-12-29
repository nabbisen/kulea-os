# Development Backlog

| Field | Value |
|---|---|
| Document ID | KOS-PMG-04 |
| Version | 1.0.5 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document lists the work that follows the documentation baseline: the validation tasks that obtain evidence still missing (section 3) and the implementation backlog in priority order (section 4). The order of phases and their gates are defined in [KOS-PMG-01](roadmap.md).

The state of the work is not kept in this document. `ROADMAP.md` at the top of the repository states which validation tasks are complete, the directory `validation/` holds their records, and the directory `rfcs/` holds the work in progress. Implementation items start only after the decisions on which they depend are Accepted ([KOS-PMG-02](decisions.md), section 6).

## 2. Rules

1. A validation task (`VT-NNN`) answers a stated question with evidence. Its result is a written record with the procedure, the environment, the baseline release, the date, and the observations. A prototype built for a validation task is discarded after the task. It is not the start of a product component.
2. A validation task is complete when its exit evidence exists and has been reviewed. A negative result is a valid completion and triggers the alternative named in the related ADR.
3. A backlog item (`BL-NNN`) is implemented against a written specification (DP-9) and is complete when its tests pass at the assurance level assigned to its component (KOS-ARC-01, section 6).
4. Priority classes: **A** is a precondition of a decision at gate G1 or G2. **B** is required before the first release candidate. **C** may follow the first general release. Where an ADR names a task of priority B or C, the task verifies the decided approach after the decision, and the ADR is accepted with the task as a recorded condition (KOS-PMG-02, section 3).
5. New items are added through the change process of [KOS-REF-03](../reference/conventions.md), section 11. Identifiers are never reused.
6. This backlog lists the work and its order. It does not assign it. An approved item is elaborated and assigned through the project's RFC process, in units that are reviewable on their own.

## 3. Validation tasks

All validation tasks run on the baseline release, on amd64 unless stated, in a virtual machine or on a physical machine as the task requires.

### 3.1 Installation, storage, and recovery

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-001 | Installer prototype: run the unmodified OpenBSD installation script in a changed root inside a live environment, with a response file held in memory. | A virtual machine installed without and with disk encryption by this method. The base conformance comparison (VT-027) of the result against a standard installation. A list of every point at which the script assumes the ramdisk environment. The network interfaces that the kernel of the installation environment attaches, compared with those of the installed system. | ADR-0012, FR-INS | A |
| VT-002 | Live installation medium: start the standard kernel from a read-only medium with a graphical session that runs one program. | A bootable image built from official file sets and packages only. Its size, its start time on two machines, and the list of files that differ from the official sets. | ADR-0012, ADR-0023, NFR-PRF-003 | A |
| VT-003 | Standard installer path: text installer with a site set and first-start configuration. | An installation that reaches the specified default configuration through the site set and `rc.firsttime`, with the list of installer questions the user still answers. The run of the apply script of KOS-ARC-08 inside the changed root of the installed system, including its service and ruleset steps. Whether the root password entered at the text installer authenticates anywhere after the site script has run. | ADR-0012, ADR-0017, FR-INS-020 | A |
| VT-004 | Storage layout and minimum resources. | Disk use per filesystem of the default installation after the initial update. The `disklabel(8)` template derived from it. Memory use of the default session with the reference workload. Proposed minimum disk and memory sizes. | ADR-0013, NFR-PRF-001 | A |
| VT-005 | Disk encryption operations. | Passphrase change through `bioctl(8)` with input on standard input. Hibernation and resume with encryption. The characters accepted at the boot loader passphrase prompt for each selectable keyboard layout. Whether the key of a CRYPTO volume stays in memory while the computer is suspended. The state of the volume after a passphrase change that a loss of power interrupts (WF-02). Hibernation on a system without disk encryption. | ADR-0013, FR-SEC-002, LN-004 | A |
| VT-006 | Interruption of installation and upgrade. | For each step boundary of installation and of release upgrade, the state of a virtual machine after power is removed, and the recovery procedure that returns it to a consistent state. For the base system upgrade, the procedure with each source of an installation kernel of the target release, without and with disk encryption (KOS-ARC-05, section 7.5). The state of each managed configuration file after an interrupted configuration change (WF-10). | NFR-REL-001, WF-01, WF-06, WF-10 | B |

### 3.2 Updates, packages, and release upgrade

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-007 | Update mechanics. | For `syspatch(8)`, `dbupdate(8)` on a system with the base patch that provides it, `pkg_add(1)`, and `fw_update(8)`: the options for a check without change, the output formats and exit statuses under success and under each failure, the conditions that require a restart, and the behavior when one step fails. The installation of firmware with `fw_update -p` from a local copy of the firmware directory. The source from which the description of a base patch is obtained (FR-UPD-003), the duration and data volume of one check, the repair of a package operation that a loss of power interrupted, and the way in which the applications to restart are determined. The dry run of a package installation started by a user without privilege, and the agreement of the package index used for the search with the content of the repositories (KOS-ARC-06, section 9). The check commands whose duration the performance indicator for the update check measures (KOS-OPS-04, section 6.3). | ADR-0004, ADR-0032, FR-UPD, FR-SWM | A |
| VT-008 | Release upgrade rehearsal from the previous OpenBSD release to the baseline release, with the default configuration and deviations applied. | A completed upgrade without and with disk encryption. The behavior of `sysmerge(8)` for each entry of the deviation register. The package update after the upgrade, and the state of the system between the restart into the new base system and the end of the package update. The run of the completion script at the first start. The report of `sysmerge -b`. Elapsed time and required free space, including the case of a full download filesystem. The working time of the rehearsal, as the first estimate for the intervals of the release alignment objective (ADR-0002). | ADR-0002, ADR-0017, NFR-CMP-003 | A |
| VT-009 | kulea package repository. | A signed test repository. Observed behavior of `pkg_add(1)` with two repositories in the package path, with name-scoped requests, and with a key of the following release series. A test port from a project ports directory with an account, a service script, and a sample file, built with and without the added line of the account registry (ADR-0021). The delivery and the rollover of the trust anchors by the package tools. | ADR-0005, ADR-0020, ADR-0021 | A |
| VT-010 | Offline package installation from media. | The dependency closure of the default desktop profile and the default application set, its size, and an installation from a local package directory without network access with signatures verified. | ADR-0012, ADR-0030, NFR-PRF-003 | A |
| VT-011 | Reproducibility of kulea package builds. | A comparison of two builds of a test package on separately installed hosts, made on the packages before they are signed, with the causes of every difference. | NFR-MNT-008, ADR-0021 | C |

### 3.3 Privilege, accounts, and session

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-012 | Privileged Helper prototype. | A two-process daemon that accepts a request on a local socket, identifies the peer, authenticates through BSD Authentication, and runs under `pledge(2)` and `unveil(2)`. The promise and path sets found necessary. The method that identifies the local session user, including a connection that stays open while the session ends and another user signs in. The state of the service account after the package is removed. Whether `passwd(1)` accepts a new password on standard input without a controlling terminal, and the method that replaces it if not. The session record programs with automatic sign-in, after an abnormal end of the session, and after an abnormal end of the display manager. `getpeereid(3)` for processes of the session. The promise and path sets for one operation of each kind. The descriptor process with `ftp(1)` and `signify(1)` under the service account. | ADR-0008, ADR-0028, NFR-SEC-006 | A |
| VT-013 | Session power actions and lock before suspend. | For each suspend path (session menu, lid, power button, `zzz(8)`, idle): whether the session is locked on resume, in a configuration without ConsoleKit2 and polkit and in a configuration with them. Shutdown and restart through the `_shutdown` group. The hibernation hook, the automatic action at the critical battery level, the power button configured for suspend, the behavior with a stopped lock request receiver, and the behavior without `apmd(8)`. The authorization rules and the running services of polkit and ConsoleKit2 in each configuration. | ADR-0008, ADR-0009, NFR-SEC-009, ADR-0031 | A |
| VT-014 | Login class and resource limits. | The limits with which the default browser and the office suite operate under the reference workload, and confirmation that a class supplied in `/etc/login.conf.d/` applies to sessions started by the display manager. | ADR-0028 | A |

### 3.4 Desktop, accessibility, localization, applications

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-015 | Xfce profile integration. | A session started by `xenodm(1)` with a configuration supplied through its configuration option. Operation of panel, notifications, power manager, mixer, and screen locker. System-wide defaults applied from `/etc/xdg` and from the defaults directories that KOS-ARC-08 places ahead of it, including the settings store of Xfce. Memory and processor use at idle. The polkit and ConsoleKit2 daemons that run in a default session, and the set-user-ID files that the default package set adds. Selection of the output device in the mixer, and the volume keys with a USB audio device. The notification log. Brightness control. The key combination of the sign-in widget that disables access control, shown to be without effect. A refused sign-in of root. Camera and microphone in the default browser, and sound from the browser and from the media player. The X server on a firmware frame buffer with the aperture setting of the baseline release. | ADR-0009, ADR-0011, ADR-0016, ADR-0024 | A |
| VT-016 | niri profile integration. | A session with panel, notifications, screen lock, idle handling, and keyboard layout, started by each candidate login path. The device access model on the baseline release. Behavior in a virtual machine without accelerated graphics. Device access from a remote login, the return to the sign-in screen when the compositor ends, the lock request receiver under Wayland, and a measure of the integration work. | ADR-0010 | C |
| VT-017 | GUI toolkit prototype. | A GTK 4 program written with gtk4-rs, built offline with the baseline Rust toolchain, that runs under `pledge(2)` and `unveil(2)`, is read by the screen reader, accepts input from the input method, and whose memory use is recorded. The means by which its interface is tested without a display and through the accessibility interface (KOS-SEC-05). | ADR-0007, AX-002, LN-005 | A |
| VT-018 | Accessibility stack. | Audible speech from the screen reader in an Xfce session. Operation of magnification, sticky keys, slow keys, bounce keys, and pointer control from the keyboard. An evaluation of the packaged on-screen keyboard. The installed size of the screen reader with its dependencies, the cost of the accessibility interface when it is enabled by default, whether magnification follows the keyboard focus, and how an automated test records the text that the screen reader sends to the speech service. | ADR-0024, AX-006 to AX-008, AX-018 | A |
| VT-019 | Japanese localization stack. | Japanese text entry with each candidate framework and engine in the applications of LN-005. Font coverage. The session environment required. Display of Japanese text by the sign-in screen. A comparison of the engines on a reference text. A single indicator for layout and input method. The files and sockets that the framework and the engine create. The confinement of the default browser with the framework in use. Each selectable keyboard layout on the console, at the sign-in screen, and in the session. The behavior of a confined GTK 4 program when the daemon of the framework starts again: in VT-017 a restart of IBus ended the program, and a restart of fcitx5 did not. | ADR-0025, LN-005, LN-013 | A |
| VT-020 | Default application evaluation. | For each function of FR-APP-001: the candidates, their versions in the release and in the updated stable packages over one release cycle, their shipped confinement, and their size. The channels through which OpenBSD announces updated packages, as input to the advisory procedure (NFR-SEC-014). For each candidate media application, the libraries of its dependency closure whose ports state patent or legal restrictions (KOS-OPS-06, section 7). The interface language of the browser and of the email client after each update of the cycle (RSK-23). The behavior of the browser for a downloaded file, a mail link, printing to a file, and an upload from outside the permitted directories. The `pledge(2)` and `unveil(2)` state of each default application. The media formats and patent or redistribution statements in the dependency closure of the media player. | ADR-0030, ADR-0022 | A |
| VT-021 | Removable media handling. | Attach, use, and removal of storage with each filesystem of FR-FIL-004 through the packaged automounter, with the mount options, ownership, and behavior on removal without eject. The verification items of ADR-0031, section 8, among them a session without ConsoleKit2 and polkit, a locked screen, and a filesystem that was not unmounted cleanly. | ADR-0031, ADR-0009, FR-FIL | A |
| VT-022 | Printing. | The services, open sockets, and firewall rules that printing to a network printer requires. | FR-DSK-013 | C |

### 3.5 Network and services

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-023 | Network configuration mechanics. | Scan, join, forget, and roaming between stored networks through `ifconfig(8)` and `hostname.if(5)`. Events delivered on the routing socket. Behavior on a network that requires sign-in through a web page, on a network that offers WPA2 and WPA3, and with manual addressing. Scans while a network is joined, for each wireless driver of the reference machines, and the routing messages after resume. A `hostname.if(5)` line that carries the network name and the key in hexadecimal form, applied by `netstart(8)`. | ADR-0014, FR-NET | A |
| VT-024 | Default packet filter ruleset. | The specified ruleset loaded on a test system, with address configuration over IPv4 and IPv6 operating and every unsolicited inbound connection blocked. The method that compares the loaded ruleset with the specified one, the start of the system with a ruleset that does not load, and the change of a service rule while connections are established. | ADR-0015, NFR-SEC-002 | A |
| VT-026 | Network connection inventory. | A 24-hour traffic capture of a newly installed system and the resulting list of destinations and purposes, and a comparison of the sockets of that system with the socket inventory of KOS-ARC-07, section 3. A capture from the first start of an installed system, a capture of an installation with the graphical Installer, and a capture with the scheduled update check turned off. A capture of the default browser and of the default email client, each started in a new account and left without input for one hour, with the configuration file that controls each function that opens a connection. | ADR-0027, NFR-PRV-002, NFR-SEC-001, ADR-0030 | B |

### 3.6 Trust, conformance, and baseline facts

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-025 | Signing key procedure rehearsal with test keys. | A written record of key generation, image and package signing, rotation to the next series, and a simulated compromise, performed by two people on offline equipment. The duration of a signing session, and a trial of the published image verification procedure on OpenBSD and on one other operating system (NFR-SEC-017). | ADR-0020, NFR-SEC-013, NFR-SEC-017 | B |
| VT-027 | Base conformance test. | A procedure that compares an installed system with the official file sets, and the classification of every differing file as relinked, generated by the installer, or a deviation. | ADR-0001, NFR-CMP-001 | A |
| VT-039 | Re-verification of source-derived facts. | Each fact in this documentation set that was taken from the development source tree, checked against the OpenBSD 8.0 release branch, and each fact about Xenocara checked against its sources. In particular: every fact about the installation script, whose examined revision postdates the release; the console scripts of `xenodm`, which were changed after the release; the ownership and mode of the video device nodes; the group that a console session receives; the port files of the default browser; the requests of the installation script to the mirror list host; the default `ntpd.conf`; the names by which `glxinfo` reports software rendering; and the options of the X tools that the qualification uses. | KOS-FND-04 section 3, KOS-REQ-03, ADR-0011, ADR-0016, ADR-0027 | A |
| VT-044 | Classification of the installed objects that no file set contains. | A procedure that judges every object of an installed system that no official file set and no installed base patch contains. An object in a directory of the base system is assigned to the mechanism of the baseline release that writes it, with the place in the release sources, or to an entry of the deviation register, or it is reported. A statement of which directories the procedure treats as directories of the base system, and how it treats the others (packages, system state, user data). The result on a standard installation of the baseline release after the first start and after all base patches, with no object reported. A demonstration that a program added to a directory of the base system fails the base conformance test (VT-027 and VT-044). | ADR-0001, NFR-CMP-001, KOS-ARC-02 sections 3.2 and 6.1 | A |

### 3.7 Languages and verification tools

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-028 | TLC pilot. | One workflow model checked with TLC on an OpenBSD host with a packaged Java runtime and on a Linux host, with the configuration, the number of states, and the run time. The way in which transition sequences of the model are obtained for the trace tests of the implementation. | ADR-0018, ADR-0019 | A |
| VT-029 | Kani pilot. | Harnesses for a parser of the core library checked in the Linux lane with the pinned toolchain, with bounds, run time, and the classes of defect found or excluded. | ADR-0018, NFR-SEC-012 | A |
| VT-030 | Property-test and fuzzing pilot. | Property-based tests executed on OpenBSD with the baseline toolchain. A fuzzing campaign of the same parser in the Linux lane. An evaluation of the packaged fuzzer on OpenBSD with Rust code, and of a mutation testing tool. | ADR-0018, ADR-0019 | B |
| VT-031 | Rust toolchain constraints. | The effective compiler settings of a package built through the ports cargo module, an offline build from vendored sources, and the rule for the minimum supported compiler version. Whether the compiler version changes in the updated stable packages during a release. Coverage instrumentation with the packaged compiler. The build of the dependency review tools with the packaged toolchain. | ADR-0006, NFR-MNT-003 | A |
| VT-032 | Build and test environment. | Isolated build hosts for the baseline release, and a QEMU test rig in which an OpenBSD guest with a graphical session is installed and operated by an automated test. The input, capture, and result transfer mechanics of the rig (KOS-OPS-02, section 2.4), and the evaluation of the job schedulers against the criteria of KOS-OPS-02, section 2.6. The four variants of the virtual reference machine with their device models, among them a wireless adapter without a driver and an adapter whose firmware is not on the media. A display of 1366 by 768 pixels. The record of the QEMU version and of the firmware image. | ADR-0019, HW-015 | A |
| VT-033 | Installation image assembly. | An image assembled from official file sets, official packages, and test kulea packages without building OpenBSD from source, with the official sets verified against their signed checksum file during assembly. The collection and verification of the package set, the rejection of an input that comes from a snapshot directory, and the firmware interfaces (UEFI, legacy BIOS) through which the assembled image starts. | ADR-0012, KOS-OPS-01 | A |

### 3.8 Hardware

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-034 | Reference machine selection and first qualification run. | Three amd64 models selected under KOS-REQ-03, section 6, each with a qualification record against the baseline release with Xfce installed from packages. The record includes the behavior of devices without a driver (Bluetooth adapters, fingerprint readers) and of touchscreens. How the camera test page of the qualification is served, and how the microcode revision that a firmware package installs is read. | ADR-0003, HW-001 to HW-014 | A |
| VT-035 | arm64 feasibility snapshot. | For one Apple Silicon model and one Raspberry Pi 4: installation by the standard installer, start of an Xfce session, and the list of functions that operate. The system time after the first start without a network on a board without a battery-backed clock. | ADR-0003 | C |
| VT-041 | Performance baselines. | The indicators of NFR-PRF-002 measured on the reference machines with the default profile. | NFR-PRF-002, NFR-PRF-004 | B |

### 3.9 Legal, usability, and documentation

| ID | Task | Exit evidence | Informs | Priority |
|---|---|---|---|---|
| VT-036 | Firmware license review. | For each firmware file considered for the installation media: its license text and the conclusion on redistribution. | ADR-0022, NFR-LIC-003 | B |
| VT-037 | Source-availability procedure. | The mapping from each package on the media to its source archives, the size of the archive for one release, and a completed retrieval test. | NFR-LIC-005 | B |
| VT-038 | Name and mark assessment. | A search for conflicting uses of the project name, and a recorded position on the use of the OpenBSD name and artwork in kulea OS materials. | ADR-0022, NFR-LIC-006 | A |
| VT-040 | Backup engine validation. | Backup, verification, and restore of the reference data set with the packaged engine to removable storage in each offered filesystem, with interruption at each stage, and a restore on a second operating system. The exit status for files that could not be read. A comparison of the packaged graphical backup program that operates the same engine with the requirements of FR-BKP (DP-2). | ADR-0029, FR-BKP | A |
| VT-042 | Usability walkthrough protocol pilot. | The protocol of NFR-USA-004 applied once to a prototype workflow, with the revised protocol. | NFR-USA-004 | C |
| VT-043 | Documentation pipeline. | The documentation set built with mdBook, a packaged user guide skeleton, and the translation workflow for one page. | FR-DOC-001, LN-011 | B |

## 4. Implementation backlog

The items are grouped by phase and listed in priority order within each phase. An item names the component of the inventory it implements and the specification that governs it.

### 4.1 Phase 0 — Foundation

| ID | Item | Depends on |
|---|---|---|
| BL-001 | Review and approval of the documentation baseline by the project owner. | — |
| BL-002 | Decisions at gate G0 (KOS-PMG-02, section 5.2). | BL-001 |
| BL-003 | Establishment of the RFC lifecycle policy, the RFC directory, and the structure and storage conventions of developer handoffs that the project rules refer to. | BL-001 |
| BL-004 | Publication setup for the documentation set (mdBook build and the consistency checks of this baseline). Complete: the book is published from the trunk, and the checks are in the repository (KOS-REF-03, section 12). | BL-001 |
| BL-005 | Public contribution policy and code of conduct for contributors outside the project team, consistent with the roles of KOS-FND-01, section 6, and the contributor terms of KOS-OPS-06, section 9. | BL-001 |

### 4.2 Phase 1 — Feasibility validation

Phase 1 consists of the validation tasks of priority A in section 3, in this order:

1. VT-032, VT-039, VT-027, VT-044 (environment, baseline facts, and base conformance).
2. VT-015, VT-013, VT-014, VT-017, VT-012 (desktop profile, session, toolkit, privilege).
3. VT-007, VT-008, VT-009, VT-010 (updates, upgrade, repository, offline packages).
4. VT-001, VT-002, VT-003, VT-033, VT-004, VT-005 (installation and storage).
5. VT-023, VT-024, VT-021, VT-040 (network, firewall, removable media, backup).
6. VT-018, VT-019, VT-020 (accessibility, localization, applications).
7. VT-028, VT-029, VT-031 (verification tools and toolchain).
8. VT-034, VT-038 (reference machines, name and marks).

| ID | Item | Depends on |
|---|---|---|
| BL-010 | Validation report for Phase 1 with the result of every task and the resulting changes to ADRs and requirements. | Validation tasks of priority A |
| BL-011 | Decisions at gate G1. | BL-010 |
| BL-012 | Supplement to the project's development and test rules for OpenBSD build and test hosts (input automation, capture, and resource limits), written from the results of VT-032. | VT-032 |

### 4.3 Phase 2 — Distribution layer on a standard OpenBSD installation

| ID | Item | Component | Governing documents | Depends on |
|---|---|---|---|---|
| BL-020 | Repositories, coding standards, static checks, and the continuous integration lanes, with the selection of the job scheduler and of the hosting of the source repository against the criteria of KOS-OPS-02, section 2.6. | KC-18, KC-19 | KOS-ARC-03, KOS-OPS-02 | BL-011 |
| BL-021 | Specifications and TLA+ models for WF-08 (privileged operation request), WF-10 (configuration change), WF-05 (routine update), WF-04 (package installation and removal), and WF-07 (trust anchor management and signature verification). Each model precedes the implementation of the component that it covers. | KC-20 | KOS-SEC-04 | BL-011 |
| BL-022 | Core library: request grammar, parameter validators, configuration file parsers and writers, release descriptor parser, with property tests and bounded verification harnesses. | KC-10 | KOS-ARC-03, KOS-SEC-03 | BL-020, BL-021 |
| BL-023 | Platform library: bindings for `pledge(2)`, `unveil(2)`, BSD Authentication, the routing socket, and device controls. | KC-11 | KOS-ARC-03 | BL-020 |
| BL-024 | Privileged Helper with the class A operations. | KC-08 | KOS-SEC-03 | BL-022, BL-023 |
| BL-025 | Default configuration package: service set, packet filter ruleset, login class, display manager configuration, trust anchors. | KC-12 | KOS-ARC-07, KOS-ARC-08 | BL-011 |
| BL-026 | Xfce profile packages and session defaults. | KC-13, KC-15 | KOS-ARC-04 | BL-025 |
| BL-027 | Base, package, protection, and socket conformance suites. | KC-19 | KOS-SEC-05 | BL-025 |
| BL-028 | Privileged Helper class B and class C operations, added per Settings module. | KC-08 | KOS-SEC-03 | BL-024 |
| BL-029 | Settings: network module. | KC-05 | KOS-ARC-07 | BL-024 |
| BL-030 | Session Agent with the network status item. | KC-09 | KOS-ARC-04 | BL-024, BL-026 |
| BL-031 | Update Manager for routine updates, with update history. | KC-04 | KOS-ARC-06 | BL-028 |
| BL-032 | Settings: accounts, security, language and keyboard, date and time modules. | KC-05 | KOS-ARC-08, KOS-SEC-03 | BL-028 |
| BL-033 | kulea package repository with test keys, and the packaging of all components. | KC-18 | KOS-ARC-06, KOS-OPS-01 | BL-020 |
| BL-034 | Backup, preceded by the specification and TLA+ model for WF-09 (backup and restore). | KC-06, KC-20 | KOS-ARC-05, KOS-SEC-04 | BL-030 |
| BL-035 | Hardware Report. | KC-07 | KOS-ARC-08 | BL-022 |
| BL-036 | Setup Assistant. | KC-03 | KOS-ARC-05 | BL-029, BL-031 |
| BL-037 | Automated acceptance tests on the virtual reference machine for the use cases implemented in this phase. | KC-19 | KOS-REQ-05 | BL-026 |
| BL-038 | User guide, first edition, with the mechanism disclosure of FR-DOC-002. | KC-14 | KOS-REQ-01 | BL-029 to BL-036 |

The result of Phase 2 is a development preview: a set of kulea packages that is installed on a standard OpenBSD installation.

### 4.4 Phase 3 — Installation media and Installer

| ID | Item | Component | Governing documents | Depends on |
|---|---|---|---|---|
| BL-050 | Decisions at gate G2. | — | KOS-PMG-02 | BL-010 |
| BL-051 | Specifications and TLA+ models for WF-01 (installation), WF-02 (disk passphrase change), and WF-03 (boot and recovery). | KC-20 | KOS-SEC-04 | BL-050 |
| BL-052 | Installation back end: installation plan validation, disk layout arithmetic, response-file generation, with bounded verification harnesses. | KC-02 | KOS-ARC-05 | BL-051 |
| BL-053 | Media builder and image signing with test keys. | KC-17 | KOS-OPS-01, KOS-SEC-06 | BL-050 |
| BL-054 | Standard installer path: site set and first-start configuration. | KC-12 | KOS-ARC-05 | BL-053 |
| BL-055 | Installer front end. | KC-01 | KOS-ARC-05 | BL-052, BL-053 |
| BL-056 | Offline package set on the media. | KC-17 | KOS-ARC-06 | BL-053 |
| BL-057 | Fault-injection and acceptance tests for installation. | KC-19 | KOS-SEC-05, KOS-REQ-05 | BL-055 |
| BL-058 | Disk passphrase change in Settings. | KC-05, KC-08 | KOS-SEC-03 | BL-051 |

### 4.5 Phase 4 — Hardening and qualification

| ID | Item | Governing documents | Depends on |
|---|---|---|---|
| BL-070 | Release upgrade workflow in the Update Manager, with the WF-06 model and the upgrade rehearsal. | KOS-ARC-06, KOS-SEC-04 | BL-031 |
| BL-071 | Remaining validation tasks of priority B. | Section 3 | — |
| BL-072 | Hardware qualification of the reference machines and publication format of the qualified hardware list. | KOS-OPS-03 | BL-055 |
| BL-073 | Accessibility evaluation and conformance statement. | KOS-REQ-04, KOS-OPS-04 | BL-055 |
| BL-074 | Completion and review of the translations of each additional language. | KOS-REQ-04 | BL-055 |
| BL-075 | Security review of the Privileged Helper and the installation back end, and review of the threat model. | KOS-SEC-01, KOS-SEC-03 | BL-055 |
| BL-076 | Performance measurement and approval of budgets. | KOS-OPS-04 | BL-072 |
| BL-077 | Usability walkthroughs. | KOS-OPS-04 | BL-055 |
| BL-078 | Key ceremony for the first release series, and decisions at gate G3. | KOS-SEC-06, KOS-PMG-02 | BL-071 |
| BL-079 | Release candidates, each evaluated against the release readiness criteria. | KOS-PMG-05 | BL-070 to BL-078 |

### 4.6 Phase 5 — First general release

| ID | Item | Governing documents | Depends on |
|---|---|---|---|
| BL-090 | Release readiness review and project-owner approval. | KOS-PMG-05 | BL-079 |
| BL-091 | Publication: image, repository, release notes, qualified hardware list, conformance statement, inventory. | KOS-OPS-01 | BL-090 |
| BL-092 | Start of the maintenance procedures: erratum tests, package monitoring, advisories. | KOS-OPS-05 | BL-091 |

### 4.7 Phase 6 — Sustaining

| ID | Item | Governing documents |
|---|---|---|
| BL-100 | Baseline adoption cycle for each OpenBSD release within the release alignment objective. | KOS-OPS-01, KOS-ARC-02 |
| BL-101 | Requirements of priority P2, in the order approved by the project owner. | KOS-REQ-01 to KOS-REQ-04 |
| BL-102 | The niri profile as an experimental profile, if ADR-0010 is accepted. | KOS-ARC-04 |
| BL-103 | Evaluation of requirements of priority P3 for scheduling. | KOS-REQ-01 to KOS-REQ-04 |
| BL-104 | Remaining validation tasks of priority C. | Section 3 |
