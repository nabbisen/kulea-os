# Intended Users and Use Cases

| Field | Value |
|---|---|
| Document ID | KOS-FND-03 |
| Version | 1.0.0 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-08 |

## 1. Purpose

This document identifies the people the product is designed for and specifies the workflows the product supports. The use cases in section 4 are the source of the functional requirements in [KOS-REQ-01](../requirements/functional.md) and of the acceptance tests in [KOS-REQ-05](../requirements/acceptance.md).

## 2. Intended users

Users are described by what they need from the product.

| ID | User group | Needs |
|---|---|---|
| U-1 | People using a personal computer for everyday tasks | Web browsing, office documents, email, media playback, and file management, with graphical installation, setup, and maintenance. |
| U-2 | People adopting OpenBSD for desktop use | A working desktop and application set after installation, with documentation that does not presuppose experience in OpenBSD administration. |
| U-3 | People experienced with OpenBSD | A preconfigured desktop on a system that remains a standard OpenBSD installation, where the documented OpenBSD tools and files keep working. |
| U-4 | People writing software or studying programming | A basic development environment: the compiler toolchain of the base system, editors, version control, and language packages. |
| U-5 | People who use assistive functions | Operation by keyboard alone, adjustable text size and contrast, and screen-reader access to the workflows of the product. |
| U-6 | People working in languages other than English | A localized interface and text input for their language. Japanese is the first additional language (ADR-0025). |

The product is designed for personal computers that one person installs and maintains. Managed fleets, multi-seat installations, and server roles are outside the design scope (NG-7, NG-15 in [KOS-FND-02](vision.md)).

## 3. Context of use

1. **Equipment.** Laptop and desktop computers of the classes defined in [KOS-REQ-03](../requirements/hardware.md).
2. **Networks.** Home, workplace, and public networks, wired and wireless, including networks the user does not control.
3. **Connectivity.** Network access is intermittent. Installation and first-boot setup are completable without network access. Updates require network access.
4. **Accounts.** One person holds the administrator role. Additional accounts are possible.
5. **Content.** Users routinely open web pages, documents, and attachments from sources they do not control, and attach removable storage.
6. **Physical exposure.** Portable computers are carried outside controlled premises and are exposed to loss and theft.

## 4. Use cases

Each use case specifies the supported workflow. Failure and alternate flows are part of the specification. The workflows describe user-visible behavior. The mechanisms are defined in the KOS-ARC documents.

### UC-01 Installation

| Item | Specification |
|---|---|
| Goal | Install kulea OS on the internal storage of a computer. |
| Actor | The person installing the system. |
| Preconditions | The installation media have been written to a removable drive and their signature has been verified by the documented procedure. Data on the target disk that is to be kept has been copied elsewhere. |
| Postconditions | The baseline OpenBSD release and the kulea OS distribution layer are installed on the selected disk. One administrator account exists. No other disk has been modified. |
| Requirements | FR-INS |

Main flow:

1. The user starts the computer from the installation media.
2. The Installer asks for the interface language and the keyboard layout.
3. The Installer shows a hardware summary: graphics, storage, network adapters, and audio. Devices that the baseline release does not support are identified as such.
4. The user selects the target disk. The Installer shows the model, capacity, and current contents of each candidate disk. The installation media are not offered as a target.
5. The user chooses whether to encrypt the disk and, if so, enters a passphrase twice.
6. The user enters the computer name, the account name, the full name, the account password, and the time zone.
7. The Installer shows a summary that names the disk to be erased. The user confirms with an explicit action that differs from the action used to advance earlier steps.
8. The Installer performs the installation and reports progress.
9. The Installer reports completion and asks the user to remove the installation media and restart.

Alternate and failure flows:

