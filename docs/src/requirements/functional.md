# Functional Requirements

| Field | Value |
|---|---|
| Document ID | KOS-REQ-01 |
| Version | 1.0.0 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-08 |

## 1. Purpose and structure

This document specifies what kulea OS does. Each requirement is a record with the fields defined in [KOS-REF-03](../reference/conventions.md), section 5. Requirements are grouped by the use cases of [KOS-FND-03](../foundation/users.md).

| Area | Use case | Section |
|---|---|---|
| FR-INS | UC-01 Installation | 2 |
| FR-FBS | UC-02 First startup | 3 |
| FR-ACC | UC-03 User creation | 4 |
| FR-NET | UC-04 Network configuration | 5 |
| FR-DSK | UC-05 Desktop usage | 6 |
| FR-APP | UC-05 Desktop usage (default applications) | 7 |
| FR-SWM | UC-06 Software installation | 8 |
| FR-UPD | UC-07 Software updates | 9 |
| FR-SEC | UC-08 Security configuration | 10 |
| FR-FIL | UC-09 File management | 11 |
| FR-BKP | UC-10 Backup and recovery | 12 |
| FR-TRB | UC-11 Troubleshooting | 13 |
| FR-DOC | UC-11 Troubleshooting (documentation) | 14 |

Terms in capitals that name components (Installer, Setup Assistant, Update Manager, Settings, Backup, Hardware Report, Privileged Helper) are defined in [KOS-ARC-01](../architecture/system.md). "Tier 1 reference machine", "administrator", "local session user", "baseline release", "official package", and "kulea package" are defined in [KOS-REF-01](../reference/glossary.md).

Verification codes: T test, R randomized testing, D demonstration, I inspection, A analysis, M model checking, B bounded verification, P proof.

## 2. Installation (FR-INS)

### FR-INS-001 Start from installation media

- **Statement:** The installation media MUST start the Installer on every Tier 1 reference machine without the user entering a command.
- **Priority:** P1
- **Rationale:** Installation begins with a predictable start on qualified hardware (UC-01, step 1).
- **Dependencies:** ADR-0003, ADR-0012, HW-001
- **Acceptance criterion:** On each Tier 1 reference machine, starting from the installation media leads to the first Installer screen with no input other than the firmware boot-device selection.
- **Verification:** T, D

### FR-INS-002 Language and keyboard selection

- **Statement:** The Installer MUST ask for the interface language and the keyboard layout before any other input and MUST apply both to the remaining Installer screens and to the installed system.
- **Priority:** P1
- **Rationale:** Every later step depends on the user being able to read the screen and type correctly, in particular when entering a passphrase.
- **Dependencies:** LN-001, LN-004
- **Acceptance criterion:** After selecting a supported language and layout, all subsequent Installer screens use them, a text field echoes the characters of the selected layout, and the first session of the installed system uses the same language and layout.
- **Verification:** T

### FR-INS-003 Hardware summary before installation

- **Statement:** The Installer MUST show, before the disk selection step, a summary that states for graphics, storage controllers, wired network adapters, wireless network adapters, and audio devices whether a driver of the baseline release is attached, and MUST identify devices that require firmware not present on the installation media.
- **Priority:** P1
- **Rationale:** The user learns about unsupported devices before a disk is modified (UC-01, step 3 and flow A1).
- **Dependencies:** FR-TRB-001, KOS-OPS-03
- **Acceptance criterion:** On a machine with one unsupported wireless adapter and one adapter that needs downloadable firmware, the summary lists the first as unsupported and the second as requiring firmware.
- **Verification:** T

### FR-INS-004 Target disk selection

- **Statement:** The Installer MUST list each candidate target disk with its device name, model, capacity, and a description of its current partitions, and MUST NOT offer the device from which the Installer was started.
- **Priority:** P1
- **Rationale:** Selecting the wrong disk destroys data. The information shown allows the user to identify the disk.
- **Dependencies:** NFR-USA-003
- **Acceptance criterion:** With two internal disks and the installation media attached, exactly the two internal disks are listed with correct model and capacity, and the installation media are absent from the list.
- **Verification:** T

### FR-INS-005 No modification before confirmation

- **Statement:** The Installer MUST NOT write to any disk other than the installation media before the user has confirmed the installation summary.
- **Priority:** P1
- **Rationale:** Cancellation at any earlier step leaves the computer unchanged (UC-01, flow A2).
- **Dependencies:** FR-INS-006
- **Acceptance criterion:** In every Installer state before confirmation, the content of all candidate target disks is bit-identical to their content before the Installer started. The installer state model has no transition that writes to a target disk from a state before confirmation.
- **Verification:** T, M

### FR-INS-006 Explicit confirmation of data destruction

- **Statement:** The Installer MUST present a summary that names the disk to be erased by model and capacity, and MUST require a confirming action that is different from the action used to advance the preceding screens.
- **Priority:** P1
- **Rationale:** A habitual "next" action must not be sufficient to erase a disk (DP-5).
- **Dependencies:** NFR-USA-003
- **Acceptance criterion:** Repeating the action that advanced the previous screens does not start the installation. The installation starts only after the distinct confirming action.
- **Verification:** T, I

### FR-INS-007 Single-disk scope

- **Statement:** The Installer MUST modify no disk other than the one that the user selected and confirmed. Outside that disk, an installation MUST change only the boot settings of the firmware that the installation script of the baseline release records for the installed system.
- **Priority:** P1
- **Rationale:** Other disks may hold the user's data or another operating system. The installation script records a boot entry for the installed system in the firmware ([S-MAN-INSTALLBOOT], KOS-ARC-05, section 6.1).
- **Dependencies:** FR-INS-004
- **Acceptance criterion:** After an installation on a machine with two internal disks, the content of the disk that was not selected is bit-identical to its content before the installation, and the boot entries of the firmware differ from their state before only by the entry for the installed system and its place in the boot order.
- **Verification:** T, M

### FR-INS-008 Disk encryption option

- **Statement:** The Installer MUST offer encryption of the installed system with a passphrase, MUST require the passphrase to be entered twice, and MUST reject a mismatch, a passphrase of fewer than 8 characters, and a passphrase that contains a character which the passphrase prompt of the boot loader does not accept with the same keys as the selected keyboard layout.
- **Priority:** P1
- **Rationale:** Portable computers are exposed to loss and theft (KOS-SEC-01). The baseline release provides bootable disk encryption (PC-11). The passphrase prompt of the boot loader does not use the selected keyboard layout, so a passphrase with other characters could be set and then not be entered (ADR-0013). The minimum length is a policy value, and the protection is as strong as the passphrase.
- **Dependencies:** ADR-0013, NFR-SEC-008
- **Acceptance criterion:** With encryption selected, the installed system requests the passphrase at startup, starts with the correct passphrase, and does not start with an incorrect one. The root, home, and swap areas are located inside the encrypted volume. A passphrase of 7 characters, and a passphrase with a character outside the set that VT-005 establishes for the selected layout, are rejected with the reason.
- **Verification:** T, I

### FR-INS-009 Passphrase guidance

- **Statement:** The Installer MUST state, on the screen where the disk passphrase is set, that data cannot be recovered without the passphrase, and MUST allow the user to display the typed passphrase.
- **Priority:** P1
- **Rationale:** Loss of the passphrase is unrecoverable (UC-10, flow A2). A mistyped passphrase under an unfamiliar keyboard layout locks the user out.
- **Dependencies:** FR-INS-002
- **Acceptance criterion:** The statement is present on the passphrase screen in every supported language, and a control reveals the passphrase text.
- **Verification:** I, T

### FR-INS-010 Account and system identity

- **Statement:** The Installer MUST collect a computer name, an account name, a full name, an account password entered twice, and a time zone, MUST validate each value before the confirmation step, MUST reject an account password of fewer than 8 characters, and MUST create the account as an administrator. It MUST propose a computer name that contains no part of the account name or of the full name, and MUST state that the networks which the computer joins receive the computer name.
- **Priority:** P1
- **Rationale:** The installed system needs one administrator account and a valid identity (UC-01, step 6). The DHCP client of the baseline release sends the computer name to every network that the computer joins (ADR-0027, KOS-ARC-07, section 3.5).
- **Dependencies:** ADR-0028, FR-ACC-004
- **Acceptance criterion:** Invalid names are rejected with the reason before confirmation. The proposed computer name contains no part of the entered account name or full name, and the statement about the computer name is shown. After installation the account exists, is an administrator, and signs in with the chosen password. The computer name and time zone are in effect.
- **Verification:** T

### FR-INS-011 Installation without network access

- **Statement:** The Installer MUST complete an installation of the baseline release, the default desktop profile, and the default application set on a computer that has no network connection.
- **Priority:** P1
- **Rationale:** Network adapters may be unusable until firmware is installed (PC-9), and network access is not available in every setting (KOS-FND-03, section 3).
- **Dependencies:** ADR-0012, ADR-0030, NFR-PRF-003
- **Acceptance criterion:** An installation performed with all network adapters disconnected results in a system that reaches the desktop and starts each default application.
- **Verification:** T

### FR-INS-012 Unmodified, verified base system

