# Threat Model

| Field | Value |
|---|---|
| Document ID | KOS-SEC-01 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-30 |

## 1. Purpose

This document states what kulea OS protects, against whom, under which assumptions, and what remains unprotected. It is specific to a desktop distribution that installs the OpenBSD base system as released, official OpenBSD packages, and a distribution layer authored by the project.

Each threat `T-NN` names the affected asset, the adversary, the controls `SCN-NN` of [KOS-SEC-02](security-architecture.md) that address it, and the residual risk. The residual risk is the part that the specified design does not remove. It is stated without qualification, because the public description of the product is derived from it (KOS-SEC-02, section 8).

The threat model describes the specified design. It makes no statement that a control is implemented or effective. The status of each control is recorded in the release readiness record ([KOS-PMG-05](../project/release-readiness.md)).

## 2. Scope and assets

### 2.1 Scope

The model covers:

1. an installed kulea OS system on a personal computer that is used by one person or by a few people who each have an account, with the default desktop profile and the default application set,
2. the installation media and the installation environment,
3. the release process of the project, as far as it determines what installed systems accept: the build infrastructure, the signing keys, the package repository, and the published verification data.

The model follows the trust boundaries TB-1 to TB-8 of [KOS-SEC-03](privilege-trust.md), section 3. Uses and adversaries outside the scope are listed in section 6.

### 2.2 Assets

| ID | Asset | Description |
|---|---|---|
| AST-1 | User data | The files of each account, including the profiles of applications and the credentials that applications store in them. |
| AST-2 | Secrets handled by the system | Account passwords, the disk passphrase, keys of wireless networks, and the backup passphrase ([KOS-SEC-02](security-architecture.md), section 6). |
| AST-3 | System integrity | The base system, the installed packages, the system configuration, and the trust anchors in `/etc/signify`. |
| AST-4 | Authority | Root privilege, the administrator role, and the session of each account. |
| AST-5 | Availability | The ability of the computer to start and operate, and the continued existence of user data. |
| AST-6 | Privacy of the user | What others can learn about the user through the computer: network activity, locations, installed software, and what the microphone, the camera, the screen, and the keyboard reveal. |
| AST-7 | Release assets of the project | The signing keys, the build infrastructure, the package repository, and the published keys, checksums, and instructions. |

## 3. Adversaries and assumptions

### 3.1 Adversaries

| ID | Adversary | Capabilities assumed |
|---|---|---|
| ADV-1 | Remote network adversary | Sends packets to the computer from any network, and operates servers to which the computer connects. |
| ADV-2 | Local network adversary | Controls or shares the network to which the computer is connected: observes, modifies, and injects traffic, answers address configuration and name resolution, and operates access points with chosen names. |
| ADV-3 | Author of hostile content | Delivers web pages, documents, media files, and mail that the user opens with an application. |
| ADV-4 | Hostile software in a session | Runs as a program with the authority of an account: an application that was compromised through content, or a program that the user installed or started. |
| ADV-5 | Holder of another account | Has a standard account on the same computer. |
| ADV-6 | Person with temporary physical access | Uses the keyboard, the ports, and the boot process of the computer for a limited time, possibly more than once, and returns it. |
| ADV-7 | Thief | Possesses the computer, its disk, or a backup medium permanently and has unlimited time. |
| ADV-8 | Supply-chain adversary | Controls a mirror, the upstream source of a package or dependency, a build host, a server of the project, or a signing key. |
| ADV-9 | Hostile device or medium | A removable storage device with crafted content, or a device that presents itself as another kind of device. |

Two causes of harm are not adversaries and are treated in the same records: an error of a user or administrator, and a technical failure such as loss of power, a failing disk, or an interrupted operation.

### 3.2 Assumptions

| ID | Assumption | Consequence if it does not hold |
|---|---|---|
| AS-1 | The release artifacts of OpenBSD and its signing keys are authentic, and its build and signing processes are not compromised. | Every installed system is compromised through the base system or official packages. No control of the project detects it. |
| AS-2 | The hardware and the firmware stored in it behave as their specifications state and are not hostile. | No software control is reliable. |
| AS-3 | The signature, hashing, key derivation, and encryption algorithms of the base system are not broken. | Signature verification and disk encryption lose their effect. |
| AS-4 | An administrator is not an adversary of the system they administer. An administrator is trusted with all data on the computer. | An administrator reads and changes everything. The design has no control against it. |
| AS-5 | The installation media are authentic: the user verified them, or obtained them from a source the user trusts (T-13). | The installed system is under the control of whoever made the media. |
| AS-6 | The kernel enforces the documented semantics of user IDs, file permissions, `pledge(2)`, and `unveil(2)`. Defects in this enforcement are the subject of T-05. | Account separation and self-restriction are bypassed. |
| AS-7 | Users keep their secrets to themselves and do not store them where others read them. | The controls that depend on a secret protect nothing against whoever knows it. |

## 4. Trust boundaries

The trust boundaries are defined in [KOS-SEC-03](privilege-trust.md), section 3, with what crosses each boundary and what enforces it. The table maps the threats of section 5 to them.

| Boundary | Threats |
|---|---|
| TB-1 Network to system | T-25, T-26, T-27 |
| TB-2 Session software to Privileged Helper | T-01, T-02, T-03, T-08, T-09 |
| TB-3 Publisher to installed system | T-10 to T-14, T-31, T-32, T-39, T-40, T-41 |
| TB-4 Untrusted content to application and user data | T-06, T-07, T-28, T-29, T-30 |
| TB-5 Physical access and removable media to system | T-20 to T-24, T-33, T-36, T-37, T-38 |
| TB-6 Installation environment to target disk | T-46, T-47, T-48 |
| TB-7 Build infrastructure to release artifacts | T-14, T-15, T-16, T-17 |
| TB-8 Account to account | T-04, T-05 |

The threats T-18, T-19, T-34, T-35, and T-42 to T-45 concern stored data, recovery, and configuration and are not tied to one boundary.

Two boundaries that a reader may expect do not exist on the platform, and the threats are written accordingly ([KOS-SEC-02](security-architecture.md), section 4.3): there is no boundary between the programs of one account, and none between the clients of one X11 display.

