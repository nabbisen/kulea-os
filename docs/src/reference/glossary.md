# Glossary

| Field | Value |
|---|---|
| Document ID | KOS-REF-01 |
| Version | 1.0.1 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document is the authority for the terms used in the kulea OS documentation set ([KOS-REF-03](conventions.md), section 9). Section 2 defines the terms of the documentation. Section 3 fixes the terms used in the interface text of kulea OS components (NFR-USA-002). Section 4 lists the identifier prefixes.

## 2. Terms of the documentation

| Term | Definition |
|---|---|
| Acceptance suite | The automated test suite that executes the acceptance test cases of KOS-REQ-05 on the virtual reference machine. |
| Accessibility conformance statement | The statement that is published for every general release on how the release meets the accessibility baseline, with the known exceptions (AX-016, ADR-0024). |
| Administrator | An account that is a member of the administrative group and may authorize class B and class C operations (ADR-0028). |
| Advisory | A statement that the project publishes about a security problem or a maintenance matter that affects installed systems, with the action that it recommends (KOS-OPS-05, section 5). |
| Apply script | The script of the default configuration package that applies the defaults of the project to a system, replaces an earlier default by the present one, and reports the state of each default (KOS-ARC-08, section 6.3). |
| Assurance level | One of the levels AL0 to AL5 that state which verification methods have been applied to a component (KOS-SEC-04, section 4). |
| Authorization period | The time of at most 5 minutes after an authentication during which further class B operations of the same administrator in the same session need no new authentication (KOS-SEC-03, section 4.1). |
| Base patch | A binary patch that OpenBSD publishes for a release in response to an erratum and that `syspatch(8)` installs. |
| Base system | The kernel, userland, and Xenocara that OpenBSD publishes as the file sets of a release. |
| Baseline conformance suite | The automated tests that re-verify, for a new baseline release, the platform constraints and the upstream interfaces on which the product depends (NFR-MNT-002). |
| Baseline release | The OpenBSD release on which a kulea OS release series is built (ADR-0002). |
| Capture | Audio recording or video recording by a device of the computer. |
| Class A, class B, class C operation | The authorization classes of the Privileged Helper: without authentication for the local session user, with administrator authentication, and with administrator authentication on every request (KOS-SEC-03, section 4). |
| Completion script | The script of the default configuration package that completes a release upgrade at the first start of the new base system: it updates the packages and applies the defaults of the target release series (KOS-ARC-06, section 5.4). |
| Component inventory | The complete list of kulea OS components (KOS-ARC-01, section 6). |
| Connection list | The documented list of every network connection that a system in the default configuration opens without a user action, with its destination, purpose, data, time, and controlling setting (ADR-0027, NFR-PRV-002). |
| Custodian | One of the two persons whom the project owner appoints for the private keys of a release series. The key custodian holds the key volumes, and the passphrase custodian holds their passphrases. Both take part in every signing session (KOS-SEC-06, section 4). |
| Default application set | The applications installed by default, one per function listed in FR-APP-001 (ADR-0030). |
| Default configuration | The state of a system installed by the Installer with every default accepted. |
| Desktop profile | A display path, a desktop environment or compositor with its session services, and their default configuration, delivered as a set of packages (KOS-ARC-01, section 8). |
| Destructive action | An action that erases data, reduces protection, or cannot be undone (KOS-ARC-01, section 7). |
| Development preview | A kulea OS release for evaluation by contributors, without a support commitment. |
| Development snapshot | A build of OpenBSD between releases, published by OpenBSD for testing. kulea OS does not deliver development snapshots to users (NG-5). |
| Deviation | A file of the base system whose installed content differs from the official file set by a decision of the project, or a file that the project adds to a directory of the base system. |
| Deviation register | The list of all deviations, each with its justification and the test that verifies it (KOS-ARC-02, section 6). |
| Disk encryption | Encryption of the installed system's storage with the `softraid(4)` CRYPTO discipline, unlocked by a passphrase at the boot loader. |
| Distribution layer | Everything on an installed system that the project authors: kulea packages and the default configuration. |
| Evidence class | The classification of a decision record by the evidence behind it: Verified, Policy, or Validation pending (KOS-PMG-02). |
| File set | One of the archives of a release from which the base system is installed, for example `base80.tgz`. |
| Firmware | Code loaded into a device by its driver. OpenBSD distributes firmware that is not part of the file sets through `fw_update(8)`. |
| First general release | The first general release of the product. Requirements of priority P1 are its criteria. |
| First-start script | The script that the site script schedules for the first start of an installed system (KOS-ARC-05, section 8.1). |
| Gate | One of the points G0 to G3 at which the project owner decides a group of decision records before the work that depends on them begins (KOS-PMG-02). |
| General release | A kulea OS release approved by the project owner for general use, with the support commitment of KOS-OPS-05. |
| Hibernate | To write the memory contents to the swap area and power off, so that the session is restored at the next start. |
| Installation environment | The system that runs from the installation media and hosts the Installer. It is not a general-purpose desktop (ADR-0023). |
| Installation image | The file that a user downloads, verifies, and writes to a removable drive to produce installation media (KOS-ARC-05, section 2). |
| Installation kernel | The RAM disk kernel `bsd.rd` of the baseline release, which starts the installer of OpenBSD. |
| Installation media | The image that the project publishes for installing kulea OS, and a storage device to which it has been written. |
| Installation plan | The set of validated choices that the Installer sends to the installation back end after the confirmation of the user (KOS-ARC-05, section 3). |
| kulea OS component | A program, library, script, configuration file, or data file authored by the project and listed in the component inventory. |
| kulea package | A package authored by the project, named `kulea-*`, and signed with the project's package key (ADR-0005). |
| kulea package repository | The repository from which kulea packages are installed and updated. It contains no third-party software. |
| Local session user | The user who is signed in to the graphical session on the console of the computer. |
| Lock | To hide the session and require the session user's password before it is shown again. |
| Media key | The `signify(1)` key of a release series that signs the checksum list of each installation image, the checksum list of the project content on each image, and the release descriptor (KOS-SEC-06, section 3.2). |
| Model | One hardware configuration of one product (KOS-REQ-03, section 2). |
| Official package | A binary package built and signed by OpenBSD for the baseline release, including its updated stable packages. |
| Operation catalog | The fixed list of operations that the Privileged Helper performs (KOS-SEC-03, section 4). |
| Package key | The `signify(1)` key of a release series that signs the kulea packages (KOS-SEC-06, section 3.2). |
| Passphrase | The secret that unlocks disk encryption or a backup repository. Distinct from a password. |
| Password | The secret that authenticates an account. |
| Platform | A combination of processor architecture and machine family (KOS-REQ-03, section 2). |
| Platform constraint | A verified property of OpenBSD or of its published policy that the design must respect (KOS-FND-04, section 3). |
| Preview key | A key that signs a development preview. No general release installs a preview key as a trust anchor (KOS-SEC-06, section 3.2). |
| Project owner | The person who holds final authority over scope, roadmap, architectural decisions, and releases (KOS-FND-01). |
| Qualification record | The dated result of the hardware qualification procedure for one model and one release (KOS-OPS-03). |
| Qualified hardware list | The list of qualified models published with each release (HW-016). |
| Reference machine | A model that the project holds and qualifies for every release (KOS-REQ-03, section 6). |
| Release alignment objective | The time within which a kulea OS release series follows a new OpenBSD release (KOS-OPS-01, section 3). |
| Release candidate | A candidate for a general release, built and signed by the release procedure. An approved candidate is published unchanged as the general release (KOS-PMG-05, section 2). |
| Release descriptor | The signed data file that describes a kulea OS release series: its baseline release, the release series that follows it, and its end of maintenance (KOS-ARC-06). |
| Release series | All kulea OS releases that share the MAJOR and MINOR version. A release series is built on one baseline release (ADR-0026). The series of development previews have the MAJOR number 0 and are separate from the series of general releases. |
| Release upgrade | The change of an installed system from one baseline release to the next, performed with `sysupgrade(8)`. |
| Response file | The file of answers that the OpenBSD installer reads in unattended mode (`autoinstall(8)`). |
| Routine update | The installation of base patches, updates of the system databases, package updates, and firmware updates within one baseline release. |
| Session | The period between sign-in and sign-out of one user at the graphical sign-in screen, and the processes that belong to it. |
| Session record | The record of the current local session, written and removed by programs that the display manager runs as root. The Privileged Helper reads it to identify the local session user (KOS-SEC-03, section 6.2). |
| Sign-in screen | The screen of the display manager at which a user starts a session. |
| Signer check | The comparison, after a package operation, of the key that signed every installed package with the key expected for its name (KOS-ARC-06, section 3.2). |
| Signing session | A session of the two-person procedure in which artifacts are signed with a private key of the project on offline equipment (KOS-SEC-06, section 4). |
| Site script | The script `install.site` of the site set, which the installation script of OpenBSD runs at the end of an installation and which makes the installed system a kulea OS installation (KOS-ARC-05, section 3.5). |
| Site set | A file set that a site adds to an OpenBSD installation through the `install.site(5)` mechanism. |
| Standard account | An account that is not an administrator. |
| Standard installer path | Installation with the text installer of OpenBSD from the kulea OS installation media, followed by first-start configuration (FR-INS-020). |
| Suspend | To place the computer in a low-power state from which the session resumes. |
| System databases | The root certificate file and the time zone data of the base system, which OpenBSD updates with `dbupdate(8)` (KOS-ARC-06, section 2). |
| Test rig | The equipment and software that operate the virtual reference machine in automated tests and supply what the product does not contain, such as the removal of power and the capture of network traffic (KOS-SEC-05, section 6). |
| Tier 1, Tier 2, Tier 3 | The hardware support tiers Supported, Limited, and Experimental (KOS-REQ-03, section 3). |
| Trust anchors | The public keys present on a system against which software is verified before installation (KOS-SEC-06). |
| Updated stable packages | The binary packages that OpenBSD rebuilds for the current release when a port receives a security or reliability fix. |
| Upstream | The project that develops a piece of software that kulea OS distributes: OpenBSD for the base system and the packages, and the respective projects for the packaged software. |
| Upstream interface inventory | The list of OpenBSD interfaces on which kulea OS components depend and that OpenBSD does not document as stable, each with its conformance test (KOS-ARC-02, section 7). |
| Validation record | The record of a validation task, the file `validation/vt-NNN/record.md` of the repository: what was observed, how it is repeated, and what follows from it. The rows of a record have names of the record's own, such as "row B-4". They are not identifiers of this documentation set. |
| Validation task | A task, identified as `VT-NNN`, that obtains evidence needed for a decision or a claim (KOS-PMG-04). |
| Virtual reference machine | The QEMU virtual machine with UEFI firmware whose configuration is fixed in KOS-OPS-03 and on which the automated tests run (KOS-REQ-03, section 6). |
| Workflow | A sequence of steps by which a user or a component completes one task. Workflows that change the system are specified as state machines (KOS-SEC-04). |