- **Statement:** The Installer MUST install the file sets of the baseline release as published by OpenBSD and MUST verify each file set against the checksum list signed with the OpenBSD base key for that release before extracting it.
- **Priority:** P1
- **Rationale:** Binary patches and release upgrades apply only to official releases (PC-1, PC-2). Verification detects corrupted or altered media.
- **Dependencies:** ADR-0001, NFR-CMP-001, NFR-SEC-004
- **Acceptance criterion:** An installation from media on which one file set has been altered by one byte stops before that file set is extracted and reports a verification failure.
- **Verification:** T, I

### FR-INS-013 Verified packages at installation

- **Statement:** The Installer MUST install only packages whose signature verifies against the OpenBSD package key of the baseline release or against the kulea package key of the kulea OS release.
- **Priority:** P1
- **Rationale:** Software integrity depends on signature verification at every installation path (KOS-SEC-06).
- **Dependencies:** ADR-0020, NFR-SEC-004
- **Acceptance criterion:** An installation from media on which one package has been altered by one byte reports a verification failure for that package and does not report success.
- **Verification:** T

### FR-INS-014 Redistributable firmware from media

- **Statement:** The Installer MUST install, from the installation media, the firmware packages that OpenBSD distributes and that match devices detected in the computer.
- **Priority:** P1
- **Rationale:** A computer whose only network adapter needs firmware cannot download that firmware (PC-9).
- **Dependencies:** NFR-LIC-003, KOS-ARC-05
- **Acceptance criterion:** On a reference machine whose wireless adapter requires a firmware package, the adapter is usable in the first session after an installation without network access.
- **Verification:** T, D

### FR-INS-015 Progress and completion

- **Statement:** The Installer MUST display the current installation step while installing and MUST report completion only after every step has finished and been checked.
- **Priority:** P1
- **Rationale:** A step is not reported as successful unless it completed (DP-8).
- **Dependencies:** NFR-REL-001
- **Acceptance criterion:** For each injected failure in the installation test suite, the Installer does not display the completion screen.
- **Verification:** T, M

### FR-INS-016 Failure reporting

- **Statement:** When an installation step fails, the Installer MUST name the failed step, MUST state whether the target disk was modified, and MUST offer to save the installation log to removable storage.
- **Priority:** P1
- **Rationale:** The user needs to know the state of the computer and needs material for a problem report (UC-01, flow A3).
- **Dependencies:** FR-INS-018, NFR-REL-007
- **Acceptance criterion:** For each injected failure, the failure screen names the step, states the disk state, and a log file is written to removable storage on request.
- **Verification:** T

### FR-INS-017 Repeatable installation

- **Statement:** After a failed or interrupted installation, the Installer MUST be able to start a new installation on the same disk without manual cleanup.
- **Priority:** P1
- **Rationale:** An interrupted installation must not leave the computer in a state that requires expert repair (DP-8).
- **Dependencies:** FR-INS-015
- **Acceptance criterion:** After power is removed at each of the defined interruption points, a new installation on the same disk completes successfully.
- **Verification:** T

### FR-INS-018 Secret handling during installation

- **Statement:** The Installer MUST NOT write the disk passphrase or an account password in clear text to persistent storage, to a log, to a process argument list, or to the environment of a process.
- **Priority:** P1
- **Rationale:** The unattended installation interface of the baseline release receives the disk passphrase as plain text (PC-8). The design confines that text to memory.
- **Dependencies:** ADR-0012, NFR-SEC-007
- **Acceptance criterion:** After an installation with known marker values as passphrase and password, a search of the target disk, the installation media, and the saved log finds neither marker. Inspection of the Installer design shows that both values are held only in memory-backed storage.
- **Verification:** T, I, A

### FR-INS-019 Remote login disabled at installation

- **Statement:** The Installer MUST configure the installed system so that the secure shell daemon is not started.
- **Priority:** P1
- **Rationale:** The default configuration exposes no network service to other hosts (O-3). The installer of the baseline release enables the daemon by default, so the product sets the value explicitly.
- **Dependencies:** ADR-0015, NFR-SEC-001, NFR-SEC-003
- **Acceptance criterion:** After a default installation, `rcctl get sshd status` reports that the daemon is disabled and no process listens on TCP port 22.
- **Verification:** T

### FR-INS-020 Standard installer path

- **Statement:** The installation media MUST also provide the installer program of the baseline release, started by a documented boot selection, and an installation performed with it using the documented answers MUST produce a kulea OS system.
- **Priority:** P1
- **Rationale:** A text installation path remains available where the graphical Installer cannot start, for example on unsupported graphics hardware, and for people who prefer the OpenBSD installer (U-3).
- **Dependencies:** ADR-0012, FR-DOC-001
- **Acceptance criterion:** Following the documented procedure with the baseline installer on a Tier 1 reference machine results in a system that passes the post-installation checks of AT-INS.
- **Verification:** T

### FR-INS-021 Default storage layout

- **Statement:** The Installer MUST create the storage layout defined in KOS-ARC-05, section 4, without asking the user partitioning questions.
- **Priority:** P1
- **Rationale:** Partitioning is a choice the user has no basis to make (DP-4). The layout carries the mount options on which base-system protections rely.
- **Dependencies:** ADR-0013
- **Acceptance criterion:** After a default installation, the partitions, filesystems, and mount options match the specified layout for the disk size class of the machine.
- **Verification:** T, I

### FR-INS-022 Minimum resource check

- **Statement:** The Installer MUST refuse a target disk smaller than the minimum disk size defined in NFR-PRF-001 and MUST warn when installed memory is below the minimum memory size defined there.
- **Priority:** P1
- **Rationale:** An installation that cannot hold the system or its upgrades fails later in a less recoverable way.
- **Dependencies:** NFR-PRF-001
- **Acceptance criterion:** A disk below the minimum size is shown as not selectable with the reason. A machine below the minimum memory size produces the warning before disk selection.
- **Verification:** T

### FR-INS-023 Manual partitioning in the graphical Installer

- **Statement:** The Installer MAY offer manual partitioning.
- **Priority:** P3
- **Rationale:** Manual partitioning remains available through the standard installer path (FR-INS-020). A graphical partition editor is a large component with data-loss risk.
- **Dependencies:** FR-INS-020
- **Acceptance criterion:** Not applicable until scheduled.
- **Verification:** Not applicable until scheduled.

### FR-INS-024 Installation beside another operating system

- **Statement:** The Installer MAY support installation beside an existing operating system on amd64.
- **Priority:** P3
- **Rationale:** Shared-disk installation multiplies the states the Installer must handle safely. It is a candidate after the whole-disk workflow has been qualified.
- **Dependencies:** ADR-0013
- **Acceptance criterion:** Not applicable until scheduled.
- **Verification:** Not applicable until scheduled.

## 3. First startup (FR-FBS)

### FR-FBS-001 Setup Assistant on first sign-in

- **Statement:** The Setup Assistant MUST start automatically in the first session of the administrator account created by the Installer and MUST NOT start automatically after it has been completed once.
- **Priority:** P1
- **Rationale:** First-boot setup brings the system to a known state (UC-02) without becoming a recurring interruption.
- **Dependencies:** FR-INS-010
- **Acceptance criterion:** The Setup Assistant appears at first sign-in, does not appear at the sign-in after completion, and appears again at the next sign-in when the first session ended before completion.
- **Verification:** T

### FR-FBS-002 Network connection step

- **Statement:** The Setup Assistant MUST offer to connect to a network when no network is connected, using the workflow of FR-NET, and MUST allow the step to be skipped.
- **Priority:** P1
- **Rationale:** Updates and downloadable firmware require a network. Setup is completable without one.
- **Dependencies:** FR-NET-002, FR-NET-003
- **Acceptance criterion:** With no network connected, the step lists wireless networks and connects to a selected network. Skipping the step leads to the next step.
- **Verification:** T

### FR-FBS-003 Firmware completion

- **Statement:** When a network is connected and a detected device requires firmware that is not installed, the Setup Assistant MUST offer to download and install that firmware with the firmware tool of the baseline release.
- **Priority:** P1
- **Rationale:** Firmware that OpenBSD cannot distribute on media is obtained after installation (PC-9).
- **Dependencies:** FR-UPD-004, ADR-0008
- **Acceptance criterion:** On a machine with such a device, accepting the offer installs the firmware, and the Setup Assistant states whether a restart is required for the device to become usable.
- **Verification:** T, D

### FR-FBS-004 Initial update

- **Statement:** When a network is connected, the Setup Assistant MUST check for updates and MUST offer to install the available updates through the Update Manager.
- **Priority:** P1
- **Rationale:** Installation media age. Patches published since the media were built are applied before the system is used.
- **Dependencies:** FR-UPD-001
- **Acceptance criterion:** On a system installed from media older than the latest published patches, the Setup Assistant lists the available updates and installs them on acceptance.
- **Verification:** T

### FR-FBS-005 Privacy and security defaults presented