## 5. Threats

Each record has the following fields. **Description** states the threat. **Asset** and **Adversary** refer to sections 2.2 and 3.1. **Controls** lists the controls of [KOS-SEC-02](security-architecture.md), section 3, that address the threat. **Residual risk** states what remains with all listed controls in effect.

### 5.1 Privilege boundaries

#### T-01 Privileged request by software in a session

- **Description:** A program that runs in the session of the local session user connects to the Privileged Helper and requests operations. The helper identifies the account of a requester, not the program ([KOS-SEC-03](privilege-trust.md), section 6.3).
- **Asset:** AST-3, AST-4, AST-5, AST-6
- **Adversary:** ADV-4
- **Controls:** SCN-10, SCN-11, SCN-13, SCN-21
- **Residual risk:** Every program in the session of the local session user can perform every class A operation without the knowledge of the user. It can join the computer to a wireless network that an adversary operates, remove stored networks, start update checks, suspend the computer, and read the state of disk encryption and of the firewall. The same holds for a process of that account outside the console session. Class B and class C operations require the password of an administrator, which such a program can obtain as described in T-03.

#### T-02 Malformed request to the Privileged Helper

- **Description:** A client sends data constructed to exploit a defect in the parsing or validation of requests, in order to obtain root privilege or to have an operation performed that the catalog does not permit.
- **Asset:** AST-3, AST-4
- **Adversary:** ADV-4. Connections from other accounts are closed before any data is read, so ADV-5 reaches this interface only while being the local session user.
- **Controls:** SCN-12, SCN-13, SCN-22, SCN-26
- **Residual risk:** A defect in the executor, which runs as root, yields root privilege. The request parser and the parameter validators are verified within stated bounds, and the design of the protocol is model-checked. Neither method covers the whole code of the executor. The tools of the base system that the executor starts run as root without restriction. A defect in one of them that valid parameters trigger is not mitigated by the helper.

#### T-03 Observation of a password or imitation of the authentication dialog

- **Description:** A program in an X11 session reads the state of the keyboard while the user types a password, or displays a window that imitates the authentication dialog of a kulea OS component. The X11 core protocol returns the keyboard state and the contents of a window to a client on request, without a condition of focus or ownership. The restrictions of the Security extension apply only to clients that connect with an authorization marked as untrusted ([S-X11-PROTOCOL], [S-X11-SECURITY-EXT]). The affected passwords are those typed in the session: in the authentication dialog, at `doas(1)` in a terminal, at the screen locker, and in applications.
- **Asset:** AST-2, AST-4
- **Adversary:** ADV-4
- **Controls:** None prevents the observation. SCN-15, SCN-16, and SCN-19 reduce the ways by which hostile software comes to run in a session.
- **Residual risk:** Any X11 client of a session can observe the keyboard input and the window contents of that session. Hostile software in the session of an administrator obtains the administrator password the next time it is typed and, with it, root privilege through the Privileged Helper or through `doas(1)`. The separation between session software and administration therefore holds only while no hostile software runs in a session in which an administrator password is typed. The sign-in screen is not affected in the same way: it is displayed before any session program runs, and the display manager grabs the keyboard ([S-MAN-XENODM]). VT-017 shows a second way to a password: with GTK 4.22.5, a program of the session obtains the content of a hidden password field through the accessibility interface, and so does a program that starts while the password still stands in the field (KOS-ARC-04, section 10, limitation 15).

**Guidance:** A person who administers a computer that others use performs administrative work in their own session, and not by typing their password in the session of another account. The Privileged Helper does not accept the password of one account in the session of another for this reason (KOS-SEC-03, section 4.1).

#### T-04 Access by one account to the data or session of another

- **Description:** The holder of a standard account attempts to read or change the files, processes, or session of another account, or to use privileged operations.
- **Asset:** AST-1, AST-4
- **Adversary:** ADV-5
- **Controls:** SCN-09, SCN-11, SCN-16
- **Residual risk:** An administrator reads every file. Files outside the home directories are protected only by their own permissions. Every account sees the process list of the system, including the argument lists of the processes of other accounts ([S-SRC-KERN-SYSCTL]). In the session power variant that uses the group `_shutdown`, every account can shut the computer down while another account has unsaved work, also from a remote login session ([KOS-ARC-04](../architecture/desktop.md), section 10). A user who knows the disk passphrase obtains root privilege as described in T-33.

#### T-05 Local privilege escalation through privileged software that the project did not write

- **Description:** A program that runs with the authority of an account exploits a defect in the kernel, in a set-user-ID program, or in a privileged service and obtains root privilege. OpenBSD published 31 errata for release 8.0 between October 20 and December 3, 2026. One of them corrects a kernel defect that its text describes as a local root exploit, and five concern X.Org components or the console ([S-OB-80-ERRATA]). The default installation also contains privileged software from packages, which is present as a dependency of the desktop environment: two set-user-ID root programs of the polkit package, the set-user-ID launch helper of the message bus, two set-group-ID programs that VT-015 found in its guest, and system services that act for session programs (KOS-SEC-03, section 2.3).
- **Asset:** AST-3, AST-4, AST-1
- **Adversary:** ADV-4, ADV-5
- **Controls:** SCN-16, SCN-19, SCN-26
- **Residual risk:** The system is exposed to each defect from its discovery by an adversary until its correction is installed, and to defects that are not known. Packaged software is not audited to the standard of the base system ([S-MAN-PACKAGES7]), and the project does not review it. The privileged programs and services of packages widen the exposure without being used by the design. On arm64, OpenBSD publishes no updated packages during a release, so a correction for packaged software arrives with the next release ([KOS-ARC-06](../architecture/packages-updates.md), section 11).

### 5.2 Application confinement

#### T-06 A compromised or hostile application acts with the full authority of the account

