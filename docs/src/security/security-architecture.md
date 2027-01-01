# Security Architecture

| Field | Value |
|---|---|
| Document ID | KOS-SEC-02 |
| Version | 1.0.5 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-01 |

## 1. Purpose

This document specifies the security architecture of kulea OS: the design requirements that every component follows, the security controls `SCN-NN` with the scope of each, the mechanisms of OpenBSD on which the controls rest and the limits of those mechanisms, the confinement of packaged applications, the handling of secrets, logging, and the vocabulary in which security properties are stated in public material.

The threats that the controls address are listed in [KOS-SEC-01](threat-model.md). The privilege model, the trust boundaries TB-1 to TB-8, and the Privileged Helper are specified in [KOS-SEC-03](privilege-trust.md). The supply chain is specified in [KOS-SEC-06](supply-chain.md).

The document describes a specified design. No control described here has been implemented or tested. Where a control depends on behavior of the baseline release, the text names the validation task that establishes it ([KOS-PMG-04](../project/backlog.md)), and states the result where the task is complete.

No control of this document, and no combination of them, makes the system secure in an absolute sense. Each control is stated with what it protects against, what it assumes, and what it does not cover. The residual risks that remain are stated in KOS-SEC-01, section 5.

## 2. Design requirements

The four design requirements below apply to every component and every default of the distribution layer. They are derived from the design principles DP-5, DP-6, DP-7, DP-10, and DP-12 ([KOS-FND-04](../foundation/principles.md)) and are made testable by the requirements named with them ([KOS-REQ-02](../requirements/non-functional.md)).

### 2.1 Least privilege

1. Code of the project runs with root privilege only in the places that [KOS-SEC-03](privilege-trust.md), section 8, lists: the executor of the Privileged Helper, the installation back end and the site script, the scripts of the default configuration package and the commands of kulea packages, the programs that the display manager runs as root, and the hook scripts of the project (NFR-SEC-005).
2. Input that crosses a trust boundary is parsed by a process without root privilege (KOS-SEC-03, section 5.1).
3. Every program of the project that runs with privilege or in the background restricts itself with `pledge(2)` and `unveil(2)` before it reads its first input, and every graphical program of the project restricts its view of the filesystem (NFR-SEC-006).
4. An account receives the administrator role only by an explicit decision. Operations are requested with the lowest class that their effect permits (KOS-SEC-03, section 4.1).
5. No program of the project is installed with a set-user-ID or set-group-ID mode.

### 2.2 Reduced attack surface

1. The default configuration offers no service on a network address other than loopback, and the default packet filter ruleset blocks unsolicited inbound traffic (NFR-SEC-001, NFR-SEC-002, NFR-SEC-003).
2. The number of components that the project authors is bounded by the component inventory, and each has a stated privilege and assurance level (NFR-MNT-001, [KOS-ARC-01](../architecture/system.md), section 6).
3. The Privileged Helper offers a closed catalog of operations and no general mechanism for running commands (NFR-SEC-012).
4. Function that the base system or an official package provides is used and not authored again. The project authors no cryptographic code, no signature verification, no package tool, no network configuration daemon, and no backup storage format (DP-2).
5. Audio and video recording are disabled by default (NFR-PRV-003).
6. Software that is installed only as a dependency of another package and that adds privileged programs or services is recorded as part of the attack surface, with the reason for its presence (KOS-SEC-03, section 2.3).

### 2.3 Explicit trust boundaries

1. The trust boundaries of the system are TB-1 to TB-8 (KOS-SEC-03, section 3). Every interface of a kulea OS component that receives data is assigned to one of them in its specification.
2. Data that crosses a boundary toward more authority is untrusted until it has been validated against a published grammar and against the state of the system (NFR-SEC-012).
3. The identity of a requester is taken from the kernel, never from the request.
4. A boundary that the platform cannot enforce is stated as absent. This applies to the separation between programs of one account and between clients of one X11 display (section 4.3).

### 2.4 Verifiable update integrity

1. Every file set, base patch, package, and firmware file is verified by the OpenBSD tool that installs it, with `signify(1)`, before any part of it is installed. No kulea OS component offers a way to install unverified software (NFR-SEC-004, FR-SWM-004).
2. The installation images and the release descriptor are signed with the media key of the release series, and the procedure by which a user verifies a downloaded image is published (NFR-SEC-017).
3. The signing keys of the project are kept offline and are used only in the two-person procedure of [KOS-SEC-06](supply-chain.md), section 4 (NFR-SEC-013).
4. The chain from source to installed artifact is documented so that a third party can repeat each verification step: the artifact chain of KOS-SEC-06, section 2, and the reproducibility objective of NFR-MNT-008.
5. A successful verification shows that an artifact was signed with a key that the system trusts. It does not show that the content is free of defects or that it is the most recent version (section 4.2, signify).

## 3. Controls

### 3.1 Overview

Each control is specified in the document named in the table. Section 3.2 states for each control what it protects against, what it assumes, and what it does not cover.

| ID | Control | Requirements | Specified in |
|---|---|---|---|
| SCN-01 | No network service by default | NFR-SEC-001, NFR-SEC-003, FR-INS-019 | [KOS-ARC-07](../architecture/network-services.md), sections 2 and 3 |
| SCN-02 | Default packet filter ruleset | NFR-SEC-002, FR-SEC-006 | KOS-ARC-07, section 5 |
| SCN-03 | Signature verification by the tools of the base system | NFR-SEC-004, FR-SWM-004, FR-UPD-004, FR-INS-012, FR-INS-013 | [KOS-ARC-06](../architecture/packages-updates.md), section 3 |
| SCN-04 | Signed installation images and release descriptor | NFR-SEC-017 | [KOS-SEC-06](supply-chain.md), section 5. KOS-ARC-06, section 7 |
| SCN-05 | Offline signing keys and two-person signing procedure | NFR-SEC-013 | KOS-SEC-06, sections 3 and 4 |
| SCN-06 | Scope of the kulea package repository | FR-SWM-005, NFR-CMP-004 | KOS-ARC-06, section 6 |
| SCN-07 | Disk encryption preselected, swap encryption kept | FR-INS-008, FR-INS-009, NFR-SEC-008 | [KOS-ARC-05](../architecture/install-boot-storage.md), section 5 |
| SCN-08 | Screen lock on idle and before suspend | NFR-SEC-009, FR-DSK-002, FR-SEC-003 | [KOS-ARC-04](../architecture/desktop.md), section 5.2 |
| SCN-09 | Account separation | NFR-SEC-016, FR-ACC-001 to FR-ACC-006 | [KOS-SEC-03](privilege-trust.md), section 2 |
| SCN-10 | Root sign-in disabled, administrator authentication | NFR-SEC-011, FR-INS-010 | KOS-SEC-03, sections 2.3 and 5.5 |
| SCN-11 | Privileged Helper with a fixed operation catalog and three classes | NFR-SEC-005, NFR-SEC-011, FR-UPD-005, FR-NET-009 | KOS-SEC-03, section 4 |
| SCN-12 | Privilege separation and self-restriction of project programs | NFR-SEC-005, NFR-SEC-006 | KOS-SEC-03, sections 5.1 and 5.6 |
| SCN-13 | Validation at the privilege boundary | NFR-SEC-012, FR-ACC-004 | KOS-SEC-03, sections 4.3, 4.5, and 5.4 |
| SCN-14 | Rules for secrets | NFR-SEC-007, FR-INS-018, FR-NET-008 | Section 6 |
| SCN-15 | Confinement shipped by packaged applications is preserved | FR-APP-004, FR-APP-005, NFR-SEC-010 | Section 5 |
| SCN-16 | Platform protections preserved | NFR-SEC-010, NFR-CMP-001 | Section 4. [KOS-ARC-02](../architecture/openbsd-integration.md), section 6 |
| SCN-17 | Audio and video recording disabled by default | NFR-PRV-003, FR-SEC-004 | [ADR-0016](../adr/0016-audio-and-capture-defaults.md), section 6 |
| SCN-18 | Removable storage mounted without device files and set-user-ID execution | FR-FIL-003 | ADR-0031 |
| SCN-19 | Timely updates | FR-UPD-001, FR-UPD-002, FR-UPD-016, NFR-SEC-014 | KOS-ARC-06, sections 4 and 8 |
| SCN-20 | Confirmation of destructive and protection-reducing changes, Security overview | NFR-USA-003, FR-SEC-001, FR-SEC-007 | [KOS-ARC-01](../architecture/system.md), section 7 |
| SCN-21 | Record of privileged operations | FR-SEC-008, NFR-REL-008 | Section 7. KOS-SEC-03, section 5.8 |
| SCN-22 | Build integrity, dependency review, and implementation rules | NFR-SEC-015, NFR-MNT-003, NFR-MNT-004, NFR-MNT-005, NFR-MNT-008 | KOS-SEC-06, sections 6 and 7. [KOS-ARC-03](../architecture/languages-toolchain.md) |
| SCN-23 | Separation and validation in the installation environment | FR-INS-005, FR-INS-006, FR-INS-018 | KOS-SEC-03, section 7 |
| SCN-24 | Privacy by default | NFR-PRV-001 to NFR-PRV-006 | [ADR-0027](../adr/0027-privacy-and-telemetry.md) |
| SCN-25 | Encrypted backup and documented recovery | FR-BKP-001 to FR-BKP-008 | KOS-ARC-05, sections 7 and 9 |
| SCN-26 | Vulnerability handling and advisories | NFR-SEC-014 | [KOS-OPS-05](../operations/maintenance-support.md), sections 3 and 5 |
| SCN-27 | Firmware only from the signed distribution of OpenBSD | FR-INS-014, FR-FBS-003, NFR-LIC-003, HW-014 | KOS-SEC-06, section 10 |
| SCN-28 | Specified workflows with defined failure outcomes | NFR-REL-001, NFR-REL-002, NFR-REL-004, NFR-REL-006 | [KOS-SEC-04](formal-methods.md), sections 5 and 6 |