## 3. User-interface terms

Interface text of kulea OS components uses the following terms with the following meanings. A term in the right-hand column is not used in interface text.

| Term in the interface | Meaning | Not used |
|---|---|---|
| Sign in, sign out | Start and end a session | Log in, log out, logon |
| Restart | Shut down and start again | Reboot |
| Shut down | Power off the computer | Halt |
| Suspend | Enter the low-power state | Sleep, standby |
| Hibernate | Save the session to disk and power off | Suspend to disk |
| Lock | Hide the session until the password is entered | — |
| Password | The secret of an account | Passcode |
| Passphrase | The secret of disk encryption or of a backup | Password (for these purposes) |
| Administrator, standard | The two account roles | Root, superuser, wheel, admin |
| Update | Install base patches, updates of the system databases, package updates, and firmware updates | Upgrade (for this purpose) |
| Upgrade | Move to the next kulea OS release series | Update (for this purpose) |
| Install, remove | Add and delete an application | Uninstall |
| Application | A program with a graphical interface that a user starts | App, package (for this purpose) |
| Wi-Fi network | A wireless network identified by its name | SSID, access point |
| Join, forget | Connect to a Wi-Fi network and store it, and delete the stored network | Associate |
| Firewall | The packet filter of the system | pf (as a label) |
| Remote login | The secure shell service | sshd (as a label) |
| Disk encryption | Encryption of the installed system's storage | FDE, softraid |
| Back up, backup | To copy user data to a backup destination, and the result | Sync |
| Restore | To copy data from a backup to the computer | Recover (for this purpose) |
| Erase | Destroy all data on a disk | Format, wipe |
| Eject | Prepare removable storage for removal | Unmount |
| Firmware | Code that a device needs in order to operate | Driver (for this purpose) |

