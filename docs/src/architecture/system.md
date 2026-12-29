# Overall System Architecture

| Field | Value |
|---|---|
| Document ID | KOS-ARC-01 |
| Version | 1.0.1 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document defines the structure of kulea OS: its layers, the components that the project authors, the rules that govern how those components relate to OpenBSD, and the inventory against which the project's maintenance scope is measured. The other KOS-ARC documents and the KOS-SEC documents elaborate individual layers and refer to the identifiers defined here.

The architecture described here is the specified design. It follows the ADRs listed in [KOS-PMG-02](../project/decisions.md), of which those with the status Proposed are recommendations, and has no implementation ([KOS-REF-03](../reference/conventions.md), section 6).

## 2. Overview

An installed kulea OS system consists of three bodies of software with three different origins.

```text
+--------------------------------------------------------------------+
| kulea OS distribution layer                 authored by the project |
|   Installer, Setup Assistant, Update Manager, Settings, Backup,     |
|   Hardware Report, Session Agent, Privileged Helper,                |
|   default configuration, desktop profile packages, user guide       |
|   delivered as kulea packages, signed with the project key          |
+--------------------------------------------------------------------+
| Packaged software                          built and signed by      |
|   desktop environment, applications,       OpenBSD, installed       |
|   libraries, fonts, input methods          unmodified               |
+--------------------------------------------------------------------+
| OpenBSD base system                        built and signed by      |
|   kernel, userland, Xenocara, installer,   OpenBSD, installed       |
|   patch and upgrade tools                  unmodified               |
+--------------------------------------------------------------------+
```

The project authors only the top body. The two lower bodies are installed exactly as OpenBSD publishes them (ADR-0001, ADR-0004). The distribution layer uses the lower bodies through their documented interfaces and can be removed without disabling them (NFR-CMP-005).

## 3. Layer model

The architecture distinguishes nine layers. Layers L1 to L7 exist on an installed system. Layers L8 and L9 exist in the project's infrastructure.

| Layer | Content | Provided by | Role of the project | Specified in |
|---|---|---|---|---|
| L1 OpenBSD kernel and base userland | Kernel, base userland, Xenocara, boot loaders, installer program, `syspatch(8)`, `dbupdate(8)`, `sysupgrade(8)`, `pkg_add(1)`, `fw_update(8)` | OpenBSD | Selects the release and installs it unmodified. | [KOS-ARC-02](openbsd-integration.md) |
| L2 Distribution-owned system configuration | Default values for services, packet filter, login classes, system controls, display manager, session defaults, trust anchors | kulea OS (KC-12) | Authors the defaults. Stores them in the files that OpenBSD documents. | [KOS-ARC-08](configuration.md) |
| L3 System services | Daemons of the base system that the default configuration enables, daemons of packages that the desktop profile requires, and the Privileged Helper | OpenBSD, with one kulea OS daemon (KC-08) | Selects the default service set. Authors one daemon. | [KOS-ARC-07](network-services.md), [KOS-SEC-03](../security/privilege-trust.md) |
| L4 Installation and recovery | Installation media, Installer, installation back end, standard installer path, recovery procedures | OpenBSD installer program, with kulea OS front end (KC-01, KC-02) | Authors the front end and the media. Uses the OpenBSD installation script unmodified. | [KOS-ARC-05](install-boot-storage.md) |
| L5 Package management and updates | Official packages and their updates, base patches, firmware, release upgrades, the kulea package repository, the release descriptor | OpenBSD tools, with kulea OS front end (KC-04, KC-16) | Operates the OpenBSD tools. Publishes kulea packages only. | [KOS-ARC-06](packages-updates.md) |
| L6 Desktop environments | Display manager, desktop environment, session services, desktop profile packages | Upstream projects packaged by OpenBSD, configured by kulea OS (KC-13, KC-15) | Selects and configures. Does not develop desktop software (NG-2). | [KOS-ARC-04](desktop.md) |
| L7 Distribution applications | Setup Assistant, Update Manager, Settings, Backup, Hardware Report, Session Agent, shared libraries, user guide | kulea OS (KC-03 to KC-07, KC-09 to KC-11, KC-14) | Authors and maintains. | This document, sections 5 and 6 |
| L8 Build and release infrastructure | Build hosts, ports directory, media builder, signing procedure, package repository, publication | kulea OS (KC-17, KC-18) | Operates. | [KOS-OPS-01](../operations/build-release.md), [KOS-OPS-02](../operations/ci.md), [KOS-SEC-06](../security/supply-chain.md) |
| L9 Verification and quality assurance | Formal models, verification harnesses, conformance suites, acceptance tests, hardware qualification | kulea OS (KC-19, KC-20) | Operates. | [KOS-SEC-04](../security/formal-methods.md), [KOS-SEC-05](../security/verification-testing.md), [KOS-OPS-03](../operations/hardware-qualification.md), [KOS-OPS-04](../operations/quality-assurance.md) |