- **Statement:** The Setup Assistant MUST present the default state of automatic update checks, audio capture, and video capture, and MUST state where each is changed.
- **Priority:** P1
- **Rationale:** The user is informed of defaults that affect privacy and security without being asked to decide them (DP-4, DP-12).
- **Dependencies:** FR-SEC-001, FR-SEC-004
- **Acceptance criterion:** The screen shows the actual state of the three settings as read from the system and names the Settings panel for each.
- **Verification:** T, I

### FR-FBS-006 Completion and later access

- **Statement:** The Setup Assistant MUST end with a pointer to the built-in documentation and MUST be startable again from Settings.
- **Priority:** P1
- **Rationale:** The user knows where help is and can repeat a skipped step (UC-02, flow A3).
- **Dependencies:** FR-DOC-001
- **Acceptance criterion:** The final screen opens the built-in documentation on request. Settings contains an entry that starts the Setup Assistant.
- **Verification:** T

### FR-FBS-007 Every step optional

- **Statement:** Every Setup Assistant step MUST be skippable, and a system on which every step was skipped MUST be fully usable.
- **Priority:** P1
- **Rationale:** The Setup Assistant assists. It does not gate use of the computer.
- **Dependencies:** None
- **Acceptance criterion:** After skipping every step, the desktop acceptance tests AT-DSK pass.
- **Verification:** T

## 4. Accounts (FR-ACC)

### FR-ACC-001 Create accounts

- **Statement:** Settings MUST allow an administrator to create a user account with an account name, a full name, a role of standard or administrator, and an initial password of at least 8 characters.
- **Priority:** P1
- **Rationale:** A shared computer needs separate accounts (UC-03).
- **Dependencies:** ADR-0008, ADR-0028
- **Acceptance criterion:** A created account appears in the system account database with the selected role, has a home directory with the default session configuration, and signs in at the sign-in screen.
- **Verification:** T

### FR-ACC-002 Change own password

- **Statement:** Settings MUST allow a user to change the password of their own account after entering the current password, and MUST reject a new password of fewer than 8 characters.
- **Priority:** P1
- **Rationale:** Password change is a routine task that must not require a terminal (O-1).
- **Dependencies:** ADR-0008
- **Acceptance criterion:** After the change, sign-in succeeds with the new password and fails with the old one. A wrong current password leaves the password unchanged.
- **Verification:** T

### FR-ACC-003 Remove accounts

- **Statement:** Settings MUST allow an administrator to remove a user account, MUST ask whether the home directory is kept or deleted, and MUST refuse to remove the last administrator account.
- **Priority:** P1
- **Rationale:** Removing the last administrator leaves the system without administration (UC-03, flow A2).
- **Dependencies:** ADR-0028
- **Acceptance criterion:** Removal with "keep" leaves the home directory in place. Removal with "delete" removes it. With one administrator account, the removal control for that account is unavailable and a direct request to the Privileged Helper is refused.
- **Verification:** T, M

### FR-ACC-004 Validation of account data

- **Statement:** The Installer and Settings MUST reject account names that are in use, reserved, or not valid under the account rules of the baseline release, before any change is made.
- **Priority:** P1
- **Rationale:** Invalid input is rejected before the system is modified (DP-8).
- **Dependencies:** KOS-SEC-03
- **Acceptance criterion:** Each name in the invalid-name test set is rejected with a reason, and the account database is unchanged.
- **Verification:** T, R

### FR-ACC-005 Change role

- **Statement:** Settings MUST allow an administrator to change the role of an account between standard and administrator, subject to the rule of FR-ACC-003 for the last administrator.
- **Priority:** P1
- **Rationale:** Roles change over the life of a shared computer.
- **Dependencies:** ADR-0028
- **Acceptance criterion:** After the change, the account's group membership matches the role, and the account's ability to authorize administrative operations matches the role at its next sign-in.
- **Verification:** T

### FR-ACC-006 No automatic sign-in by default

- **Statement:** The product MUST NOT configure automatic sign-in in the default installation.
- **Priority:** P1
- **Rationale:** Automatic sign-in removes the protection of the account password for anyone with physical access to a running or resumed computer.
- **Dependencies:** ADR-0011
- **Acceptance criterion:** After a default installation, the sign-in screen requires a password.
- **Verification:** T

## 5. Network (FR-NET)

### FR-NET-001 Automatic wired configuration

- **Statement:** The installed system MUST configure a wired network adapter automatically for IPv4 by DHCP and for IPv6 by stateless address autoconfiguration when a cable is attached.
- **Priority:** P1
- **Rationale:** A wired connection requires no user decision (UC-04, step 1).
- **Dependencies:** ADR-0014
- **Acceptance criterion:** On a network that offers DHCP and router advertisements, the adapter obtains an IPv4 address and an IPv6 address after the cable is attached, without user action, and name resolution works.
- **Verification:** T

### FR-NET-002 List wireless networks

- **Statement:** The network panel MUST list the wireless networks in range with name, signal strength, and security type, and MUST refresh the list on request.
- **Priority:** P1
- **Rationale:** The user selects a network from what is available (UC-04, step 2).
- **Dependencies:** ADR-0014, ADR-0008
- **Acceptance criterion:** In a test environment with three access points of different security types, the panel lists all three with the correct security type.
- **Verification:** T

### FR-NET-003 Join a wireless network

- **Statement:** The network panel MUST join a selected wireless network that uses a security mode supported by the baseline release, after the user enters the passphrase where one is required.
- **Priority:** P1
- **Rationale:** Joining a wireless network is the most common network task on portable computers.
- **Dependencies:** ADR-0014, HW-005
- **Acceptance criterion:** On each Tier 1 reference machine with a wireless adapter, joining a WPA2-PSK network results in connectivity, and the panel shows the connected state.
- **Verification:** T, D

### FR-NET-004 Remembered networks

- **Statement:** The installed system MUST remember each joined wireless network and MUST rejoin a remembered network in range after startup, resume, and loss of signal, without user action.
- **Priority:** P1
- **Rationale:** A portable computer moves between known networks (UC-04, step 5).
- **Dependencies:** ADR-0014
- **Acceptance criterion:** With two remembered networks, the computer connects to whichever is in range after startup and after resume, and switches when one becomes unavailable and the other is in range.
- **Verification:** T, D

### FR-NET-005 Forget a network

- **Statement:** The network panel MUST allow the user to remove a remembered network together with its stored network key.
- **Priority:** P1
- **Rationale:** Stored credentials are removable by the user (UC-04, flow A2).
- **Dependencies:** FR-NET-004
- **Acceptance criterion:** After removal, the network is not rejoined automatically, and its name and network key are absent from the network configuration files.
- **Verification:** T, I

### FR-NET-006 Connection state and failure

- **Statement:** The network panel MUST show the connection state of each adapter, and when joining fails it MUST report the failure and keep the previously remembered networks unchanged.
- **Priority:** P1
- **Rationale:** A failed attempt must not degrade a working configuration (DP-8).
- **Dependencies:** NFR-REL-002
- **Acceptance criterion:** After an attempt with a wrong passphrase, the panel reports that no connection was established, and the previously remembered networks still connect.
- **Verification:** T

### FR-NET-007 Unsupported security modes

- **Statement:** The network panel MUST show a wireless network that uses a security mode not supported by the baseline release as unavailable and MUST state the reason.
- **Priority:** P1
- **Rationale:** A real limitation is stated plainly at the point where it matters (UC-04, flow A4).
- **Dependencies:** KOS-ARC-07
- **Acceptance criterion:** A test access point configured with an unsupported mode is listed, cannot be selected for joining, and shows the reason.
- **Verification:** T

### FR-NET-008 Protection of stored network credentials

- **Statement:** The key of a wireless network MUST be stored only in the network configuration files of the baseline release, in the derived form that these files accept, with permissions that prevent reading by accounts other than root, and the passphrase from which it is derived MUST NOT be stored.
- **Priority:** P1
- **Rationale:** Configuration is held in the files OpenBSD documents (DP-7), and credentials are not readable by other users.
- **Dependencies:** ADR-0014, ADR-0017
- **Acceptance criterion:** After joining a network, its network key is present only in the interface configuration file, that file has the mode 0600 and the owner root, the passphrase is present in no file, and no kulea OS component holds another copy.
- **Verification:** T, I

### FR-NET-009 Joining networks without administrator authentication

- **Statement:** A local session user MUST be able to join and forget wireless networks without administrator authentication.
- **Priority:** P1
- **Rationale:** Joining a network is routine activity for any person using a portable computer. The operation is restricted to the person at the console and to a validated request (KOS-SEC-03, section 4).
- **Dependencies:** ADR-0008
- **Acceptance criterion:** A standard user signed in at the console joins a network without a password prompt for an administrator. The same request from another account, and the same request while no session is running on the console, are refused.
- **Verification:** T

### FR-NET-010 Manual address configuration

- **Statement:** Settings SHOULD allow an administrator to configure a static IPv4 or IPv6 address, gateway, and name servers for an adapter.
- **Priority:** P2
- **Rationale:** Some networks do not offer automatic configuration. The interface configuration files remain editable by hand in the first general release.
- **Dependencies:** ADR-0014
- **Acceptance criterion:** A static configuration entered in Settings is written to the interface configuration file, takes effect, and persists across restart.
- **Verification:** T