- **Description:** An application is compromised through content that it processes, or is hostile itself. The platform has no mechanism that confines a program from outside (KOS-SEC-02, section 4.3). An application that does not restrict itself reads and changes every file of the account, including the credentials that other applications store, changes the files that start the session, observes the keyboard and the screen of the session, opens network connections, and requests class A operations.
- **Asset:** AST-1, AST-2, AST-6
- **Adversary:** ADV-3, ADV-4
- **Controls:** SCN-09, SCN-15, SCN-16, SCN-17, SCN-19
- **Residual risk:** For every application that does not restrict itself, a successful exploit is a compromise of the whole account. The email client package runs without its sandbox ([S-PORTS-MAIL]). For the other applications of the default application set, no confinement is assumed until VT-020 records it. The damage is limited to the account by SCN-09, subject to T-03 and T-05.

#### T-07 The confinement of an application is disabled or does not cover a function

- **Description:** The confinement that a browser package ships is turned off in its files under `/etc`, in order to obtain a function that the confinement prevents or because troubleshooting advice says so. The Firefox ESR package documents that screen sharing requires `pledge(2)` to be disabled for the main process ([S-PORTS-BROWSERS]). Independently of this, the confinement leaves the browser connected to the display server and able to write to the download directory.
- **Asset:** AST-1, AST-6
- **Adversary:** ADV-3, and the administrator by error
- **Controls:** SCN-15, SCN-16
- **Residual risk:** An administrator can disable the confinement, and no component reports afterwards that the files differ from those of the package. A confined browser process that is compromised still observes the X11 session and still reads and writes the browser profile and the download directory.

### 5.3 Administrative operations

#### T-08 Use of an unattended administrator session or of the authorization period

- **Description:** A person at the keyboard of an unlocked administrator session, or a program in that session, requests class B operations during the authorization period of at most 5 minutes after an authentication, or uses a terminal in which `doas(1)` has a persisting authorization.
- **Asset:** AST-3, AST-4
- **Adversary:** ADV-6, ADV-4
- **Controls:** SCN-08, SCN-10, SCN-11, SCN-21
- **Residual risk:** During the authorization period, every program in the session can perform every class B operation without the password: install and remove packages, create an account, change the password of a standard account, and change network, time, and mirror settings. Class C operations stay protected, because each requires its own authentication. The period cannot be shortened or turned off by the user in the first general release.

#### T-09 Harmful request that is valid

- **Description:** An authenticated administrator requests a destructive operation by error, such as the removal of the wrong account with its home directory, or is led to request it by misleading content.
- **Asset:** AST-1, AST-5
- **Adversary:** None, or ADV-3
- **Controls:** SCN-11, SCN-20, SCN-21, SCN-25
- **Residual risk:** A valid, confirmed request is performed. The removal of a home directory and the change of the disk passphrase are not reversible. The helper refuses only what its rules name, such as the removal of the last administrator.

### 5.4 Package authenticity

#### T-10 Modified package, patch, or file set

- **Description:** An adversary who controls a mirror or the network path changes an artifact before it reaches the computer.
- **Asset:** AST-3
- **Adversary:** ADV-1, ADV-2, ADV-8
- **Controls:** SCN-03
- **Residual risk:** A changed artifact fails verification and is not installed. The code of the base system that retrieves an artifact and verifies its signature processes data from the network before the signature is established, and a defect in that code is exposed to this adversary. What the adversary learns from the requests is the subject of T-27, and what the adversary withholds is the subject of T-40.

#### T-11 Package signed by a trusted key outside its scope

- **Description:** `pkg_add(1)` accepts a package that is signed by any package key in `/etc/signify`, from any repository and under any package name ([S-MAN-PKG-ADD], [S-SRC-PKG-ADD]). The directory holds the package keys of several OpenBSD releases and, on a kulea OS system, the kulea package keys of the current and the following release series (DEV-05). The holder of any one of the corresponding secret keys can sign a package with the name of any official package.
- **Asset:** AST-3
- **Adversary:** ADV-8
- **Controls:** SCN-03, SCN-05, SCN-06
- **Residual risk:** The kulea package key has the same authority on an installed system as the package key of OpenBSD. Name scoping and the signer check of the Privileged Helper detect a mismatch between name and signer after the installation and do not prevent it. They do not apply when `pkg_add(1)` is used in a terminal.

#### T-12 Additional trust anchor on the system

- **Description:** A key file is added to `/etc/signify` by a person or program with root privilege, for example on the instruction of a third-party software source. From then on, packages signed with that key are accepted under every name (T-11).
- **Asset:** AST-3
- **Adversary:** ADV-8, ADV-4 with root privilege, or the administrator by error
- **Controls:** SCN-10, SCN-11
- **Residual risk:** No operation of the Privileged Helper changes the trust anchors, so the kulea OS tools cannot be used to add one. An administrator can add a key with the tools of the base system. The comparison of the key files reports a key file whose name begins with `kulea-` (KOS-SEC-06, section 3.1, rule 5). No component reports a key under another name.

### 5.5 Release signing

#### T-13 Counterfeit installation image

- **Description:** A user obtains an installation image that the project did not publish: from an imitation of the project site, from a compromised mirror, or changed on the network path. OpenBSD states for its own images: "If someone were to make a rogue installation image, they could certainly change the installer to say the files were legitimate." ([S-OB-FAQ-INSTALL])
- **Asset:** AST-3, AST-1, AST-2
- **Adversary:** ADV-8, ADV-1, ADV-2
- **Controls:** SCN-04
- **Residual risk:** The verification of an image depends on the user performing it, on a system that is not compromised, with a key obtained through a channel that the adversary does not control. A first-time user has no earlier key and receives the image, the key, and the instructions through the same channel. A counterfeit image controls the installed system completely and receives the disk passphrase and the account password when they are typed.

#### T-14 Theft or misuse of a signing key of the project

- **Description:** An adversary obtains the secret package key or media key of a release series from the signing equipment, from a backup, or through a person who has access.
- **Asset:** AST-7, AST-3
- **Adversary:** ADV-8
- **Controls:** SCN-05, SCN-26
- **Residual risk:** A single compromised package key of the project allows malicious packages that every installed system of that release series accepts, under any package name (T-11). A compromised media key allows counterfeit images and release descriptors that verify correctly. `signify(1)` has no revocation and no expiry of keys ([S-MAN-SIGNIFY]). A compromised key is withdrawn by an update that removes its public key, which an adversary who also controls the network path can withhold (T-40), and by a published advisory. The public keys of the following series are installed in advance, so the same applies to them before their first use.