- **A1 — Unsupported hardware.** At step 3 the summary shows a device without support. The user continues or stops. Stopping leaves all disks unmodified.
- **A2 — Cancellation.** At any step before the confirmation in step 7, the user cancels. No disk has been modified.
- **A3 — Installation failure.** A step after confirmation fails. The Installer reports which step failed, offers to save a log to removable storage, and does not report success. The target disk is left in a state from which the installation can be started again.
- **A4 — Existing operating system.** The first general release installs to a whole disk. Installation beside another operating system is supported only where the platform requires it (KOS-ARC-05, section 6).

### UC-02 First startup

| Item | Specification |
|---|---|
| Goal | Bring a newly installed system to a state ready for daily use. |
| Actor | The administrator account holder. |
| Preconditions | UC-01 has completed. |
| Postconditions | The session language, keyboard layout, and time zone are in effect. The network state and the update state are known to the user. First-boot setup is recorded as complete. |
| Requirements | FR-FBS |

Main flow:

1. The computer starts. If the disk is encrypted, the boot loader asks for the disk passphrase.
2. The sign-in screen appears. The user signs in.
3. The Setup Assistant starts in the first session. It offers to connect to a network if none is connected.
4. With a network connection, the Setup Assistant checks for updates and offers to install them (UC-07).
5. The Setup Assistant presents the settings that have a privacy or security effect, with their defaults: automatic update checks, and the state of audio and video capture.
6. The Setup Assistant points to the built-in documentation and finishes. It does not start again automatically.

Alternate and failure flows:

- **A1 — No network.** Steps 3 and 4 are skipped. The update check runs when a network becomes available.
- **A2 — Interrupted setup.** The session ends before step 6. The Setup Assistant resumes at the next sign-in.
- **A3 — Later use.** The Setup Assistant is started again on request from Settings.

### UC-03 User creation

| Item | Specification |
|---|---|
| Goal | Create, modify, and remove user accounts. |
| Actor | An administrator. |
| Preconditions | The administrator is signed in. |
| Postconditions | The account database reflects the change. A new account has a home directory with the default session configuration. |
| Requirements | FR-ACC |

Main flow:

1. The administrator opens the account settings.
2. The administrator authenticates.
3. The administrator creates an account by entering an account name, a full name, a role (standard or administrator), and an initial password.
4. The new account is available on the sign-in screen at the next sign-in.

Alternate and failure flows:

- **A1 — Password change.** A user changes the password of their own account after entering the current password.
- **A2 — Removal.** The administrator removes an account and chooses whether the home directory is kept or deleted. The last administrator account is not removable.
- **A3 — Invalid input.** A name that is in use or not permitted is rejected with the reason before any change is made.

### UC-04 Network configuration

| Item | Specification |
|---|---|
| Goal | Connect the computer to a network. |
| Actor | Any signed-in user for joining networks. An administrator for changes that affect all users. |
| Preconditions | The computer has a network adapter that the baseline release supports, with its firmware installed. |
| Postconditions | The computer has network connectivity. A joined wireless network is remembered and rejoined when in range. |
| Requirements | FR-NET |

Main flow:

1. With a cable attached, a wired connection is configured automatically.
2. For wireless, the user opens the network panel, which lists the networks in range with their signal strength and security type.
3. The user selects a network and enters its passphrase.
4. The panel reports the connection state. The network is added to the remembered networks.
5. When the computer moves between remembered networks, it connects without user action.

Alternate and failure flows:

- **A1 — Wrong passphrase or failed association.** The panel reports that the connection was not established and keeps the previous configuration.
- **A2 — Forget.** The user removes a remembered network.
- **A3 — Network requiring sign-in through a web page.** The connection is established and the user completes sign-in in the web browser.
- **A4 — Unsupported security mode.** A network that uses a security mode the baseline release does not support is shown as unavailable, with the reason.

### UC-05 Desktop usage

| Item | Specification |
|---|---|
| Goal | Perform everyday work in a desktop session. |
| Actor | Any user. |
| Preconditions | The user has an account. |
| Postconditions | Not applicable. |
| Requirements | FR-DSK, FR-APP |

Supported operations:

