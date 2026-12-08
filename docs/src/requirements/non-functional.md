# Non-Functional Requirements

| Field | Value |
|---|---|
| Document ID | KOS-REQ-02 |
| Version | 1.0.0 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-08 |

## 1. Purpose and structure

This document specifies the qualities that kulea OS has, independent of any single workflow. Each requirement is a record with the fields defined in [KOS-REF-03](../reference/conventions.md), section 5. Functional requirements are in [KOS-REQ-01](functional.md). Hardware, accessibility, and localization requirements are in [KOS-REQ-03](hardware.md) and [KOS-REQ-04](accessibility-localization.md).

| Area | Subject | Section |
|---|---|---|
| NFR-SEC | Security | 2 |
| NFR-PRV | Privacy | 3 |
| NFR-REL | Reliability and recoverability | 4 |
| NFR-PRF | Performance and resources | 5 |
| NFR-USA | Usability | 6 |
| NFR-CMP | Compatibility with OpenBSD | 7 |
| NFR-MNT | Maintainability | 8 |
| NFR-LIC | Licensing | 9 |

In this document, "kulea OS component" means a program, script, or configuration file authored by the project and listed in the component inventory ([KOS-ARC-01](../architecture/system.md), section 6). "Default configuration" means the state of a system installed by the Installer with every default accepted.

Verification codes: T test, R randomized testing, D demonstration, I inspection, A analysis, M model checking, B bounded verification, P proof.

## 2. Security (NFR-SEC)

A security requirement states a property of the product. It does not state that the system is secure. The threats that each requirement addresses, and the limits of each control, are described in [KOS-SEC-01](../security/threat-model.md) and [KOS-SEC-02](../security/security-architecture.md).

### NFR-SEC-001 No network service offered by default

- **Statement:** In the default configuration, an installed system MUST NOT run a process that accepts TCP connections or unsolicited UDP datagrams on an address other than a loopback address.
- **Priority:** P1
- **Rationale:** A desktop computer that offers no service to other hosts presents no service to attack from the network (objective O-3). The baseline release enables `sshd(8)` unless the installer is told otherwise, and its mail daemon listens on the loopback interface only ([S-SRC-INSTALL-SUB], [S-SRC-RC-CONF], [S-SRC-SMTPD-CONF]).
- **Dependencies:** ADR-0015, KOS-ARC-07
- **Acceptance criterion:** On a newly installed Tier 1 reference machine, the list of open sockets equals the socket inventory published in KOS-ARC-07, section 3. In that inventory the only listening socket is bound to loopback addresses, and every socket of address configuration and of time synchronization is listed with the input that it accepts. A scan of all TCP ports and of the UDP ports listed in the test procedure from a second host on the same network segment finds no open port.
- **Verification:** T, I

### NFR-SEC-002 Default packet filter policy

- **Statement:** The default `pf(4)` ruleset MUST block every inbound packet that does not belong to a connection initiated by the system, on every interface other than loopback, with only the exceptions for IPv6 neighbor discovery, IPv6 address configuration, and multicast listener queries that are listed in KOS-ARC-07, section 5.3.
- **Priority:** P1
- **Rationale:** The ruleset of the baseline release passes inbound traffic by default ([S-SRC-PF-CONF]). A restrictive default protects services that a user or a package enables later without intending to expose them.
- **Dependencies:** ADR-0015, NFR-CMP-001
- **Acceptance criterion:** The ruleset loaded on a newly installed system equals the ruleset published in KOS-ARC-07, section 5, and a listener started on a test port is unreachable from a second host until an administrator changes the firewall state through Settings (FR-SEC-006).
- **Verification:** T, I

### NFR-SEC-003 Remote login disabled by default

- **Statement:** `sshd(8)` MUST be disabled in the default configuration and MUST remain disabled until an administrator enables it.
- **Priority:** P1
- **Rationale:** Remote login is not required by any use case of the product and is the most commonly attacked service on a networked computer. The administrator enables it deliberately (FR-SEC-005).
- **Dependencies:** ADR-0015, FR-INS-019
- **Acceptance criterion:** On a newly installed system, `rcctl get sshd status` reports the service as disabled, no `sshd` process runs, and the state is unchanged after a routine update and after a release upgrade.
- **Verification:** T, I

### NFR-SEC-004 Verification of installed software

- **Statement:** Every file set, package, firmware file, base patch, and system database archive that a kulea OS component installs MUST be verified with `signify(1)` against a public key in the trust anchors of the system before any part of it is installed or executed, and no kulea OS component may offer an option that disables this verification. The site set of the installation media MUST be verified against the media key by the installation back end before the installation script runs.
- **Priority:** P1
- **Rationale:** Signature verification detects modification of software between its publisher and the computer. It does not establish that the signed content is free of defects, and it depends on the integrity of the trust anchors (KOS-SEC-06). On the standard installer path no kulea OS component performs the installation, and the site set is covered only by the verification of the installation image before it is written (KOS-ARC-05, section 10.3).
- **Dependencies:** ADR-0020, KOS-SEC-06
- **Acceptance criterion:** For each of these artifact classes, an artifact that has been altered by one bit, an artifact signed with a key outside the trust anchors, and an unsigned artifact are each rejected before installation, and inspection finds no interface element, option, or configuration key of a kulea OS component that bypasses verification.
- **Verification:** T, I

### NFR-SEC-005 Confinement of privileged code

- **Statement:** Code authored by the project MUST run with root privilege only in the programs and scripts that KOS-SEC-03, section 8, lists, and every process of a kulea OS component that presents a graphical interface MUST run without root privilege.
- **Priority:** P1
- **Rationale:** The amount of project-authored code that runs with full privilege determines how much code must be reviewed to the highest assurance level (DP-6). Graphical toolkits are large and are not designed to run with privilege.
- **Dependencies:** ADR-0008, KOS-SEC-03
- **Acceptance criterion:** Inspection of the installed packages and of the process table during each use-case acceptance test finds no project-authored process with effective user ID 0 other than those listed in KOS-SEC-03, section 8, and no process of a kulea OS component that is connected to the display server with effective user ID 0. The display manager of the base system is outside this criterion.
- **Verification:** T, I