### 3.2 Control records

#### SCN-01 No network service by default

- **Control:** The default configuration starts no service that accepts connections on an address other than loopback. `sshd(8)` is not started. The socket inventory of the default configuration is published and tested.
- **Protects against:** Attacks from the network on services of the computer (T-25).
- **Assumes:** The service set is the default one. The installed packages start no listener by themselves, which the socket inventory test checks for the default package set.
- **Does not cover:** Services that an administrator turns on. Client programs and the network client daemons of the base system, which process data from the network (T-26). Software that the user installs later.

#### SCN-02 Default packet filter ruleset

- **Control:** `pf(4)` is enabled with a ruleset that blocks unsolicited inbound traffic and permits outbound traffic and its replies. The ruleset of the baseline release, which passes inbound connections, is replaced (DEV-01, [S-SRC-PF-CONF]).
- **Protects against:** Connections from the network to a listener that exists through error or through later installation of software (T-25).
- **Assumes:** The packet filter is enabled and the default ruleset is loaded. The Security overview shows whether both are true.
- **Does not cover:** Outbound connections of any program. Replies to connections that a program of the computer opened. The content of permitted traffic. Attacks on the network stack itself.

#### SCN-03 Signature verification by the tools of the base system

- **Control:** File sets, base patches, packages, and firmware are installed only by the OpenBSD tools, which verify each artifact with `signify(1)` before installation. The Privileged Helper sets none of the options that disable verification, and its request grammar has no field for them (KOS-ARC-06, section 3.2).
- **Protects against:** Modification of an artifact on a mirror or on the network path (T-10, T-17, T-31).
- **Assumes:** The public keys in `/etc/signify` are the published ones. The tools and `signify(1)` of the installed system are intact. The secret keys of the publishers are under their control.
- **Does not cover:** An artifact that a publisher signed and that contains a defect or hostile code (T-39). Old signed artifacts offered in place of current ones (T-40). The scope of a package key: `pkg_add(1)` accepts a package signed by any package key in `/etc/signify` under any name (T-11). An administrator who uses the bypass options of the tools in a terminal.

#### SCN-04 Signed installation images and release descriptor

- **Control:** Installation images and the release descriptor are signed with the media key of the release series. Checksums, signatures, and the verification procedure are published. The release descriptor carries a sequence number and a review date (KOS-ARC-06, section 7.3).
- **Protects against:** A counterfeit or damaged image, when the user performs the verification (T-13). Replay of an older descriptor (T-40).
- **Assumes:** The user obtains the public key or its fingerprint through a channel that the adversary does not control, and performs the verification on a system that is not compromised.
- **Does not cover:** The first download by a user who has no trusted key and no trusted system: the key and the image arrive through the same channel. A user who skips the verification. An image signed with a stolen key (T-14).

#### SCN-05 Offline signing keys and two-person signing procedure

- **Control:** Each release series has its own package key and media key. The secret keys exist only on offline signing equipment and its backups, and every signing session is performed and recorded by two people (KOS-SEC-06, sections 3 and 4).
- **Protects against:** Theft of a signing key through a compromised build host, repository server, or developer workstation (T-14, T-15). Misuse of a key by one person acting alone.
- **Assumes:** The offline equipment and the people who operate it are not compromised. The procedure is followed. VT-025 rehearses it.
- **Does not cover:** Collusion of the two people. Signing of an artifact that was already hostile when it reached the signing session (T-15, T-16). Revocation: `signify(1)` has no revocation mechanism, so a compromised key is withdrawn only by an update that removes its public key and by a published advisory (KOS-SEC-06, section 9).

#### SCN-06 Scope of the kulea package repository

- **Control:** The kulea package repository contains only packages that the project authors, with names that begin with `kulea-`. The helper requests such names with a package path of the OpenBSD repositories followed by that repository, and all other names from the OpenBSD repositories only, and compares the signer recorded for each installed package with the signer expected for its name (KOS-ARC-06, sections 3.2 and 6.3).
- **Protects against:** An answer of the kulea repository to a request for an official name. Undetected installation, through the kulea OS tools, of a package whose signer does not match its name (T-11).
- **Assumes:** The behavior of `pkg_add(1)` with two repositories that VT-009 observed (KOS-ARC-06, section 6.3).
- **Does not cover:** A holder of the kulea package key who also controls a repository or the network path. `pkg_add(1)` accepts a package signed with that key under any name, and the signer check reports the mismatch after installation and does not prevent it (T-39). A package under an official name in the kulea repository that a kulea package requires in a higher version: `pkg_add(1)` replaces the installed official package without a message, and the signer check reports it afterwards (VT-009).

#### SCN-07 Disk encryption preselected, swap encryption kept

- **Control:** The Installer preselects encryption of the whole OpenBSD partition with the CRYPTO discipline of `softraid(4)` and a passphrase. Installing without it requires a distinct confirmation (DA-02). The swap encryption of the baseline release stays enabled ([S-MAN-SYSCTL2]).
- **Protects against:** Reading of the stored data on a computer or disk that is powered off (T-19, T-21, T-36). Reading of stored data by a person who starts the computer from other media or in single-user mode without the passphrase (T-33).
- **Assumes:** The passphrase resists guessing (T-21). The computer was powered off, or hibernated, when it left the control of its user.
- **Does not cover:** A computer that is running, locked, or suspended: the key is in memory (T-23, T-37). Changes to the unencrypted boot loader and EFI system partition (T-22). Detection of changed ciphertext. Observation of the passphrase when it is typed (T-24). Systems installed without encryption.

#### SCN-08 Screen lock on idle and before suspend