## 4. Architecture rules

The following rules apply to every component and every design document. Each rule names the principle or requirement from which it derives.

| ID | Rule | Derives from |
|---|---|---|
| AR-1 | The project places no code in L1. Files of L1 are changed only by mechanisms of OpenBSD or as entries of the deviation register (KOS-ARC-02, section 6). | DP-1, NFR-CMP-001 |
| AR-2 | A kulea OS component uses OpenBSD through an interface that OpenBSD documents: a command, a file format, a library call, or a system call. Each dependency on an interface that OpenBSD does not document as stable is listed in the upstream interface inventory (KOS-ARC-02, section 7) with the test that detects a change. | DP-1, NFR-MNT-002 |
| AR-3 | System state is stored only in the files and databases that OpenBSD documents. kulea OS components read that state from the system each time they need it and keep no copy that can diverge. | DP-7, NFR-CMP-006 |
| AR-4 | Every process that presents a graphical interface runs without root privilege. Every privileged operation of the installed system is performed by the Privileged Helper, on a validated request from its fixed operation catalog. | DP-6, NFR-SEC-005, NFR-SEC-012 |
| AR-5 | Logic that does not depend on the operating system is placed in the core library (KC-10) and is free of OpenBSD-specific calls. Calls to OpenBSD interfaces are confined to the platform library (KC-11), which is kept thin. | ADR-0018, ADR-0019 |
| AR-6 | A workflow that changes the system is implemented as an explicit state machine whose states, transitions, and failure outcomes are specified before implementation. | DP-8, DP-9, NFR-REL-001 |
| AR-7 | A desktop profile is a set of packages and session configuration above a distribution layer that is common to all profiles. No kulea OS component in L2, L3, L4, L5, or L7 depends on a particular desktop environment, other than through the interfaces listed in section 8. | NG-6 |
| AR-8 | The installed system starts and is usable when kulea OS daemons are not running, and remains a working OpenBSD installation when kulea packages are removed. | NFR-REL-003, NFR-CMP-005 |
| AR-9 | A component is added to the inventory of section 6 only by an Accepted ADR that names the existing software evaluated for the function and the recurring maintenance cost. | DP-2, DP-3, NFR-MNT-001 |
| AR-10 | No kulea OS component replaces a function of OpenBSD with its own implementation. In particular, the project authors no package manager, service manager, configuration database, network management daemon, display server, or kernel code. | NG-1, NG-2, NG-3 |

## 5. Components authored by the project

Each component is described by its responsibility, its interfaces, its position relative to trust boundaries, its dependencies, and its lifecycle. Trust boundaries are defined in [KOS-SEC-03](../security/privilege-trust.md).

### 5.1 Installer (KC-01) and installation back end (KC-02)

- **Responsibility:** The Installer collects the choices of UC-01 (language, keyboard layout, target disk, disk encryption, account, system identity), presents the hardware summary, obtains the confirmation of data destruction, and reports progress and results. The installation back end converts the validated choices into a response file and a disk layout for the OpenBSD installation script, runs that script unmodified, and reports its outcome.
- **Interfaces:** The Installer passes one validated installation plan to the back end. The back end uses the response-file interface of the OpenBSD installer, the site set mechanism, and `disklabel(8)` templates ([S-MAN-AUTOINSTALL], [S-MAN-INSTALL-SITE], [S-MAN-DISKLABEL]).
- **Trust boundary:** The back end runs as root in the installation environment only. The Installer runs as an unprivileged account. The installation plan is the only data that crosses from the Installer to the back end, and it is validated by the back end.
- **Dependencies:** ADR-0012, ADR-0013, ADR-0020. Core library, platform library, GUI toolkit.
- **Lifecycle:** Present on installation media only. Not installed on the target system.