### NFR-SEC-006 Self-restriction of privileged and background programs

- **Statement:** The Privileged Helper and every kulea OS component that runs without a graphical interface MUST restrict itself with `pledge(2)` and `unveil(2)` before it reads a request, a file supplied by a user, or data from the network, and every graphical kulea OS component MUST restrict its filesystem view with `unveil(2)` before it does so.
- **Priority:** P1
- **Rationale:** `pledge(2)` and `unveil(2)` are restrictions that a program applies to itself. They limit what a defect in the program can reach. They do not constrain a program that does not call them, and they are not a substitute for correct code ([S-MAN-PLEDGE], [S-MAN-UNVEIL]).
- **Dependencies:** ADR-0006, ADR-0007, KOS-SEC-02
- **Acceptance criterion:** For each component, the promises and unveiled paths in the source equal those recorded in its specification, a regression test confirms that an operation outside the recorded set terminates or fails the process, and the component completes its acceptance tests under these restrictions.
- **Verification:** T, I

### NFR-SEC-007 Handling of secrets

- **Statement:** A kulea OS component MUST NOT write a password, passphrase, or network key to a log, a command-line argument, an environment variable, a temporary file, or any persistent storage other than the destination that the baseline release defines for that secret.
- **Priority:** P1
- **Rationale:** Command lines and environment variables are visible to other processes, and logs and temporary files outlive the operation that needed the secret. The baseline release accepts passphrases on standard input (`bioctl(8)`) and stores wireless keys in a file readable only by root ([S-SRC-BIOCTL], [S-MAN-HOSTNAME-IF]).
- **Dependencies:** ADR-0008, ADR-0012, KOS-SEC-02
- **Acceptance criterion:** After each acceptance test that handles a secret, a search of all logs, of the process accounting and trace output recorded during the test, and of every filesystem and swap area on the test disk finds the test secret only in the destinations listed for it in KOS-SEC-02, section 6. The exposures that tools of the baseline release cause by themselves are listed in that section, among them the wireless key that `netstart(8)` passes to `ifconfig(8)` as an argument, and are excepted by name.
- **Verification:** T, I

### NFR-SEC-008 Scope of disk encryption

- **Statement:** When disk encryption is selected, every partition that the Installer creates on the target disk, other than the partition that the boot firmware must read, MUST be located inside the `softraid(4)` CRYPTO volume, and swap encryption MUST remain enabled in every configuration.
- **Priority:** P1
- **Rationale:** Disk encryption protects stored data when the computer is powered off and in the hands of another person. It does not protect a running or suspended system, and it does not detect modification of the unencrypted boot partition (KOS-SEC-01).
- **Dependencies:** ADR-0013, FR-INS-008
- **Acceptance criterion:** On a system installed with encryption selected, the disklabel of the physical disk contains only the boot partition and the RAID partition, the installed filesystems and the swap area are on the CRYPTO volume, and `sysctl vm.swapencrypt.enable` returns 1.
- **Verification:** T, I

### NFR-SEC-009 Screen lock on suspend and on idle

- **Statement:** A graphical session MUST lock before the system suspends or hibernates and after an idle period that defaults to 10 minutes and is adjustable by the user from 1 minute to 60 minutes, and unlocking MUST require the password of the session user.
- **Priority:** P1
- **Rationale:** A locked session protects an unattended computer against casual access. Turning the idle lock off is a change that reduces protection and follows FR-SEC-007.
- **Dependencies:** ADR-0009, FR-DSK-002, FR-SEC-003
- **Acceptance criterion:** On every Tier 1 reference machine, the session is locked on resume after suspend by lid close, by the session menu, by the power button, and by `zzz(8)`, the screen shows no session content before the password is entered, and the session locks after the configured idle period at the default, minimum, and maximum settings.
- **Verification:** T

### NFR-SEC-010 Platform protections preserved

- **Statement:** The default configuration and kulea OS components MUST NOT disable or weaken a protection that the baseline release enables by default, including the `nodev` and `nosuid` mount options, the scope of `wxallowed`, the security level, kernel and library relinking, swap encryption, the default value of `hw.blockcpu`, and the `pledge(2)` and `unveil(2)` configuration that packaged applications ship.
- **Priority:** P1
- **Rationale:** The protections of the baseline release are part of the reason for building on it (DP-1). A convenience setting that removes one of them changes the security properties of the product without being visible to the user.
- **Dependencies:** ADR-0001, ADR-0013, KOS-ARC-02
- **Acceptance criterion:** The protection inventory test compares the mount options, the system control values, the boot-time relinking state, and the unveil files of the default browser on a newly installed system with the values of a reference installation of the baseline release, and reports no difference other than entries in the deviation register.
- **Verification:** T, I

### NFR-SEC-011 Authentication for administrative operations

- **Statement:** Every operation of class C (KOS-SEC-03, section 4) MUST require an authentication of the requesting administrator through BSD Authentication for that request alone. Every operation of class B MUST require such an authentication for the request, or an authentication of the same administrator in the same session that is at most 5 minutes old. The default configuration MUST NOT contain a rule that lets an interactive user execute arbitrary commands as root without authentication.
- **Priority:** P1
- **Rationale:** Administrative changes are attributable to an authenticated administrator, and software running in a user session cannot change the system by itself. The period for class B operations limits repeated password entry during one administrative task. Its residual risk is stated in the threat model (KOS-SEC-01, T-08).
- **Dependencies:** ADR-0008, ADR-0028, KOS-SEC-03
- **Acceptance criterion:** Each class B and class C operation requested without authentication, with a wrong password, and by an account that is not an administrator is refused and logged. A class B request is refused without a new authentication when the last authentication is more than 5 minutes old, belongs to an earlier session, or precedes a suspend. A class C request is refused without its own authentication at every time. Inspection of `doas.conf(5)` and of every authorization rule installed by default finds no rule that grants the execution of arbitrary commands as root without authentication.
- **Verification:** T, I

### NFR-SEC-012 Validation at the privilege boundary