- **Control:** The session locks after 10 minutes without input by default and before the computer suspends or hibernates. Unlocking requires the password of the session user.
- **Protects against:** Use of an unattended session by a person at the keyboard (T-08, T-37).
- **Assumes:** `apmd(8)` runs, and the lock request receiver and the screen locker of the session act. VT-013 shows the lock before the suspend on the paths through `apmd(8)` in a guest of the test rig; the lid, the battery level, and the firmware of a computer are examined in hardware qualification (KOS-ARC-04, sections 5.1 and 5.2). The screen locker has no defect that lets input through.
- **Does not cover:** The time before the idle period ends. A session whose user turned the idle lock off (DA-09). Access to memory or storage that does not pass through the keyboard and screen (T-23). The text consoles, which are separate sign-ins. A session whose lock request receiver does not act: it stays unlocked across the suspend (VT-013). A suspend by the power button, which the default configuration does not offer. A session started from an own `.xsession` file (KOS-ARC-04, section 10).

#### SCN-09 Account separation

- **Control:** Each person uses a separate account. Home directories have mode 0700. Accounts are standard accounts unless an administrator changes their role. Automatic sign-in is off. All accounts use the login class `kulea` (KOS-SEC-03, section 2.2).
- **Protects against:** Reading and changing of one account's files by another account (T-04). Unbounded resource use by one account, within the limits of the login class.
- **Assumes:** The kernel enforces file permissions. The other account is not an administrator.
- **Does not cover:** An administrator, who can read every file. Defects that give one account root privilege (T-05). Files that a user places outside the home directory or makes readable. Processes of one account against each other (T-06). Sessions of two accounts on one X11 display, which the design does not offer.

#### SCN-10 Root sign-in disabled, administrator authentication

- **Control:** Root has no usable password. Administrative operations require the password of an administrator, through the Privileged Helper for class B and class C operations and through `doas(1)` in a terminal. No rule grants root privilege without authentication.
- **Protects against:** Guessing of a root password, which does not exist. Administrative changes by software or persons who do not know the password of an administrator (T-01, T-08).
- **Assumes:** The administrator password is not known to the adversary and resists guessing. The limit on failed attempts of the helper applies only to requests through the helper.
- **Does not cover:** Software that runs in the session of an administrator and observes the password when it is typed (T-03). A person at the console of a system without disk encryption, who obtains a root shell in single-user mode without a password (T-33). Privileged programs of packages (T-05).

#### SCN-11 Privileged Helper with a fixed operation catalog and three classes

- **Control:** Graphical components reach root privilege only through the operations of the catalog. Each operation has a class that fixes who may request it and with which authentication (KOS-SEC-03, section 4).
- **Protects against:** Use of privileged function by accounts other than the local session user. Arbitrary commands with root privilege on behalf of a session program (T-01). Privileged effects other than those the catalog specifies (T-09).
- **Assumes:** The determination of the local session user is correct. VT-012 shows the mechanism on the baseline release, with the limits of KOS-SEC-03, section 6.3. The helper is implemented as specified.
- **Does not cover:** Class A operations requested by any software in the session of the local session user: they need no authentication (T-01). Operations that an authenticated administrator requests in error. Requests by a process of the same account outside the console session (KOS-SEC-03, section 6.3).

#### SCN-12 Privilege separation and self-restriction of project programs

- **Control:** The helper parses client input in an unprivileged, pledged process and executes in a separate root process that is itself pledged and unveiled. Background and graphical components of the project restrict themselves (KOS-SEC-03, sections 5.1 and 5.6).
- **Protects against:** Escalation to root through a memory or logic defect in the parsing of requests (T-02). Unlimited file access by a compromised component of the project.
- **Assumes:** The kernel enforces `pledge(2)` and `unveil(2)` as documented. The promise and path sets recorded in the specification of each program are the ones in the released program (NFR-SEC-006). VT-012 and VT-017 recorded the sets of two prototypes.
- **Does not cover:** Defects in the executor after validation. The tools that the executor starts: they run as root without the restrictions of the executor (section 4.2). Programs that the project did not write.

#### SCN-13 Validation at the privilege boundary

- **Control:** Every request is checked against a published grammar with a closed vocabulary and one valid encoding per request, and every parameter against the state of the system, before any privileged action. No part of a request reaches a command interpreter. Values that are written to files read by a shell are written only in hexadecimal form (KOS-SEC-03, sections 4.5 and 5.4).
- **Protects against:** Injection of commands, options, or paths through request parameters, including through data that originates outside the computer, such as the name of a wireless network (T-02, T-26).
- **Assumes:** The validators implement the specified rules. They are verified at assurance level AL4 for stated bounds (KOS-SEC-04, section 4).
- **Does not cover:** Defects in the tools of the base system when they process valid parameters. Semantically harmful requests that are valid, such as the removal of the wrong account (T-09).

#### SCN-14 Rules for secrets

- **Control:** Each password, passphrase, and key has a specified place of entry, path, and set of permitted destinations (section 6). Secrets are not written to logs, argument lists, environments, temporary files, or reports.
- **Protects against:** Disclosure of a secret to other accounts through the process table, logs, or leftover files (T-19, T-24, T-47).
- **Assumes:** The components follow section 6. The acceptance test of NFR-SEC-007 searches for test secrets after each test that handles one.
- **Does not cover:** Observation of a secret at entry by software of the same X11 session or by a person (T-03, T-24). Secrets of applications, which the applications store by their own rules. The storage of wireless keys in clear text in a file that root can read (T-19).

#### SCN-15 Confinement shipped by packaged applications is preserved

- **Control:** The `pledge(2)` and `unveil(2)` configuration that the browser packages ship is installed unchanged, is not relaxed by any kulea OS component, and is explained to the user where it affects file access (section 5).
- **Protects against:** Reduction of the protection that the package maintainers provide against hostile web content (T-07, T-28).
- **Assumes:** The packages ship the configuration that their documentation describes ([S-PORTS-BROWSERS]).
- **Does not cover:** Applications that ship no such configuration, among them the email client package, which is built with its sandbox disabled ([S-PORTS-MAIL]) (T-06, T-29). Defects in the confinement itself. A user or administrator who disables it in the files under `/etc`.

#### SCN-16 Platform protections preserved

- **Control:** No default of the project disables or weakens a protection that the baseline release enables: mount options, the scope of `wxallowed`, the security level, kernel and library relinking, swap encryption, restrictions on tracing and kernel memory access, and processor mitigations. Deviations from the files of the baseline release are limited to the deviation register (KOS-ARC-02, section 6).
- **Protects against:** Loss of exploit mitigations through convenience settings (T-05, T-25, T-28, T-29).
- **Assumes:** The protections are in effect on the baseline release as documented. The protection inventory test compares an installed system with a reference installation.
- **Does not cover:** Defects that the mitigations do not stop. Each mitigation raises the cost of an attack and removes none of the underlying defects (section 4.2).

#### SCN-17 Audio and video recording disabled by default

- **Control:** The system controls `kern.audio.record` and `kern.video.record` keep their default value 0. Turning recording on is a class C operation with confirmation (OP-35, DA-08).
- **Protects against:** Recording through the microphone or camera by a compromised or hostile program of a session, as long as recording is off (T-06, T-28).
- **Assumes:** The kernel enforces the controls ([S-MAN-SYSCTL2], [S-OB-FAQ-MEDIA]).
- **Does not cover:** The time during which an administrator has turned recording on: the setting applies to the whole system and to every program. Screen contents and keyboard input, which the controls do not concern.

#### SCN-18 Removable storage mounted without device files and set-user-ID execution

- **Control:** Filesystems on removable storage are mounted with the options `nodev` and `nosuid` ([S-MAN-MOUNT]).
- **Protects against:** Privilege escalation through device files or set-user-ID programs placed on a storage device (T-20).
- **Assumes:** The attach mechanism selected by ADR-0031 applies the options on every path.
- **Does not cover:** Defects in the filesystem code of the kernel that a crafted filesystem triggers. Hostile files that the user opens. Devices that present themselves as keyboards or network adapters.