### FR-NET-011 Networks that require sign-in through a web page

- **Statement:** The default network configuration MUST NOT prevent sign-in to a network that requires authentication through a web page.
- **Priority:** P1
- **Rationale:** Such networks are common in public places (UC-04, flow A3). The requirement constrains the default name-resolution configuration.
- **Dependencies:** ADR-0014
- **Acceptance criterion:** On a test network with a sign-in page, the default browser reaches the sign-in page and, after sign-in, reaches external sites, with the default configuration.
- **Verification:** T

### FR-NET-012 Virtual private networks

- **Statement:** Settings MAY provide a graphical configuration for virtual private network interfaces of the baseline release.
- **Priority:** P3
- **Rationale:** Candidate function. The interfaces of the baseline release remain configurable by hand.
- **Dependencies:** ADR-0014
- **Acceptance criterion:** Not applicable until scheduled.
- **Verification:** Not applicable until scheduled.

## 6. Desktop session (FR-DSK)

### FR-DSK-001 Graphical sign-in

- **Statement:** The installed system MUST present a graphical sign-in screen after startup on which a user signs in with account name and password.
- **Priority:** P1
- **Rationale:** UC-05, operation 1.
- **Dependencies:** ADR-0011
- **Acceptance criterion:** On each Tier 1 reference machine, the sign-in screen appears after startup and a valid account name and password start the desktop session.
- **Verification:** T, D

### FR-DSK-002 Screen lock

- **Statement:** The desktop session MUST lock the screen on request, after the idle period configured in Settings, and before the computer suspends, and MUST require the user's password to unlock.
- **Priority:** P1
- **Rationale:** An unattended or resumed computer does not expose the session.
- **Dependencies:** NFR-SEC-009, ADR-0009
- **Acceptance criterion:** The lock engages in each of the three cases. After resume, no content of the session is visible before the password is entered.
- **Verification:** T

### FR-DSK-003 Session and power actions

- **Statement:** The session menu MUST offer lock, sign out, suspend, restart, and shut down, and a local session user MUST be able to perform them without administrator authentication.
- **Priority:** P1
- **Rationale:** Power actions are routine for the person at the console (UC-05, operation 5).
- **Dependencies:** ADR-0008, ADR-0009, HW-008
- **Acceptance criterion:** Each action, selected by a standard user at the console, takes effect without a password prompt for an administrator.
- **Verification:** T, D

### FR-DSK-004 Desktop elements

- **Statement:** The default desktop profile MUST provide an application menu, a window list, at least two workspaces, a clock, and indicators for network state, audio volume, battery charge on battery-powered machines, and notifications.
- **Priority:** P1
- **Rationale:** UC-05, operations 2, 4, and 6.
- **Dependencies:** ADR-0009
- **Acceptance criterion:** Each element is present after first sign-in and reflects the actual system state.
- **Verification:** T, I

### FR-DSK-005 Audio output control

- **Statement:** The desktop session MUST allow the user to change the output volume, to mute, and to select the output device among the audio devices attached by the baseline release.
- **Priority:** P1
- **Rationale:** UC-05, operation 4.
- **Dependencies:** ADR-0016, HW-006
- **Acceptance criterion:** On each Tier 1 reference machine, the volume control changes the audible level, and with a USB audio device attached, selecting it moves playback to that device.
- **Verification:** T, D

### FR-DSK-006 Display configuration

- **Statement:** The desktop session MUST allow the user to set the resolution, arrangement, and primary display of the attached displays and to adjust backlight brightness on machines whose backlight the baseline release controls.
- **Priority:** P1
- **Rationale:** UC-05, operation 4.
- **Dependencies:** ADR-0009, HW-003, HW-004
- **Acceptance criterion:** On each Tier 1 reference laptop, an external display is detected and configurable, the configuration persists across sign-out, and the brightness control changes the backlight.
- **Verification:** T, D

### FR-DSK-007 Keyboard layout and input method switching

- **Statement:** The desktop session MUST allow the user to select keyboard layouts and to switch between the configured layouts and input methods with a documented key combination and an on-screen indicator.
- **Priority:** P1
- **Rationale:** UC-05, operation 4, and U-6.
- **Dependencies:** ADR-0025, LN-004, LN-005
- **Acceptance criterion:** With English and Japanese configured, the key combination switches the input method, the indicator shows the active method, and Japanese text is entered in the default browser, the office suite, and the text editor.
- **Verification:** T

### FR-DSK-008 Suspend and resume

- **Statement:** On machines qualified for suspend, the desktop session MUST suspend the computer on request and when the lid is closed, and the session MUST be usable after resume with network and audio restored.
- **Priority:** P1
- **Rationale:** UC-05, operation 5. Suspend is a baseline expectation on portable computers.
- **Dependencies:** HW-008, FR-DSK-002, FR-NET-004
- **Acceptance criterion:** On each Tier 1 reference laptop, 20 consecutive suspend and resume cycles complete with the session locked on resume, the display restored, the remembered wireless network rejoined, and audio playback working.
- **Verification:** T, D

### FR-DSK-009 Battery state and critical charge

- **Statement:** On battery power, the desktop session MUST warn at the low charge level, and the installed system MUST perform at the critical charge level the action that KOS-ARC-04, section 5.1, specifies for the computer.
- **Priority:** P1
- **Rationale:** Loss of power in a running session loses unsaved work (UC-05, flow F2).
- **Dependencies:** ADR-0009, HW-008
- **Acceptance criterion:** With a simulated or real discharge, the warning appears at the low level and the specified action is taken at the critical level.
- **Verification:** T

### FR-DSK-010 Fallback session

- **Statement:** When the default desktop session fails to start, the sign-in screen MUST return, and a fallback session that provides a terminal MUST be selectable by a documented method.
- **Priority:** P1
- **Rationale:** A broken session configuration must not lock the user out (UC-05, flow F1).
- **Dependencies:** ADR-0011
- **Acceptance criterion:** With the session configuration of the test account deliberately broken, the sign-in screen returns after the failed start, and the fallback session starts by the documented method.
- **Verification:** T

### FR-DSK-011 Notifications

- **Statement:** The desktop session MUST display notifications from applications and from the Update Manager and MUST keep them retrievable until dismissed.
- **Priority:** P1
- **Rationale:** UC-05, operation 6. Update notifications must not be missed because the user was away.
- **Dependencies:** ADR-0009, FR-UPD-002
- **Acceptance criterion:** A test notification and an update notification are displayed and remain listed until dismissed.
- **Verification:** T

### FR-DSK-012 Printing to PDF

- **Statement:** The default browser, office suite, and document viewer MUST be able to print to a PDF file.
- **Priority:** P1
- **Rationale:** Producing a PDF document is a routine office task and requires no printing service.
- **Dependencies:** ADR-0030
- **Acceptance criterion:** Each of the three applications writes a PDF file that the default document viewer opens.
- **Verification:** T

### FR-DSK-013 Printing to printers

- **Statement:** The product SHOULD support printing to network printers through a print service that is not installed by default and that is added and configured through Settings.
- **Priority:** P2
- **Rationale:** A print service adds a local service and, for printer discovery, network listeners. It is scheduled after the first general release, together with its security analysis.
- **Dependencies:** ADR-0015, ADR-0030
- **Acceptance criterion:** After the print service is added, a test page prints on a reference network printer, and the default installation without the service has no print-related listener.
- **Verification:** T, D

### FR-DSK-014 Alternative desktop profile

- **Statement:** The product MAY offer an alternative desktop profile that is installed after installation through Settings and selected at sign-in.
- **Priority:** P2
- **Rationale:** One default profile is installed (NG-6). An alternative profile is an opt-in addition with its own qualification status (ADR-0010).
- **Dependencies:** ADR-0010, ADR-0011
- **Acceptance criterion:** After the alternative profile is added, both profiles are selectable at sign-in, and removing the alternative profile restores the default-only state.
- **Verification:** T

### FR-DSK-015 Time zone and clock

- **Statement:** Settings MUST allow an administrator to change the time zone, and the installed system MUST keep the clock synchronized using the time daemon of the baseline release in its default configuration.
- **Priority:** P1
- **Rationale:** Correct time is required for certificate validation and for update checks.
- **Dependencies:** ADR-0015
- **Acceptance criterion:** A time zone change takes effect in new sessions. With network access, the clock offset reported by the time daemon is within its normal synchronized range.
- **Verification:** T

## 7. Default applications (FR-APP)

### FR-APP-001 Default application set

- **Statement:** A default installation MUST provide one application for each of the following functions: web browser, email client, office suite, PDF viewer, image viewer, audio and video player, text editor, file manager, archive manager, terminal emulator, calculator, and screenshot tool.
- **Priority:** P1
- **Rationale:** The desktop is ready for everyday tasks after installation (O-1). One application per function keeps the set small (DP-3).
- **Dependencies:** ADR-0030
- **Acceptance criterion:** Each function has exactly one application in the application menu after a default installation, and each starts on every Tier 1 reference machine.
- **Verification:** T, I

### FR-APP-002 Applications from official packages