- **Statement:** The Privileged Helper MUST accept only requests that conform to its published request grammar, MUST reject every other input before it performs any privileged action, and MUST NOT pass any part of a request to a command interpreter.
- **Priority:** P1
- **Rationale:** The request interface of the Privileged Helper is the boundary between unprivileged session software and root. Every value that crosses it is treated as supplied by an adversary (KOS-SEC-03).
- **Dependencies:** ADR-0008, KOS-SEC-03, KOS-SEC-04
- **Acceptance criterion:** The request parser passes its property-based tests and its fuzzing campaign with no accepted non-conforming input and no abnormal termination, the bounded verification harness for the parser reports no failing assertion within its stated bounds, and source inspection finds no invocation of `sh`, `ksh`, or `system(3)` with request data.
- **Verification:** T, R, B, I

### NFR-SEC-013 Protection of signing keys

- **Statement:** A private key that signs kulea OS release media or kulea packages MUST be generated and stored on equipment that has no network connection, MUST be used for one kulea OS release series only, and the public key of the next release series MUST be distributed in the preceding release.
- **Priority:** P1
- **Rationale:** Every installed system trusts these keys for software installation. `pkg_add(1)` accepts a package signed by any package key present in the trust anchor directory, so a kulea key carries the same authority on an installed system as the OpenBSD package key ([S-SRC-PKG-ADD]).
- **Dependencies:** ADR-0020, KOS-SEC-06
- **Acceptance criterion:** The key ceremony record of each release series shows generation and use on offline equipment under the two-person procedure of KOS-SEC-06, the keys of two consecutive release series differ, and the trust anchors installed by release N contain the public keys of release N and release N+1.
- **Verification:** I, A

### NFR-SEC-014 Vulnerability handling

- **Statement:** The project MUST publish a contact for reporting vulnerabilities and MUST publish an advisory for every vulnerability corrected in a kulea OS component, stating the affected releases, the corrected version, and the action required of the user.
- **Priority:** P1
- **Rationale:** Users and administrators act on advisories. Vulnerabilities in the baseline release and in packaged software are handled by their own projects, and the product delivers their corrections (KOS-OPS-05).
- **Dependencies:** KOS-OPS-05
- **Acceptance criterion:** The contact is published on the project site and in the user guide, and for each security correction in the change history of a release an advisory with the required content exists.
- **Verification:** I

### NFR-SEC-015 Memory-safe implementation and control of unsafe code

- **Statement:** kulea OS components MUST be implemented in the languages permitted by ADR-0006, and every Rust `unsafe` block MUST be located in a module listed in the unsafe-code inventory of its component and MUST carry a written justification of the conditions under which it is sound.
- **Priority:** P1
- **Rationale:** Safe Rust excludes classes of memory errors in the code that is written in it. It does not cover `unsafe` blocks, foreign code, or logic errors, and on OpenBSD these properties rest on a compiler target that the Rust project classifies as Tier 3 ([S-RUST-PLATFORM]).
- **Dependencies:** ADR-0006, KOS-ARC-03
- **Acceptance criterion:** The build denies `unsafe` code in every crate not listed in the inventory, and inspection finds a justification comment on every `unsafe` block in the listed modules.
- **Verification:** T, I

### NFR-SEC-016 Private home directories

- **Statement:** A home directory created by a kulea OS component MUST be created with mode 0700.
- **Priority:** P1
- **Rationale:** Accounts on a shared computer do not read each other's files by default. The installer of the baseline release creates the first home directory with the default file creation mask ([S-SRC-INSTALL-SUB]).
- **Dependencies:** ADR-0028, FR-ACC-001
- **Acceptance criterion:** The home directory of the account created during installation and of an account created through Settings each have mode 0700 and are owned by the account.
- **Verification:** T

### NFR-SEC-017 Signed installation images and published verification procedure

- **Statement:** Every installation image MUST be published together with a `signify(1)` signature made with the media key of its release series and with its SHA-256 checksum, and the download page and the user guide MUST describe how to verify the image, on OpenBSD and on at least one other operating system, before it is written to a storage device.
- **Priority:** P1
- **Rationale:** The official installation images of the baseline release carry no signature for the file sets they contain, and an image is verified as a whole before use (PC-7). The computer on which an image is downloaded usually does not run OpenBSD.
- **Dependencies:** ADR-0020, NFR-SEC-013, KOS-SEC-06
- **Acceptance criterion:** For the release candidate, a person who did not take part in the release verifies the published image by following the published instructions on OpenBSD and on one other operating system, an image altered by one byte fails the verification on both, and the record is part of the release readiness record.
- **Verification:** T, I

## 3. Privacy (NFR-PRV)

### NFR-PRV-001 No collection of usage data

- **Statement:** A kulea OS component MUST NOT transmit usage data, diagnostic data, or hardware information to any host unless the user initiates the transmission of that data.
- **Priority:** P1
- **Rationale:** The product is used without the project learning anything about the installation (DP-12, NG-12).
- **Dependencies:** ADR-0027
- **Acceptance criterion:** A capture of all traffic of a newly installed, idle system over 24 hours, and of each use-case acceptance test, contains only the connections listed under NFR-PRV-002 and connections that the test operator initiated.
- **Verification:** T, I

### NFR-PRV-002 Documented network connections

- **Statement:** Every network connection that a system in the default configuration opens without a user action MUST be listed in the user guide with its destination, its purpose, the data it carries, and the setting that controls it.
- **Priority:** P1
- **Rationale:** A person can decide what their computer communicates only when the communication is documented. The list includes connections made by components of the baseline release, such as time synchronization ([S-SRC-NTPD-CONF]).
- **Dependencies:** ADR-0027, ADR-0032, KOS-ARC-07
- **Acceptance criterion:** The destinations observed in the 24-hour capture of NFR-PRV-001 equal the documented list.
- **Verification:** T, I

### NFR-PRV-003 Capture disabled by default