### 5.6 Build infrastructure

#### T-15 Compromised build host

- **Description:** An adversary controls a host on which kulea packages or installation images are built and changes the output.
- **Asset:** AST-7, AST-3
- **Adversary:** ADV-8
- **Controls:** SCN-05, SCN-22
- **Residual risk:** The signing keys are not on build hosts, so the adversary cannot sign. An output that was changed during the build is signed in a regular signing session unless a second, independent build shows the difference. That comparison depends on reproducible builds, which are an objective whose feasibility VT-011 establishes.

#### T-16 Compromised dependency or toolchain

- **Description:** Hostile or defective code enters a kulea OS component through a library that is compiled into it, or through the compiler and the libraries of the baseline release with which it is built.
- **Asset:** AST-7, AST-3
- **Adversary:** ADV-8
- **Controls:** SCN-22
- **Residual risk:** Dependency review reduces and does not exclude this. The toolchain is taken as signed by OpenBSD and is not reviewed by the project (AS-1). Each added dependency adds code that runs with the privilege of the component that contains it.

#### T-17 Changed upstream artifacts at image assembly

- **Description:** The file sets, packages, and firmware files that are collected for an installation image are changed before the image is assembled.
- **Asset:** AST-7, AST-3
- **Adversary:** ADV-8
- **Controls:** SCN-03, SCN-04, SCN-22
- **Residual risk:** The assembly verifies each collected artifact with the OpenBSD keys, so a changed artifact is rejected. The image contains what OpenBSD had signed when it was assembled, including packages whose defects became known later. The initial update after installation addresses the age of the media (SCN-19).

### 5.7 Local storage

#### T-18 Loss or corruption of stored data

- **Description:** Power is lost during a write, a disk fails, an update is interrupted, or a filesystem fills. The kernel configuration of the baseline release contains no journaling filesystem ([S-SRC-KERNCONF]). A filesystem check that cannot be completed automatically at startup ends in a root shell on the console ([S-SRC-RC]). Package operations are not transactional (KOS-ARC-06, section 11). A CRYPTO volume has no redundancy ([S-MAN-SOFTRAID]).
- **Asset:** AST-5, AST-1
- **Adversary:** None. The cause is a failure.
- **Controls:** SCN-25, SCN-28
- **Residual risk:** Data written since the last backup is lost with the disk. A user without a backup has no remedy. A filesystem check that needs manual work is performed at a text console with the documented procedure ([KOS-ARC-05](../architecture/install-boot-storage.md), section 7). VT-007 shows that after a loss of power during an update of packages the system can stop at this check and wait for a person, that files of packages can be neither the old nor the new ones, and that the repair does not restore them (KOS-ARC-06, section 10.5).

#### T-19 Secrets stored on the disk

- **Description:** Secrets at rest are read from the disk or by a process with sufficient privilege: the keys of wireless networks, the password hashes, the credentials that applications store, and the hibernation image.
- **Asset:** AST-2
- **Adversary:** ADV-7, ADV-6, ADV-4 with root privilege
- **Controls:** SCN-07, SCN-09, SCN-14
- **Residual risk:** Wi-Fi keys are stored in plain text in a file that only root can read. Whoever obtains root privilege, or the disk of a system without disk encryption, reads the keys of all remembered networks. While the network start script applies a configuration, the key is also visible in the process list (KOS-SEC-02, section 6.3). Credentials in application profiles are protected only by the permissions of the home directory and by disk encryption.

#### T-20 Hostile removable storage or peripheral

- **Description:** A storage device carries a filesystem constructed to trigger a defect in the kernel when it is attached, or files with set-user-ID mode or device files. A device presents itself as a keyboard and types commands.
- **Asset:** AST-4, AST-3, AST-1
- **Adversary:** ADV-9, ADV-6
- **Controls:** SCN-08, SCN-16, SCN-18
- **Residual risk:** The filesystem code of the kernel processes the structure of an attached filesystem with kernel privilege, and the mount options do not affect that. The time at which that code is reached depends on the mechanism that ADR-0031 selects. With the packaged automounter, storage is mounted at attachment, also while the session is locked, and a filesystem that is not clean is checked and repaired by a root process without a question to the user. With mounting through the Privileged Helper, storage is mounted on a request in the unlocked session. The design has no control that distinguishes a hostile input device from a keyboard. In an unlocked session such a device acts as the user. A locked session receives its input at the lock screen.

### 5.8 Full-disk encryption

#### T-21 Offline attack on the disk passphrase

- **Description:** An adversary who has the disk tests guesses of the passphrase against the metadata of the encrypted volume. The key derivation uses `bcrypt_pbkdf(3)` with a number of rounds that is set from the performance of the machine on which the passphrase is set ([S-SRC-BIOCTL], [S-MAN-BIOCTL]).
- **Asset:** AST-1, AST-2
- **Adversary:** ADV-7, ADV-6
- **Controls:** SCN-07
- **Residual risk:** The protection is as strong as the passphrase. The Installer requires a minimum length (FR-INS-008) and gives guidance (FR-INS-009) and cannot measure how guessable a passphrase is. The cost of one guess is fixed when the passphrase is set and does not grow with faster hardware.

#### T-22 Changed boot components

- **Description:** The boot loader and the EFI system partition are not encrypted and not authenticated, and the baseline release has no verification of the boot chain (KOS-SEC-02, section 4.3). A person with access to the computer replaces the boot loader with one that records the passphrase or starts a changed kernel, and collects the result at a later visit or over the network.
- **Asset:** AST-2, AST-3, AST-1
- **Adversary:** ADV-6
- **Controls:** None.
- **Residual risk:** The boot loader prompt is unauthenticated and the boot partition is not integrity-protected. The design does not detect or prevent a change of the boot components and makes no claim against this attack (ADR-0013).

#### T-23 Access to a running, locked, or suspended computer