- **Statement:** Every application in the default application set MUST be installed from an official package of the baseline release, without modification of the package.
- **Priority:** P1
- **Rationale:** Applications then receive the security updates that OpenBSD publishes for the release (PC-4), and the project maintains no application builds (NG-4).
- **Dependencies:** ADR-0004, NFR-CMP-004
- **Acceptance criterion:** For each default application, the installed package signature is the official one, and the package appears in the package index of the baseline release.
- **Verification:** I, T

### FR-APP-003 File type associations

- **Statement:** The default desktop profile MUST associate common document, image, audio, video, archive, and web file types with the corresponding default application.
- **Priority:** P1
- **Rationale:** Opening a file starts the expected application (UC-09, operation 2).
- **Dependencies:** FR-APP-001
- **Acceptance criterion:** Each file in the file-type test set opens in the specified default application from the file manager.
- **Verification:** T

### FR-APP-004 Browser confinement preserved

- **Statement:** The product MUST NOT weaken the `pledge(2)` and `unveil(2)` configuration with which the default browser is packaged.
- **Priority:** P1
- **Rationale:** The browser processes content from sources the user does not control (KOS-SEC-01). The confinement shipped with the package limits the files a compromised browser process can reach.
- **Dependencies:** ADR-0030, NFR-SEC-010
- **Acceptance criterion:** The browser confinement configuration files on a default installation are identical to those in the official package, and no kulea OS component writes to them.
- **Verification:** I, T

### FR-APP-005 Browser file access documented in place

- **Statement:** The built-in documentation and the Setup Assistant MUST state which directories the default browser can read and write, and that files outside those directories cannot be uploaded or saved directly.
- **Priority:** P1
- **Rationale:** The confinement changes ordinary behavior, for example attaching a file to a web form. The user is told what to expect and why.
- **Dependencies:** FR-APP-004, FR-DOC-001
- **Acceptance criterion:** The statement is present in both places and matches the packaged configuration of the baseline release.
- **Verification:** I

### FR-APP-006 Development tools

- **Statement:** A default installation MUST include the compiler file set of the baseline release, and the software tool MUST offer a version control client and a scripting language interpreter for installation.
- **Priority:** P1
- **Rationale:** Basic software development is an intended use (U-4). The compiler file set is part of a complete OpenBSD installation and of every release upgrade.
- **Dependencies:** ADR-0030
- **Acceptance criterion:** A C program compiles and runs on a default installation. The named packages are found and installed through the software tool.
- **Verification:** T

### FR-APP-007 Removal of default applications

- **Statement:** The software tool MUST allow an administrator to remove any default application that is not required by the desktop profile or by a kulea OS component.
- **Priority:** P1
- **Rationale:** The default set is a starting point. The user decides what stays installed.
- **Dependencies:** FR-SWM-003, ADR-0021
- **Acceptance criterion:** The office suite is removable, and after removal, routine updates and release upgrades do not reinstall it.
- **Verification:** T

## 8. Software management (FR-SWM)

### FR-SWM-001 Search packages

- **Statement:** The software tool MUST search the configured package repositories by package name and description and MUST show name, version, and description for each result.
- **Priority:** P1
- **Rationale:** UC-06, steps 1 and 2.
- **Dependencies:** ADR-0004
- **Acceptance criterion:** A search for a term that occurs in a package description returns that package with its version.
- **Verification:** T

### FR-SWM-002 Install packages

- **Statement:** The software tool MUST install a selected package with the package tools of the baseline release, after showing the additional packages to be installed and the disk space required, and after administrator authorization.
- **Priority:** P1
- **Rationale:** UC-06, steps 3 and 4. The package database remains the one OpenBSD maintains (DP-7).
- **Dependencies:** ADR-0004, ADR-0008
- **Acceptance criterion:** After installation through the tool, `pkg_info` lists the package and its dependencies, and the application starts.
- **Verification:** T

### FR-SWM-003 Remove packages

- **Statement:** The software tool MUST remove a selected package after administrator authorization and MUST refuse to remove a package that is required by the desktop profile or by a kulea OS component, stating which component requires it.
- **Priority:** P1
- **Rationale:** UC-06, flow A1. Removal through the tool cannot disable the product's own workflows.
- **Dependencies:** ADR-0021
- **Acceptance criterion:** An ordinary package is removed. An attempt to remove a required package is refused with the reason.
- **Verification:** T

### FR-SWM-004 Mandatory signature verification

- **Statement:** The software tool MUST NOT install a package whose signature does not verify against a trusted package key and MUST NOT offer a way to bypass verification.
- **Priority:** P1
- **Rationale:** UC-06, flow A2, and KOS-SEC-06.
- **Dependencies:** ADR-0020, NFR-SEC-004
- **Acceptance criterion:** A package altered by one byte, served from a test repository, is not installed and the failure is reported. The Privileged Helper interface has no request that installs an unsigned package.
- **Verification:** T, I

### FR-SWM-005 Repository scope

- **Statement:** The software tool MUST use only the OpenBSD package repository for the baseline release, selected through the installation URL of the system, and the kulea package repository.
- **Priority:** P1
- **Rationale:** The product does not operate or integrate third-party software channels (NG-11). The trust boundary of package sources stays fixed.
- **Dependencies:** ADR-0004, ADR-0005
- **Acceptance criterion:** The repository list used by the tool consists of the two sources. The tool has no control for adding a source.
- **Verification:** I, T

### FR-SWM-006 Interrupted package operations

- **Statement:** After an interrupted package operation, the software tool MUST detect the inconsistent state at its next start and MUST offer to repair it with the package tools of the baseline release.
- **Priority:** P1
- **Rationale:** UC-06, flow A3, and DP-8.
- **Dependencies:** NFR-REL-001
- **Acceptance criterion:** After power is removed during a package installation, the next start of the tool reports the state, and the offered repair results in a consistent package database as reported by the package checking tool.
- **Verification:** T

### FR-SWM-007 Mirror selection

- **Statement:** Settings SHOULD allow an administrator to select the OpenBSD mirror used for packages, patches, and upgrades from the list of mirrors that OpenBSD publishes.
- **Priority:** P2
- **Rationale:** The default mirror is sufficient for the first general release. The installation URL file remains editable by hand.
- **Dependencies:** ADR-0004
- **Acceptance criterion:** After selection, the installation URL file contains the selected mirror and an update check uses it.
- **Verification:** T

## 9. Updates and upgrades (FR-UPD)

### FR-UPD-001 Unified update check

- **Statement:** The Update Manager MUST check, in one operation, for base system patches, updates of the system databases that the baseline release distributes with a tool of their own, updated official packages, updated kulea packages, and firmware updates, using the corresponding tools of the baseline release.
- **Priority:** P1
- **Rationale:** One workflow covers every update source (O-4, UC-07).
- **Dependencies:** ADR-0004, ADR-0008
- **Acceptance criterion:** On a test system with one pending item in each category, a single check lists an item of every category.
- **Verification:** T

### FR-UPD-002 Scheduled check and notification

- **Statement:** While a user is signed in and a network is available, the installed system MUST check for updates at the start of the session and every 24 hours afterward whenever the last completed check is older than 24 hours, MUST notify the signed-in administrator when updates are available, and MUST allow the scheduled check to be disabled in Settings.
- **Priority:** P1
- **Rationale:** Security patches are useful only when the user learns of them. A system on which nobody is signed in has nobody to notify and performs no check (ADR-0032). The check is the only connection without a user action that a component of the project opens, and it is under user control (DP-12).
- **Dependencies:** ADR-0032, NFR-PRV-002
- **Acceptance criterion:** With a pending patch on the test mirror, a notification appears in the session of an administrator within 24 hours of network availability, and after a sign-in that follows a period of more than 24 hours without a session, it appears after the duration of one check. With the check disabled, no connection to the update sources is made.
- **Verification:** T

### FR-UPD-003 Update listing

- **Statement:** The Update Manager MUST list each available update with its category, its identifier or package name, the installed and the available version where applicable, and the description published with it.
- **Priority:** P1
- **Rationale:** The administrator sees what will change before authorizing it (DP-4).
- **Dependencies:** FR-UPD-001
- **Acceptance criterion:** For a pending base patch, the list shows the patch identifier and the description that OpenBSD published for it, obtained from the source that VT-007 establishes. For a package, it shows both versions.
- **Verification:** T

### FR-UPD-004 Verified updates only

- **Statement:** The Update Manager MUST install only updates that the tools of the baseline release have verified against the trusted keys of the installed release, and MUST report a verification failure without installing the item concerned.
- **Priority:** P1
- **Rationale:** O-4 and KOS-SEC-06.
- **Dependencies:** ADR-0020, NFR-SEC-004
- **Acceptance criterion:** With an altered patch, package, or firmware file on the test mirror, the item is not installed and the failure is reported, while unaffected items are handled according to FR-UPD-006.
- **Verification:** T

### FR-UPD-005 Administrator authorization

- **Statement:** The Update Manager MUST require administrator authentication before installing updates.
- **Priority:** P1
- **Rationale:** Installing software changes the system for all users (KOS-SEC-03).
- **Dependencies:** ADR-0008
- **Acceptance criterion:** A standard user sees available updates and cannot install them. An administrator installs them after authentication.
- **Verification:** T