1. Sign in, lock the screen, unlock, sign out.
2. Start applications from the application menu, switch between windows, and use multiple workspaces.
3. Browse the web, read and write email, create and edit office documents, view PDF documents and images, and play audio and video with the default applications.
4. Adjust volume, screen brightness, display arrangement, and keyboard layout, and switch the input method.
5. Suspend and resume, restart, and shut down from the session menu.
6. Receive notifications from the desktop and from the Update Manager.

Failure flows:

- **F1 — Session start failure.** If the desktop session fails to start, the sign-in screen returns and a fallback session is available.
- **F2 — Low battery.** On battery power, the session warns at a low charge level and suspends or shuts down at a critical level according to the documented default.

### UC-06 Software installation

| Item | Specification |
|---|---|
| Goal | Install and remove application software. |
| Actor | An administrator. |
| Preconditions | Network access to the configured package repositories. |
| Postconditions | The selected packages are installed or removed. Every installed package was verified against a trusted signing key. |
| Requirements | FR-SWM |

Main flow:

1. The administrator opens the software tool and searches by name or description.
2. The tool shows the matching packages from the configured repositories, with name, version, and description.
3. The administrator selects a package to install. The tool shows the additional packages that will be installed and the disk space required.
4. The administrator authorizes the operation. The tool installs the packages and reports the result.

Alternate and failure flows:

- **A1 — Removal.** The administrator removes a package. Packages that the product requires are marked and are not removable through the tool.
- **A2 — Verification failure.** A package whose signature does not verify is not installed. The tool reports the failure.
- **A3 — Interrupted operation.** After an interruption, the tool reports the state of the package database and offers to complete or revert the incomplete operation by the means the package tools provide.

### UC-07 Software updates

| Item | Specification |
|---|---|
| Goal | Keep the base system, packages, and firmware current, and move to a new release. |
| Actor | An administrator. |
| Preconditions | Network access. |
| Postconditions | All available updates that were selected are installed, or the system is in its previous state with a report of what was not applied. |
| Requirements | FR-UPD |

Main flow — routine updates:

1. The Update Manager checks for updates on a schedule and on request.
2. When updates are available, a notification appears. The Update Manager lists base system patches, package updates, and firmware updates.
3. The administrator starts the update. Each item is verified before it is installed.
4. The Update Manager reports the result and states whether a restart is required.

Main flow — release upgrade:

1. When a kulea OS release for a new OpenBSD release is available, the Update Manager offers the upgrade and links to the release notes.
2. The Update Manager checks the prerequisites: free disk space, power source, and pending routine updates. It advises the user to make a backup (UC-10).
3. The administrator confirms. The Update Manager downloads and verifies the new release.
4. The computer restarts, the base system is upgraded, and the computer restarts again.
5. Packages are updated to the new release. The Update Manager reports completion.

Alternate and failure flows:

- **A1 — Prerequisite not met.** The upgrade does not start. The unmet prerequisite and its remedy are shown.
- **A2 — Download or verification failure.** Nothing is installed. The failure is reported.
- **A3 — Interrupted upgrade.** The documented recovery procedure completes or repeats the upgrade from installation media (UC-10).
- **A4 — Unsupported release.** When the installed release no longer receives updates, the Update Manager states this and offers the upgrade.

### UC-08 Security configuration

| Item | Specification |
|---|---|
| Goal | Review the security state of the system and change security settings. |
| Actor | An administrator. |
| Preconditions | The administrator is signed in. |
| Postconditions | The setting is changed and the change is recorded in the system log. |
| Requirements | FR-SEC |

Main flow:

1. The administrator opens the security overview. It shows: disk encryption state, update state, firewall state, remote login state, and the state of audio and video capture.
2. The administrator selects a setting to change.
3. The administrator authenticates. The change is applied and the overview shows the new state.

Supported changes: disk passphrase, screen lock delay, audio capture, video capture, remote login service, and automatic update checks.