#### SCN-19 Timely updates

- **Control:** The system checks for updates once per day while a user is signed in and a network is available, notifies the administrator, installs base patches, system databases, packages, and firmware in one workflow, and states when maintenance of the installed release has ended. The project tests each base patch of OpenBSD within the period stated in KOS-OPS-05, section 3.
- **Protects against:** Continued exposure to defects for which a correction is published (T-05, T-25, T-28, T-29, T-45).
- **Assumes:** An administrator installs the updates. OpenBSD publishes corrections: base patches for the two most recent releases, and updated packages for the most recent release on amd64 and i386, and not on arm64 ([S-OB-80-ERRATA], KOS-ARC-06, section 2.2).
- **Does not cover:** Defects that are not yet known or not yet corrected. Package updates on arm64, for which OpenBSD publishes no updated packages during a release (KOS-ARC-06, section 11). A system at the sign-in screen, which performs no check. Suppression of updates by a party that controls the network path, within the limits of T-40.

#### SCN-20 Confirmation of destructive and protection-reducing changes, Security overview

- **Control:** Each action of the list in KOS-ARC-01, section 7, requires a distinct confirmation that states its effect. The Security overview shows the state of disk encryption, updates and the scheduled update check, the firewall, remote login, audio and video recording, automatic sign-in, and the idle screen lock of the signed-in user, read from the system when it is opened (FR-SEC-001).
- **Protects against:** Loss of data or protection through an unintended action (T-42, T-46). Unnoticed deviation from the default state, when the user opens the overview (T-43).
- **Assumes:** The user reads the confirmation.
- **Does not cover:** A deliberate decision of an administrator. Changes that the overview does not show. Changes made with other tools between two openings of the overview.

#### SCN-21 Record of privileged operations

- **Control:** The helper records every request with time, account, operation, authorization, and result in the system log, without secrets: one record at its acceptance and one with its result (section 7).
- **Protects against:** Unattributed administrative changes through the kulea OS tools. It supports the investigation of T-01, T-08, and T-09 and does not prevent them.
- **Assumes:** The log has not been altered.
- **Does not cover:** Changes made as root outside the helper, except the use of `doas(1)`, which the base system logs. Alteration of the log by root. Transfer of the log to another system, which the default configuration does not perform.

#### SCN-22 Build integrity, dependency review, and implementation rules

- **Control:** Releases are built on isolated hosts without network access from reviewed sources and pinned, reviewed dependencies. Components are written in the languages of ADR-0006, and `unsafe` code is confined to listed modules. Static checks run on every change.
- **Protects against:** Introduction of hostile or defective code through a dependency or a build host (T-15, T-16). Classes of memory errors in code of the project (T-02).
- **Assumes:** The review finds what it looks for. The toolchain of the baseline release, which is taken as signed by OpenBSD, is not compromised.
- **Does not cover:** Logic errors. Defects in the compiler, the standard library, and reviewed dependencies that the review did not find. Code of the base system and of official packages, which the project does not review.

#### SCN-23 Separation and validation in the installation environment

- **Control:** The graphical Installer runs without root privilege. The installation back end accepts one validated installation plan, compares the target disk with the hardware, and changes nothing before the confirmation of data destruction. Secrets are held in memory only (KOS-SEC-03, section 7).
- **Protects against:** Destruction of data on a disk that the user did not select or confirm (T-46). Secrets left on the installed system or on the media (T-47). Escalation through a defect of the graphical program (T-48).
- **Assumes:** The installation media are authentic (SCN-04). The installation script of the baseline release behaves as its source states. VT-001 observed it in a changed root, with one program of its file tree replaced (KOS-ARC-05, section 3.4, item 10). The installation environment is the subject of VT-002.
- **Does not cover:** The person at the keyboard, who has full control of the computer. A user who confirms the wrong disk. Hostile installation media.

#### SCN-24 Privacy by default

- **Control:** No component of the project collects usage data or creates an installation identifier, every connection that the default configuration opens without a user action is documented, and reports are created locally and reviewed by the user before they leave the computer (ADR-0027). A data reporting function of the default browser or of the default email client is turned off where the application provides a system-wide configuration file for it, and is documented otherwise (ADR-0027, section 6, rule 9).
- **Protects against:** Disclosure of data about the user to the project or to third parties through the distribution layer (T-27).
- **Assumes:** The connection list is complete, established by VT-026.
- **Does not cover:** What the documented connections reveal to their destinations and to observers of the network: address, time, release, and, at every check, the names of the installed packages for which OpenBSD publishes updated packages (KOS-ARC-06, section 4.3). The connections of applications other than the two named in the control. Identifiers that the base system, packages, and the hardware provide without an action of the project (ADR-0027, section 1). The network to which the computer is connected.

#### SCN-25 Encrypted backup and documented recovery

- **Control:** Backup writes encrypted, verified backups to storage that the user chooses. Recovery procedures for the documented failure cases use the installation media and are described in the built-in user guide.
- **Protects against:** Loss of user data through disk failure, loss of the computer, a forgotten disk passphrase, or a failed upgrade (T-18, T-34). Reading of a lost backup medium without its passphrase (T-38).
- **Assumes:** The user makes backups, keeps the storage apart from the computer, and keeps the backup passphrase.
- **Does not cover:** Data changed since the last backup. A lost backup passphrase. Deletion or loss of the backup storage. Metadata that the repository format leaves readable: host name, user name, size, and times ([S-RESTIC-DESIGN]).

#### SCN-26 Vulnerability handling and advisories

- **Control:** The project publishes a contact for reports, assesses reports within the periods of KOS-OPS-05, section 5, corrects defects in its own components, and publishes advisories. Defects in OpenBSD and in packaged software are reported to their maintainers.
- **Protects against:** Long exposure to known defects in components of the project (T-02, T-05). Uncoordinated response to a compromised key or repository (T-14, T-41).
- **Assumes:** Reports reach the project, and maintainers are available.
- **Does not cover:** Corrections in software that the project does not maintain. Their timing is decided upstream.

#### SCN-27 Firmware only from the signed distribution of OpenBSD

- **Control:** Device firmware is installed only by `fw_update(8)`, which verifies the signed list of the OpenBSD firmware distribution. Firmware on the installation media is limited to files whose license permits redistribution, taken from the same distribution (VT-036).
- **Protects against:** Modified firmware files on the network path or on the media (T-31).
- **Assumes:** The firmware key in `/etc/signify` is authentic. The transport is plain HTTP, so integrity rests on the signature alone ([S-SRC-FW-UPDATE]).
- **Does not cover:** The content of firmware. Firmware is code of the device manufacturer that neither OpenBSD nor the project can inspect, and some of it has known defects that are not corrected ([S-MAN-BWFM]) (T-32). Firmware stored in the computer and its devices, which the operating system does not install.

#### SCN-28 Specified workflows with defined failure outcomes

- **Control:** Installation, disk passphrase change, the start of the system, package operations, updates, upgrades, trust anchor changes, privileged requests, backup, and configuration changes are specified as state machines with invariants and with a defined state after every interruption (WF-01 to WF-10). Configuration files are replaced atomically and restored when the new content cannot be applied.
- **Protects against:** A system that does not start, or that is left in an unknown state, after an interrupted operation (T-18, T-34).
- **Assumes:** The tools of the base system behave under interruption as the workflows assume. VT-007 shows that the package tools do not behave so after a loss of power while packages are replaced (KOS-ARC-06, section 10.5); VT-008 shows the same for step U6 of a release upgrade (KOS-ARC-06, section 5.6). VT-006 records the behavior for the installation and for the upgrade environment.
- **Does not cover:** Properties of the base system that the workflows cannot change: the filesystem has no journal, and package operations are not transactional (KOS-ARC-06, section 11). A loss of power while packages are replaced, or within a second after the tool has ended: the system can need a manual filesystem check to start, and neither a new run nor the repair restores the packages. What the product does then is not decided (KOS-ARC-06, section 10.5). Hardware failure.