- **Statement:** Audio recording and video recording MUST be disabled in the default configuration and MUST be enabled only by an administrator action (FR-SEC-004).
- **Priority:** P1
- **Rationale:** The baseline release disables capture through the `kern.audio.record` and `kern.video.record` system controls (PC-12). The product keeps the default and makes the control visible.
- **Dependencies:** ADR-0016, FR-SEC-004
- **Acceptance criterion:** On a newly installed system both controls return 0, a recording application receives silence and no video frames, and after an administrator enables a control through Settings the corresponding capture works and the state is shown in the Security overview.
- **Verification:** T

### NFR-PRV-004 Hardware reports stay local and are reviewable

- **Statement:** The Hardware Report MUST be written only to local storage chosen by the user, MUST exclude passwords, keys, wireless network names and credentials, and file contents from user home directories, and MUST replace serial numbers, hardware addresses, the host name, and account names with placeholders unless the user chooses to include them.
- **Priority:** P1
- **Rationale:** A report that a person attaches to a public problem report does not disclose identifying data without their decision (FR-TRB-002).
- **Dependencies:** FR-TRB-001, FR-TRB-002
- **Acceptance criterion:** A report generated on a test system seeded with known identifiers and secrets contains none of them in the default mode, and contains exactly the identifier classes that the operator selected in the review step.
- **Verification:** T, R

### NFR-PRV-005 No installation identifier

- **Statement:** A kulea OS component MUST NOT create or transmit an identifier that is unique to the installation or to the user.
- **Priority:** P1
- **Rationale:** Update checks and downloads are indistinguishable between installations except by the network address that any connection reveals.
- **Dependencies:** ADR-0027, ADR-0032
- **Acceptance criterion:** Source inspection finds no generated or stored identifier in any component, and the requests captured during update checks from two separately installed systems differ only in fields determined by time, network address, and installed package versions.
- **Verification:** T, I

### NFR-PRV-006 Name resolution follows the connected network

- **Statement:** The default configuration MUST use the name servers supplied by the connected network or entered by the user and MUST NOT direct name resolution to a resolver selected by the project.
- **Priority:** P1
- **Rationale:** The choice of a resolver discloses browsing activity to its operator. The baseline release takes name servers from address configuration through `resolvd(8)` ([S-MAN-RESOLVD]).
- **Dependencies:** ADR-0014
- **Acceptance criterion:** On a test network that supplies a name server by DHCP, every name query of a newly installed system is sent to that server, and `resolv.conf(5)` contains no other name server.
- **Verification:** T, I

## 4. Reliability and recoverability (NFR-REL)

### NFR-REL-001 Defined outcome of interruption

- **Statement:** Each workflow listed in KOS-SEC-04, section 5, MUST, when interrupted at any step by loss of power, leave the system either in the state that preceded the workflow or in a state from which the documented recovery procedure of that workflow reaches a consistent state without loss of user data outside the stated target of the workflow.
- **Priority:** P1
- **Rationale:** Installation, updates, upgrades, backups, and passphrase changes modify state that the system needs in order to start (DP-8). The fast file system of the baseline release has no journal and treats the `softdep` mount option as having no effect, so recovery relies on the order of operations and on `fsck(8)` ([S-MAN-MOUNT], [S-SRC-KERNCONF]).
- **Dependencies:** ADR-0018, KOS-SEC-04, KOS-SEC-05
- **Acceptance criterion:** For each workflow, a model-checking record shows that the recovery invariant holds in every reachable state of the workflow model for its stated configuration, and a fault-injection test that removes power from a virtual machine at each step boundary of the implemented workflow ends, after the documented recovery procedure, in a system that starts and passes the consistency check of the workflow.
- **Verification:** M, T

### NFR-REL-002 Atomic configuration changes

- **Statement:** A kulea OS component that changes a system configuration file MUST validate the new content, write it to a new file on the same filesystem, synchronize it to storage, and replace the previous file by `rename(2)`, and MUST restore the previous content when the new configuration cannot be activated.
- **Priority:** P1
- **Rationale:** A partially written or invalid configuration file can prevent networking, sign-in, or startup. Replacement by rename leaves either the old file or the new file.
- **Dependencies:** ADR-0017, KOS-ARC-08
- **Acceptance criterion:** For each configuration file listed in KOS-ARC-08, section 4, a test that interrupts the write at each step finds either the old or the new content and never a partial file, and a test that supplies content rejected by the consuming program finds the previous content restored and the previous configuration active.
- **Verification:** T, R

### NFR-REL-003 Startup independent of kulea OS services

- **Statement:** An installed system MUST start to the graphical sign-in screen and MUST allow a user to sign in and start a session when every daemon authored by the project is disabled or fails to start.
- **Priority:** P1
- **Rationale:** A defect in a project-authored component does not prevent use of the computer or access to the user's data (DP-7).
- **Dependencies:** ADR-0001, KOS-ARC-01
- **Acceptance criterion:** With each project-authored daemon disabled in turn, and with all of them disabled, the system reaches the sign-in screen, a user signs in, and the desktop, the file manager, and the default browser start.
- **Verification:** T

### NFR-REL-004 Idempotent steps

- **Statement:** Each step executed by the Setup Assistant, the Update Manager, and the installation scripts of kulea packages MUST produce the same resulting state when it is executed again after it completed or after it was interrupted.
- **Priority:** P1
- **Rationale:** Recovery from an interruption repeats steps. A step that cannot be repeated safely turns an interruption into a failure.
- **Dependencies:** NFR-REL-001
- **Acceptance criterion:** For each step, a test that executes the step twice, and a test that interrupts and then repeats it, end in a state equal to the state after one uninterrupted execution.
- **Verification:** T, R

### NFR-REL-005 Space check before writing

- **Statement:** A kulea OS component MUST compute the free space that an operation requires on each affected filesystem and MUST NOT start the operation when the required space is not available.
- **Priority:** P1
- **Rationale:** The storage layout uses separate filesystems of fixed size (KOS-ARC-05). An operation that fills a filesystem part-way through leaves a state that is harder to recover than a refusal. `sysupgrade(8)` itself refuses to run when `/usr` is more than 90 % full ([S-SRC-SYSUPGRADE]).
- **Dependencies:** ADR-0013, FR-UPD-009
- **Acceptance criterion:** For package installation, routine update, release upgrade, and backup, a test on filesystems with less free space than the computed requirement shows that the operation is refused before any change, with a message that names the filesystem and the missing amount.
- **Verification:** T