### FR-UPD-006 Update result

- **Statement:** After an update run, the Update Manager MUST report for each item whether it was installed, MUST state whether a restart is required, and MUST state which running applications need to be restarted to use their updated version.
- **Priority:** P1
- **Rationale:** UC-07, step 4. A patched kernel or an updated browser takes effect only after restart.
- **Dependencies:** FR-UPD-001
- **Acceptance criterion:** After installing a kernel patch, the restart indication is shown and remains until restart. After updating a running application, that application is named.
- **Verification:** T

### FR-UPD-007 Update history

- **Statement:** The Update Manager MUST keep and display a history of update runs with date, items, and result.
- **Priority:** P1
- **Rationale:** UC-11, operation 3. The history supports troubleshooting and audit.
- **Dependencies:** ADR-0017
- **Acceptance criterion:** After two update runs, both appear in the history with their items and results, and the history survives restart.
- **Verification:** T

### FR-UPD-008 Offer of a release upgrade

- **Statement:** When a kulea OS release for the OpenBSD release that follows the installed baseline is published, the Update Manager MUST offer the upgrade with a link to its release notes.
- **Priority:** P1
- **Rationale:** UC-07, release upgrade, step 1.
- **Dependencies:** ADR-0002, KOS-OPS-01
- **Acceptance criterion:** With upgrade metadata for the following release on the test repository, the offer appears with the release notes link. Without that metadata, no offer appears even when the OpenBSD release exists on the mirror.
- **Verification:** T

### FR-UPD-009 Upgrade prerequisites

- **Statement:** Before a release upgrade, the Update Manager MUST verify that routine updates are installed, that the free space required by the upgrade tool of the baseline release is available, and that a battery-powered machine is on external power, and MUST NOT start the upgrade while a prerequisite is unmet.
- **Priority:** P1
- **Rationale:** UC-07, flow A1. The upgrade tool refuses to run when the `/usr` filesystem is nearly full, and a failed precondition is cheaper to report before the restart than after.
- **Dependencies:** KOS-ARC-06
- **Acceptance criterion:** For each prerequisite, a test system that violates it shows the unmet prerequisite with its remedy, and the upgrade does not start.
- **Verification:** T, M

### FR-UPD-010 Backup advice before upgrade

- **Statement:** Before a release upgrade, the Update Manager MUST show the date of the last completed backup and MUST offer to start Backup.
- **Priority:** P1
- **Rationale:** UC-07, release upgrade, step 2.
- **Dependencies:** FR-BKP-001
- **Acceptance criterion:** The upgrade confirmation screen shows the last backup date or states that no backup exists, and the offer starts Backup.
- **Verification:** T

### FR-UPD-011 Release upgrade with the upstream mechanism

- **Statement:** The Update Manager MUST perform the base system upgrade with the upgrade tool of the baseline release, using file sets verified against the OpenBSD base key of the target release.
- **Priority:** P1
- **Rationale:** PC-2 and DP-1. The project does not implement its own base upgrade.
- **Dependencies:** ADR-0001, ADR-0004
- **Acceptance criterion:** After the upgrade, the kernel and base system are those of the target OpenBSD release, and the binary patch tool of the target release lists and installs patches.
- **Verification:** T

### FR-UPD-012 Upgrade completion

- **Statement:** After the base system upgrade, the installed system MUST update official packages and kulea packages to the target release, MUST apply the configuration changes of the kulea OS release, and MUST report completion only when each of these steps has finished and been checked.
- **Priority:** P1
- **Rationale:** UC-07, release upgrade, step 5. A base upgrade without matching packages leaves applications unusable.
- **Dependencies:** FR-UPD-011, FR-UPD-014, KOS-ARC-06
- **Acceptance criterion:** After an upgrade rehearsal on each Tier 1 reference machine, all packages are at the versions of the target release, the desktop acceptance tests AT-DSK pass, and the Update Manager reports completion.
- **Verification:** T, D

### FR-UPD-013 Resumable upgrade

- **Statement:** The release upgrade MUST be resumable: after an interruption at any step following the base system upgrade, the installed system MUST continue from the interrupted step at the next start or at the next start of the Update Manager.
- **Priority:** P1
- **Rationale:** UC-07, flow A3, and DP-8.
- **Dependencies:** NFR-REL-001, KOS-SEC-04
- **Acceptance criterion:** For each defined interruption point, the upgrade completes after restart without manual repair. The upgrade state model has no reachable state without a transition toward completion or toward a documented recovery procedure.
- **Verification:** T, M

### FR-UPD-014 Configuration merge after upgrade

- **Statement:** After a release upgrade, the Update Manager MUST detect configuration files that the upgrade could not merge automatically, MUST merge those that kulea OS manages, and MUST list the others for the administrator with the documented merge procedure.
- **Priority:** P1
- **Rationale:** The upgrade of the baseline release leaves locally modified configuration files for manual merging. Files that the product itself changed are the product's responsibility.
- **Dependencies:** ADR-0017, KOS-ARC-08
- **Acceptance criterion:** After an upgrade rehearsal with one kulea-managed file and one user-modified file changed upstream, the first is merged automatically and the second is listed.
- **Verification:** T

### FR-UPD-015 No skipped releases

- **Statement:** The Update Manager MUST offer an upgrade only to the release that immediately follows the installed baseline.
- **Priority:** P1
- **Rationale:** Upgrades are supported from one release to the next (PC-2).
- **Dependencies:** ADR-0002
- **Acceptance criterion:** On a system two releases behind, the offered upgrade targets the next release, and a second upgrade is offered after the first completes.
- **Verification:** T

### FR-UPD-016 End of maintenance notice

- **Statement:** When the installed baseline no longer receives application security updates or base system patches, the Update Manager MUST state this in its main view and in a notification, together with the available upgrade.
- **Priority:** P1
- **Rationale:** UC-07, flow A4. Application security updates end when the following OpenBSD release is published (PC-4).
- **Dependencies:** KOS-OPS-05
- **Acceptance criterion:** With repository metadata that marks the installed release as past maintenance, the statement and notification appear.
- **Verification:** T

### FR-UPD-017 Failure isolation in routine updates

- **Statement:** When one item of a routine update fails, the Update Manager MUST leave the system in a consistent state as reported by the package and patch tools and MUST report which items were installed and which were not.
- **Priority:** P1
- **Rationale:** DP-8. Network loss during an update is an ordinary event.
- **Dependencies:** NFR-REL-001
- **Acceptance criterion:** With the network disconnected during the package phase of an update run, the package database is consistent, the report distinguishes installed from pending items, and a later run completes the update.
- **Verification:** T

### FR-UPD-018 Reverting a base patch

- **Statement:** The Update Manager SHOULD allow an administrator to revert the most recently installed base system patch using the binary patch tool of the baseline release.
- **Priority:** P2
- **Rationale:** The tool provides the function. A graphical control is scheduled after the first general release. The command is documented for the first general release.
- **Dependencies:** FR-DOC-002
- **Acceptance criterion:** After reverting, the patch is listed as available again and the patched files are restored.
- **Verification:** T

### FR-UPD-019 Automatic installation of updates

- **Statement:** The Update Manager MAY install routine updates automatically when the administrator has enabled this in Settings.
- **Priority:** P3
- **Rationale:** Unattended installation changes software under a running session and requires a decision on its default and its failure handling (ADR-0032).
- **Dependencies:** ADR-0032
- **Acceptance criterion:** Not applicable until scheduled.
- **Verification:** Not applicable until scheduled.

## 10. Security settings (FR-SEC)

### FR-SEC-001 Security overview

- **Statement:** Settings MUST provide one view that shows the state of disk encryption, updates and the scheduled update check, the host firewall, the remote login service, audio capture, video capture, automatic sign-in, and the idle screen lock of the signed-in user, each read from the system when the view is opened.
- **Priority:** P1
- **Rationale:** UC-08, step 1, and DP-7.
- **Dependencies:** ADR-0008, ADR-0017
- **Acceptance criterion:** After each state is changed with command-line tools, reopening the view shows the changed state.
- **Verification:** T

### FR-SEC-002 Change the disk passphrase

- **Statement:** Settings MUST allow an administrator to change the passphrase of the encrypted system disk after entering the current passphrase, and MUST apply the rules of FR-INS-008 to the new passphrase.
- **Priority:** P1
- **Rationale:** A passphrase that may have been observed needs to be replaceable without reinstalling.
- **Dependencies:** ADR-0008, ADR-0013, FR-INS-008, NFR-SEC-007
- **Acceptance criterion:** After the change, the system starts with the new passphrase and not with the old one. A wrong current passphrase leaves the volume unchanged.
- **Verification:** T

### FR-SEC-003 Screen lock delay

- **Statement:** Settings MUST allow a user to set the idle period after which the screen locks, within the limits specified in NFR-SEC-009.
- **Priority:** P1
- **Rationale:** UC-08.
- **Dependencies:** FR-DSK-002
- **Acceptance criterion:** The screen locks after the configured period.
- **Verification:** T

### FR-SEC-004 Audio and video capture