## 4. OpenBSD mechanisms used and their limits

### 4.1 Rule

The design uses the security mechanisms that the baseline release provides and assumes no mechanism of another operating system. A mechanism is described here by what it does according to OpenBSD's documentation and source, and by its limits. A statement that a mechanism is in effect on an installed kulea OS system is made only by the conformance tests of [KOS-SEC-05](verification-testing.md), section 5.

### 4.2 Mechanisms used

| Mechanism | What it does | How the design uses it | Limits |
|---|---|---|---|
| `pledge(2)` | A process restricts itself to named groups of system calls. A violation ends the process ([S-MAN-PLEDGE]). | Every non-graphical and privileged component of the project pledges before it reads input. Packaged browsers pledge their processes. | It is applied by the program to itself. A program that does not call it is not restricted, and no facility imposes it on an unmodified program from outside. The restriction is not passed to a program that the process executes, unless execution promises are set ([S-SRC-KERN-EXEC]). A promise group permits every call in the group. |
| `unveil(2)` | A process restricts its view of the filesystem to listed paths and permissions ([S-MAN-UNVEIL]). | Components of the project unveil the paths they need. Packaged browsers read their path lists from files under `/etc`. | It is applied by the program to itself. It concerns file paths only: open descriptors, sockets, and services that the process can reach are not affected. The view is discarded when the process executes another program, in the same case as for `pledge(2)`. |
| W^X | Memory is not writable and executable at the same time. A program that needs such memory must be marked for it and must be on a filesystem mounted with `wxallowed` ([S-MAN-MOUNT], [S-OB-INNOVATIONS]). | The mount options of the installation script are kept. | Programs that generate code at run time are exempted on the filesystems that carry the option. The mechanism does not stop attacks that reuse existing code. |
| Privilege separation | Daemons of the base system divide their work between a privileged process and unprivileged processes ([S-OB-INNOVATIONS]). | The network client daemons and services of the default configuration are those of the base system. The Privileged Helper follows the same pattern. | It is a property of each program. A defect in the privileged part is not contained. |
| Kernel and library relinking | The kernel is relinked in a new random order for each start, and the C library, the cryptographic library, and the dynamic linker are relinked at startup ([S-SRC-RC], [S-OB-INNOVATIONS]). | The default configuration leaves relinking enabled and waits for the kernel relink before it installs base patches ([KOS-ARC-06](../architecture/packages-updates.md), section 4.4). | It makes the layout of code differ between systems and between starts. It removes no defect. An adversary who can read the memory or the files of the running system learns the layout. |
| `softraid(4)` CRYPTO | A volume that encrypts every block of one chunk with AES in XTS mode with 256-bit keys. The volume key is protected with a key derived from the passphrase by `bcrypt_pbkdf(3)`, with a number of rounds that is set from the performance of the machine on which the passphrase is set ([S-MAN-SOFTRAID], [S-MAN-BIOCTL], [S-SRC-BIOCTL], [S-SRC-SOFTRAID]). | Disk encryption of the Installer (SCN-07). The hibernation image is written through the same volume. | The manual describes confidentiality of stored data. It describes no integrity protection and no redundancy. The boot loader and the EFI system partition are outside the volume. While the volume is attached, the key is in kernel memory. There is one passphrase and no recovery key. |
| `pf(4)` | Packet filter with state tracking ([S-SRC-PF-CONF]). | Default ruleset (SCN-02). The rule for remote login is added and removed with the service (OP-20, OP-34). | It decides by addresses, protocols, ports, and state. It does not identify the program that opens a connection and does not examine content. |
| BSD Authentication | The authentication framework of the base system. Authentication styles are separate programs, selected by the login class ([S-MAN-BSDAUTH], [S-SRC-LIBEXEC-LOGIN]). | Sign-in through `xenodm(1)`, the screen locker, `doas(1)`, and the Privileged Helper all verify passwords through it. | The default styles are password based. The non-interactive interface that a daemon uses does not work with challenge-response styles. The framework does not limit the rate of attempts; each caller does. |
| Login classes | Resource limits, authentication styles, password hashing parameters, and environment for the accounts of a class ([S-MAN-LOGIN-CONF]). | The class `kulea` for all accounts (DEV-03). | A class sets limits on resources. It is not an access control mechanism. VT-014 shows that the limits of a class apply to a session of the display manager. The environment of a class does not reach such a session. |
| `signify(1)` | Signatures with one key per release and purpose. The keys of the following release are shipped with each release ([S-MAN-SIGNIFY], [S-SRC-SIGNIFY-KEYS]). | All verification of artifacts (SCN-03, SCN-04). The kulea keys are added to `/etc/signify` (DEV-05). | Keys have no expiry and no revocation. A signature identifies the key, not the quality of the content. `pkg_add(1)` does not bind a key to a repository or to package names ([S-SRC-PKG-ADD]). |
| Mount options | `nodev` and `nosuid` on the filesystems to which the installation script assigns them ([S-MAN-MOUNT]). | Kept for the installed system. Applied to removable storage (SCN-18). | They concern device files and set-user-ID execution only. |
| Security level | The startup script raises the security level to 1 ([S-SRC-RC], [S-MAN-SECURELEVEL]). | Kept. | It restricts a defined list of operations for root. It is not a boundary against a root process in general. |
| System control defaults | Swap encryption on, recording off, tracing of unrelated processes off, kernel memory devices closed, processor cores blocked as the baseline release decides ([S-MAN-SYSCTL2]). | Kept (SCN-16). The recording controls are changed only through OP-21 and OP-35. | Each is one setting that root can change. |
| Process visibility | The environment of a process is readable by the same account and by root. The argument list of a process is readable by every account ([S-SRC-KERN-SYSCTL]). | Secrets are never placed in argument lists (section 6). | The design cannot hide the argument lists of tools of the base system. |

### 4.3 Mechanisms that are absent

The following mechanisms are not part of the baseline release. The design does not assume them, and no document of this specification attributes their effect to kulea OS.

| Absent mechanism | Evidence | Consequence for the design |
|---|---|---|
| A facility that confines an unmodified program from outside, such as a profile-based sandbox | `pledge(2)` and `unveil(2)` are called by the program itself ([S-MAN-PLEDGE], [S-MAN-UNVEIL]). | An application is confined only if its package ships that confinement (section 5). The project cannot add confinement to packaged applications without modifying them, which ADR-0004 excludes. |
| Capsicum | No implementation in the examined source tree ([S-SRC-TREE]). | Not used. |
| Jails and comparable containers | No implementation in the examined source tree ([S-SRC-TREE]). `chroot(2)` exists and is used by the request parser as an additional step, not as a boundary of its own. | No isolation of applications or services in containers. |
| Mandatory access control frameworks | No implementation in the examined source tree ([S-SRC-TREE]). | Access control is the discretionary model of user IDs, groups, and file modes. |
| Secure Boot and verification of the boot chain | No support in the examined source tree ([S-SRC-TREE]). | The design makes no statement about the integrity of the boot loader or the kernel at startup (T-22). On computers that enforce Secure Boot, the user turns it off to start the installation media ([KOS-REQ-03](../requirements/hardware.md)). |
| Use of a Trusted Platform Module for keys or measurement | The driver `tpm(4)` provides state handling for suspend and resume only ([S-MAN-TPM]). | The disk key is protected by the passphrase alone. There is no binding of the disk to the computer and no sealed key. |
| Authentication at the boot loader | The `boot(8)` prompt accepts commands from the keyboard without authentication ([S-MAN-BOOT8]). | A person at the keyboard selects a kernel and boot options (T-33). |
| PAM in the base system | The base system authenticates through BSD Authentication ([S-MAN-BSDAUTH], [S-SRC-TREE]). | Display managers and screen lockers that require PAM bring an additional library into the authentication path ([S-PORTS-DISPLAY-MANAGERS]). The default profile uses none. |
| Isolation between the clients of an X11 display | The core protocol lets a client query the keyboard state and read the contents of a drawable. The Security extension restricts only clients that connect with an authorization marked as untrusted ([S-X11-PROTOCOL], [S-X11-SECURITY-EXT]). | Every program of an X11 session can observe keyboard input and window contents of that session (T-03). The profile based on a Wayland compositor has a different model, whose compositor also treats unconfined programs as trusted ([S-NIRI-WIKI]). |