### NFR-REL-006 Success reported only after checking

- **Statement:** A kulea OS component MUST report an operation as successful only after it has read back the resulting system state and found it equal to the intended state.
- **Priority:** P1
- **Rationale:** The exit status of a tool does not always describe the resulting state of the system. A false report of success delays recovery (DP-8).
- **Dependencies:** ADR-0017
- **Acceptance criterion:** For each operation in the operation catalog of KOS-SEC-03, section 4, the specification names the state that is read back, and a test in which the underlying tool is replaced by a stub that exits successfully without making the change results in a reported failure.
- **Verification:** T, I

### NFR-REL-007 Content of error messages

- **Statement:** Every error that a kulea OS component presents MUST state what failed, what state the system is in, and what the user can do next, and MUST give the location of the detailed log.
- **Priority:** P1
- **Rationale:** A person can act on an error only when the message describes the situation and the next step (DP-4).
- **Dependencies:** FR-INS-016, FR-UPD-006
- **Acceptance criterion:** Every entry of the error catalog of each component contains the four elements, every error raised during fault-injection testing maps to an entry of the catalog, and no error is presented as an untranslated internal message.
- **Verification:** T, I

### NFR-REL-008 Standard logging

- **Statement:** kulea OS components MUST record their operations through `syslog(3)` under a documented program name and MUST NOT require a kulea OS tool to read the records.
- **Priority:** P1
- **Rationale:** Logs remain readable with the standard tools of the baseline release, from a text console, and after a kulea OS component is removed (DP-7).
- **Dependencies:** ADR-0017, FR-SEC-008
- **Acceptance criterion:** Each privileged operation performed during the acceptance tests produces a record in the system log files under the documented program name, readable with `less(1)` from a text console.
- **Verification:** T, I

## 5. Performance and resources (NFR-PRF)

The values in this section are budgets that bound the design. They are not measurements. Measured values are recorded per release in the release readiness record ([KOS-PMG-05](../project/release-readiness.md)).

### NFR-PRF-001 Minimum system resources

- **Statement:** Each release MUST publish the minimum disk size and the minimum memory size with which the release installs and meets the requirements of this section, both values MUST be established by measurement on that release, and they MUST NOT exceed 32 GB of disk and 4 GB of memory.
- **Priority:** P1
- **Rationale:** The Installer refuses or warns on the basis of these values (FR-INS-022), so they are measured, not estimated. The upper bounds keep the product usable on computers of modest capacity.
- **Dependencies:** ADR-0013, FR-INS-022, KOS-ARC-05
- **Acceptance criterion:** The release readiness record contains the measurement procedure and results, an installation on a virtual machine configured with exactly the published minimums completes, and the use-case acceptance tests pass on that machine.
- **Verification:** T

### NFR-PRF-002 Measured performance indicators

- **Statement:** For every release and every Tier 1 reference machine, the project MUST measure and record the performance indicators defined in KOS-OPS-04, section 6: time from boot loader to sign-in screen, time from sign-in to usable desktop, memory in use after sign-in, duration of installation, duration of an update check, and processor time used by an idle session over one hour.
- **Priority:** P1
- **Rationale:** Performance is managed against recorded measurements. No performance statement about the product is published without one (DP-10).
- **Dependencies:** KOS-OPS-04
- **Acceptance criterion:** The release readiness record contains each indicator for each Tier 1 reference machine, with the measurement procedure and the number of runs.
- **Verification:** T

### NFR-PRF-003 Size of installation media

- **Statement:** The installation image MUST NOT exceed 7,000 MiB and MUST contain everything required to install the baseline release, the default desktop profile, and the default application set without network access.
- **Priority:** P1
- **Rationale:** The image fits on a storage device sold as 8 GB and supports installation without a network (FR-INS-011).
- **Dependencies:** ADR-0012, ADR-0030
- **Acceptance criterion:** The size of the published image is at or below the limit, and the offline installation test passes with that image.
- **Verification:** T, I

### NFR-PRF-004 Performance budgets

- **Statement:** A general release MUST meet the budget approved for each performance indicator of NFR-PRF-002 on every Tier 1 reference machine, and the budgets MUST be approved by the project owner before the first general release on the basis of the measurements of the development previews.
- **Priority:** P1
- **Rationale:** A budget that is set from measurement is achievable and detects regression. A budget set without measurement is arbitrary.
- **Dependencies:** NFR-PRF-002, KOS-PMG-05
- **Acceptance criterion:** The release readiness record shows each measured indicator at or within its approved budget, or a waiver approved by the project owner.
- **Verification:** T

### NFR-PRF-005 Background activity of kulea OS components

- **Statement:** A kulea OS component that runs without a user action MUST be driven by events or by a schedule and MUST NOT poll with a period shorter than 60 seconds.
- **Priority:** P1
- **Rationale:** Background activity consumes battery charge and delays processor idle states. The baseline release reports changes of network state through the routing socket, which a program reads without polling ([S-MAN-ROUTE4]).
- **Dependencies:** KOS-ARC-01
- **Acceptance criterion:** A system-call trace of each background component over one idle hour shows no periodic wake-up with a period under 60 seconds.
- **Verification:** T, I

## 6. Usability (NFR-USA)

### NFR-USA-001 Graphical completion of use cases

- **Statement:** The main flow of each use case UC-01 to UC-11 MUST be completable on every Tier 1 reference machine through graphical workflows without the user entering a command.
- **Priority:** P1
- **Rationale:** Objective O-1.
- **Dependencies:** KOS-FND-03, KOS-REQ-05
- **Acceptance criterion:** The acceptance test groups AT-INS to AT-TRB are executed on each Tier 1 reference machine by an operator who uses no terminal, and all pass. The cases that verify a function which is specified for a terminal or a text console are excepted: AT-APP-06 (FR-APP-006) and AT-TRB-04 (FR-TRB-004).
- **Verification:** T, D

### NFR-USA-002 Interface text names the object and the consequence