- **Statement:** Settings MUST allow an administrator to enable and disable audio capture and video capture using the system controls of the baseline release, and the default installation MUST leave both disabled.
- **Priority:** P1
- **Rationale:** Capture is disabled by default in the baseline release (PC-12). Video calls and recording require enabling it.
- **Dependencies:** ADR-0016, NFR-PRV-003
- **Acceptance criterion:** After a default installation both controls report disabled. Enabling each in Settings changes the system control, persists across restart, and makes capture work in the default browser on a reference machine with the corresponding device.
- **Verification:** T, D

### FR-SEC-005 Remote login service

- **Statement:** Settings MUST allow an administrator to enable and disable the secure shell daemon, MUST state before enabling that the computer will accept connections from the network, and MUST adjust the host firewall rule for the service together with the service state. When the ruleset is a custom ruleset (KOS-ARC-07, section 5.7), Settings MUST change the service state only and MUST state that the ruleset was not changed.
- **Priority:** P1
- **Rationale:** UC-08, flow A1. The service and its firewall rule change together so that neither is left open without the other.
- **Dependencies:** ADR-0015, NFR-REL-002
- **Acceptance criterion:** After enabling, the daemon accepts a connection from another host. After disabling, no process listens on the service port and the firewall rule is absent. With a custom ruleset, the ruleset file is unchanged after enabling and after disabling, and the statement is shown both times.
- **Verification:** T

### FR-SEC-006 Firewall state

- **Statement:** The installed system MUST enable the packet filter of the baseline release with the default ruleset specified in KOS-ARC-07, and Settings MUST show whether the packet filter is enabled and whether the loaded ruleset is the default one.
- **Priority:** P1
- **Rationale:** O-3. An administrator who edits the ruleset by hand is not overridden, and the view states that the ruleset differs from the default.
- **Dependencies:** ADR-0015, NFR-SEC-002
- **Acceptance criterion:** After a default installation, the view reports enabled and default. After a manual rule change, it reports that the ruleset differs.
- **Verification:** T

### FR-SEC-007 Confirmation of changes that reduce protection

- **Statement:** Before applying a change that reduces protection, Settings MUST state the effect of the change and MUST require a confirmation that is separate from any authentication which the change requires.
- **Priority:** P1
- **Rationale:** DP-5.
- **Dependencies:** NFR-USA-003
- **Acceptance criterion:** Turning off the firewall (DA-06), enabling remote login (DA-07), enabling audio or video capture (DA-08), turning off the idle screen lock (DA-09), and turning off the scheduled update check (DA-15) each show the effect statement and require confirmation. Automatic sign-in is confirmed under FR-ACC-006 (DA-05).
- **Verification:** T, I

### FR-SEC-008 Record of security-relevant changes

- **Statement:** The Privileged Helper MUST record every operation it performs in the system log with time, requesting account, operation, and result, and MUST NOT record secrets.
- **Priority:** P1
- **Rationale:** UC-08 postcondition. Administrative changes are attributable.
- **Dependencies:** ADR-0008, NFR-SEC-007
- **Acceptance criterion:** After each operation of the Privileged Helper test suite, the system log contains the record. A search of the log for the marker passwords used in the tests finds none.
- **Verification:** T

## 11. Files and removable storage (FR-FIL)

### FR-FIL-001 File operations

- **Statement:** The default file manager MUST allow a user to browse, create, rename, copy, move, and delete files and folders, and MUST move deleted items to a trash folder from which they can be restored.
- **Priority:** P1
- **Rationale:** UC-09, operation 1.
- **Dependencies:** ADR-0030
- **Acceptance criterion:** Each operation succeeds in the home directory of a standard user, and a deleted file is restored from the trash.
- **Verification:** T

### FR-FIL-002 Attach and detach removable storage

- **Statement:** A local session user MUST be able to attach removable storage that carries a supported filesystem, to access it in the file manager, and to detach it so that all data are written before removal is indicated as safe, without administrator authentication.
- **Priority:** P1
- **Rationale:** UC-09, operation 3. Exchanging files on removable storage is routine activity.
- **Dependencies:** ADR-0031, ADR-0008
- **Acceptance criterion:** A standard user at the console attaches a FAT-formatted USB drive, copies a file to it, detaches it, and the file is intact when the drive is read on another computer.
- **Verification:** T, D

### FR-FIL-003 Mount restrictions for removable storage

- **Statement:** Removable storage attached through the desktop MUST be mounted with options that prevent device files and set-user-ID programs on it from taking effect.
- **Priority:** P1
- **Rationale:** Removable storage is content from a source the user may not control (KOS-SEC-01).
- **Dependencies:** ADR-0031
- **Acceptance criterion:** For a test drive that contains a set-user-ID program and a device file, the program runs without elevated privilege and the device file is not usable.
- **Verification:** T

### FR-FIL-004 Supported filesystems on removable storage

- **Statement:** The product MUST support reading and writing FAT filesystems on removable storage and MUST document, for each other filesystem type, whether it is supported for reading, for reading and writing, or not at all.
- **Priority:** P1
- **Rationale:** FAT is the common exchange format and is supported by the base system. The status of other formats depends on packaged drivers and is stated per release.
- **Dependencies:** ADR-0031, FR-DOC-004
- **Acceptance criterion:** FAT read and write pass the removable-storage tests. The documentation contains the filesystem table for the release, and each entry matches the test result.
- **Verification:** T, I

### FR-FIL-005 Unsupported or read-only storage

- **Statement:** When attached storage carries a filesystem that cannot be mounted, the desktop MUST report that the storage is not readable, and when a filesystem is mounted read-only, the file manager MUST identify it as read-only.
- **Priority:** P1
- **Rationale:** UC-09, flows F1 and F2.
- **Dependencies:** ADR-0031
- **Acceptance criterion:** A drive with an unsupported filesystem produces the report. A read-only mount is marked in the file manager and a write attempt produces a clear message.
- **Verification:** T

### FR-FIL-006 Archives

- **Statement:** The default archive manager MUST create and extract ZIP and compressed tar archives.
- **Priority:** P1
- **Rationale:** UC-09, operation 4.
- **Dependencies:** ADR-0030
- **Acceptance criterion:** Archives of both types created on the product extract correctly, and reference archives of both types extract correctly on the product.
- **Verification:** T

### FR-FIL-007 Access to remote file shares

- **Statement:** The file manager MAY provide access to remote file shares.
- **Priority:** P3
- **Rationale:** Candidate function. Protocol support depends on packaged components and requires a security analysis of each protocol.
- **Dependencies:** ADR-0030
- **Acceptance criterion:** Not applicable until scheduled.
- **Verification:** Not applicable until scheduled.

## 12. Backup and recovery (FR-BKP)

### FR-BKP-001 Backup of user data

- **Statement:** Backup MUST copy the files of the signed-in user's home directory, except the documented exclusions, to removable storage selected by the user.
- **Priority:** P1
- **Rationale:** UC-10. Disk encryption and whole-disk reinstallation make a current copy of user data essential.
- **Dependencies:** ADR-0029, ADR-0023
- **Acceptance criterion:** After a backup of a test home directory, every file not covered by an exclusion is present in the backup with identical content.
- **Verification:** T

### FR-BKP-002 Encrypted backups

- **Statement:** Backup MUST encrypt the backup with a key derived from a passphrase set by the user, MUST state when the passphrase is set that the backup cannot be read without it, and MUST state there which information about the computer and the backup stays readable for a holder of the storage.
- **Priority:** P1
- **Rationale:** Removable storage is exposed to loss and theft. UC-10, flow A3. The repository format of the selected engine keeps the computer name and the account name outside the encryption ([S-RESTIC-DESIGN], ADR-0029).
- **Dependencies:** ADR-0029, NFR-SEC-007
- **Acceptance criterion:** Without the passphrase, no file name or file content of the test home directory is readable from the backup storage. Both statements are shown when the passphrase is set, and the second names every item that the written analysis finds readable without the passphrase.
- **Verification:** T, I, A

### FR-BKP-003 Verified completion

- **Statement:** Backup MUST verify the written backup against the source data or against stored checksums before reporting completion, and MUST report the date and size of the completed backup.
- **Priority:** P1
- **Rationale:** A backup is reported complete only when it was checked (DP-8).
- **Dependencies:** ADR-0029
- **Acceptance criterion:** With a storage device that corrupts one written block, Backup does not report completion and reports a verification failure.
- **Verification:** T

### FR-BKP-004 Previous backup preserved on interruption

- **Statement:** When a backup run is interrupted, the most recent completed backup on the same storage MUST remain restorable, and the interrupted run MUST NOT be presented as a completed backup.
- **Priority:** P1
- **Rationale:** UC-10, flow A1. An interrupted run must not destroy the copy it was meant to replace.
- **Dependencies:** ADR-0029, NFR-REL-001
- **Acceptance criterion:** After removing the storage or the power at each defined interruption point of a second backup run, a restore returns the complete data of the first run, and the backup list shows only the first run as complete.
- **Verification:** T, M

### FR-BKP-005 Restore