## 5. Application confinement of packaged applications

### 5.1 Model

Applications are official OpenBSD packages, installed unmodified (ADR-0004). An application runs with the full authority of the account that starts it, unless the application restricts itself. The project adds no confinement layer, because the platform has none that works from outside (section 4.3).

OpenBSD states that the packages collection is not audited to the standard of the base system: "The packages are not as thoroughly audited as the main OpenBSD source tree (in many cases, they have not been audited at all)" ([S-MAN-PACKAGES7]), and the ports collection "does not go through the same thorough security audit that is performed on the OpenBSD base system" ([S-OB-FAQ-PKG]). This applies to every application of the default application set and to the desktop environment.

### 5.2 Browsers

| Property | Firefox package | Chromium package |
|---|---|---|
| Mechanism | `pledge(2)` and `unveil(2)` for each process type ([S-PORTS-BROWSERS]) | `pledge(2)` and `unveil(2)` for each category of process ([S-PORTS-BROWSERS]) |
| Configuration | Files `/etc/firefox/pledge.*` and `/etc/firefox/unveil.*` for the main, content, GPU, RDD, socket, and utility processes | Files under `/etc/chromium`, among them `unveil.main` |
| Writable locations of the main process by default | `~/Downloads` and `/tmp`, in addition to the profile directory of the browser | Defined by the unveil file of the package |
| Disabling | A file that contains the word `disable` turns the mechanism off for that process type. The package documents this for troubleshooting. | The package documentation advises against disabling either mechanism. |
| Recording | Camera and microphone use requires the system controls for recording to be turned on ([S-OB-FAQ-MEDIA]). | The same system controls apply. |

Design rules:

1. The files are installed as the package ships them. No kulea OS component writes to them (FR-APP-004, NFR-SEC-010). The protection inventory test compares them with the files of the package.
2. The default browser is selected in ADR-0030. The consequence of the confinement for the user is the same for the candidates: the browser can read and write only the locations that its unveil files list. A file to be uploaded is placed in the download directory first.
3. The user guide and the first start of the browser state this behavior and name the directory (FR-APP-005). The statement is part of the product, because a refused file access without explanation leads users to look for ways to turn the confinement off.
4. Functions that the confinement of a package prevents are documented as unavailable and are not enabled by relaxing the confinement. The Firefox ESR package documents that screen sharing requires `pledge(2)` to be disabled for the main process ([S-PORTS-BROWSERS]). Screen sharing in that browser is therefore not a supported function of the default configuration.
5. The confinement of a browser limits what a compromised browser process can open in the filesystem. It does not separate the browser from the other clients of the X11 display, to which the browser is connected (section 4.3).

### 5.3 Email client

The Thunderbird package is built with the sandbox of the application disabled, and its build definition records that `pledge(2)` strings are not defined for it ([S-PORTS-MAIL]). An email client processes content from senders that the user does not choose. A defect in the email client that hostile mail triggers therefore yields the full authority of the account: all files of the home directory, the session, and the network.

Design rules:

1. The limitation is stated in the user guide and in the release notes wherever the email client is described (FR-DOC-004).
2. The evaluation of the default application set considers the confinement of each candidate as a criterion (ADR-0030, VT-020).
3. The update policy for security-critical applications applies to the email client as to the browser ([KOS-ARC-06](../architecture/packages-updates.md), section 8).
4. The project does not rebuild the package with other options. A change of this property is requested upstream ([KOS-ARC-03](../architecture/languages-toolchain.md), section 5).

### 5.4 Other applications

For the office suite, the document viewer, the media player, and the other applications of the default application set, the specification makes no statement of confinement. VT-020 records for each selected application whether its package applies `pledge(2)` or `unveil(2)`. Until that record exists, each of these applications is treated as unconfined in the threat model (T-06, T-29).

### 5.5 Components of the project

The graphical components of the project restrict their own view of the filesystem with `unveil(2)`, and the non-graphical components also restrict their system calls with `pledge(2)` (NFR-SEC-006). VT-017 recorded the sets of a prototype with GTK 4, which ran under both calls ([KOS-ARC-03](../architecture/languages-toolchain.md), section 8). A program under `pledge(2)` is ended at the first character that is typed into a password field of the toolkit, unless it holds the promise `error`; what a graphical component that takes a password does is decided at gate G1 (KOS-ARC-04, section 10, limitation 16). These restrictions limit the consequences of a defect in a component. They are not a boundary between the component and the rest of the session.

### 5.6 What the design does not provide

1. No permission prompts for applications and no mediation of file access between applications.
2. No separation between applications of one account. An application can read the files, the session cookies, and the stored passwords that another application of the same account keeps in the home directory.
3. No protection of the session against a program that the user downloads and starts (T-30). The home directory is not mounted with an option that prevents execution, because the baseline layout does not do so and development work requires it.
4. No screening of files or mail for hostile content.

## 6. Handling and destinations of secrets

### 6.1 Rules

The rules apply to every kulea OS component. They implement NFR-SEC-007 and FR-INS-018.

1. **One place of entry.** Each secret is typed in the component named in section 6.2 and nowhere else. Entry fields do not display the typed text unless the user asks for it, where FR-INS-009 requires that option.
2. **Forbidden locations.** A secret is never written to a log, an argument list, an environment variable, a temporary file, a core file, a report, the clipboard, or any persistent storage other than the destinations of section 6.2.
3. **Permitted transport.** A secret travels only through memory of the component, the local socket of the Privileged Helper, a pipe to the standard input of a tool of the base system, or a library call. No kulea OS component sends a secret over a network.
4. **Lifetime.** A buffer that held a secret is overwritten as soon as the operation that needed it has ended. Components that handle secrets disable core dumps.
5. **No copies.** No component keeps a secret to avoid asking again. The class B authorization period of the helper stores the fact of an authentication, not the password.
6. **No recovery copy.** The project provides no escrow, no recovery key, and no hint for any secret. The consequence is stated to the user where the secret is set (FR-INS-009, FR-BKP-002).
7. **Derived values.** Where the baseline release stores a derived value in place of a secret, the component derives it before the value leaves the component, and the secret itself is not transported further.
8. **Reports.** The Hardware Report contains no secret and no content of the files that hold them (FR-TRB-002).

### 6.2 Secrets and their destinations

The column "Only permitted destinations" is the list against which the acceptance test of NFR-SEC-007 searches.