- **Statement:** The text of every control in a kulea OS component that changes system state MUST name the object that is changed and the consequence of the change, using the terms of the user-interface term list in KOS-REF-01.
- **Priority:** P1
- **Rationale:** DP-4. A label such as "Apply" or "OK" on a state-changing control does not tell the user what will happen.
- **Dependencies:** KOS-REF-01
- **Acceptance criterion:** A review of every state-changing control against the term list finds no generic label and no term that is used with two meanings.
- **Verification:** I

### NFR-USA-003 Distinct confirmation of destructive actions

- **Statement:** An action that erases data, reduces protection, or cannot be undone MUST require a confirmation step that names the object affected and the consequence, in which the confirming control is not the default control and is not activated by the Enter key alone.
- **Priority:** P1
- **Rationale:** DP-5. Routine confirmation dialogs are answered by habit. A destructive action is distinguishable from them.
- **Dependencies:** FR-INS-005, FR-INS-006, FR-SEC-007
- **Acceptance criterion:** For each action in the destructive-action list of KOS-ARC-01, section 7, pressing Enter repeatedly from the start of the workflow does not perform the action, and the confirmation text contains the name of the affected disk, account, network, or setting.
- **Verification:** T, I

### NFR-USA-004 Independent walkthrough before release

- **Statement:** Before a general release, each use case MUST be performed on the release candidate by at least three people who did not take part in developing the workflow, and every finding that prevented completion of a main flow MUST be resolved or waived by the project owner.
- **Priority:** P1
- **Rationale:** People who built a workflow do not experience its obstacles. A small structured evaluation finds the obstacles that block completion.
- **Dependencies:** KOS-OPS-04
- **Acceptance criterion:** The release readiness record contains the walkthrough records, with the participants' relation to the project, the findings, and their resolution.
- **Verification:** D, A

### NFR-USA-005 Back and cancel until the point of change

- **Statement:** Every multi-step workflow of a kulea OS component MUST allow the user to return to the previous step and to cancel without any change to the system until the step at which changes are applied, and that step MUST be identified as such in the interface.
- **Priority:** P1
- **Rationale:** DP-4 and DP-5. A person can explore a workflow safely when the point at which changes begin is explicit.
- **Dependencies:** FR-INS-005
- **Acceptance criterion:** For each multi-step workflow, cancelling at every step before the identified step leaves the system state unchanged, as shown by comparison of the configuration files and disk contents affected by the workflow.
- **Verification:** T

### NFR-USA-006 Stated defaults

- **Statement:** Where a kulea OS workflow presents a choice for which a safe default exists, the default MUST be preselected and identified as the default.
- **Priority:** P1
- **Rationale:** DP-4. A person who has no basis for a choice proceeds with a default that the project has selected and documented.
- **Dependencies:** KOS-ARC-08
- **Acceptance criterion:** Each choice in each workflow either has a preselected, labeled default that equals the documented default or is recorded in the specification as a choice that has no safe default.
- **Verification:** I

## 7. Compatibility with OpenBSD (NFR-CMP)

### NFR-CMP-001 Unmodified base system files

- **Statement:** The files installed from the official file sets of the baseline release MUST be identical to the contents of those sets, except for files changed by mechanisms of the baseline release itself and files listed in the deviation register (KOS-ARC-02, section 6).
- **Priority:** P1
- **Rationale:** `syspatch(8)` supports only official releases (PC-1), and a system whose base files are those of OpenBSD behaves as the OpenBSD documentation describes. The baseline release itself relinks the kernel and selected libraries on the installed system, and its installer and `sysmerge(8)` write configuration files, so those files are compared by class and not by checksum ([S-OB-INNOVATIONS], [S-SRC-RC]).
- **Dependencies:** ADR-0001, KOS-ARC-02
- **Acceptance criterion:** The base conformance test compares every file of a newly installed system that originates from the file sets with the contents of the official sets and reports no difference outside the relinked files, the files written by the installer of the baseline release, and the entries of the deviation register.
- **Verification:** T

### NFR-CMP-002 Base patches apply

- **Statement:** `syspatch(8)` MUST install and revert every base patch that OpenBSD publishes for the baseline release on an installed kulea OS system without error.
- **Priority:** P1
- **Rationale:** Base system security corrections reach users through the mechanism of the baseline release (objective O-2).
- **Dependencies:** ADR-0001, NFR-CMP-001
- **Acceptance criterion:** For each erratum published for the baseline release, the automated test installs the patch on a kulea OS virtual machine, verifies the installed patch list, reverts the patch, and reports success, within the period defined in KOS-OPS-05.
- **Verification:** T

### NFR-CMP-003 Release upgrade with the upstream mechanism

- **Statement:** An installed kulea OS system MUST be upgradable to the next OpenBSD release by the unmodified `sysupgrade(8)` of the baseline release with official file sets.
- **Priority:** P1
- **Rationale:** PC-2. The upgrade path of the product is the upgrade path that OpenBSD tests and documents.
- **Dependencies:** ADR-0001, ADR-0002, FR-UPD-011
- **Acceptance criterion:** The upgrade rehearsal upgrades a kulea OS installation of the previous baseline, with and without disk encryption, to the new baseline by `sysupgrade(8)`, and the upgraded system passes the use-case acceptance tests.
- **Verification:** T

### NFR-CMP-004 Official packages unmodified and not shadowed

- **Statement:** kulea OS MUST install official packages as OpenBSD publishes them, and a kulea package MUST NOT have the name of an official package or install a file at a path that an official package installs.
- **Priority:** P1
- **Rationale:** Package updates from OpenBSD replace official packages cleanly only when the installed packages are the official ones and no other package owns their files (NG-4).
- **Dependencies:** ADR-0004, ADR-0005, ADR-0021
- **Acceptance criterion:** The package conformance test verifies the signature of every installed official package against the OpenBSD package key and finds no kulea package name or packing-list path that occurs in the package index of the baseline release.
- **Verification:** T, I

### NFR-CMP-005 Separable distribution layer