Alternate and failure flows:

- **A1 — Change that reduces protection.** Before a change that reduces protection is applied, its effect is stated and confirmation is requested.
- **A2 — Authentication failure.** The setting is not changed.

### UC-09 File management

| Item | Specification |
|---|---|
| Goal | Organize personal files and exchange files through removable storage. |
| Actor | Any user. |
| Preconditions | The user is signed in. |
| Postconditions | Not applicable. |
| Requirements | FR-FIL |

Supported operations:

1. Browse, create, rename, copy, move, and delete files and folders, with a trash folder for deleted items.
2. Open a file with the default application for its type.
3. Attach removable storage, access it, and detach it safely.
4. Create and extract archives.

Failure flows:

- **F1 — Unsupported filesystem.** Storage with a filesystem that the baseline release does not support is reported as not readable, with the filesystem name where it is identified.
- **F2 — Read-only filesystem.** Storage that is supported for reading only is attached read-only and identified as such.

### UC-10 Backup and recovery

| Item | Specification |
|---|---|
| Goal | Protect user data against loss and restore a working system. |
| Actor | Any user for their own data. An administrator for system recovery. |
| Preconditions | For backup: removable storage with sufficient capacity. |
| Postconditions | For backup: an encrypted copy of the selected data exists on the removable storage and has been verified. For restore: the selected data exist in the user's home directory. |
| Requirements | FR-BKP |

Main flow — backup:

1. The user opens Backup, selects the removable storage, and sets a backup passphrase on first use.
2. Backup copies the user's data and settings and verifies the copy.
3. Backup reports completion with the date and the amount of data.

Main flow — restore:

1. The user opens Backup, attaches the storage, and enters the backup passphrase.
2. The user selects a complete restore or individual items.
3. Backup restores the selection and reports the result.

Main flow — system recovery:

1. The administrator starts the computer from the installation media and selects recovery.
2. The recovery workflow offers: repeating an interrupted upgrade, and reinstalling the system.
3. After a reinstallation, user data are restored from backup.

Alternate and failure flows:

- **A1 — Interrupted backup.** The previous complete backup remains intact and usable. The interrupted backup is not reported as complete.
- **A2 — Lost disk passphrase.** Data on an encrypted disk are not recoverable without the passphrase. The product documentation states this at the point where encryption is selected.
- **A3 — Lost backup passphrase.** The backup is not recoverable without its passphrase. The product documentation states this at the point where the passphrase is set.

### UC-11 Troubleshooting

| Item | Specification |
|---|---|
| Goal | Diagnose a problem and obtain the information needed to resolve or report it. |
| Actor | Any user. Some information requires an administrator. |
| Preconditions | None. |
| Postconditions | Not applicable. |
| Requirements | FR-TRB, FR-DOC |

Supported operations:

1. Open the built-in documentation without network access.
2. Generate a hardware and system report with the Hardware Report tool. The user reviews the report before saving or sharing it. The tool transmits nothing.
3. View the result of the last update and the last backup.
4. Start the computer from the installation media to reach the recovery workflow (UC-10).

Failure flows:

- **F1 — Graphical session unavailable.** The documentation describes how to reach a text console, and which commands produce the same report.

## 5. Traceability

| Use case | Requirement area | Acceptance test group |
|---|---|---|
| UC-01 | FR-INS | AT-INS |
| UC-02 | FR-FBS | AT-FBS |
| UC-03 | FR-ACC | AT-ACC |
| UC-04 | FR-NET | AT-NET |
| UC-05 | FR-DSK, FR-APP | AT-DSK, AT-APP |
| UC-06 | FR-SWM | AT-SWM |
| UC-07 | FR-UPD | AT-UPD |
| UC-08 | FR-SEC | AT-SEC |
| UC-09 | FR-FIL | AT-FIL |
| UC-10 | FR-BKP | AT-BKP |
| UC-11 | FR-TRB, FR-DOC | AT-TRB, AT-DOC |