| Secret | Where it is typed | How it travels | Only permitted destinations |
|---|---|---|---|
| Password of the first account, at installation | Installer | Hashed by the Installer in memory with the password hashing function of the base system. The installation plan and the response file carry the hash, which the installation script accepts in place of a password ([KOS-ARC-05](../architecture/install-boot-storage.md), section 3.2, [S-SRC-INSTALL-SUB]). | The password database of the installed system, as a hash. The response file in memory-backed storage holds the hash until the installation environment ends. |
| Root password | Not typed. No root password exists. | The response file contains the value that disables password sign-in for root ([S-MAN-AUTOINSTALL]). | None. |
| Disk passphrase, at installation | Installer | In the installation plan to the installation back end, then as plain text in the response file in memory-backed storage, from which the installation script passes it to `bioctl(8)` on standard input ([S-SRC-INSTALL-SUB], [S-SRC-BIOCTL], PC-8). | None. The passphrase is stored nowhere. The disk holds the volume key in a form protected by a key derived from the passphrase. The response file exists in memory until the installation script has ended and the back end has overwritten and removed it (KOS-ARC-05, section 3.4, item 8). |
| Disk passphrase, at startup and at resume from hibernation | Boot loader of the base system | Inside the boot loader and the kernel. No kulea OS component takes part. | None. |
| Disk passphrase, current and new, at a change | Settings | Secret fields of the request for OP-36 to the helper, then to `bioctl -s -P` on standard input ([S-SRC-BIOCTL]). The sequence is established by VT-005. | None. |
| Account password, to authorize a class B or class C operation | Authentication dialog of the requesting component | Authentication message to the helper, then to `auth_userokay(3)`, which overwrites the value before it returns ([S-MAN-BSDAUTH]). | None. |
| Account password, at sign-in, at the screen locker, and at `doas(1)` | Programs of the base system and the packaged screen locker | Inside those programs and BSD Authentication. No kulea OS component takes part. | None. |
| New password of an account (OP-13, OP-14) | Settings | Secret field of the request to the helper, then to `passwd(1)` on standard input. VT-012 shows the method; `passwd(1)` ends with status 0 also when it changed nothing, so the result is the read-back ([KOS-SEC-03](privilege-trust.md), section 4.5). | The password database, as a hash. |
| Current and new password of the own account | Settings | To `passwd(1)`, started as the session user, on standard input. | The password database, as a hash. |
| Wi-Fi passphrase | Settings or Setup Assistant | The component derives the 256-bit key from the passphrase and the network name and discards the passphrase. The key travels as 64 hexadecimal digits in the request for OP-03 to the helper, which writes it to the interface configuration file. The graphical Installer configures no network and handles no network key (KOS-ARC-05, section 2.2). | The passphrase: none. The key: the file `/etc/hostname.<interface>`, owner root, group `wheel`, mode 0600, in clear text. While `netstart(8)` applies the file, the key is in the argument list of `ifconfig(8)`, as on every OpenBSD system. A wireless network that a user configures at the installer of the baseline release on the standard installer path is stored by that installer with the passphrase as typed ([S-SRC-INSTALL-SUB]), and the site script sets the mode of that file to 0600 (KOS-ARC-05, section 3.5). |
| Backup repository passphrase | Backup | To the backup engine through its password command interface, over a pipe (ADR-0029). | None. The repository holds its master key in a file protected by a key derived from the passphrase ([S-RESTIC-DESIGN]). The passphrase is asked for at every run. |
| Signing keys of the project and their passphrases | Offline signing equipment ([KOS-SEC-06](supply-chain.md), section 4) | Not transported over a network. | The offline signing equipment and its backups. Never an installed system, a build host, a repository server, or a workstation connected to a network. Installed systems hold the public keys only (DEV-05). |
| Secrets of applications: saved web passwords, mail passwords, SSH keys, tokens | The application | By the rules of the application. No kulea OS component reads or transports them. | Files of the application in the home directory. Their protection is that of the home directory (SCN-09) and of disk encryption (SCN-07). |

### 6.3 Exposures that remain

The following exposures are properties of the specified design. They are published with the limitations of each release (FR-DOC-004).

1. **Observation in the session.** A password typed into a dialog of an X11 session can be observed by any other program connected to the same display (section 4.3, T-03). With GTK 4.22.5, a program of the session obtains the content of a hidden password field through the accessibility interface, and so does a program that starts while the password still stands in the field (KOS-ARC-04, section 10, limitation 15).
2. **Wi-Fi keys at rest.** Wireless keys are stored in clear text in a file that root can read. Disk encryption protects the file on a powered-off computer. A person who obtains root privilege reads all stored keys (T-19).
3. **Wi-Fi keys in the process table.** While the network start script applies an interface configuration, the key is visible in the argument list of `ifconfig(8)` to every local account for the duration of that command ([S-SRC-NETSTART], [S-SRC-KERN-SYSCTL]). This is the behavior of the baseline release and is not changed.
4. **Disk passphrase during installation.** The passphrase exists as plain text in the memory-backed response file until the installation script has ended and the back end has overwritten and removed the file. A person with access to the running installation environment reads it until then. Whether a copy stays in the memory of the environment after that was not examined. After a completed installation with encryption, the kernel holds the key of the volume until the restart (KOS-ARC-05, section 3.3).
5. **Memory.** The disk key, and the secrets of running applications, are in the memory of a running or suspended computer (T-23). A hibernation image contains memory contents. It is written to the encrypted volume when disk encryption is in use, and to an unencrypted disk when it is not ([S-SRC-SOFTRAID]).
6. **Password hashes.** The password database is readable by root only. A person who obtains it, from a system without disk encryption or with root privilege, can test guesses against the hashes without limit.

## 7. Logging and audit

### 7.1 Records

Components of the project write their records through `syslog(3)` and create no log files of their own outside the locations of this table (NFR-REL-008).

| Record | Written by | Location | Readable by | Content |
|---|---|---|---|---|
| Privileged operations | Executor of the Privileged Helper, facility `authpriv` | `/var/log/secure` ([S-SRC-SYSLOG-CONF]) | Root | Two records for each request, one at its acceptance and one with its result, each with a sequence number: operation, account, class, authorization, result, and the parameters listed in [KOS-SEC-03](privilege-trust.md), section 4.3. |
| Use of `doas(1)` | `doas(1)` of the base system, facility `authpriv` ([S-SRC-DOAS]) | `/var/log/secure` | Root | Account, command, and result, as the base system writes them. |
| Authentication messages of the base system | Programs of the base system, facility `auth` | `/var/log/authlog` ([S-SRC-SYSLOG-CONF]) | Root and the group `wheel` | As the base system writes them. |
| Update history | Executor of the Privileged Helper | State directory of the helper ([KOS-ARC-06](../architecture/packages-updates.md), section 10.3) | Every local account | Time, operation, authorizing account, items with versions, and result. |
| Tool output | Executor of the Privileged Helper | State directory of the helper | Root and the group `wheel` | Bounded output of the tools of the last operations, for diagnosis. |
| Messages of session components | Components that run as the session user | The system log, facility `user`, and the session error file in the home directory ([KOS-ARC-04](../architecture/desktop.md), section 4.4) | As the base system configures | Errors and state changes. No personal data beyond the account name. |
| Installation log | Installation back end | Memory of the installation environment. The Installer offers to save it to removable storage ([KOS-ARC-05](../architecture/install-boot-storage.md), section 3.4, FR-INS-016). | The person who performs the installation | The output of the installation script. The script prints a fixed word in place of the answers to password and passphrase questions ([S-SRC-INSTALL-SUB]). |

### 7.2 Rules

1. **No secrets.** No record contains a password, passphrase, key, or password hash. The names of wireless networks are not written to the records of OP-03 and OP-04, because they reveal places the user has been.
2. **Local only.** No record leaves the computer through a kulea OS component. The default configuration sends no log to another system (NFR-PRV-001).
3. **Rotation.** Rotation and retention are those of `newsyslog(8)` in the baseline release for the files of the base system. The update history is kept for the lifetime of the installation, because FR-UPD-007 requires it, and is bounded in size by the number of operations.
4. **Failure.** A failure to write a log record does not block the operation of class A. For class B and class C operations the executor refuses a request when it cannot write the record of the request, so that no administrative change through the helper is unrecorded.
5. **Reports.** The Hardware Report includes the update history and excludes `/var/log/secure` and `/var/log/authlog` (FR-TRB-001, FR-TRB-002).

### 7.3 Limits

1. The records are operational records. They are not tamper-evident. A process with root privilege can change or delete them, and nothing in the default configuration detects this.
2. The records cover the Privileged Helper and what the base system logs. A change made in a root shell is recorded only as the `doas(1)` invocation that started the shell.
3. The design uses no kernel audit facility. Process accounting of the base system stays in its default state.
4. The records are stored on the system they describe. On a system without disk encryption they are readable by a person with physical access.