The name of the underlying OpenBSD mechanism is given in the detail view of each tool, as FR-DOC-002 requires.

## 4. Identifier prefixes

| Prefix | Meaning | Defined in |
|---|---|---|
| `KOS-<GROUP>-NN` | Document | KOS-REF-03, section 2 |
| `ADR-NNNN` | Architecture Decision Record | KOS-PMG-02 |
| `FR-`, `NFR-`, `HW-`, `AX-`, `LN-` | Requirements | KOS-REF-03, section 5 |
| `UC-NN` | Use case | KOS-FND-03 |
| `O-N`, `NG-N` | Objective, non-goal | KOS-FND-02 |
| `SC-N`, `DLV-N` | Success criterion, deliverable | KOS-FND-01 |
| `DP-N`, `PC-N`, `RC-N` | Design principle, platform constraint, project constraint | KOS-FND-04 |
| `AR-N` | Architecture rule | KOS-ARC-01, section 4 |
| `TC-N`, `CR-N` | Toolchain constraint, coding rule for Rust | KOS-ARC-03, sections 3.4 and 3.5 |
| `KC-NN` | kulea OS component | KOS-ARC-01, section 6 |
| `DA-NN` | Destructive or protection-reducing action | KOS-ARC-01, section 7 |
| `DEV-NN` | Entry of the deviation register | KOS-ARC-02, section 6 |
| `UI-NN` | Entry of the upstream interface inventory | KOS-ARC-02, section 7 |
| `OP-NN` | Operation of the Privileged Helper | KOS-SEC-03, section 4 |
| `TB-N` | Trust boundary | KOS-SEC-03, section 3 |
| `T-NN` | Threat | KOS-SEC-01, section 5 |
| `AST-N`, `ADV-N`, `AS-N` | Asset, adversary, assumption of the threat model | KOS-SEC-01, sections 2 and 3 |
| `SCN-NN` | Security control | KOS-SEC-02 |
| `WF-NN` | Workflow specified as a state machine | KOS-SEC-04, section 5 |
| `AL0` to `AL5` | Assurance level | KOS-SEC-04, section 4 |
| `AT-<AREA>-NN` | Acceptance test | KOS-REQ-05 |
| `E-<NAME>` | Test environment | KOS-REQ-05, section 3.1 |
| `Q-<AREA>` | Hardware qualification item | KOS-OPS-03 |
| `RRC-NN` | Release readiness criterion | KOS-PMG-05 |
| `RSK-NN` | Risk | KOS-PMG-03 |
| `DEP-NN` | External dependency | KOS-PMG-03 |
| `M0` to `M9`, `G0` to `G3` | Milestone, decision gate | KOS-PMG-01, section 5, and KOS-PMG-02, section 5.2 |
| `VT-NNN` | Validation task | KOS-PMG-04 |
| `BL-NNN` | Backlog item | KOS-PMG-04 |
| `S-NAME` | Source register entry | KOS-REF-02 |