- **Statement:** Files installed by kulea packages MUST reside in the locations assigned to the project in KOS-ARC-08, section 3, and removing every kulea package MUST leave a system that starts, signs users in, and is administered as an OpenBSD installation with the same official packages.
- **Priority:** P1
- **Rationale:** The distribution layer is an addition to an OpenBSD system and is removable (DP-7). A person who stops using kulea OS components keeps a working system and their data.
- **Dependencies:** ADR-0001, ADR-0017, ADR-0021
- **Acceptance criterion:** After removal of all kulea packages from a test installation, the system starts to a sign-in screen, a user signs in to a desktop session, `syspatch(8)` and `pkg_add(1)` operate, and no file outside the assigned locations and the deviation register differs from its state before the kulea packages were installed.
- **Verification:** T

### NFR-CMP-006 Standard administration preserved

- **Statement:** A change made with the tools and configuration files that the baseline release documents MUST be shown by kulea OS tools when they next read the system state, and a kulea OS component MUST NOT overwrite such a change without an action by the user.
- **Priority:** P1
- **Rationale:** DP-7. The OpenBSD documentation remains valid on a kulea OS system, and an administrator who edits a file is not surprised by a tool that reverts it.
- **Dependencies:** ADR-0017, KOS-ARC-08
- **Acceptance criterion:** For each configuration item managed through Settings, a change made with the standard tool or by editing the file is displayed by Settings after it is reopened, and remains in effect after a restart, a routine update, and a release upgrade.
- **Verification:** T

## 8. Maintainability (NFR-MNT)

### NFR-MNT-001 Bounded component inventory

- **Statement:** Every kulea OS component MUST be listed in the component inventory (KOS-ARC-01, section 6) with its purpose, its specification, its assurance level, and its privilege, and a component that is not listed MUST NOT be included in a release.
- **Priority:** P1
- **Rationale:** DP-2, DP-3, and objective O-7. The inventory is the measure of what the project maintains.
- **Dependencies:** KOS-ARC-01
- **Acceptance criterion:** The set of files installed by kulea packages and present on the installation media, other than official OpenBSD content, maps completely to entries of the inventory.
- **Verification:** I, T

### NFR-MNT-002 Baseline conformance suite

- **Statement:** For every baseline release, the project MUST execute the baseline conformance suite, which re-verifies each platform constraint of KOS-FND-04, section 3, and each upstream interface listed in KOS-ARC-02, section 7, and MUST resolve every failure before a kulea OS release on that baseline.
- **Priority:** P1
- **Rationale:** The product depends on interfaces of the baseline release that are not all stable interfaces, such as the questions of the installer. A change in a new release is detected by test before it reaches users (DP-13).
- **Dependencies:** ADR-0002, KOS-ARC-02, KOS-OPS-02
- **Acceptance criterion:** The release readiness record contains the conformance suite result for the baseline release with no unresolved failure.
- **Verification:** T

### NFR-MNT-003 Builds from the baseline toolchain without network access

- **Statement:** Every kulea OS component MUST build on the baseline release with the compilers and tools of the base system and of the official packages of that release, with no network access during the build.
- **Priority:** P1
- **Rationale:** Deliverables are built with the toolchain that OpenBSD ships for the release, which provides the stable Rust channel only ([S-PORTS-RUST]). A build that fetches from the network is neither repeatable nor reviewable.
- **Dependencies:** ADR-0006, ADR-0019, ADR-0021
- **Acceptance criterion:** The release build runs to completion in the build environment of KOS-OPS-01 with outbound network access blocked, using only vendored dependencies whose checksums are recorded.
- **Verification:** T

### NFR-MNT-004 Dependency control

- **Statement:** Every third-party library that is compiled into a kulea OS component MUST be recorded with its version, license, and checksum, MUST be admitted through the dependency review of KOS-SEC-06, section 6, and MUST be available as a package of the baseline release or as a vendored source archive.
- **Priority:** P1
- **Rationale:** Each dependency is code that the project ships and is responsible for updating. The dependency set is kept small and known (DP-3).
- **Dependencies:** ADR-0006, ADR-0007, KOS-SEC-06
- **Acceptance criterion:** The dependency list generated from the lock files of a release equals the reviewed list, and the build fails when a dependency is absent from the reviewed list.
- **Verification:** T, I

### NFR-MNT-005 Static checks

- **Statement:** kulea OS source code MUST pass the formatter, the compiler with warnings treated as errors, and the lint configuration defined in KOS-ARC-03, section 6, in the continuous integration pipeline before it is merged.
- **Priority:** P1
- **Rationale:** Uniform, warning-free code is cheaper to review and maintain.
- **Dependencies:** ADR-0006, KOS-ARC-03, KOS-OPS-02
- **Acceptance criterion:** The pipeline record of every merged change shows the three checks passing.
- **Verification:** T

### NFR-MNT-006 Specification and implementation change together

- **Statement:** A change to a specified behavior or interface of a kulea OS component MUST update the specification and the tests derived from it in the same change.
- **Priority:** P1
- **Rationale:** DP-9. A specification that lags the implementation cannot be used to derive tests or to review a design.
- **Dependencies:** KOS-OPS-04
- **Acceptance criterion:** Review of the change history of a release finds no change of specified behavior without a corresponding specification change.
- **Verification:** I

### NFR-MNT-007 Requirement traceability

- **Statement:** Every requirement of priority P1 MUST be traced to at least one verification item in KOS-REQ-05, and every verification item MUST be executed for a general release.
- **Priority:** P1
- **Rationale:** A requirement without a verification item is not known to be met.
- **Dependencies:** KOS-REQ-05, KOS-PMG-05
- **Acceptance criterion:** The traceability check reports no P1 requirement without a verification item, and the release readiness record contains a result for every item.
- **Verification:** I, T

### NFR-MNT-008 Reproducible package builds

- **Statement:** Building a kulea package twice from the same source revision in the documented build environment SHOULD produce packages with identical contents.
- **Priority:** P2
- **Rationale:** A reproducible build allows a second party to confirm that a published package corresponds to its source. The conditions under which the packaging tools of the baseline release produce identical output are established by validation before this requirement is scheduled.
- **Dependencies:** ADR-0019, ADR-0021, KOS-SEC-06
- **Acceptance criterion:** Two builds on separately installed build hosts produce packages whose packing lists and file checksums are equal.
- **Verification:** T