- **Description:** While the encrypted volume is attached, its key is in the memory of the kernel. A computer that is running, locked, or suspended is attacked through its memory, through a defect of the screen locker, or through its devices and network connections. Resume from suspend requires only the password of the screen locker.
- **Asset:** AST-1, AST-2
- **Adversary:** ADV-6, ADV-7
- **Controls:** SCN-08
- **Residual risk:** Disk encryption protects only a powered-off computer. This includes a hibernated computer, whose memory image is on the encrypted volume and whose resume requires the passphrase ([S-SRC-SOFTRAID]). A suspended computer is protected by the screen lock alone, and a session whose lock request receiver did not act is not locked (KOS-ARC-04, section 10, limitation 6).

**Guidance:** A user who leaves a computer where others have access to it shuts it down or hibernates it.

#### T-24 Exposure of the disk passphrase at entry or change

- **Description:** The passphrase is observed by a person or a camera when it is typed. It is typed at the boot loader, in the Installer, and in Settings when it is changed. In Settings it is typed in an X11 session (T-03). During installation it is held in a response file in memory (KOS-SEC-02, section 6.2).
- **Asset:** AST-2
- **Adversary:** ADV-6, ADV-4
- **Controls:** SCN-14, SCN-23
- **Residual risk:** Software in the session of an administrator observes the passphrase during a change. A passphrase change re-encrypts the stored volume keys with a key derived from the new passphrase and leaves the volume keys themselves unchanged ([S-SRC-SOFTRAID]). A person who knew the old passphrase and holds a copy of the old volume metadata can still decrypt the disk. An exposed passphrase is remedied completely only by a new installation and a restore from backup.

### 5.9 Network exposure

#### T-25 Remote attack on a network service

- **Description:** An adversary on the network connects to a service of the computer or sends packets that exploit a defect of the network stack.
- **Asset:** AST-3, AST-4
- **Adversary:** ADV-1, ADV-2
- **Controls:** SCN-01, SCN-02, SCN-16, SCN-19
- **Residual risk:** The default configuration has no listener on a network address. The network stack of the kernel processes every received packet, and the errata of the baseline release include corrections in that code ([S-OB-80-ERRATA]). When an administrator turns remote login on, `sshd(8)` is exposed to the networks that the firewall rule admits, and the protection of the accounts is their passwords.

#### T-26 Hostile local network

- **Description:** The network to which the computer connects supplies address configuration, routes, and name resolution, and carries all traffic. An adversary operates the network, or an access point that announces the name of a network the computer has stored. The base system joins a stored network when it finds its name in a scan ([S-MAN-IFCONFIG]). Its wireless stack implements WPA2 with a pre-shared key, does not implement WPA3, and needs a package for networks with per-user authentication ([S-SRC-NET80211]). The validating resolver of the base system is disabled by default ([S-SRC-RC-CONF]), and the design keeps the name servers that the network announces (NFR-PRV-006). Names of wireless networks are chosen by whoever operates an access point and reach the configuration files of the system.
- **Asset:** AST-6, AST-1, AST-3
- **Adversary:** ADV-2
- **Controls:** SCN-02, SCN-13, SCN-16, SCN-19
- **Residual risk:** The network observes and can redirect all traffic that applications do not protect themselves. Answers of name resolution are not validated. A stored open network is joined again wherever an access point announces its name, and a stored protected network wherever an access point announces its name and knows its key. The network client daemons of the base system process the data that the network supplies.

#### T-27 Disclosure through outbound connections

- **Description:** Connections that the system opens without a user action reveal its network address, the time, and details of the system to their destinations and to observers of the path. The time daemon of the base system contacts the servers named in its default configuration, which are `pool.ntp.org` and `time.cloudflare.com`, and obtains time constraints over HTTPS from `9.9.9.9`, `2620:fe::fe`, and `www.google.com` ([S-SRC-NTPD-CONF]). The update check contacts the configured mirror, `ftp.openbsd.org` for the system databases, the firmware host of OpenBSD over plain HTTP when a device of the computer asks for firmware, and the kulea package repository (KOS-ARC-06, section 4.3). The installation script of the baseline release schedules a firmware download and a patch check for the first start, and on the standard installer path with a configured network it contacts the mirror list host of OpenBSD (ADR-0027, section 1).
- **Asset:** AST-6
- **Adversary:** ADV-1, ADV-2
- **Controls:** SCN-24
- **Residual risk:** The operators of these hosts and observers of the network learn that a system with this address runs this release. The operator of the mirror learns in addition, at every check, the names of its installed packages for which OpenBSD publishes updated packages (VT-007); an observer of the network reads them where the mirror is used without TLS. The firmware request is readable on the path. The repository server of the project receives the addresses of the systems that check it. The design contains no means of hiding the network address.

### 5.10 Browser and document security

#### T-28 Hostile web content

- **Description:** A web page exploits a defect of the browser, or leads the user to grant it access to the camera, the microphone, or files.
- **Asset:** AST-1, AST-2, AST-6
- **Adversary:** ADV-3, ADV-1
- **Controls:** SCN-15, SCN-16, SCN-17, SCN-19
- **Residual risk:** A compromised browser process is limited to the files that its confinement lists. These include the browser profile, with its cookies and saved passwords, and the download directory. It keeps its network access and its connection to the display server, through which it observes the session (T-03). Corrections for the browser depend on the updated packages of OpenBSD, which are published for amd64 and i386, and not for arm64 (KOS-ARC-06, section 2.2).

#### T-29 Hostile document, media file, or mail

- **Description:** A file or a message exploits a defect of the application that opens it: the email client, the office suite, a viewer, or a media player.
- **Asset:** AST-1, AST-2, AST-6
- **Adversary:** ADV-3
- **Controls:** SCN-16, SCN-17, SCN-19. SCN-15 does not cover these applications.
- **Residual risk:** The email client package runs without its sandbox ([S-PORTS-MAIL]), and no confinement is assumed for the other applications (T-06). A successful exploit acts with the full authority of the account. Mail is delivered by its senders, so the user does not choose what the email client processes.

#### T-30 A downloaded program is run by the user