### 5.2 Setup Assistant (KC-03)

- **Responsibility:** Guides the first sign-in of UC-02: network connection, firmware completion, initial update, and presentation of the privacy and security defaults. Every step is optional (FR-FBS-007).
- **Interfaces:** Requests operations from the Privileged Helper. Starts the corresponding pages of Settings and the Update Manager for later access.
- **Trust boundary:** Runs as the session user.
- **Dependencies:** KC-05, KC-04, KC-08.
- **Lifecycle:** Started at the first sign-in of the account created during installation. Available afterward from the application menu.

### 5.3 Update Manager (KC-04)

- **Responsibility:** Presents one workflow for base patches, package updates, firmware updates, and release upgrades (UC-07). Shows what is available, obtains administrator approval, reports results, and records history.
- **Interfaces:** Requests the check, update, and upgrade operations from the Privileged Helper, which runs `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, `fw_update(8)`, and `sysupgrade(8)`. Reads the release descriptor (KC-16).
- **Trust boundary:** Runs as the session user. It never handles package files or signatures itself. Verification is performed by the OpenBSD tools under the Privileged Helper (NFR-SEC-004).
- **Dependencies:** ADR-0004, ADR-0005, ADR-0032. KC-08, KC-09, KC-16.
- **Lifecycle:** Started by the user or from a notification of the Session Agent.

### 5.4 Settings (KC-05)

- **Responsibility:** Presents the system-level settings that the desktop environment does not provide on OpenBSD: network, accounts, security (firewall state, remote login, capture, disk passphrase, screen lock delay), language, keyboard layout and input method, date and time, and software sources. Session-level settings such as appearance, display arrangement, and power behavior remain with the settings of the desktop environment.
- **Interfaces:** Reads system state through the platform library. Requests changes from the Privileged Helper. Applies the rule that a configuration it recognizes is managed and a configuration it does not recognize is displayed as custom and left unchanged (KOS-ARC-08).
- **Trust boundary:** Runs as the session user.
- **Dependencies:** ADR-0014, ADR-0015, ADR-0016, ADR-0017, ADR-0028. KC-08.
- **Lifecycle:** Started by the user.

### 5.5 Backup (KC-06)

- **Responsibility:** Configures, runs, verifies, and restores backups of user data (UC-10), and reminds the user when the last backup is older than the configured age.
- **Interfaces:** Operates the packaged backup engine as the session user (ADR-0029). Reads removable storage state.
- **Trust boundary:** Runs as the session user. It reads only files that the user can read. The repository passphrase is handled under NFR-SEC-007.
- **Dependencies:** ADR-0029, ADR-0031. KC-09.
- **Lifecycle:** Started by the user or from a reminder of the Session Agent.

### 5.6 Hardware Report (KC-07)

- **Responsibility:** Collects the hardware and system information of UC-11 into a report that the user reviews, redacts, and saves (FR-TRB-001 to FR-TRB-004).
- **Interfaces:** Reads the system message buffer, system controls, and package and patch lists. Provides a graphical interface and a command-line interface for use without a graphical session.
- **Trust boundary:** Runs as the invoking user. It transmits nothing (NFR-PRV-004).
- **Dependencies:** KC-10, KC-11. KC-08 for the one item that needs privilege, the state of disk encryption (operation OP-07, KOS-ARC-08, section 7.2).
- **Lifecycle:** Started by the user.

### 5.7 Privileged Helper (KC-08)

- **Responsibility:** Performs every privileged operation that the graphical components request on an installed system, and nothing else. The operations form a fixed catalog (KOS-SEC-03, section 4).
- **Interfaces:** A local socket that accepts requests in a published grammar. It identifies the peer by its credentials, classifies the operation, authenticates an administrator where the class requires it, validates every parameter, performs the operation with the tools of the base system, reads back the result, and logs the operation.
- **Trust boundary:** The request socket is the boundary between session software and root. The helper is privilege-separated: the process that parses requests holds no root privilege, and the process that holds root privilege accepts only parsed operations.
- **Dependencies:** ADR-0008, ADR-0028. KC-10, KC-11.
- **Lifecycle:** A system service started at boot by the service mechanism of the base system. The system is usable without it (AR-8).

### 5.8 Session Agent (KC-09)

- **Responsibility:** One background process per graphical session that shows the status items of the project's components in the desktop panel (network state, available updates, backup age), raises their notifications, and triggers the scheduled update check. If variant A of the session power design is chosen at gate G1 (KOS-ARC-04, section 5.1), the component also contains the session action command, which a session menu entry starts for suspend and hibernation (KOS-ARC-04, section 7).
- **Interfaces:** The status item and notification interfaces of the desktop profile. Event sources of the base system. Requests the update check from the Privileged Helper.
- **Trust boundary:** Runs as the session user.
- **Dependencies:** ADR-0009, ADR-0032. KC-08.
- **Lifecycle:** Started with the session. Driven by events and schedules (NFR-PRF-005).

### 5.9 Core library (KC-10) and platform library (KC-11)

- **Responsibility:** The core library contains the data models, parsers, validators, and workflow state machines shared by the components. The platform library contains the bindings to OpenBSD interfaces, including `pledge(2)`, `unveil(2)`, device controls, the routing socket, and BSD Authentication.
- **Interfaces:** Library interfaces used by the components of this section.
- **Trust boundary:** The parsers of the core library process untrusted input on both sides of the privilege boundary. Unsafe code is permitted only in the platform library (NFR-SEC-015).
- **Dependencies:** ADR-0006, ADR-0018.
- **Lifecycle:** Built into the components. The core library is the subject of the verification methods that run outside OpenBSD (ADR-0019).

### 5.10 Default configuration (KC-12)

- **Responsibility:** Supplies the default system configuration of L2 and applies it at installation and at first start.
- **Interfaces:** Configuration files in the locations assigned by KOS-ARC-08, the first-start mechanism of the base system, and package installation scripts.
- **Trust boundary:** Its scripts run as root during installation and package operations. They take no input from users or from the network.
- **Dependencies:** ADR-0015, ADR-0017, ADR-0020.
- **Lifecycle:** Installed and updated as a kulea package.

### 5.11 Other components

Desktop profile packages (KC-13), the user guide (KC-14), artwork (KC-15), the release descriptor (KC-16), the media builder (KC-17), the ports directory (KC-18), the conformance and test suites (KC-19), and the formal models and verification harnesses (KC-20) are described in the documents named in section 6.

## 6. Component inventory

The inventory is the complete list of what the project authors and maintains. Assurance levels AL0 to AL5 are defined in [KOS-SEC-04](../security/formal-methods.md), section 4. The level stated is the target for the first general release.

| ID | Component | Layer | Form | Privilege on the installed system | Assurance target | Specified in |
|---|---|---|---|---|---|---|
| KC-01 | Installer | L4 | Graphical program on installation media | None (installation environment account) | AL2 | KOS-ARC-05 |
| KC-02 | Installation back end | L4 | Program on installation media | Root in the installation environment | AL3, with AL4 for layout arithmetic and response-file generation | KOS-ARC-05 |
| KC-03 | Setup Assistant | L7 | Graphical program | Session user | AL1 | KOS-ARC-05 |
| KC-04 | Update Manager | L5, L7 | Graphical program | Session user | AL2, workflow at AL3 | KOS-ARC-06 |
| KC-05 | Settings | L7 | Graphical program | Session user | AL2 | KOS-ARC-07, KOS-ARC-08 |
| KC-06 | Backup | L7 | Graphical program | Session user | AL2, workflow at AL3 | KOS-ARC-05 |
| KC-07 | Hardware Report | L7 | Graphical and command-line program | Invoking user | AL2 | KOS-ARC-08 |
| KC-08 | Privileged Helper | L3 | Daemon | Root, privilege-separated | AL3, with AL4 for the request parser and parameter validators | KOS-SEC-03 |
| KC-09 | Session Agent | L7 | Session background process | Session user | AL1 | KOS-ARC-04 |
| KC-10 | Core library | L7 | Library | — | AL2, with AL4 for designated functions | KOS-ARC-03 |
| KC-11 | Platform library | L7 | Library | — | AL2, with inspection of every unsafe block | KOS-ARC-03 |
| KC-12 | Default configuration | L2 | Package of configuration files and scripts | Root during package operations | AL1 | KOS-ARC-08 |
| KC-13 | Desktop profile packages | L6 | Meta-packages and session configuration | — | AL1 | KOS-ARC-04 |
| KC-14 | User guide | L7 | Packaged documentation | — | AL0 | KOS-REQ-01, FR-DOC |
| KC-15 | Artwork | L6 | Packaged images and theme settings | — | AL0 | KOS-OPS-06 |
| KC-16 | Release descriptor | L5 | Signed data file per release series | — | AL2, with AL4 for its parser | KOS-ARC-06 |
| KC-17 | Media builder | L8 | Build-time program | Not installed | AL1 | KOS-OPS-01 |
| KC-18 | Ports directory | L8 | Package build descriptions | Not installed | AL1 | KOS-OPS-01 |
| KC-19 | Conformance and test suites | L9 | Automated tests | Not installed | — | KOS-SEC-05, KOS-OPS-02 |
| KC-20 | Formal models and verification harnesses | L9 | Specifications and harnesses | Not installed | — | KOS-SEC-04 |

Bounds:

1. The inventory contains one daemon (KC-08) and one session background process (KC-09).
2. The inventory contains no package manager, service manager, network daemon, display manager, window manager, compositor, or toolkit.
3. An addition, removal, or change of privilege requires an ADR (AR-9).

## 7. Destructive and protection-reducing actions

The actions in this list require the distinct confirmation of NFR-USA-003. The list is complete for the specified product. A new action of this kind is added here when it is specified.

| ID | Action | Component | Requirement |
|---|---|---|---|
| DA-01 | Erase the target disk at installation | Installer | FR-INS-005, FR-INS-006 |
| DA-02 | Install without disk encryption | Installer | FR-INS-008 |
| DA-03 | Remove an account and its home directory | Settings | FR-ACC-003 |
| DA-04 | Give an account the administrator role | Settings | FR-ACC-005 |
| DA-05 | Turn on automatic sign-in | Settings | FR-ACC-006 |
| DA-06 | Turn off the firewall | Settings | FR-SEC-006, FR-SEC-007 |
| DA-07 | Turn on remote login | Settings | FR-SEC-005, FR-SEC-007 |
| DA-08 | Turn on audio or video recording | Settings | FR-SEC-004, FR-SEC-007 |
| DA-09 | Turn off the idle screen lock | Settings | FR-SEC-003, FR-SEC-007 |
| DA-10 | Change the disk passphrase | Settings | FR-SEC-002 |
| DA-11 | Start a release upgrade | Update Manager | FR-UPD-008 to FR-UPD-013 |
| DA-12 | Revert a base patch | Update Manager | FR-UPD-018 |
| DA-13 | Restore a backup over existing files | Backup | FR-BKP-005 |
| DA-14 | Delete a backup repository or its snapshots | Backup | FR-BKP-001 |
| DA-15 | Turn off the scheduled update check | Settings | FR-UPD-002, FR-SEC-007 |

## 8. Shared distribution layer and desktop profiles

kulea OS is published as one operating system, not as editions (NG-6). A desktop profile is the combination of a display path, a desktop environment or compositor with its session services, and their default configuration. The Xfce profile is the default profile (ADR-0009). A niri profile is proposed for a later release (ADR-0010).

The distribution layer is shared by all profiles. The components of section 5 depend on a desktop profile only through the following interfaces, which every profile provides.

| Interface | Used by | Provided in the Xfce profile by |
|---|---|---|
| Graphical toolkit display connection (X11 or Wayland) | All graphical components | Xenocara X server |
| Status item and notification interfaces | Session Agent | Xfce panel and notification service |
| Session start hook | Session Agent, Setup Assistant | Autostart entries of the session |
| Screen lock: the lock command, the lock request receiver, and the lock configuration command (KOS-ARC-04, section 9) | Every suspend path of the default configuration, through the hook scripts of `apmd(8)`. Session actions. Settings. | Xfce screen locker, with `xidle(1)` of the base system as lock request receiver |
| Session record | Privileged Helper, hook scripts of `apmd(8)` | Session record programs that the display manager runs (KOS-SEC-03, section 6.2) |
| Accessibility interface (AT-SPI) | All graphical components | Accessibility service started by the session |
| Input method interface of the toolkit | All graphical components | Input method framework started by the session |
| Text scaling, theme, and animation settings | All graphical components | Toolkit settings supplied by the session |

A profile that does not provide one of these interfaces is not offered. The feasibility of this separation rests on two verified facts: every component the project authors uses one toolkit that operates on X11 and on Wayland, and the functions that the components need from a session are standard desktop interfaces and not interfaces of one desktop environment ([S-GTK-A11Y], [S-PORTS-XFCE], [S-PORTS-NIRI]). For the Xfce profile, VT-012 (the session record), VT-013, VT-015, and VT-017 observed these interfaces in guests of the test rig, with the exceptions that KOS-ARC-04, section 10, states. For a niri profile, the validation task of ADR-0010 establishes them.

## 9. Run-time views

### 9.1 Idle installed system

On an idle installed system in the default configuration, the processes that originate from the project are the Privileged Helper and, per graphical session, the Session Agent. All other processes belong to the base system or to official packages. The default service set is defined in KOS-ARC-07.

### 9.2 Administrative operation

1. The user selects an action in a graphical component, which runs as the session user.
2. The component builds a request from the operation catalog and sends it to the Privileged Helper.
3. The helper identifies the peer, classifies the operation, and, for class B and class C operations, authenticates an administrator.
4. The helper validates each parameter, performs the operation with the tool of the base system, reads back the resulting state, and writes a log record.
5. The component displays the result that the helper reports, and re-reads the system state.

### 9.3 Update

1. The Session Agent triggers the scheduled check. The helper runs the check operations of the OpenBSD tools and returns the list of available updates.
2. The user opens the Update Manager from the notification, reviews the list, and approves it as an administrator.
3. The helper runs the update steps in a fixed order. Each step is verified by the OpenBSD tool that performs it. The failure of one step does not prevent the report of the others (FR-UPD-017).
4. The Update Manager shows the result of each step and whether a restart is required.

The workflows are specified as state machines in [KOS-SEC-04](../security/formal-methods.md), section 6.

## 10. Traceability

| Requirement area | Components |
|---|---|
| FR-INS | KC-01, KC-02, KC-12, KC-17 |
| FR-FBS | KC-03, KC-08, KC-12 |
| FR-ACC | KC-05, KC-08 |
| FR-NET | KC-05, KC-08, KC-09 |
| FR-DSK | KC-13, KC-12, KC-09 |
| FR-APP | KC-13 |
| FR-SWM | KC-04, KC-08 |
| FR-UPD | KC-04, KC-08, KC-09, KC-16 |
| FR-SEC | KC-05, KC-08 |
| FR-FIL | KC-13, KC-12 |
| FR-BKP | KC-06, KC-09 |
| FR-TRB | KC-07 |
| FR-DOC | KC-14 |
| NFR-SEC, NFR-PRV, NFR-REL | All components, in particular KC-08, KC-10, KC-12 |
| NFR-CMP, NFR-MNT | KC-12, KC-17, KC-18, KC-19 |
| HW | KC-19, with the qualification procedure of KOS-OPS-03 |
| AX, LN | All graphical components, KC-13 |

<!-- source-links -->
[S-GTK-A11Y]: ../reference/sources.md#s-gtk-a11y
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-DISKLABEL]: ../reference/sources.md#s-man-disklabel
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-PORTS-NIRI]: ../reference/sources.md#s-ports-niri
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