## 8. Security statement vocabulary

### 8.1 Scope

This section fixes how security properties of kulea OS are worded in public material: the website, release notes, the user guide, interface text, announcements, and the description of the project in its repositories. It applies the editorial policy of [KOS-REF-03](../reference/conventions.md), section 8.2. Statements about verification additionally use the claim vocabulary of [KOS-SEC-04](formal-methods.md), section 3.

### 8.2 Rules

1. **Form.** A security statement names the mechanism, what it protects, the condition under which it does so, and what it does not protect. A statement that lacks the last part is not published.
2. **No absolute terms.** The words and phrases of section 8.4 are not used.
3. **No attribution to a single property.** No statement presents the security of the system as the result of one property. This applies in particular to the use of OpenBSD as the base, to the Rust language, to cryptographic signatures, to disk encryption, and to formal methods. Each of these is described by its specific effect.
4. **Origin.** A statement distinguishes what OpenBSD provides from what the distribution layer adds. Properties of OpenBSD are stated with reference to OpenBSD's own documentation and are not presented as work of the project.
5. **Status.** A control is described as implemented, tested, or qualified only when the evidence required by KOS-REF-03, section 6, exists. Before that, public material describes it as specified or planned.
6. **Verification claims.** A property is described as model-checked, verified within bounds, or proven only with the configuration, bounds, or theorem for which that is true, and never with a stronger term than the method supports.
7. **No comparison.** Security statements do not compare kulea OS with other operating systems or distributions.
8. **Limitations with equal weight.** Every place that lists security features also contains or links the list of limitations of the release, which includes the residual risks of [KOS-SEC-01](threat-model.md), section 5.
9. **Traceability.** Each public security statement corresponds to a control of section 3 and to its evidence. The release readiness record lists the statements checked for a release ([KOS-PMG-05](../project/release-readiness.md)).
10. **Numbers.** Counts and dates, such as the number of published corrections, are given with their date and source.

### 8.3 Approved wordings

The wordings in this table are the reference forms. Material for a release adapts them only by adding detail.

| Subject | Wording |
|---|---|
| Base system | "kulea OS installs the OpenBSD base system as OpenBSD releases it. The security mechanisms of the base system are those of OpenBSD and are described in the OpenBSD documentation." |
| Disk encryption | "Disk encryption protects the data on the disk of a computer that is powered off or hibernated. It does not protect a computer that is running, locked, or suspended, and it does not detect changes to the boot loader. Without the passphrase the data cannot be recovered." |
| Updates | "Base patches, packages, and firmware are installed only after the OpenBSD tools have verified their signatures. A signature shows which key signed a file. It does not show that the file is free of defects." |
| Packages | "Applications are official OpenBSD packages. OpenBSD states that packages are not audited to the standard of its base system." |
| Administration | "Changes to the system require the password of an administrator. Programs that run in the session of an administrator can observe that password when it is typed." |
| Session | "Programs of one desktop session are not isolated from each other. On X11, each program of a session can observe the keyboard input and the window contents of that session." |
| Browser | "The browser package restricts the files that the browser can read and write. By default, downloads and uploads use the download directory." |
| Email client | "The email client package runs without a sandbox. Hostile mail that exploits a defect of the email client acts with the full access of the user's account." |
| Firewall | "With the default settings, connections from the network to the computer are blocked, and no service accepts connections from the network." |
| Privacy | "kulea OS components collect no usage data and create no installation identifier. The connections that an installed system opens without user action are listed in the documentation." |
| Wi-Fi | "Keys of wireless networks are stored in a system file that only the administrator account root can read, in clear text." |
| Firmware | "Device firmware is code of the device manufacturer. It is installed from the firmware distribution of OpenBSD after signature verification, and its content cannot be inspected." |
| Signing keys | "kulea packages and installation images are signed with keys of the project. A person who obtains one of these keys can produce packages that installed systems accept." |
| Implementation language | "Components of the project are written in Rust. Code that does not use `unsafe` is free of several classes of memory errors. Logic errors are not excluded." |
| Formal methods | "The design of the named workflow is model-checked for the stated configuration." Or the corresponding term of KOS-SEC-04, section 3, with its bounds. |
| Physical access | "A person with physical access to a computer without disk encryption can read and change all data on it. With disk encryption, a person with repeated physical access can change the boot loader." |
| Loss of power during an update or a release upgrade | "An update of packages and a release upgrade are not protected against a loss of power. If the power is lost while packages are replaced, the computer may not start without a repair at the text console, files of the packages can be damaged, and a release upgrade may not complete by itself." |

### 8.4 Terms that are not used

The following terms are not used to describe kulea OS or any of its parts, in any language into which material is translated: `secure` or `safe` without the object and the condition, `unbreakable`, `hack-proof`, `bulletproof`, `tamper-proof`, `military-grade`, `bank-grade`, `guaranteed`, `fully protected`, `completely private`, `anonymous`, `untraceable`, `trusted` without stating who trusts what, `hardened` without the list of measures, `proven` outside the vocabulary of KOS-SEC-04, and `impossible` for an attack.

The following forms of statement are not used: that a mechanism "ensures" or "provides" security as a whole, that kulea OS is more secure than another system, that software is secure because it is written in a particular language or because it is signed, and that a property holds for the product when it has been shown only for a model or a component.

<!-- source-links -->
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-BIOCTL]: ../reference/sources.md#s-man-bioctl
[S-MAN-BOOT8]: ../reference/sources.md#s-man-boot8
[S-MAN-BSDAUTH]: ../reference/sources.md#s-man-bsdauth
[S-MAN-BWFM]: ../reference/sources.md#s-man-bwfm
[S-MAN-LOGIN-CONF]: ../reference/sources.md#s-man-login-conf
[S-MAN-MOUNT]: ../reference/sources.md#s-man-mount
[S-MAN-PACKAGES7]: ../reference/sources.md#s-man-packages7
[S-MAN-PLEDGE]: ../reference/sources.md#s-man-pledge
[S-MAN-SECURELEVEL]: ../reference/sources.md#s-man-securelevel
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SOFTRAID]: ../reference/sources.md#s-man-softraid
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-TPM]: ../reference/sources.md#s-man-tpm
[S-MAN-UNVEIL]: ../reference/sources.md#s-man-unveil
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-FAQ-MEDIA]: ../reference/sources.md#s-ob-faq-media
[S-OB-FAQ-PKG]: ../reference/sources.md#s-ob-faq-pkg
[S-OB-INNOVATIONS]: ../reference/sources.md#s-ob-innovations
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-DISPLAY-MANAGERS]: ../reference/sources.md#s-ports-display-managers
[S-PORTS-MAIL]: ../reference/sources.md#s-ports-mail
[S-RESTIC-DESIGN]: ../reference/sources.md#s-restic-design
[S-SRC-BIOCTL]: ../reference/sources.md#s-src-bioctl
[S-SRC-DOAS]: ../reference/sources.md#s-src-doas
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERN-EXEC]: ../reference/sources.md#s-src-kern-exec
[S-SRC-KERN-SYSCTL]: ../reference/sources.md#s-src-kern-sysctl
[S-SRC-LIBEXEC-LOGIN]: ../reference/sources.md#s-src-libexec-login
[S-SRC-NETSTART]: ../reference/sources.md#s-src-netstart
[S-SRC-PF-CONF]: ../reference/sources.md#s-src-pf-conf
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-SIGNIFY-KEYS]: ../reference/sources.md#s-src-signify-keys
[S-SRC-SOFTRAID]: ../reference/sources.md#s-src-softraid
[S-SRC-SYSLOG-CONF]: ../reference/sources.md#s-src-syslog-conf
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
[S-X11-PROTOCOL]: ../reference/sources.md#s-x11-protocol
[S-X11-SECURITY-EXT]: ../reference/sources.md#s-x11-security-ext