## 9. Licensing (NFR-LIC)

### NFR-LIC-001 License of project-authored work

- **Statement:** Every source file authored by the project MUST be licensed under the Apache License 2.0 and MUST carry an SPDX license identifier, except contributions prepared for an upstream project, which carry the license that the upstream project requires.
- **Priority:** P1
- **Rationale:** RC-4 and PC-17.
- **Dependencies:** ADR-0022, KOS-OPS-06
- **Acceptance criterion:** The automated license check finds an SPDX identifier in every source file of every project repository.
- **Verification:** T, I

### NFR-LIC-002 Inventory of redistributed software

- **Statement:** Each release MUST include an inventory of every package and file set on the installation media, with name, version, license, and origin.
- **Priority:** P1
- **Rationale:** The project is the redistributor of everything on its media and knows what it redistributes.
- **Dependencies:** ADR-0022, KOS-OPS-06
- **Acceptance criterion:** The inventory published with the release lists every package and file set found on the image, and the automated comparison of image contents and inventory reports no difference.
- **Verification:** T, I

### NFR-LIC-003 Redistributable firmware only

- **Statement:** Installation media MUST contain only firmware files whose license permits redistribution by the project, as recorded in the firmware license review of the release.
- **Priority:** P1
- **Rationale:** Most firmware ports in the OpenBSD ports tree carry no statement that permits redistribution by third parties ([S-PORTS-FIRMWARE]). Firmware that is not redistributable is fetched from OpenBSD's firmware server by `fw_update(8)` on the installed system (PC-9).
- **Dependencies:** ADR-0022, FR-INS-014
- **Acceptance criterion:** Every firmware file on the image has an entry in the firmware license review with the license text and the conclusion that redistribution is permitted.
- **Verification:** I, A

### NFR-LIC-004 Notices preserved

- **Statement:** The license texts and notices of redistributed software MUST be present on the installation media and in the installed system as their packages provide them, and the notices required for software compiled into kulea OS components MUST be installed with those components.
- **Priority:** P1
- **Rationale:** Attribution and notice conditions of the licenses involved.
- **Dependencies:** ADR-0022
- **Acceptance criterion:** Inspection of a release finds the notice file of each kulea OS component, generated from its reviewed dependency list, and finds no license file removed from an official package.
- **Verification:** I

### NFR-LIC-005 Source availability

- **Statement:** For every binary on kulea OS media that is distributed under a license requiring that source code be made available, the project MUST make the corresponding source available in the manner and for the period that the license requires.
- **Priority:** P1
- **Rationale:** The project redistributes binary packages built by OpenBSD from sources under copyleft licenses. The obligation falls on each redistributor.
- **Dependencies:** ADR-0022, KOS-OPS-06
- **Acceptance criterion:** For each release, the source archive of every such package version on the media is retained and retrievable through the published procedure, as shown by a retrieval test on a sample defined in KOS-OPS-06.
- **Verification:** I, T

### NFR-LIC-006 Names and marks of other projects

- **Statement:** kulea OS media, interfaces, and publications MUST use the names of other projects only to identify their software and MUST NOT use their logos or artwork except under a license or permission recorded in KOS-OPS-06.
- **Priority:** P1
- **Rationale:** The product does not suggest affiliation with or endorsement by another project (KOS-FND-01, section 7).
- **Dependencies:** ADR-0022
- **Acceptance criterion:** Inspection of the media, the default desktop configuration, and the project site finds each third-party logo or artwork covered by a recorded license or permission.
- **Verification:** I, A

### NFR-LIC-007 License compatibility of dependencies

- **Statement:** Third-party code compiled into a kulea OS component MUST be under a license on the approved list of KOS-OPS-06, section 4.
- **Priority:** P1
- **Rationale:** The license of each component remains the Apache License 2.0 with compatible notices.
- **Dependencies:** ADR-0022, NFR-MNT-004
- **Acceptance criterion:** The automated license check of the lock files of a release reports only licenses on the approved list.
- **Verification:** T, I

## 10. Summary

| Area | P1 | P2 | P3 | Total |
|---|---|---|---|---|
| NFR-SEC | 17 | 0 | 0 | 17 |
| NFR-PRV | 6 | 0 | 0 | 6 |
| NFR-REL | 8 | 0 | 0 | 8 |
| NFR-PRF | 5 | 0 | 0 | 5 |
| NFR-USA | 6 | 0 | 0 | 6 |
| NFR-CMP | 6 | 0 | 0 | 6 |
| NFR-MNT | 7 | 1 | 0 | 8 |
| NFR-LIC | 7 | 0 | 0 | 7 |
| Total | 62 | 1 | 0 | 63 |

<!-- source-links -->
[S-MAN-HOSTNAME-IF]: ../reference/sources.md#s-man-hostname-if
[S-MAN-MOUNT]: ../reference/sources.md#s-man-mount
[S-MAN-PLEDGE]: ../reference/sources.md#s-man-pledge
[S-MAN-RESOLVD]: ../reference/sources.md#s-man-resolvd
[S-MAN-ROUTE4]: ../reference/sources.md#s-man-route4
[S-MAN-UNVEIL]: ../reference/sources.md#s-man-unveil
[S-OB-INNOVATIONS]: ../reference/sources.md#s-ob-innovations
[S-PORTS-FIRMWARE]: ../reference/sources.md#s-ports-firmware
[S-PORTS-RUST]: ../reference/sources.md#s-ports-rust
[S-RUST-PLATFORM]: ../reference/sources.md#s-rust-platform
[S-SRC-BIOCTL]: ../reference/sources.md#s-src-bioctl
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERNCONF]: ../reference/sources.md#s-src-kernconf
[S-SRC-NTPD-CONF]: ../reference/sources.md#s-src-ntpd-conf
[S-SRC-PF-CONF]: ../reference/sources.md#s-src-pf-conf
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-SRC-SMTPD-CONF]: ../reference/sources.md#s-src-smtpd-conf
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