- **Description:** The user runs a program or a script from a download, pastes a command from a web page into a terminal, or installs software from outside the two repositories.
- **Asset:** AST-1, AST-4
- **Adversary:** ADV-3, ADV-8
- **Controls:** SCN-03, SCN-09, SCN-10
- **Residual risk:** The program runs with the authority of the account (T-06). When an administrator runs it with `doas(1)`, it runs as root. The kulea OS tools install only signed packages of the two repositories. They do not prevent other ways of running software, and the home directory permits the execution of files.

### 5.11 Firmware distribution

#### T-31 Changed firmware file in distribution

- **Description:** A firmware file is changed on the firmware host, on the network path, or on the installation media. `fw_update(8)` retrieves firmware over plain HTTP and verifies the signed list of the firmware distribution ([S-SRC-FW-UPDATE]).
- **Asset:** AST-3
- **Adversary:** ADV-2, ADV-8
- **Controls:** SCN-03, SCN-27
- **Residual risk:** A changed file fails verification. The integrity rests on the signature alone, and the request is visible on the path (T-27). Firmware on the installation media is as old as the media.

#### T-32 Opaque or defective device firmware

- **Description:** Firmware is code of the device manufacturer that is loaded into a device. Neither OpenBSD nor the project has its source, and it is distributed as published by the manufacturer. The manual of one wireless driver states of its firmware: "The firmware is outdated and contains known vulnerabilities." ([S-MAN-BWFM])
- **Asset:** AST-3, AST-6
- **Adversary:** ADV-2, ADV-8
- **Controls:** SCN-27 covers the distribution and not the content.
- **Residual risk:** Firmware is opaque code. The project cannot inspect or correct it, and a defect in it is corrected only when the manufacturer and OpenBSD publish a new version. The hardware qualification records name the firmware that each qualified machine requires (HW-014).

### 5.12 Recovery procedures

#### T-33 The recovery path is used as an attack path

- **Description:** The boot loader accepts commands without authentication: it starts another kernel, starts the installed system in single-user mode, or the firmware starts the computer from other media ([S-MAN-BOOT8]). In single-user mode `init(8)` gives a root shell on the console without a password, because the console is marked as secure in the terminal configuration of the baseline release ([S-MAN-INIT], [S-SRC-ETC]). The recovery procedures of the product use the same facilities.
- **Asset:** AST-4, AST-1, AST-3
- **Adversary:** ADV-6, ADV-7, ADV-5
- **Controls:** SCN-07
- **Residual risk:** On a system without disk encryption, a person at the keyboard obtains root privilege and all data. On a system with disk encryption, the passphrase is required first, and every person who knows the passphrase obtains root privilege in this way. On a computer that several people start, each of them knows the passphrase. The separation between standard accounts and administrators therefore does not hold against a holder of a standard account who has the computer in front of them.

#### T-34 Recovery fails

- **Description:** The disk passphrase is forgotten, the password of the only administrator is forgotten, the system does not start after an interrupted upgrade, or a filesystem check needs manual work. A CRYPTO volume has one passphrase and no recovery key ([S-MAN-BIOCTL]). Root has no password, so a lost administrator password is replaced in single-user mode.
- **Asset:** AST-5, AST-1
- **Adversary:** None. The cause is an error or a failure.
- **Controls:** SCN-25, SCN-28
- **Residual risk:** Without the disk passphrase the data on the disk cannot be recovered by anyone. The recovery procedures use the text console and the installation media. They are in English, and the assistive functions of the desktop are not available in them.

#### T-35 Hostile recovery instructions or media

- **Description:** A user whose system has a fault follows instructions from an unofficial source: commands to run as root, a key file to add, or a recovery image that is not authentic.
- **Asset:** AST-3, AST-1, AST-2
- **Adversary:** ADV-3, ADV-8
- **Controls:** SCN-04, SCN-25
- **Residual risk:** The documented procedures are available without a network in the built-in user guide, which removes one reason to search elsewhere. Nothing prevents an administrator from running a command, and the recovery environment authenticates nobody.

### 5.13 Physical theft

#### T-36 Theft of a powered-off computer

- **Description:** The computer or its disk is stolen while it is powered off or hibernated.
- **Asset:** AST-1, AST-2
- **Adversary:** ADV-7
- **Controls:** SCN-07
- **Residual risk:** With disk encryption, the thief is limited to the attack of T-21 and to the contents of the unencrypted boot partition. Without disk encryption, the thief reads everything, including stored wireless keys, password hashes, and application credentials.

#### T-37 Theft of a running or suspended computer

- **Description:** The computer is stolen while it is running, locked, or suspended.
- **Asset:** AST-1, AST-2
- **Adversary:** ADV-7
- **Controls:** SCN-08
- **Residual risk:** As T-23. The disk key is in memory, and the screen lock is the only barrier.

#### T-38 Theft of a backup medium

- **Description:** The storage that holds the backup repository is stolen or lost.
- **Asset:** AST-1, AST-5
- **Adversary:** ADV-7
- **Controls:** SCN-25
- **Residual risk:** The content is encrypted with a key derived from the backup passphrase and is open to passphrase guessing without limit. The host name, the user name, the size of the backup, and the times of the runs are readable without the passphrase ([S-RESTIC-DESIGN]). When the medium was the only backup, the remedy for T-18 and T-34 is lost with it.

### 5.14 Malicious updates

#### T-39 Malicious update signed with a legitimate key

- **Description:** Hostile or defective code is distributed with a valid signature. It enters an official package through the upstream project of that package or through its port, and OpenBSD signs the package. Or it enters a kulea package through the source, a dependency, or a build host of the project (T-15, T-16). Or the holder of a stolen key signs it (T-14).
- **Asset:** AST-3, AST-1
- **Adversary:** ADV-8
- **Controls:** SCN-05, SCN-06, SCN-22, SCN-26
- **Residual risk:** Signature verification does not detect this. The installation scripts of a package run as root. A single compromised signing key of the project allows malicious kulea packages on every system of the release series. The design has no staged delivery and no second, independent attestation of a package before installation.

#### T-40 Suppressed, delayed, or replayed update