- **Statement:** Backup MUST restore a complete backup or selected files and folders into the user's home directory after the user enters the backup passphrase, and MUST ask before overwriting an existing file.
- **Priority:** P1
- **Rationale:** UC-10, restore flow.
- **Dependencies:** ADR-0029
- **Acceptance criterion:** A complete restore into an empty home directory reproduces the backed-up files with identical content. A selective restore reproduces only the selection. A conflict produces the question.
- **Verification:** T

### FR-BKP-006 Restore without kulea OS tools

- **Statement:** A backup MUST be restorable on an OpenBSD system of the baseline release using only official packages and a documented procedure.
- **Priority:** P1
- **Rationale:** DP-7. Access to the user's data does not depend on a kulea OS component being available.
- **Dependencies:** ADR-0029, FR-DOC-004
- **Acceptance criterion:** Following the documented procedure on an OpenBSD installation without kulea packages restores the test data.
- **Verification:** T

### FR-BKP-007 Documented exclusions

- **Statement:** Backup MUST apply a fixed, documented list of exclusions that is limited to caches, temporary files, and trash, and MUST show the list in its interface.
- **Priority:** P1
- **Rationale:** The user knows what is and is not in the backup.
- **Dependencies:** FR-DOC-004
- **Acceptance criterion:** The list shown in the interface, the documented list, and the paths skipped in the backup test are identical.
- **Verification:** T, I

### FR-BKP-008 Recovery from installation media

- **Statement:** The installation media MUST provide a recovery workflow that repeats an interrupted base system upgrade and that reinstalls the system, and that gives an administrator access to a shell of the baseline installer environment.
- **Priority:** P1
- **Rationale:** UC-10, system recovery.
- **Dependencies:** ADR-0012, FR-INS-020
- **Acceptance criterion:** On a test system with an upgrade interrupted during the base phase, the recovery workflow completes the upgrade. The reinstallation path and the shell are reachable.
- **Verification:** T

### FR-BKP-009 Backup age reminder

- **Statement:** Backup SHOULD notify the user when the last completed backup is older than a period set by the user.
- **Priority:** P2
- **Rationale:** A backup that is not repeated loses value. The reminder is off until the user sets a period.
- **Dependencies:** FR-DSK-011
- **Acceptance criterion:** With a period of one day and a backup two days old, the notification appears.
- **Verification:** T

### FR-BKP-010 Reinstallation that keeps user data

- **Statement:** The Installer MAY offer a reinstallation that keeps the existing home filesystem.
- **Priority:** P3
- **Rationale:** Candidate function. It adds Installer states that operate on a disk with data to be preserved and requires its own safety analysis.
- **Dependencies:** ADR-0012, ADR-0013
- **Acceptance criterion:** Not applicable until scheduled.
- **Verification:** Not applicable until scheduled.

## 13. Troubleshooting (FR-TRB)

### FR-TRB-001 Hardware and system report

- **Statement:** The Hardware Report tool MUST generate a text report that contains the kernel message buffer, the attached devices with their drivers, the devices without a driver, the firmware status, the installed release and patch level, and the graphics driver in use.
- **Priority:** P1
- **Rationale:** UC-11, operation 2. The same report format is used for hardware qualification (KOS-OPS-03).
- **Dependencies:** ADR-0008
- **Acceptance criterion:** The report generated on a reference machine contains each listed section, and the content matches the output of the corresponding base-system commands.
- **Verification:** T

### FR-TRB-002 Report review and redaction

- **Statement:** The Hardware Report tool MUST remove hardware addresses, serial numbers, the computer name, account names, and wireless network names from the report by default, MUST display the report to the user before it is saved, and MUST NOT transmit it.
- **Priority:** P1
- **Rationale:** DP-12. A report intended for a public issue tracker does not carry identifying data unless the user chooses to include it.
- **Dependencies:** NFR-PRV-004
- **Acceptance criterion:** A report from a test machine with known identifiers contains none of them. The tool opens no network connection during generation, display, and saving.
- **Verification:** T, R, I

### FR-TRB-003 Status of last update and backup

- **Statement:** The Update Manager and Backup MUST each show the date and result of their last run.
- **Priority:** P1
- **Rationale:** UC-11, operation 3.
- **Dependencies:** FR-UPD-007, FR-BKP-003
- **Acceptance criterion:** After a failed and a successful run of each, the last result shown matches the most recent run.
- **Verification:** T

### FR-TRB-004 Report generation without a graphical session

- **Statement:** The Hardware Report tool MUST be usable from a text console with the same report content.
- **Priority:** P1
- **Rationale:** UC-11, flow F1. Graphics failures are among the problems the report is needed for.
- **Dependencies:** FR-TRB-001
- **Acceptance criterion:** Run from a text console without a graphical session, the tool writes a report with the same sections to a file.
- **Verification:** T

### FR-TRB-005 Problem reporting guidance

- **Statement:** The built-in documentation MUST state where problems in kulea OS components are reported and how problems in the baseline release or in packaged software are reported to their own projects.
- **Priority:** P1
- **Rationale:** Defects are reported to the project that can correct them (KOS-FND-01, section 7).
- **Dependencies:** FR-DOC-001
- **Acceptance criterion:** The documentation contains both procedures.
- **Verification:** I

## 14. Documentation and help (FR-DOC)

### FR-DOC-001 Built-in user guide

- **Statement:** A default installation MUST include a user guide that is readable without network access, that covers each use case of KOS-FND-03, and that is reachable from the application menu and from the Setup Assistant.
- **Priority:** P1
- **Rationale:** UC-11, operation 1.
- **Dependencies:** None
- **Acceptance criterion:** With the network disconnected, the guide opens from both places and contains a chapter for each use case.
- **Verification:** T, I

### FR-DOC-002 Mechanism disclosed for each tool

- **Statement:** The documentation of each kulea OS tool MUST name the base-system commands the tool runs and the files it reads and writes.
- **Priority:** P1
- **Rationale:** DP-7. An administrator can perform and inspect every operation without the tool.
- **Dependencies:** ADR-0017
- **Acceptance criterion:** For each operation in the Privileged Helper operation table, the documentation names the commands and files, and they match the implementation.
- **Verification:** I

### FR-DOC-003 Release notes

- **Statement:** Each kulea OS release MUST be published with release notes that state the baseline release, the changes in behavior, the known limitations, and the upgrade procedure, and the release notes MUST be readable from the Update Manager before an upgrade and from the installed system afterward.
- **Priority:** P1
- **Rationale:** The product does not change behavior between releases without a release note (KOS-FND-02, section 2).
- **Dependencies:** KOS-OPS-01
- **Acceptance criterion:** The release notes of a test release contain the four parts and open from the Update Manager before the upgrade and from the documentation afterward.
- **Verification:** I, T

### FR-DOC-004 Stated limitations and qualified hardware

- **Statement:** The user guide MUST include the limitations of the release, the filesystem support table, and the qualified hardware list of the release or a reference to its published location.
- **Priority:** P1
- **Rationale:** DP-10 and KOS-REF-03, section 8.5.
- **Dependencies:** KOS-OPS-03
- **Acceptance criterion:** The three items are present and match the release records.
- **Verification:** I

### FR-DOC-005 Manual pages

- **Statement:** Every command and every configuration file that a kulea package installs MUST have a manual page.
- **Priority:** P1
- **Rationale:** The baseline platform documents its interfaces in manual pages. kulea OS components follow the same practice (U-3).
- **Dependencies:** ADR-0021
- **Acceptance criterion:** For every executable and configuration file in the packing lists of the kulea packages, `man` displays a page.
- **Verification:** T, I

### FR-DOC-006 Text console access

- **Statement:** The user guide MUST describe how to reach a text console when the graphical session is unavailable and which commands perform the update, report, and recovery functions.
- **Priority:** P1
- **Rationale:** UC-11, flow F1.
- **Dependencies:** FR-TRB-004
- **Acceptance criterion:** Following the described procedure on a Tier 1 reference machine reaches a text console, and the listed commands work as described.
- **Verification:** T, I

## 15. Requirement summary

| Area | P1 | P2 | P3 | Total |
|---|---|---|---|---|
| FR-INS | 22 | 0 | 2 | 24 |
| FR-FBS | 7 | 0 | 0 | 7 |
| FR-ACC | 6 | 0 | 0 | 6 |
| FR-NET | 10 | 1 | 1 | 12 |
| FR-DSK | 13 | 2 | 0 | 15 |
| FR-APP | 7 | 0 | 0 | 7 |
| FR-SWM | 6 | 1 | 0 | 7 |
| FR-UPD | 17 | 1 | 1 | 19 |
| FR-SEC | 8 | 0 | 0 | 8 |
| FR-FIL | 6 | 0 | 1 | 7 |
| FR-BKP | 8 | 1 | 1 | 10 |
| FR-TRB | 5 | 0 | 0 | 5 |
| FR-DOC | 6 | 0 | 0 | 6 |
| **Total** | **121** | **6** | **6** | **133** |

<!-- source-links -->
[S-MAN-INSTALLBOOT]: ../reference/sources.md#s-man-installboot
[S-RESTIC-DESIGN]: ../reference/sources.md#s-restic-design