- **Description:** An adversary who controls a mirror or the network path withholds new patches and packages, or serves an older, correctly signed state. OpenBSD's package tools update a special package with every update and display its signature date, which the manual describes as a measure against a partial mirror with outdated packages, and they consider only newer versions as update candidates ([S-MAN-PACKAGES7], [S-MAN-PKG-ADD]). The release descriptor of the project carries a sequence number and a review date (KOS-ARC-06, section 7.3).
- **Asset:** AST-3, AST-5
- **Adversary:** ADV-2, ADV-8
- **Controls:** SCN-03, SCN-04, SCN-19
- **Residual risk:** Signature verification establishes who signed an artifact and not that it is current. A system that is held on an older state reports that no updates are available. The review date of the release descriptor leads the Update Manager to report an unknown maintenance status after that date. Until then the user receives no indication.

#### T-41 Compromise of the distribution infrastructure of the project

- **Description:** An adversary controls the website or the repository server of the project without holding a signing key. The adversary replaces published fingerprints, checksums, download links, and instructions, serves older packages, removes advisories, and records the addresses of requesting systems.
- **Asset:** AST-7, AST-6
- **Adversary:** ADV-8
- **Controls:** SCN-04, SCN-05, SCN-26
- **Residual risk:** Installed systems reject changed packages and descriptors, because the keys are not on the servers. They remain exposed to suppression (T-40). A new user, who takes the key and the image from the same site, is exposed completely (T-13).

### 5.15 User misconfiguration

#### T-42 Protection reduced through Settings

- **Description:** An administrator turns off the firewall, turns on remote login, audio or video recording, or automatic sign-in, or turns off the scheduled update check or the idle screen lock, and the setting stays in effect after its purpose has passed.
- **Asset:** AST-3, AST-6, AST-4
- **Adversary:** None. The cause is a decision or an error of the administrator.
- **Controls:** SCN-11, SCN-20, SCN-21
- **Residual risk:** The setting persists until someone changes it. The Security overview shows each of these states when a user opens it (FR-SEC-001). Nothing reminds a user of them.

#### T-43 Changes made outside the kulea OS tools

- **Description:** An administrator changes the system with an editor or with the tools of the base system: the packet filter ruleset, the service configuration, a `doas.conf(5)` rule without authentication, the trust anchors, or software that opens a listener. Standard administration is preserved by design (NFR-CMP-006).
- **Asset:** AST-3
- **Adversary:** None, or ADV-3 through instructions that the administrator follows
- **Controls:** SCN-02, SCN-20
- **Residual risk:** The kulea OS tools report the state that they read and leave a configuration that they do not recognize unchanged ([KOS-ARC-08](../architecture/configuration.md), section 5). They do not assess whether such a configuration is safe, and the statements of this document apply to the default configuration only.

#### T-44 Weak or reused secrets

- **Description:** A user chooses a short or common password or passphrase, or uses the same one for the account, the disk, and the backup.
- **Asset:** AST-2
- **Adversary:** ADV-6, ADV-7, ADV-5
- **Controls:** SCN-07, SCN-10
- **Residual risk:** The components require a minimum length and do not check a secret against lists of known passwords. The limit on failed authentication attempts of the Privileged Helper applies to the helper only. Attempts at the sign-in screen, at the screen locker, and at a text console are handled by the programs of the base system and of the desktop profile as released.

#### T-45 Operation without disk encryption or without updates

- **Description:** A user installs without disk encryption, does not install updates, or continues to use a release after its maintenance has ended. The disk passphrase prompt of the boot loader is a text prompt without speech output, and users who cannot operate it install without encryption (ADR-0013). Standard accounts cannot install updates (FR-UPD-005), so a computer whose administrator is absent stays without them.
- **Asset:** AST-1, AST-3
- **Adversary:** ADV-7 and every adversary of known defects
- **Controls:** SCN-19, SCN-20
- **Residual risk:** The system continues to operate without the protection or the corrections. The confirmation at installation, the Security overview, and the end-of-maintenance notice inform the user and enforce nothing.

### 5.16 Installation

#### T-46 Data destroyed on a disk that the user did not intend

- **Description:** The installation erases a disk other than the intended one, or erases the intended disk before the user has decided.
- **Asset:** AST-1, AST-5
- **Adversary:** None. The cause is an error of the user or a defect.
- **Controls:** SCN-20, SCN-23
- **Residual risk:** A user who confirms the wrong disk loses its content. An external disk that is attached during installation appears among the candidates. The erasure cannot be undone.

#### T-47 Secrets left behind by the installation

- **Description:** The disk passphrase or the account password remains readable after installation: on the installed system, on the installation media, or in the installation environment.
- **Asset:** AST-2
- **Adversary:** ADV-6, ADV-5
- **Controls:** SCN-14, SCN-23
- **Residual risk:** The disk passphrase exists as plain text in memory-backed storage of the installation environment until that environment is shut down (KOS-SEC-02, section 6.3). A person with access to the keyboard during that time reads it.

#### T-48 Attack on or through the installation environment

- **Description:** The installation environment processes data that it does not control: the partition tables and the identifiers of the disks of the computer. It runs a graphical program. No network interface is configured in it (KOS-ARC-05, section 2.2). The media also carry the installer environment of the baseline release, which gives the person at the keyboard a root shell and, on the standard installer path, configures a network when the user chooses so (KOS-ARC-05, sections 7.5 and 10).
- **Asset:** AST-3, AST-2
- **Adversary:** ADV-9, ADV-6, ADV-2
- **Controls:** SCN-03, SCN-13, SCN-23
- **Residual risk:** The person at the keyboard has full control of the computer, because the installer environment of the baseline release provides a root shell without authentication. A defect in the kernel code that reads the partition tables of existing disks is exposed to their content. The graphical path uses no network (FR-INS-011). On the standard installer path with a configured network, the installer of the baseline release is exposed to that network while it runs.

### 5.17 Residual risks published with every release

The following residual risks are stated in the release notes and in the user guide of every release, in the wording of KOS-SEC-02, section 8.3, where that section has a wording for the risk (FR-DOC-004).

| Residual risk | Threat |
|---|---|
| Any X11 client of a session can observe the keyboard input and the window contents of that session. | T-03 |
| The boot loader prompt is unauthenticated, and the boot partition is not integrity-protected. | T-22, T-33 |
| Disk encryption protects only a powered-off computer. | T-23, T-37 |
| A person who knows the disk passphrase and has the computer in front of them obtains root privilege. | T-33 |
| Without the disk passphrase, the data cannot be recovered. | T-34 |
| `pkg_add(1)` trusts every package key in `/etc/signify` for every package name. | T-11 |
| Packaged software is not audited to the standard of the base system. | T-05, T-06 |
| Wi-Fi keys are stored in plain text in a root-only file. | T-19 |
| The email client package runs without its sandbox. | T-06, T-29 |
| Firmware is opaque code. | T-32 |
| A single compromised signing key of the project allows malicious kulea packages. | T-14, T-39 |
| Signature verification establishes origin and not currency. | T-40 |
| Programs in the session of the local session user perform class A operations without authentication. | T-01 |
| On arm64, packaged software receives no corrections during a release. | T-05 |
| A loss of power while packages are replaced can leave a system that does not start without a person at the text console, and files of packages that are neither the old nor the new ones. The package tools do not repair this state. | T-18 |
| With GTK 4.22.5, a program of a session obtains the content of a hidden password field through the accessibility interface, also when it starts while the password still stands in the field. | T-03 |

The last two rows state the design as it stands after the validation tasks VT-007 and VT-017. Both are subjects of decisions at gate G1 (KOS-ARC-06, section 10.5; KOS-ARC-04, section 10, limitation 15), and the rows are revised with them.

## 6. Out of scope

The design provides no specific control against the following, and the product makes no statement about them.

1. **Compromise of OpenBSD.** A compromise of the source, the build, the signing keys, or the release infrastructure of OpenBSD (AS-1).
2. **Hostile or defective hardware and system firmware.** Hardware implants, hostile UEFI firmware, management processors, and attacks through hardware interfaces that give access to memory (AS-2).
3. **Adversaries with unpublished exploits.** An adversary who holds an unpublished exploit for the kernel, the browser, or another application meets only the general mitigations of the platform (SCN-16).
4. **Side channels.** Attacks through timing, speculative execution beyond the mitigations of the baseline release, power, sound, or electromagnetic emission.
5. **Hostile administrators and coercion.** An administrator acting against the users of the computer (AS-4), and a user who is forced to disclose a secret.
6. **Denial of service.** Exhaustion of network or computing resources from the network, and physical destruction. Loss of data through failure is in scope (T-18).
7. **Anonymity.** Concealment of the network address or of the fact that the system is in use (T-27).
8. **Server and multi-user hosting use.** Operation as a network server, and use by many mutually distrusting accounts. The default configuration offers no service, and T-33 limits what account separation achieves on a shared computer.
9. **Services outside the computer.** The security of web services, mail providers, and networks that the user uses.
10. **Software beyond the default installation.** Software that the user installs is covered only by the general records T-06 and T-30.
11. **Data outside the system disk.** Data on removable storage and on network shares, other than the backup repository (T-38).

## 7. Review per release

### 7.1 Occasions

The threat model is reviewed, and its version is raised when it changes,

1. before every release, as part of the adoption of a baseline release ([KOS-ARC-02](../architecture/openbsd-integration.md), section 5),
2. when an operation is added to the catalog of the Privileged Helper, when an action is added to the list of destructive and protection-reducing actions, and when a component is added to the component inventory,
3. when the default service set, the default application set, or a desktop profile changes,
4. when a validation task ends with a result that differs from an assumption of this document,
5. when a security advisory of the project or an erratum of OpenBSD shows a threat that no record describes.

### 7.2 Content of the review

1. Each assumption of section 3.2 is confirmed against the baseline release, including the absent mechanisms of [KOS-SEC-02](security-architecture.md), section 4.3. A mechanism that a new baseline release adds is evaluated for the controls it would strengthen.
2. Each threat record is read against the current design. Its controls are confirmed as specified, and its residual risk is rewritten when the design or the platform has changed.
3. The errata and package corrections published for the baseline release since the last review are classified by the threat they belong to. A class of defect without a record leads to a new record.
4. The socket inventory, the list of privileged programs and services of the default installation ([KOS-SEC-03](privilege-trust.md), section 2.3), and the protection inventory of the release candidate are compared with those of the previous release, and each difference is assigned to a record.
5. The table of section 5.17 is compared with the limitations published for the release.

### 7.3 Record

The review is recorded in the release readiness record with its date, the persons who performed it, the records that changed, and the open items. An open item that the release accepts is entered in the risk register ([KOS-PMG-03](../project/risks.md)). The release is not approved while a record names a control that the release does not contain, unless the residual risk of that record has been rewritten for the release and published.

<!-- source-links -->
[S-MAN-BIOCTL]: ../reference/sources.md#s-man-bioctl
[S-MAN-BOOT8]: ../reference/sources.md#s-man-boot8
[S-MAN-BWFM]: ../reference/sources.md#s-man-bwfm
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-INIT]: ../reference/sources.md#s-man-init
[S-MAN-PACKAGES7]: ../reference/sources.md#s-man-packages7
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SOFTRAID]: ../reference/sources.md#s-man-softraid
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-FAQ-INSTALL]: ../reference/sources.md#s-ob-faq-install
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-MAIL]: ../reference/sources.md#s-ports-mail
[S-RESTIC-DESIGN]: ../reference/sources.md#s-restic-design
[S-SRC-BIOCTL]: ../reference/sources.md#s-src-bioctl
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-KERN-SYSCTL]: ../reference/sources.md#s-src-kern-sysctl
[S-SRC-KERNCONF]: ../reference/sources.md#s-src-kernconf
[S-SRC-NET80211]: ../reference/sources.md#s-src-net80211
[S-SRC-NTPD-CONF]: ../reference/sources.md#s-src-ntpd-conf
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-SRC-SOFTRAID]: ../reference/sources.md#s-src-softraid
[S-X11-PROTOCOL]: ../reference/sources.md#s-x11-protocol
[S-X11-SECURITY-EXT]: ../reference/sources.md#s-x11-security-ext
