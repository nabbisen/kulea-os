# Package Management and Updates

| Field | Value |
|---|---|
| Document ID | KOS-ARC-06 |
| Version | 1.0.7 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-30 |

## 1. Purpose

This document specifies layer L5 of the architecture ([KOS-ARC-01](system.md), section 3): the sources from which software reaches an installed kulea OS system, the verification applied to each kind of artifact, the routine update workflow (WF-05), the release upgrade workflow (WF-06), the kulea package repository, the release descriptor (KC-16), the policy for security-critical application updates, and the installation and removal of packages.

It serves the requirements FR-SWM-001 to FR-SWM-007 and FR-UPD-001 to FR-UPD-019 ([KOS-REQ-01](../requirements/functional.md)), and NFR-SEC-004, NFR-CMP-002 to NFR-CMP-004, NFR-REL-001, NFR-REL-004, and NFR-REL-005 ([KOS-REQ-02](../requirements/non-functional.md)).

The design follows ADR-0004, which is Accepted, and the recommendations of ADR-0005, ADR-0020, ADR-0021, and ADR-0032, which are Proposed ([KOS-PMG-02](../project/decisions.md)). It is a specified design and has no implementation ([KOS-REF-03](../reference/conventions.md), section 6).

Statements about OpenBSD tools are taken from their manual pages and from their sources in a development tree that is later than the 8.0 release. VT-039 checked them against the release, and [KOS-REF-02](../reference/sources.md) states the result for each source. Where a validation task has observed a tool in a guest of the test rig, the text names the record of the task, and the statement holds for the runs of that record. Where the design depends on run-time behavior of a tool that is not observed yet, the section names the validation task that establishes it ([KOS-PMG-04](../project/backlog.md)).

## 2. Sources of software

### 2.1 Source table

An installed system receives software from the sources in the following table and from no other source (FR-SWM-005, [ADR-0004](../adr/0004-package-sources-and-application-updates.md), [ADR-0005](../adr/0005-kulea-package-repository-scope.md)). `NN` is the number of the baseline release without the dot, for example `80` for OpenBSD 8.0. The key names of the project are specified in [KOS-SEC-06](../security/supply-chain.md), section 3.

| Source | Publisher | Installed or read by | Location | Signing key |
|---|---|---|---|---|
| File sets of the base system | OpenBSD | Installation script, `sysupgrade(8)` | `<mirror>/<release>/<architecture>/` | `openbsd-NN-base` |
| Base patches | OpenBSD | `syspatch(8)` | `<mirror>/syspatch/<release>/<architecture>/` | `openbsd-NN-syspatch` |
| System databases: the root certificate file and the time zone data | OpenBSD | `dbupdate(8)` | `https://ftp.openbsd.org/pub/OpenBSD/dbupdates/` | `openbsd-NN-base` |
| Official packages: release packages and updated stable packages | OpenBSD | `pkg_add(1)` | `<mirror>/<release>/packages/<architecture>/` and `<mirror>/<release>/packages-stable/<architecture>/` | `openbsd-NN-pkg` |
| Firmware that is not part of the file sets | OpenBSD | `fw_update(8)` | `http://firmware.openbsd.org/firmware/<release>/` | `openbsd-NN-fw` |
| kulea packages | The project | `pkg_add(1)` | kulea package repository (section 6) | `kulea-NN-pkg` |
| Release descriptor | The project | Privileged Helper, in a process without root privilege | kulea package repository (section 7) | `kulea-NN-media` |

The locations and keys of the OpenBSD sources are those that the tools contain ([S-SRC-SYSPATCH], [S-SRC-SYSUPGRADE], [S-SRC-DBUPDATE], [S-MAN-PKG-ADD], [S-SRC-FW-UPDATE], [S-OB-80]).

`<mirror>` is the URL in `/etc/installurl`. The installation script writes this file, with `https://cdn.openbsd.org/pub/OpenBSD` as its content when no other mirror was used during installation ([S-SRC-INSTALL-SUB], [S-MAN-INSTALLURL]). `syspatch(8)`, `sysupgrade(8)`, and `pkg_add(1)` read it. `fw_update(8)` and `dbupdate(8)` use the fixed hosts shown in the table. Operation OP-18 changes the mirror to another entry of the mirror list that OpenBSD publishes (FR-SWM-007).

### 2.2 What OpenBSD maintains

The design rests on the following published facts.

1. Fixes for the base system are issued for the two most recent releases. Binary patches for `syspatch(8)` are provided for amd64, arm64, and i386 ([S-OB-FAQ-SYSMGMT], [S-OB-80-ERRATA]). For OpenBSD 8.0, 31 errata were published between 2026-10-20 and 2026-12-03 ([S-OB-80-ERRATA]).
2. Security fixes for packaged software are, in the words of the OpenBSD FAQ, "normally only backported to the most recent release", and updated binary packages are "available on amd64 and i386" ([S-OB-FAQ-SYSMGMT]). The mirror carries a `packages-stable` directory for amd64 and i386 only, for 8.0 and for 7.9 ([S-MIR-STABLE-80], [S-MIR-STABLE-79]). The 7.9 directory was last changed on 2026-10-21, the day after the 8.0 release ([S-MIR-STABLE-79]).
3. On 2026-12-04 the 8.0 `packages-stable` directory for amd64 held 386 packages, not counting debug packages ([S-MIR-STABLE-80]). The table shows the applications that matter most for a desktop.

   | Application | 8.0 release package | Updated stable package on 2026-12-04 |
   |---|---|---|
   | Firefox | 157.0p0 | 161.0.1 |
   | Firefox ESR | 153.4.0 | 153.8.0 |
   | Chromium | 154.0.8037.92 | 156.0.8078.73 |
   | Thunderbird | 153.4.0 | 153.8.0 |
   | CUPS | 2.4.19p0 | 2.4.20 |
   | LibreOffice | 26.8.0.3v0 | None published |

   Sources: [S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80].
4. `pkg_add(1)` searches the `packages-stable` directory before the release directory without any configuration, and tolerates its absence ([S-MAN-PKG-ADD], [S-SRC-PKG-PATH]).
5. OpenBSD states that packages "are not as thoroughly audited as the main OpenBSD source tree", and describes the signature of a package as a basic assurance that the package was not altered in transit ([S-MAN-PACKAGES7]).
6. The `quirks` package is always updated by `pkg_add(1)`, which displays its signature date. It contains a list of older packages that have security issues, and `pkg_add(1)` warns when such a package is installed and cannot be updated. OpenBSD describes this as the protection against a partial mirror with outdated packages ([S-MAN-PACKAGES7]).
7. `dbupdate(8)` entered OpenBSD 8.0 through erratum 005 of 2026-10-23. It updates `/etc/ssl/cert.pem` and `/usr/share/zoneinfo`, which OpenBSD describes as unsuitable for distribution through `syspatch(8)`, `fw_update(8)`, or `sysmerge(8)`. It is written to be run regularly from `cron(8)`, and no scheduled job of the base system in the examined tree runs it ([S-OB-80-ERRATA], [S-MAN-DBUPDATE], [S-SRC-DBUPDATE]).

### 2.3 Consequences

1. amd64 is the only architecture of interest to the project that receives every OpenBSD source of the table. On arm64, packaged applications receive no updates between OpenBSD releases. This is the reason why arm64 is limited to Tier 3 ([KOS-REQ-03](../requirements/hardware.md), ADR-0003).
2. Updates of packaged applications for a release series end when the next OpenBSD release is published. The release alignment objective ([KOS-OPS-01](../operations/build-release.md), section 3) and the end-of-maintenance notice (section 5.8) follow from this fact.
3. The tools derive the release and the architecture from the running kernel ([S-SRC-SYSPATCH], [S-SRC-FW-UPDATE], [S-SRC-PKG-ADD]). The kernel of a kulea OS system is the unmodified OpenBSD kernel, and the kulea OS version is written neither into the kernel nor into a file that these tools read ([ADR-0026](../adr/0026-versioning-and-release-identification.md)).
4. FR-UPD-001 and NFR-SEC-004 name the system databases of fact 7 as a category and an artifact class of their own. The design treats their update as part of the base system step (section 4.4).

## 3. Trust and verification per artifact class

### 3.1 Verification table

Every artifact is verified by an OpenBSD tool before any part of it is installed or used (NFR-SEC-004). The table states what each tool does.

| Artifact | Verified by | Key | Verification | Retrieved as |
|---|---|---|---|---|
| File sets at installation | Installation script | `openbsd-NN-base` | The checksum list `SHA256.sig` is verified with `signify(1)`. Each set is compared with the list before it is extracted ([S-SRC-INSTALL-SUB]). | See [KOS-ARC-05](install-boot-storage.md) |
| File sets at upgrade | `sysupgrade(8)` | `openbsd-NN-base` of the target release | The key name in `SHA256.sig` must match the pattern `openbsd-NN-base.pub`. The list is verified with `signify(1)`, and each downloaded set is compared with it. The upgrade environment then installs the sets from the local directory without a second signature check ([S-SRC-SYSUPGRADE]). | `_syspatch` |
| Base patch | `syspatch(8)` | `openbsd-NN-syspatch`, named explicitly | `SHA256.sig` is verified with `signify(1)`. Each patch archive is compared with the list before extraction ([S-SRC-SYSPATCH]). | `_syspatch` |
| System databases | `dbupdate(8)` | `openbsd-NN-base`, named explicitly | The signed checksum list and the archive are verified with `signify(1)` before extraction ([S-SRC-DBUPDATE]). | Root |
| Package | `pkg_add(1)` | Any key file `/etc/signify/*-pkg.pub` | The signature embedded in the package is verified with `signify(1)` before the package is decompressed and unpacked. Unsigned packages are rejected by default ([S-MAN-PKG-ADD], [S-SRC-PKG-ADD]). | `_pkgfetch` |
| Firmware | `fw_update(8)` | `openbsd-NN-fw`, named explicitly | `SHA256.sig` is verified with `signify(1)`. Each firmware file is compared with the list. The transport is plain HTTP ([S-SRC-FW-UPDATE]). | `_file` |
| Release descriptor | `signify(1)`, started by the descriptor process of the Privileged Helper | `kulea-NN-media`, named explicitly | The signature is verified before the content is parsed (section 7). | `_kuleahelper` |

### 3.2 Rules

1. No kulea OS component implements signature verification, and none reads the content of a package, patch, file set, or firmware file. The release descriptor is the only signed artifact that a kulea OS component reads, and its signature is verified by `signify(1)`.
2. The Privileged Helper starts every tool with an environment that it constructs. The environment contains no variable of the session, and of the variables that the package tools read it contains only the package path of section 6.3. The helper never sets `TRUSTED_PKG_PATH`, never passes `-D unsigned` to `pkg_add(1)`, never passes `-f` to `sysupgrade(8)`, and never answers a verification question of a tool. The request grammar of the helper has no field that maps to one of these options (FR-SWM-004, [KOS-SEC-03](../security/privilege-trust.md), section 4.3).
3. `pkg_add(1)` accepts a package that is signed by any package key in `/etc/signify`, for every repository and for every package name. It has no setting that binds a key to a repository. Its manual page describes a definition `-D SIGNER` that lists the trusted signers, and no code of the examined tree reads that definition ([S-SRC-PKG-ADD], [S-SRC-SIGNIFY], [S-SRC-PKG-PATH]). The design therefore does not rely on a restriction of signers inside `pkg_add(1)`. VT-009 confirmed both on the baseline release: a package under an official name that was signed with another package key of the directory was accepted, and `-D SIGNER` restricted nothing (record of VT-009, rows S-3 and S-4).
4. Because of rule 3, the kulea package key has the same authority on an installed system as the OpenBSD package key. The controls are the protection of the key (KOS-SEC-06, sections 3 and 4), the order of the package path, the scoping of names (section 6.3), and the signer check of rule 5.
5. After every package operation, the helper reads the signer that `pkg_add(1)` recorded for every installed package, and compares it with the key expected for the package name: the package key of the installed kulea OS series for names that begin with `kulea-`, and `openbsd-NN-pkg` for every other name. The package key of the series is `kulea-NN-pkg`, or the key that replaced it in a compromise response (KOS-SEC-06, section 9), and the default configuration package records which key it is. `pkg_add(1)` records the signing key as the `@signer` annotation of the installed packing list ([S-MAN-PKG-CREATE], [S-MAN-PKG-INFO]). A mismatch is reported as a failed verification in the result and in the log of the helper. This check detects a package that was signed with an unexpected key. It does not prevent its installation. It reads every installed package, and not only those that the request names, because a dependency can replace a package that the request did not name (section 6.3). VT-009 read the signers of the 237 packages of a guest in 0.0 seconds as the rig measures (row S-4).
6. An operation is reported as successful only after the helper has read back the resulting state (NFR-REL-006). The item results of sections 4 and 5 are computed from the state of the system before and after each step, and not from the output of the tool. The output of each tool is kept for diagnosis. In VT-009, `pkg_add(1)` ended with status 0 when a name was not found, when the listing of a repository could not be retrieved, and when the account of a package could not be created, and a failed installation left a dependency installed (record of VT-009, rows R-5, R-6, A-2, and R-4). The read-back therefore includes the accounts and groups that the installed kulea packages declare. VT-010 adds two cases from a local directory: a run without the package `quirks` ended with status 0 and without a message, and a package with changed content ended the run without naming the packages that were not installed (record of VT-010, rows I-2 and I-3).

## 4. Routine update workflow

### 4.1 Overview

A routine update installs base patches, system database updates, package updates, and firmware updates within one baseline release. The workflow is WF-05. Its state machine and invariants are specified in [KOS-SEC-04](../security/formal-methods.md), section 6. The Update Manager (KC-04) presents the workflow, the Session Agent (KC-09) triggers the scheduled check, and the Privileged Helper (KC-08) runs the tools as operations OP-01 and OP-10 of its catalog ([KOS-SEC-03](../security/privilege-trust.md), section 4.3).

```text
Idle --check (OP-01)--> Checked --administrator approves (OP-10)--> Installing
Installing: step 1 base system, step 2 official packages,
            step 3 kulea packages, step 4 firmware
Installing --every step read back--> Reported --> Idle
Installing --consistency check fails--> Repair needed (section 10)
```

### 4.2 Check

The check is operation OP-01, a class A operation. It installs nothing. One of its steps writes to the system: `dbupdate -n` creates the directory `/var/dbupdate` and a file in it. The other steps change no path (record of VT-007, rows B-1 and M-2).

The rows B-2 to B-4 of VT-007, on which the statements of sections 4.2 to 4.5 about a run of `dbupdate(8)` rest, ran against a stand-in for its host inside the guest. They do not show the certificate chain, the server, or the name resolution of `ftp.openbsd.org` (record of VT-007, section 3.3).

1. **Trigger.** The Session Agent requests a scheduled check at the start of a session and every 24 hours afterward, when a default route exists and the last completed check is older than 24 hours ([KOS-ARC-04](desktop.md), section 7). The Update Manager requests a check when the user asks for one, and the Setup Assistant requests one at first sign-in (FR-FBS-004). The request states whether the check is scheduled or requested by the user.
2. **Record of the last check.** The helper stores the result and the time of the last completed check in its state directory, for the whole system. It limits the rate of the operation, and within the limit it answers from the stored result (KOS-SEC-03, section 4.2). The stored result is not system state: installed patches, packages, and firmware are always read from the system (AR-3).
3. **Switch.** The scheduled check is switched on by default. Settings contains a system-wide switch for it (FR-UPD-002). Switching it off is operation OP-39, a class C operation with the effect statement and confirmation of FR-SEC-007. Switching it on again is operation OP-23. While the switch is off, the Session Agent requests no check and the helper refuses a scheduled request, so that the system opens no connection to the update sources by itself. A check that the user requests in the Update Manager remains available.
4. **Sequence.** The helper runs the check modes of the tools in a fixed sequence and collects their results.

   | Order | Category | Command | Notes |
   |---|---|---|---|
   | 1 | Base patches | `syspatch -c` | Lists the patches that are not installed. The option is documented as suitable for `cron(8)` and requires root ([S-MAN-SYSPATCH], [S-SRC-SYSPATCH]). |
   | 2 | System databases | `dbupdate -n` | Run when the tool is present. Reports what a run would install ([S-MAN-DBUPDATE]). The tool takes its source from its own text and from no setting. It ends with status 0 also when it could not retrieve its list. The helper therefore takes the result from the output, which has one line for an update, one for no change, and one for a failed retrieval (record of VT-007, rows B-1 to B-3). |
   | 3 | Official packages | `pkg_add -u -s -I -x`, for the installed packages whose names do not begin with `kulea-` (section 6.3) | `pkg_add(1)` documents two dry-run modes, `-n` and `-s`. Both print the same list of candidates. For the same updates, `-s` received 24.0 million bytes in VT-007 and `-n` 217.3 million, the complete packages (row K-1). |
   | 4 | kulea packages | `pkg_add -u` in the same dry-run mode, for the installed packages whose names begin with `kulea-` | Package path of section 6.3. |
   | 5 | Firmware | `fw_update -n` | Reports the steps that a run would take ([S-MAN-FW-UPDATE]). |
   | 6 | Release descriptor | Retrieval and verification by the descriptor process (section 7.3) | Supplies the upgrade offer and the maintenance status. |

   The helper does not take the exit status of a tool for the result of its step (record of VT-007, section 2.1). `syspatch -c` ends with 0 with and without missing patches. With updates available, the dry run of `pkg_add(1)` ends with 1 and reports packages as not installable that the installation then installs without an error (row K-1). The check does not report a package as not installable on the word of the dry run alone. How it presents such packages is specified with the helper.

5. **Result.** The result is the list of available items. A category whose source was not reached, or whose tool failed, is part of the result as not checked, and the Update Manager does not state for it that no update is available. Each item has its category, its identifier or package name, the installed and the available version where the category has versions, and a description (FR-UPD-003). The description of a package is its one-line comment. The identifier of a base patch comes from `syspatch -c`, which reports identifiers only. The description of a base patch is taken from the signed patch file that OpenBSD publishes for the erratum ([S-OB-80-ERRATA]). VT-007 shows that each identifier leads to one file `IDENTIFIER.patch.sig` in the patch directory of the release on the mirror, which verifies with the base key of the release, and whose text before "Apply by" is the description (row P-5). The result also carries the signature date that `pkg_add(1)` displays for the `quirks` package, as the age of the package data in use, the warnings of `pkg_add(1)` about packages with security issues that cannot be updated (section 2.2, fact 6), and the values of the accepted release descriptor.
6. **Notification.** When the result contains at least one item, the Session Agent shows the status item for available updates. In the session of an administrator it also raises a notification when the result differs from the result that was last announced in that session. In the session of a standard account the status item states that an administrator installs updates (FR-UPD-005).

The scheduled check runs only while a user is signed in, because the Session Agent triggers it. A system at the sign-in screen performs no check. The next sign-in starts one.

### 4.3 What the check transmits

The tools retrieve files with `ftp(1)` of the base system, whose requests carry the User-Agent "OpenBSD ftp" ([S-SRC-FTP]). The descriptor process of the helper retrieves the release descriptor with the same program. No request contains an identifier of the installation or of the user (NFR-PRV-005). The requests of a kulea OS system to the OpenBSD hosts are those that the same tools issue on any OpenBSD installation.

| Destination | Transport | Requested | Visible to the server |
|---|---|---|---|
| Mirror of `/etc/installurl` | HTTPS for the default mirror | The signed patch list, a part of each patch archive that is not installed, the signed patch file of each such patch, the package directory listings, the `quirks` package, and the beginning of the archive of each installed package that `packages-stable` holds, also when no newer version exists. With updates available the requests name further installed packages (record of VT-007, section 6.5) | Network address, time, release, architecture, the patches concerned, and the names of the installed packages that `packages-stable` holds, at every check |
| `firmware.openbsd.org` | HTTP | The signed firmware list, when a device of the computer asks for firmware. Without such a device `fw_update -n` sends no request (record of VT-007, row F-1) | Network address, time, and release. The request is readable on the network path. |
| `ftp.openbsd.org` | HTTPS | The signed list of the system databases, and the archive when the list has changed. While an update is available and not installed, every check retrieves the archive again (record of VT-007, row B-2) | Network address, time, and release |
| kulea package repository | HTTPS | The directory listing, data of kulea packages for which a newer version exists, and the release descriptor | Network address, time, release, architecture, and the kulea packages concerned |

These connections are entries of the documented connection list of NFR-PRV-002. Their completeness is established by VT-026.

VT-007 measured one complete check of the four tools of OpenBSD, in a guest with 237 installed packages and from a copy of the sources over HTTP (record of VT-007, section 6.5). With no update available it received 6.6 to 6.8 million bytes in 3.0 to 3.1 seconds. With one base patch and 19 package updates available it received 24.3 to 25.3 million bytes in 6.4 to 6.6 seconds. Nearly all of it is the package step. The step of `dbupdate(8)` was measured apart and added. The figures hold for that number of packages. Name resolution, TLS, and the mirror add to them, and the kulea packages and the release descriptor are not in them.

### 4.4 Installation

Installation is operation OP-10, a class B operation that an administrator approves (FR-UPD-005). The request has no parameter, and the operation installs every available item (KOS-SEC-03, section 4.3). Items cannot be selected individually: base patches are cumulative and `syspatch(8)` installs all missing patches ([S-MAN-SYSPATCH]), and an update of one package with `pkg_add(1)` also updates the packages on which it depends ([S-MAN-PKG-ADD]).

Before the first step the helper records the operation in its journal (section 10.1). The helper performs one operation at a time (KOS-SEC-03, section 5.9).

The steps run in the following fixed order. The order follows the dependencies of the layers: the base system first, the official packages second, the kulea packages, which depend on official packages, third, and the firmware, which is independent of the others, last.

| Step | Category | Command | Preconditions checked by the helper | Read-back |
|---|---|---|---|---|
| 1a Base patches | Base patches | `syspatch` | No kernel relink is running. `syspatch(8)` refuses to apply patches while the relink that follows every system start is running ([S-SRC-SYSPATCH], [S-SRC-REORDER-KERNEL]). The helper waits for the relink for a bounded time and otherwise marks the step as deferred. | `syspatch -c` lists no patch. `syspatch -l` lists the installed patches. |
| 1b System databases | Base patches (section 2.3) | `dbupdate` | The tool is present. | `dbupdate -n` prints that the databases have not changed. Its line for a failed retrieval is not this result. |
| 2 Official packages | Official packages | `pkg_add -u -I -x`, without interaction and without progress meter, for the installed packages whose names do not begin with `kulea-` | The package path contains the official repositories only. The request names the packages, because an update of all installed packages ends with an error for the installed kulea packages (section 6.3). | The installed packages are compared with the candidates of the check, and the dry run lists no candidate. Signer check of section 3.2, rule 5. |
| 3 kulea packages | kulea packages | `pkg_add -u` in the same manner, for the installed packages whose names begin with `kulea-` | The package path is the one of section 6.3. | As for step 2. |
| 4 Firmware | Firmware | `fw_update` | None. | `fw_update -n` reports no step. |

Notes on the steps:

1. `syspatch(8)` checks the free space and the write access of each affected filesystem before it installs a patch, keeps a rollback archive of the replaced files under `/var/syspatch`, and reverts a patch whose installation fails ([S-SRC-SYSPATCH]). `pkg_add(1)` reports a filesystem that is read-only or not large enough before it installs a package ([S-SRC-PKG-VSTAT]). These checks of the tools implement NFR-REL-005 for the routine update. VT-007 shows both refusals. After the refusal of `syspatch(8)` an empty directory of the first patch remains under `/var/syspatch` (rows P-3 and P-4).
2. `syspatch(8)` ends with exit status 2 when no additional patch was installed, and also when it has updated itself and must be run again ([S-MAN-SYSPATCH], [S-SRC-SYSPATCH]). The helper decides between the two cases by the read-back, and runs the tool a second time when patches are still listed. In VT-007 one run installed all 35 patches of the examined state and a second run ended with 2; no patch among them updates `syspatch(8)` itself (row P-2).
3. A package update replaces a configuration file that the package installed as a sample only when the installed file is unchanged. A file that the administrator changed is kept ([S-MAN-PKG-CREATE], [S-SRC-PKG-SAMPLE]). VT-007 shows both: the unchanged file is replaced without a message, and the output names the changed one (row K-4).
4. Each step can be repeated after its completion, and after a failure of its tool, with the same resulting state, because each tool installs only what is missing (NFR-REL-004; record of VT-007, first part). After a loss of power this holds where the tool had replaced nothing yet (rows XK-1 and XF-1), and where `sync(8)` had followed the tool (row XK-8). At the other points that VT-007 examined in the package steps and in the firmware step it does not hold: a new run did not bring the state of a run that was not interrupted (section 10.5).
5. No step takes the exit status of its tool for its result. The read-back decides (record of VT-007, section 2.1). `syspatch(8)` ends with 1 for every failure, whether a part of the patches was installed or none. `dbupdate(8)` ends with 0 when it could not retrieve its list. `pkg_add -u` ends with 0 and prints nothing about it when the source lacks one of the updated packages and the installed version still serves the packages that need it; the other packages are updated. `fw_update(8)` ends with 0 when a firmware package is changed or missing, and says so in its output.
6. `dbupdate(8)` installs the zone files before the certificates. With a full root filesystem it installed the first and not the second, ended with 1, and left a temporary file in `/etc/ssl`. A later run installed both (record of VT-007, row B-3). After an update, `/etc/ssl/cert.pem` and the zone files differ from the file sets of the release in mode or group as well as in content (row B-2). A verification of an installed system takes this into account.
7. When the tool of a step has ended, the helper runs `sync(8)` before the read-back and before it reports a result. A tool ends before the files that it wrote are on the disk: a loss of power within one second after `pkg_add -u` had ended with status 0 left about 2840 of 2962 replaced files with content that was neither the old nor the new one, and the same loss after `sync(8)` left every package installed (record of VT-007, rows XK-5 and XK-8). Sixty seconds after the end the files were on the disk without it (row XK-9). The same loss after `fw_update(8)` left a damaged entry (row XF-3); `sync(8)` after that tool was not run in a row. VT-007 did not examine whether `sync(8)` returns only when the data are on the disk.

VT-007 established the use of the tools without interaction, their exit statuses, and their behavior under each failure, with each tool run as a daemon runs it, without a terminal. The table of outcomes is in section 2.1 of its record. Its second part removed the power during the package steps and the firmware step; section 10.5 has the results.

### 4.5 Result and restart indication

After the last step the Update Manager shows, for each item of the approved list, whether it is installed (FR-UPD-006). The further indications are derived from the system each time they are displayed, so that they remain correct after a restart of the Update Manager. The helper returns them with the result of OP-10. They need no privilege, and the Update Manager computes them again through the platform library when it is opened (KOS-SEC-03, section 4.4).

1. **Restart required.** A restart is indicated when a base patch or a firmware package was installed after the system was started. The patch directories under `/var/syspatch` that hold a rollback archive and the firmware entries of the package database are compared with the start time of the system. A patch directory without a rollback archive is not an installed patch: a run that failed left one (record of VT-007, row P-4). Of a firmware package the entry of the package database carries the time of the installation, and the installed files do not (row F-5). The indication ends with the next start. A patch that replaces kernel objects causes `syspatch(8)` to relink the kernel, and the new kernel is used from the next start ([S-SRC-SYSPATCH]). Patched libraries and programs of the base system are used by processes that start after the patch. The rule is coarse by intent: every base patch leads to the indication. Of the 35 patches of the examined state, 26 hold files of the kernel relink (row P-4).

   An installed update of the system databases leads to the same indication. `dbupdate(8)` names no restart, and VT-007 shows that a program which loaded the certificates before the update goes on trusting a certificate that the update removed (row B-4). From which state of the system the indication is derived in this case is not yet established.
2. **Applications to restart.** For each package that the run updated, the names of the files that the package installs are compared with the command names of the running processes of the session, and the installed packages that depend on the updated package are included. The Update Manager names the applications found in this way and states that signing out ends all of them. VT-007 examined the comparison in one session of 41 processes (row K-5). With the packages that depend directly on an updated package it named the 32 processes that load a file of an updated package and no other, and it missed 6 of 71 pairs of process and package: libraries that a program reaches through another package. With the dependents of dependents it missed no pair and named one process that loads nothing of the updated packages. A script runs under the name of its interpreter, and its package is not found by the name. The comparison therefore includes the dependents of dependents: it can name an application that need not be restarted, and it does not find scripts.

   A daemon is not covered by this comparison. `pkg_add(1)` does not restart a running daemon of a package that it updates, and `pkg_delete(1)` neither stops one nor takes it from the list of the enabled services; with `-c` it removes the account while the process runs on (record of VT-009, rows A-3 and A-4). A daemon of the project therefore runs the old program until it is restarted. How the helper restarts a daemon of the project after an update, itself included, is not decided.
3. **History.** The helper appends the record of the run to the update history (section 10.3) and removes the journal entry.

### 4.6 Failure isolation

1. A step whose tool reports a failure, and after which the consistency check of section 10.2 passes, does not end the run. The following steps run, and the result marks the items of the failed step as not installed (FR-UPD-017).
2. A step after which the consistency check fails ends the run. The workflow enters the state Repair needed.
3. An item whose verification fails is not installed. The result names the item and the failure (FR-UPD-004). Later base patches of the same run are not installed either, because patches are installed in sequence. They remain in the list of available items. VT-007 shows this for a changed patch archive: the patches before it are installed, and `syspatch(8)` names the archive (row P-3). A changed package is not installed, and its installed version stays. `pkg_add(1)` reports it as a premature end of the archive and not as a signature that does not match, and it records a partial package (section 10.1). The helper cannot tell a changed package from a shortened one by the message (row K-3). VT-009 and VT-010 saw a second form: a test package with one changed byte was refused with "Error while reading header", and nothing of it was installed (record of VT-009, row S-2; record of VT-010, row I-3). Neither message names the signature.
4. A step that could not start, for example because the network was lost, leaves its items in the list. A later run installs them.

### 4.7 Reverting a base patch

Operation OP-38, a class C operation and destructive action DA-12, runs `syspatch -r`, which reverts the most recently installed patch from its rollback archive ([S-MAN-SYSPATCH]). The read-back is the reappearance of the patch in `syspatch -c`. The graphical control has priority P2 (FR-UPD-018). The first general release documents the command in the user guide.

### 4.8 Automatic installation

Updates are installed only after approval by an administrator. Installation without approval (FR-UPD-019) is not part of the first general release ([ADR-0032](../adr/0032-update-check-and-installation-defaults.md)).

## 5. Release upgrade workflow

### 5.1 Offer

A release upgrade moves an installed system from one baseline release to the next. The workflow is WF-06 ([KOS-SEC-04](../security/formal-methods.md), section 6), and starting it is operation OP-37, a class C operation and destructive action DA-11 ([KOS-SEC-03](../security/privilege-trust.md), section 4.3).

The Update Manager offers an upgrade when, and only when, the release descriptor that the helper has accepted names a following series (FR-UPD-008). The existence of a newer OpenBSD release on the mirror does not create an offer. The request of OP-37 carries no version and no location. The helper computes the target, the release that immediately follows the running release, by itself, and starts the upgrade only when the accepted descriptor names that release as the baseline of the following series (FR-UPD-015).

### 5.2 Prerequisites

The Update Manager shows each prerequisite with its state and its remedy. The helper evaluates the prerequisites at the start of OP-37 and refuses the request while one is unmet (FR-UPD-009).

| Prerequisite | Basis | Evaluated by |
|---|---|---|
| The accepted release descriptor names the target release as the baseline of the following series. | FR-UPD-008, FR-UPD-015 | Helper |
| A check that the helper performs at the start of OP-37 lists no available routine update. | FR-UPD-009 | Helper |
| The kulea package repository of the target release lists a version of every installed kulea package. | The completion of the upgrade needs these packages (section 5.4). | Helper, with the package tools |
| The `/usr` filesystem is less than 90 % full. | `sysupgrade(8)` refuses to run at 90 % or more ([S-SRC-SYSUPGRADE]). The upgrade guide requires a `/usr` partition of at least 1.1 GB ([S-OB-80-UPGRADE]). In VT-008 a system of OpenBSD 7.9 with every base patch and a working set of packages stood at 41 to 47 %, and at 92 % the tool refused before it made a request (rows U-1 and S-3). | Helper. `sysupgrade(8)` enforces the rule again. |
| The filesystem that holds `/home/_sysupgrade` has room for the file sets of the target release. | `sysupgrade(8)` downloads all sets to this directory ([S-MAN-SYSUPGRADE]). The sets and kernels of 8.0 for amd64 total about 0.8 GB ([S-MIR-80-AMD64]). The figure for a target release is taken from the descriptor. VT-008 measured 813,154 KiB for 8.0. A run without that room ended with an error, left a part of the sets, and staged nothing (rows S-1 and S-2). | Helper |
| The filesystem of `/usr/local` has room for the package update. | The figure is measured in the upgrade rehearsal of each release and published in the descriptor. In VT-008 the update of a working set of 250 official packages needed 600,808 KiB beside the installed set at its largest. `pkg_add(1)` checks the space for each package before it installs it ([S-SRC-PKG-VSTAT]): with less room it installed what fitted and ended with an error, and the system held packages of two releases until room was made and the step ran again (rows S-1 and S-4). A check against the measured figure alone does not prevent this state. | Helper |
| A computer with a battery is on external power. | FR-UPD-009 | Helper |
| The release notes of the target series have been offered for reading, and the backup advice has been shown. | FR-UPD-008, FR-UPD-010 | Update Manager |

The confirmation screen shows the date of the last completed backup, or states that none exists, and offers to start Backup (FR-UPD-010). It states that the computer restarts twice, that the upgrade continues on a text screen before the sign-in screen returns, and, when the disk is encrypted, that the passphrase is requested at each restart. VT-008 observed both requests, each by the boot loader; the upgrade environment asked nothing. When the second request appears, the new release is installed and the completion has not run (row E-2).

### 5.3 Steps

| Step | Actor | Action | State recorded |
|---|---|---|---|
| U1 | Helper | Authenticates an administrator, evaluates the prerequisites of section 5.2, and records the target release. | Requested |
| U2 | `sysupgrade(8)` | The helper runs `sysupgrade -n -R <target>`. The tool downloads the file sets of the target release to `/home/_sysupgrade`, verifies them (section 3.1), retrieves firmware for the new kernel, and installs the upgrade kernel as `/bsd.upgrade` without restarting ([S-MAN-SYSUPGRADE], [S-SRC-SYSUPGRADE]). | Armed |
| U3 | Helper | Appends the start of the completion script (section 5.4) to `/etc/rc.firsttime`, which `sysupgrade(8)` has written, reads back the staged upgrade, and restarts the computer. | Armed |
| U4 | Boot loader and upgrade environment | The boot loader starts `/bsd.upgrade` and removes its execute permission, so that the upgrade is attempted once ([S-SRC-STAND-BOOT]). The installation script of the target release installs the sets, schedules `sysmerge -b` and `fw_update` for the next start, and restarts ([S-SRC-INSTALL-SUB]). | Unchanged |
| U5 | Base system of the target release | At the first start, `sysmerge -b` runs before the network daemons start. `/etc/rc.firsttime` is executed once, before the package daemons and the display manager start ([S-MAN-RC], [S-SRC-RC]). | Unchanged |
| U6 | Completion script | Confirms that the running release is the target release, and updates the official packages. | Official packages done |
| U7 | Completion script | Updates the kulea packages from the repository of the target series. | kulea packages done |
| U8 | Completion script of the target series | Applies the configuration changes of the kulea OS release and determines the configuration files that were not merged (section 5.5). | Configuration done |
| U9 | Completion script of the target series | Checks the result (section 5.4) and records completion. | Complete |

The helper passes to `sysupgrade(8)`, with the option `-R`, the release that the tool also computes by itself. Without that option the tool falls back to the directory of the installed release when the list of the next release cannot be retrieved. With it, a failed retrieval ends the step with an error and no change ([S-SRC-SYSUPGRADE]).

VT-008 ran the steps from OpenBSD 7.9 to OpenBSD 8.0 in guests of the test rig, with a job of the rig in the place of the helper and a prototype of the completion script (record of VT-008). Three observations concern the steps themselves.

1. In step U2 the tool also asks for the file `INSTALL.amd64` of the target release and ends when it cannot get it. An upgrade from a mirror or from a medium needs that file there (rows U-2 and U-4).
2. With `-R` and a list that could not be retrieved, the tool ended with status 1 and staged nothing. Without `-R` it took the list of the installed release and refused it as older (row U-3).
3. In step U4 the upgrade environment takes its answers from the file `/auto_upgrade.conf`, which `sysupgrade(8)` writes, among them the answer that continues without verification. The sets are verified in step U2 and not a second time in step U4 (row U-5).

### 5.4 Completion at first start

The packages of the previous series were built for the previous release. Whether they run on the base system of the target release is not a property that OpenBSD documents, and the upgrade guide directs the administrator to update the packages after the base upgrade ([S-OB-80-UPGRADE]). The design therefore does not depend on any installed package between steps U5 and U7.

1. The completion script is a shell script of the default configuration component (KC-12). It uses programs of the base system only.
2. It runs from `/etc/rc.firsttime`, before the display manager starts, and reports its progress on the console. The start script runs `/etc/rc.firsttime` once and does not repeat a run that was interrupted ([S-SRC-RC]). The completion script therefore schedules its own next run before its first change and removes that schedule after its last step. This is invariant I11 of workflow WF-06 ([KOS-SEC-04](../security/formal-methods.md), section 6.7).
3. It waits a bounded time for a default route. Without a network it records the pending step, schedules itself for the next start, and lets the system start continue to the sign-in screen.
4. Steps U6 and U7 use the commands, package paths, and signer check of section 4.4. On the running target release, `pkg_add(1)` selects the package directories of that release by itself ([S-MAN-PKG-ADD]). The kulea packages of the target series are signed with the key of that series, whose public key the previous series already installed ([KOS-SEC-06](../security/supply-chain.md), section 3).
5. After step U7 the script starts the script of the target series, which the package update installed, for steps U8 and U9.
6. Step U9 passes when every installed package carries a signer of the target series, when the packages without a version in the target release are listed, and when the consistency check of section 10.2 passes (FR-UPD-012). OpenBSD removes and renames packages between releases, and `pkg_add(1)` applies these changes through its `quirks` package ([S-MAN-PKG-ADD]). A package that has no version in the target release remains installed and is named in the completion report.
7. The base patches of the target release are not installed by the completion script. They are offered as a routine update at the first check after sign-in (FR-UPD-011).

VT-008 ran the complete sequence on a system without and on a system with disk encryption (record of VT-008). From the state Armed it completed with no input other than the passphrase: without encryption the sign-in screen stood 161 s after the start. This is a value of the rig and no figure for a reference machine; the durations of the encrypted run are in the record (rows U-11 and E-2). What the rehearsal found:

- **Packages of the previous series on the new base system.** With the completion held back, the desktop session and a daemon of the packages of 7.9 ran on the base system of 8.0; the log of the session held warnings and was not compared with a session on 7.9 (row U-7). This is one pair of releases, and the design stays independent of it.
- **Item 2.** The script scheduled its next run before its first change and removed the schedule after its last step (row U-10). Two gaps remain. A script that fails before it schedules itself is not run again, since the start script runs `/etc/rc.firsttime` once; this is concluded from the start script and was not observed. And a first start that is interrupted loses the lines of that file behind the line of the script, among them `fw_update` and the check for base patches of the new release (row I-3). Without a network they run once and are not repeated, which is concluded from their place in the file (row I-1). Who does that work then is not decided.
- **Item 3.** The prototype waits up to 60 s at each of its two starts in one completion. Without a network it waited 60 s and recorded `pending network`, the start went on to the sign-in screen, and the next start with a network completed (row I-1). The length of the wait is not specified; it belongs to the specification of the completion script.
- **Item 4.** `pkg_add -u` replaced 245 of 250 official packages and left 5 that do not differ between the releases. With one file of the path missing, it ended with status 1 and left 108 packages at 7.9, and no message of `pkg_add(1)` said that a file could not be retrieved: its messages spoke of libraries (row U-8). An upgrade thus needs every package of the set in the package path that it reads, also those whose version does not change. A refused connection left partial installations and the state `armed` with `pending official-packages` (record of VT-008, section 2.9).
- **Item 6 cannot pass as it is written.** The installed records of 7.9 name no signer, and a package that does not differ is not replaced: after a complete update 5 of 253 packages carried no signer of the target series. A check by signer and name does not find a rebuilt package of unchanged name that was left (rows U-8 and U-10). The rule of step U9 is not decided. No package was without a version in 8.0, so that part of the item met no case. 13 official packages stayed that a new installation of the target does not have; whether they are named or removed is not decided.
- **A running service.** The test daemon ran during step U7 and kept its old program (one daemon, one run). In the start of the upgrade the package daemons start after the script, so the new program ran; where the script was run in a running system, it did not (rows U-6, U-9, and U-11; section 4.5). How such a service is restarted is not decided (matter 10).
- **Reports.** The output of `rc.sysmerge` and of `rc.firsttime`, with that of the script, is shown on the console and mailed to `root`. It arrived in the mailbox of the first account, through the file `/root/.forward` that the installer of 7.9 had written. Where the product reads it is not decided (row U-6).
- **The reason of a pending step** is not recorded by the prototype: no room, a refused connection, and a missing file gave one state (rows S-4 and U-8; record of VT-008, section 2.9).

The open points are the matters 10 and 14 of [KOS-PMG-02](../project/decisions.md), section 7.

### 5.5 Configuration merge

`sysmerge(8)` updates a configuration file of the base system automatically when the file has no local changes, and in batch mode saves the files that differ for later manual processing ([S-MAN-SYSMERGE]).

1. The deviation register ([KOS-ARC-02](openbsd-integration.md), section 6) lists the files in which a kulea OS system differs from a default OpenBSD installation, as entries DEV-01 to DEV-09. One entry replaces a file that the configuration set of the base system contains: the packet filter configuration (DEV-01, [S-SRC-ETC]). Entry DEV-09, the file `/etc/sysmerge.ignore`, names that file, so that `sysmerge(8)` leaves it out of its comparison (KOS-ARC-02, section 6.3). The other entries add files that the set does not contain, or change the account database, which `sysmerge(8)` excludes from comparison ([S-MAN-SYSMERGE]). With the exclusion in place, `sysmerge -b` reports no entry of the register as unhandled. In VT-008 the reference of the file was the same in 7.9 and in 8.0, so `/etc/pf.conf` was not pending, with the exclusion or without it. In a constructed case, in which the reference copy on the system was replaced by one with a changed `/etc/pf.conf`, the file was pending at every run without the exclusion, also after the apply script had replaced it, and was not named with it (rows M-1 and M-2).
2. In step U8 the completion script starts the apply script of the target series in its mode `update`. The apply script replaces a default of the project whose installed content is still the default of the previous series by the default of the target series, and leaves a changed file as it is ([KOS-ARC-08](configuration.md), sections 6.3 and 6.6). The packet filter ruleset of the target series reaches the system through the apply script, and not through `sysmerge(8)`. It arrives one step before step U8: the package of KC-12 starts the apply script at the end of its own update, in step U7 (KOS-ARC-08, section 6.2, item 4). VT-008 observed this, and the run of step U8 found every entry in place (row U-10).
3. The completion script then runs `sysmerge -b` again and takes the list of files that the run leaves unhandled. A repeated run reports the same files ([S-SRC-SYSMERGE]). They are files of the base system that differ from the reference of the previous release and that the upgrade could not merge. An administrator edited them, or a base patch replaced them: in VT-008 the list named `/etc/ssl/cert.pem`, which nobody had edited, because a base patch of 7.9 replaces the file and not the reference (row U-10). The list is therefore no list of files that the user changed.
4. The files of that list are recorded. The packet filter configuration is added to the record when the default of the project changed and the installed ruleset is a custom one, because `sysmerge(8)` no longer reports it (KOS-ARC-08, section 6.6). After sign-in the Update Manager shows the recorded files with the documented merge procedure, which is `sysmerge(8)` in a terminal (FR-UPD-014). In VT-008 the record of the prototype held the path of each file and nothing else, and the new version of an unmerged file lay in a directory of `/tmp` with a random name (rows M-1 and M-4). What the record keeps is not decided.

The form in which `sysmerge -b` reports unhandled files is not described in its manual page. The dependency is recorded for the upstream interface inventory (section 10.4). VT-008 recorded the form on OpenBSD 8.0: one line of plain text for each file, `===> Updating` with the path for a file that was replaced, and `----` with the path and `unhandled, re-run sysmerge to merge the new version` for one that was left (row M-1).

### 5.6 Interruption and resumption

The state of the workflow is a small file in the state directory of the helper ([KOS-ARC-08](configuration.md), section 3), replaced atomically at each transition. It records the target release and the last completed step. Everything else is read from the system: the running release, the presence and mode of `/bsd.upgrade`, and the package database.

| Interruption | State found at the next start | Continuation |
|---|---|---|
| During U2, before the restart | Requested. The installed system is unchanged. | A new request repeats U2. `sysupgrade(8)` keeps the sets that match the verified list and retrieves the others ([S-SRC-SYSUPGRADE]). In the one run of VT-008 the previous release started with nothing armed, and the second request retrieved every file again, also those that had arrived in full. No set had been on the disk for longer than about a minute when the power was removed; that their data had not reached the disk is inferred (row I-2). |
| Between U2 and the restart | Armed, and `/bsd.upgrade` is executable. | The next start performs U4. |
| During U4 | The upgrade environment did not finish. The boot loader does not start it a second time. The installed system is a mixture of two releases and must not be relied on to start. | The documented recovery procedure: start an installation kernel of the target release and repeat the upgrade of the base system, with the sets that are still in `/home/_sysupgrade`. The upgrade environment removes the upgrade kernel from the disk before it extracts the sets, so the kernel comes from one of the sources that [KOS-ARC-05](install-boot-storage.md), section 7.5, names ([S-SRC-INSTALL-SUB], UC-07). |
| U4 did not take place | Armed, the running release is the previous release, and `/bsd.upgrade` is not executable. | The completion script records the failure and changes nothing. The Update Manager reports that the upgrade did not take place and offers to start it again. In VT-008 the previous release started, and the line of `sysupgrade(8)` in `/etc/rc.firsttime` removed the retrieved sets; `/bsd.upgrade` and `/auto_upgrade.conf` stayed (row I-4). By the source a new attempt retrieves the sets again; none was made. |
| During U6, U7, or U8 | The last completed step. | The completion script continues with the next step at the next start. The Update Manager offers the same continuation after sign-in, as a request of OP-37 in its form `continue`, which the helper accepts only while the recorded state shows an incomplete upgrade (KOS-SEC-03, section 4.3). Each step is repeatable (NFR-REL-004). In VT-008, after a loss of power in step U7 the next start continued to completion without input, in one run at the most favourable point of the step; after a loss of power in step U6 it did not (below). |

The acceptance criterion of FR-UPD-013 requires that, for each defined interruption point after step U5, the upgrade completes after a restart without manual repair. **VT-008 shows that this design does not meet the criterion after a loss of power in step U6.** The power was removed while `pkg_add(1)` replaced the official packages. The next start checked the file systems and reached the sign-in screen, the completion script ran step U6 again, and `pkg_add(1)` failed on damaged package records, in each of the two starts that were observed (row I-3). That no later start completes is concluded and was not observed. It is the damage that section 10.5 describes for a routine update. No repair was tried: the recovery after an interrupted upgrade is the subject of VT-006, and what the product offers in this state is decided before gate G1 (matter 8 of [KOS-PMG-02](../project/decisions.md), section 7). The requirement is not changed.

When the graphical session of a partly upgraded system does not start, the user guide gives the command that runs the completion script from the console. VT-008 ran it so, by the first account through `doas`, on a system whose completion waited for the network, and it completed (row I-1). VT-008 removed the power at three fixed points, in the steps U2, U6, and U7 (rows I-2 and I-3); a point outside this list is not covered. The upgrade environment of step U4, a loss of power between step U2 and the restart, and the recovery belong to VT-006.

### 5.7 Skipped releases and downgrade

The upgrade proceeds by one release. A system that is two releases behind is offered the next release, and after its completion the following one (FR-UPD-015). OpenBSD supports upgrades only from one release to the release that immediately follows ([S-OB-80-UPGRADE]).

There is no downgrade path. `sysupgrade(8)` refuses sets that are older than the installed system, and its manual states that downgrading is unlikely to work ([S-SRC-SYSUPGRADE], [S-MAN-SYSUPGRADE]). A return to the previous release is a new installation followed by a restore from backup. This is the reason for the backup advice of section 5.2.

### 5.8 End of maintenance

The release descriptor carries the dates on which maintenance ends (section 7), and the helper returns the values of the accepted descriptor with the result of a check. The Update Manager shows a statement in its main view, and the Session Agent raises a notification, from the first of the following events (FR-UPD-016).

1. The descriptor states that OpenBSD has published the following release. From that date the installed release receives no further updates of packaged applications (section 2.2, fact 2). The statement says so and presents the upgrade.
2. The date of the end of maintenance of the series has passed ([KOS-OPS-05](../operations/maintenance-support.md), section 2). From that date the project publishes no kulea packages for the series.
3. The review date of the last verified descriptor has passed and no newer descriptor has been obtained. The statement says that the maintenance status of the installation is not known and names the release notes location.

Between the publication of an OpenBSD release and the publication of the upgrade path, a period bounded by the release alignment objective of 7 days, the descriptor is unchanged and the statement of event 1 does not yet appear.

## 6. kulea package repository

### 6.1 Content

The kulea package repository contains the packages that the project authors, and nothing else ([ADR-0005](../adr/0005-kulea-package-repository-scope.md)). Every package name begins with `kulea-`. Every package is built as [ADR-0021](../adr/0021-packaging-of-kulea-software.md) specifies and is signed with the package key of its release series, `kulea-NN-pkg` ([KOS-SEC-06](../security/supply-chain.md), section 3). The repository contains no rebuilt, patched, or newer version of an official package.

### 6.2 Structure and service

1. The repository has one directory for each baseline release and architecture. Each directory holds the kulea packages of that release series and the release descriptor of the series.
2. The package path entry of the repository contains the release and the architecture through the expansions that `pkg_add(1)` provides, and does not contain the sequence `%c/packages/`. `pkg_add(1)` therefore searches one directory for it and adds no second directory ([S-MAN-PKG-ADD], [S-SRC-PKG-PATH]).
3. The repository is a set of static files served over HTTPS. `pkg_add(1)` takes the package list of an HTTPS repository from the links in the directory listing that the server returns ([S-SRC-PKG-PATH]). VT-009 found that `pkg_add(1)` requests the listing and the package files and nothing else of a repository, that it accepts the automatic index of `httpd(8)`, and that the certificate of the server must lead to an authority of the certificate file of the system. When a listing named a file that was not there, `pkg_add(1)` installed an older version of the same name without a message. The publication of the repository therefore checks that every listed file is present (record of VT-009, rows R-1 and R-6).
4. The address of the repository is recorded in one file that the default configuration package installs. No request to the helper and no control of Settings changes it (FR-SWM-005).
5. Every kulea package of a kulea OS build carries the version of that build (ADR-0021, [ADR-0026](../adr/0026-versioning-and-release-identification.md)). `pkg_add(1)` does not consider versions older than the installed one unless its `downgrade` definition is given, and the helper never gives it ([S-MAN-PKG-ADD]).
6. The installation media carry the same packages for installation without a network ([KOS-ARC-05](install-boot-storage.md)). VT-010 installed a working set of packages from directories of a medium without a network. The installed packing lists record the directory as the origin of each package. `pkg_add -u` later updated such packages from a repository without a further step, and it needs free space in `/usr/local` beside the installed set to do so (record of VT-010, rows I-1 and I-6).

The publication procedure and the protection of the repository are specified in [KOS-OPS-01](../operations/build-release.md), section 8, and in KOS-SEC-06, section 8.

### 6.3 Package path and name scoping

`pkg_add(1)` takes a package from the first repository of its path that has a match for the name, and does not consult the later repositories for that name ([S-SRC-PKG-PATH]). The helper uses two package paths.

| Request | Package path | Names requested |
|---|---|---|
| Official packages: update, installation, preview | The official repositories of `/etc/installurl` only | Names that do not begin with `kulea-` |
| kulea packages: update, installation, preview | The official repositories, followed by the kulea package repository | Names that begin with `kulea-` |

A name that begins with `kulea-` is supplied by the kulea package repository, because the official repositories contain no such name (section 6.4). The second path lists the official repositories first so that the dependencies of a kulea package on official packages are supplied by the official repositories. The helper derives the path from the validated name and accepts no path from a request ([KOS-SEC-03](../security/privilege-trust.md), section 4.3).

Name scoping keeps the kulea package repository from supplying an official package for a name that is requested. It does not protect an installed official package against a dependency (item 3 below), and it does not limit a person who holds the kulea package key and controls a repository or the network path: a kulea package can declare a dependency that the same repository supplies, and a package signed with the kulea key is accepted under any name (section 3.2, rule 3). VT-009 observed the two paths with a test repository (record of VT-009, rows R-1 to R-5):

1. The first repository of the path that has a name supplies it. The later ones are not asked for that name, and nothing is printed about them.
2. A kulea package whose dependencies are official packages takes them from the official repositories. With the kulea package repository alone the installation fails, and nothing is installed.
3. The order of the path does not protect an installed official package against a dependency. When a package of the second repository required a higher version under an official name, `pkg_add(1)` replaced the official package with the one of the second repository, with status 0 and without a message. The signer check of section 3.2, rule 5, is the control that reports it. How a replaced official package is put back was not examined.
4. An update of all installed packages with the first path updates the official packages, leaves a replaced one as it is without mentioning it, and ends with status 1 and "Couldn't find updates" for the installed kulea packages. A request of the helper for the official repositories therefore names the official packages, as the table states, and not all installed ones. This form of the request was not run in VT-007 or in VT-009.
5. The word `installpath` in the path makes `pkg_add(1)` ask the directory of the updated packages of the release before the directory of the release.

### 6.4 No shadowing

A kulea package does not have the name of an official package and does not install a file at a path that an official package installs (NFR-CMP-004). `pkg_add(1)` reports a file that already exists on the system as a problem before it installs a package ([S-SRC-PKG-VSTAT]). The package conformance test compares the names and packing lists of all kulea packages with the package index of the baseline release at every build ([KOS-SEC-05](../security/verification-testing.md), section 5). In VT-009, `pkg_add(1)` refused a package with a file at an existing path with status 1 and installed nothing of it, also when the content of the file was equal (record of VT-009, row R-7). For the comparison at build time, `index.txt` of the package directory gives the names, and the database of the official package `pkglocatedb` gives the paths of the files of all official packages. A path that no official package owns is found by neither (row R-8).

## 7. Release descriptor

### 7.1 Purpose

The release descriptor (KC-16) is the one data file through which the project informs installed systems about a release series. It answers three questions that the OpenBSD tools do not answer for a kulea OS system: whether an upgrade path to the following series is published, when updates for the installed series end, and what the upgrade requires. It contains no program, no command, no package path, and no key.

### 7.2 Content

The descriptor is a text file of at most 4096 bytes of printable ASCII characters and line feeds. Each line has the form `name=value`. The set of names is fixed for a format version.

| Name | Content | Present |
|---|---|---|
| `format` | Version of the descriptor format, an integer | Always |
| `series` | kulea OS series, as `MAJOR.MINOR` ([ADR-0026](../adr/0026-versioning-and-release-identification.md)) | Always |
| `baseline` | OpenBSD release of the series | Always |
| `sequence` | Issue number of the descriptor within the series, increasing by one with each issue | Always |
| `issued` | Date of issue | Always |
| `review` | Date after which a system that has obtained no newer descriptor reports its maintenance status as not known | Always |
| `next-series`, `next-baseline` | The following kulea OS series and its OpenBSD release | When the upgrade path is published |
| `next-released` | Date on which OpenBSD published the following release | When the upgrade path is published |
| `next-notes` | Location of the release notes of the following series, an HTTPS address on the project site | When the upgrade path is published |
| `next-space-sets`, `next-space-packages` | Free space that the upgrade requires for the file sets and for the package update | When the upgrade path is published |
| `end-of-maintenance` | Date on which maintenance of the series ends | When the upgrade path is published |

A descriptor is issued when a series is published, and again when the upgrade path to the following series is published. The second issue sets the end of maintenance 30 days after its date ([KOS-OPS-05](../operations/maintenance-support.md), section 2). Further issues renew the review date.

The descriptor of a series of development previews is signed with a preview key and never names a series of general releases as the following series (ADR-0026, [KOS-PMG-05](../project/release-readiness.md), section 2.1).

### 7.3 Signature, retrieval, and acceptance

1. The descriptor is signed with the media key of its series, `kulea-NN-media`, in a signing session of the key procedure ([KOS-SEC-06](../security/supply-chain.md), section 4). The signed file embeds the content.
2. During a check, the Privileged Helper starts a descriptor process that gives up root privilege before it reads any data and runs as the account `_kuleahelper` ([KOS-SEC-03](../security/privilege-trust.md), section 5.1). This process retrieves the signed file by running `ftp(1)` of the base system and verifies it by running `signify(1)` with the public key file of the installed series named explicitly ([S-MAN-SIGNIFY]). No component of the project contains code for the transfer or for the verification, and no process with root privilege opens the connection or reads the file. A file that does not verify is discarded and reported in the log.
3. The descriptor process parses the verified content (section 7.4) and passes the values to the executor of the helper as a typed message.
4. The executor accepts a descriptor when its `series` equals the series of the installed system, its `baseline` equals the running release, and its `sequence` is not lower than the sequence of the last accepted descriptor. It stores the accepted values in its state directory. A descriptor with a lower sequence is rejected, which prevents the replay of an older issue.
5. A descriptor with an unknown `format`, an unknown name, a missing required name, or a malformed value is rejected as a whole. A rejected or missing descriptor never creates an upgrade offer.
6. The `review` date limits the effect of a withheld descriptor. A system that cannot obtain a newer descriptor, because the repository is unreachable or because an older issue is replayed, states after that date that its maintenance status is not known (section 5.8).
7. A descriptor cannot cause a privileged action by itself. It is a condition for the upgrade offer and for the start of OP-37, which in addition requires the authentication of an administrator and the other prerequisites of section 5.2.

### 7.4 Parser

The parser of the descriptor is a function of the core library (KC-10). It takes a byte string of bounded length and returns either a complete descriptor or an error, without input or output. Its assurance target is AL4: bounded verification of the absence of panics and of out-of-range access for every input up to the size limit, in addition to property tests and fuzzing ([KOS-SEC-04](../security/formal-methods.md), section 4). The parser runs in the descriptor process, without root privilege and restricted to computation, on content whose signature has been verified. It treats that content as untrusted input.

The values of a descriptor are used for display and for the evaluations of sections 5.1, 5.2, and 5.8. No value is passed to a command line, and the address in `next-notes` is opened only by an action of the user in the session.

## 8. Security-critical application update policy

### 8.1 Scope

The policy governs security updates of the applications of the default application set (ADR-0030) and of the packaged libraries that they use to process content from the network. The set of monitored packages is fixed for each release series in [KOS-OPS-05](../operations/maintenance-support.md), section 4.

### 8.2 Policy

1. **Source.** Applications are official packages. Their security updates are the updated stable packages of OpenBSD, delivered by the routine update of section 4 ([ADR-0004](../adr/0004-package-sources-and-application-updates.md)).
2. **Monitoring.** For each monitored package the project records the date of each security release of the software and the date on which the corresponding updated stable package is available on the mirror. The difference is the update latency. The record is published with the maintenance reports of the series.
3. **Report from the tools.** `pkg_add(1)` warns about installed packages that its `quirks` package lists as having security issues and that cannot be updated ([S-MAN-PACKAGES7]). The result of a check includes this warning (section 4.2).
4. **Missing fix.** When a security fix for a monitored package of the default application set is not available as an updated stable package within the threshold of KOS-OPS-05, section 4, the project reports the missing update to OpenBSD through the channel that OpenBSD documents for ports, and publishes an advisory that names the affected package and versions, a mitigation, and the status (KOS-OPS-05, section 5).
5. **Exception.** The project builds an update of an official package itself only as an exception that the project owner approves for one named vulnerability and one package. An exception is a recorded deviation from NFR-CMP-004 and from the repository scope of ADR-0005. No infrastructure for exceptions is built in advance, and no exception is used before its procedure, including the return to the official package, has been specified and rehearsed.
6. **End of the series.** Updates of packaged applications end when OpenBSD publishes the following release (section 2.2). The response is the release upgrade within the release alignment objective, and the notice of section 5.8.

### 8.3 What the policy does not provide

1. kulea OS cannot deliver a fix for a packaged application before OpenBSD publishes it.
2. On arm64 the policy has no effect, because OpenBSD publishes no updated packages for that architecture.
3. Until an exception procedure has been rehearsed, the responses to a missing fix are the report to OpenBSD and the advisory with its mitigation.

The versions of the default applications in the release and in the updated stable packages over one release cycle are recorded by VT-020.

## 9. Software installation and removal

The software tool of the FR-SWM requirements is a view of the Update Manager (KC-04). The package database is the one that OpenBSD maintains, and the view reads it each time it is shown (AR-3).

| Function | Design | Requirement |
|---|---|---|
| Search | Names, versions, and one-line descriptions of official packages are read from the text index of the ports tree that the official `portslist` package installs. OpenBSD builds this package from the ports tree, marks it for update with every build, and includes in each index line whether a package may be distributed and for which architectures it is built ([S-PORTS-SQLPORTS]). The view shows the entries for which the repository listing contains a package. kulea packages are listed from the kulea package repository. `pkg_info -Q` searches names only, and only in the first repository of the path unless `-a` is given ([S-MAN-PKG-INFO]). | FR-SWM-001 |
| Preview | Before authorization, the view obtains the additional packages and the change in disk use from a dry run of the installation, which it starts itself without privilege ([S-MAN-PKG-ADD]). The dry run uses the mode `-s` of the check, which reports the change in disk use and does not retrieve complete packages ([S-MAN-PKG-ADD]). The package tools end with an error for a user other than root only outside the dry-run mode ([S-SRC-PKG-ADD]). The catalog of the Privileged Helper therefore has no operation for the preview. VT-007 ran the dry run of an installation by a user without privilege in the mode `-n` (row K-6): it changed nothing outside `/tmp`, and it retrieved the complete package. It then ran both modes for this use (row V-1): both name the additional packages and change no path; `-s` states the change in disk use, which `-n` does not, and for one package it received 366,063 bytes where `-n` received 122,020,723. The output of the dry run has lines that read as if something had been installed, for example on new `rc.d(8)` scripts. The view does not show the output of the tool. | FR-SWM-002 |
| Installation | Operation OP-11, class B. The helper runs `pkg_add(1)` for the validated names with the package path of section 6.3, followed by the signer check and the read-back of the package database. A package installed in this way is recorded by `pkg_add(1)` as manually installed. | FR-SWM-002, FR-SWM-004, FR-SWM-005 |
| Removal | Operation OP-12, class B. The helper runs `pkg_delete(1)`, which refuses to delete a package that other installed packages require and lists those packages ([S-MAN-PKG-DELETE]). The packages of the desktop profile and the kulea OS components declare the packages they need as dependencies, so that the refusal covers them. The view marks such packages before a removal is requested, from the reverse dependencies in the package database ([S-MAN-PKG-INFO]), and names the component that requires them. | FR-SWM-003 |
| Sources | The view shows the two sources of section 6.3 and has no control for adding a source. | FR-SWM-005 |
| Interrupted operation | Section 10. | FR-SWM-006 |
| Mirror | Operation OP-18 writes `/etc/installurl` with a mirror selected from the list that OpenBSD publishes, and the next check uses it. | FR-SWM-007 |

VT-007 examined the `portslist` package (row K-7). 0.7 million bytes are retrieved for it, and it installs 4.5 million. The listing of the package directory has 13,060 packages, and 11,423 of them are in the index with the same name and version. Counted by name without version, 344 names have another version in the index, 1,120 names are in the listing only, all but one of them `debug-` packages, and 193 are in the index only. The view therefore takes the version of an entry from the repository listing and its description from the index.

**Guidance:** The view presents applications by the name and description of their package. A catalog with categories, ratings, or screenshots is not part of the design, because it would need data that neither OpenBSD nor the project maintains.

## 10. Failure handling and history

### 10.1 Journal

Before the helper starts a tool that changes the base system or the package database, it writes a journal entry with the operation and the step. It removes the entry after the read-back of the operation. The journal is a file in the state directory of the helper ([KOS-ARC-08](configuration.md), section 3), replaced atomically and written to the disk before the tool starts: an entry that a loss of power can take away does not show the interruption.

An interrupted operation is detected in two ways.

1. A journal entry without a running operation shows that an operation was interrupted, for example by a loss of power.
2. A package whose name begins with `partial-` in the package database shows an installation that `pkg_add(1)` recorded as interrupted. `pkg_add(1)` documents that it records an installation interrupted by a signal in this way ([S-MAN-PKG-ADD]). `pkg_add(1)` also left such a package when it refused a package file whose signature check failed after the first part of the file, without an interruption (record of VT-032). A refused installation can therefore leave files on the disk. VT-007 shows the same for a changed and for a shortened package during an update, and that a second run of the update with the cause removed ends with success and leaves no such package (record of VT-007, row K-3). The helper records such a package in the journal as an interrupted package operation when it finds it, and it looks for one after every package operation that did not succeed. After a loss of power no package was recorded in this way in any row of VT-007, also where packages were damaged (rows XK-4 to XK-7): the journal entry is then the only sign.

The helper evaluates both at its start and at each check. The Update Manager reports the interrupted operation when it is opened and offers the repair (FR-SWM-006). The workflow is then in the state Repair needed, and the helper accepts no other package operation until the repair has run.

### 10.2 Consistency check and repair

1. The consistency check of the package database is `pkg_check(8)` in the mode that performs checks without changes. `pkg_check(8)` verifies the packing lists, the dependencies in both directions, and the presence and checksums of the files of every package ([S-MAN-PKG-CHECK]). The helper takes the result from the output and not from the exit status: `pkg_check(8)` ended with status 0 while it reported checksums that did not match and paths that were missing (record of VT-007, row XR-2). The check looks at what an entry of the database names. Files that no entry names are not found by it (the same row).
2. The consistency check of the base patches is the agreement of `syspatch -l` with the patch directories. `syspatch -l` lists the directories that hold a rollback archive, and `syspatch(8)` reverts a patch whose installation fails ([S-SRC-SYSPATCH]). A patch directory without a rollback archive is left by a run that failed before it installed the patch (record of VT-007, row P-4). It is no installed patch and no inconsistency, and the next run of `syspatch(8)` removes it ([S-SRC-SYSPATCH]). This check does not find a patch whose files were replaced in part.
3. The repair is operation OP-24, a class B operation that the helper accepts only while the journal records an interrupted package operation (KOS-SEC-03, section 4.3). It runs `pkg_check(8)` with the option that removes invalid package information, and reads the result back with the consistency check. OpenBSD documents `pkg_check(8)` as the tool "to recover after a catastrophic system failure in the middle of" a package installation or removal ([S-MAN-PKG-CHECK]). VT-007 shows that this repair does not restore the states that a loss of power left during an update or an installation of packages: it ended with status 0, in one state it removed the entries of 14 packages, among them packages that others need, the database then did not pass the check, and the update that followed ended with an error (record of VT-007, rows XK-4 to XK-6, XR-2, and XR-3). After an interrupted removal it restored, in one repetition, lists of dependencies that a new run alone had not restored (row XK-7).
4. After the repair, the Update Manager performs a new check and offers the interrupted update or installation again. The items of the interrupted operation that the package database no longer contains are part of that offer. The tools install what is missing. In the states of item 3 the offered update did not complete.

The states that an interruption of each step leaves behind, and the result of the repair for each, are established by fault injection. For the package steps and the firmware step of the routine update the second part of VT-007 established them (section 10.5). For the release upgrade VT-008 established them for a loss of power in the steps U2, U6, and U7 (section 5.6), and VT-006 does for the upgrade environment and for the recovery.

### 10.3 History

The helper appends one record to the update history for each run of OP-10, OP-11, OP-12, OP-37, and OP-38 (FR-UPD-007). A record contains the start and end time, the operation, the account that authorized it, the items with their versions before and after, the result of each item, and the result of the signer check. The history is a text file in the state directory of the helper that local users can read, as they can read the package database ([KOS-SEC-03](../security/privilege-trust.md), section 5.8). The Update Manager displays it. The helper also writes a log record for each request, and `pkg_add(1)` logs installations and updates itself ([S-MAN-PKG-ADD]).

The history is written by the helper and not by the Update Manager, because an operation continues to its end when the client disconnects (KOS-SEC-03, section 5.9). The history is a log. It is not a source of system state: the installed patches and packages are always read from `syspatch(8)` and from the package database (AR-3).

### 10.4 Dependencies on tool behavior

The following dependencies are on behavior that OpenBSD does not document as a stable interface. They are recorded for the upstream interface inventory ([KOS-ARC-02](openbsd-integration.md), section 7), each with a test in the baseline conformance suite (NFR-MNT-002).

| Dependency | Used for |
|---|---|
| Output of `syspatch -c` and `syspatch -l`, and the exit statuses of `syspatch(8)` | Check, read-back |
| Directory names under `/var/syspatch` and the rollback archive in each | Restart indication, consistency check |
| Output of the dry-run modes of `pkg_add(1)`, including the signature date of `quirks` and the warnings | Check, preview |
| Output of `fw_update -n` and of `dbupdate -n`, with the lines by which `dbupdate(8)` tells an update, no change, and a failed retrieval apart | Check, read-back |
| Output of `pkg_check(8)` and the `partial-` naming of `pkg_add(1)` | Consistency check, detection |
| The report of `sysmerge -b` about unhandled files | Configuration merge |
| `/etc/rc.firsttime` as written by `sysupgrade(8)` and by the upgrade environment | Start of the completion script |
| The package list format of an HTTPS repository | kulea package repository |
| The line format of the ports index in the `portslist` package | Search |

### 10.5 What a loss of power leaves

VT-007 removed the power at fixed points of the package steps and of the firmware step, three times at each, and then applied the means of this section: a new run of the interrupted command, and the repair of section 10.2 followed by a new run (record of VT-007, sections 12 to 18). One point in time stands for each row. The rows ran in a virtual machine, whose end stands for the loss of power. The rows on the step of the base patches are run as well; their results are withheld for now ([KOS-OPS-05](../operations/maintenance-support.md), section 5.6).

| Loss of power | What it left | A new run, and the repair |
|---|---|---|
| While the first package of an update, or the firmware package, is retrieved (rows XK-1, XF-1) | Nothing was replaced. | A new run completes the step. |
| While the packages of an update are replaced (XK-2, XK-3) | The system does not start without a person: the automatic check of a filesystem stops and asks for a manual run. After a manual `fsck -y` it starts, and most of the replaced files are neither the old nor the new ones (XR-3). | Neither restores the packages. |
| After the last package of an update, and within one second after `pkg_add -u` has ended with status 0 (XK-4, XK-5) | The system starts. Most of the replaced files are neither the old nor the new ones. Every package is listed as installed. | Neither restores the packages. |
| Within one second after `sync(8)` that follows the update (XK-8) | Every package is installed. | Not needed. |
| While a package is installed with the packages that it needs (XK-6) | Files that are neither old nor new, and packages that are listed with a packing list that cannot be read. | Neither restores the packages. |
| While the files of a package are removed (XK-7) | The package is listed as installed, and part of its files are gone. | A new run removes the package. Two generated files differ from those after a removal that was not interrupted. |
| While the firmware package is installed, and within one second after `fw_update(8)` has ended (XF-2, XF-3) | A temporary or a damaged entry in the package database, and in some runs files that are written in part. | A new run writes the files. The entry stays as it is; in the second case `fw_update(8)` prints a failure and ends with status 0. |

A second loss of power during the repair left the packages as damaged as before (row XR-1, one run).

**A mount with the option `sync`.** With the filesystems that the update writes to mounted with this option for the time of the step, a loss of power in the middle of the update still left a system that did not start without a person, in one repetition of three and in a trial. In the other two repetitions the system started, no file of a package had other content than the old or the new, and a new run completed the update; temporary files of the interrupted package stayed. After the last package one generated file was empty in every repetition, and once two symbolic links had no target; no check reported them and no run restored them (rows XS-1 and XS-2). The update took about three times as long.

**What the design draws from the rows.** The helper runs `sync(8)` when a tool has ended (section 4.4, note 7), writes the journal to the disk before a tool starts (section 10.1), and takes no exit status for the result of the consistency check (section 10.2).

**What is open.** For a loss of power while packages are replaced, the design does not meet NFR-REL-004, and the repair that FR-SWM-006 requires does not give a consistent package database. Four questions are not decided: what the user is told before such an operation; what the product does when its journal shows such an interruption; how a system that does not start is brought back, and by whom; and whether the installing steps run with the mount. They are decided with the design of the release upgrade, which replaces every package in the same way and in which VT-008 found the same damage (section 5.6). They are matter 8 of [KOS-PMG-02](../project/decisions.md), section 7. Until then limitations 1 and 11 of section 11 describe the product.

## 11. Limitations

1. **Packages are not transactional.** OpenBSD states that the package system "cannot account for system failures" and names `pkg_check(8)` as the repair tool ([S-MAN-PACKAGES7]). The design detects an interrupted package operation by its journal and provides no rollback of package updates. VT-007 shows that the damage of a loss of power is not limited to the package database and that the repair does not remove it: after a loss of power while packages were replaced, files of packages were neither the old nor the new ones, and neither the repair nor a new run brought them back (section 10.5). VT-008 found damaged package records after a loss of power in step U6 of a release upgrade, and the upgrade did not complete in the two starts that followed (section 5.6).
2. **arm64 has no updated packages.** On arm64 the package steps of the routine update find kulea package updates only. Packaged applications keep the versions of the release until the next release upgrade (section 2.3).
3. **Fix latency is OpenBSD's.** kulea OS installs base patches and updated packages after OpenBSD publishes them. It cannot shorten the time between the disclosure of a vulnerability and the publication of a fix by OpenBSD (section 8.3).
4. **Signature verification has a defined scope.** It detects a modification between the publisher and the computer. It does not show that the signed software is free of defects, and it depends on the trust anchors and on the keys behind them ([KOS-SEC-06](../security/supply-chain.md), section 11).
5. **The signer check detects and does not prevent.** A package signed with an unexpected key is reported after `pkg_add(1)` has installed it (section 3.2).
6. **No check without a session.** A system on which no user is signed in performs no scheduled check (section 4.2).
7. **The upgrade has a text phase.** Between the second restart and the sign-in screen, the upgrade continues on the console. With disk encryption the passphrase is entered at each of the two restarts, so the upgrade needs a person at the computer (section 5.2).
8. **An interrupted base upgrade needs the recovery procedure.** A loss of power while the upgrade environment installs the file sets leaves a system that is recovered by repeating the upgrade from an installation kernel of the target release (section 5.6).
9. **Firmware requests are not encrypted.** `fw_update(8)` retrieves over HTTP. The integrity of the firmware rests on its signature, and the requests are readable on the network path (section 4.3).
10. **The list of applications to restart is an aid.** It is found by names (section 4.5). It can name an application that need not be restarted, and it does not find a script, which runs under the name of its interpreter. Signing out ends every application of the session.
11. **A loss of power during an update of packages can leave a system that does not start without a person.** The automatic check of the filesystem at the start can stop and ask for a manual run. In a virtual machine with the default mount options this happened in every run in which the power was removed while packages were replaced (section 10.5). The product has no means for this case yet.

<!-- source-links -->
[S-MAN-DBUPDATE]: ../reference/sources.md#s-man-dbupdate
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-INSTALLURL]: ../reference/sources.md#s-man-installurl
[S-MAN-PACKAGES7]: ../reference/sources.md#s-man-packages7
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MAN-PKG-CHECK]: ../reference/sources.md#s-man-pkg-check
[S-MAN-PKG-CREATE]: ../reference/sources.md#s-man-pkg-create
[S-MAN-PKG-DELETE]: ../reference/sources.md#s-man-pkg-delete
[S-MAN-PKG-INFO]: ../reference/sources.md#s-man-pkg-info
[S-MAN-RC]: ../reference/sources.md#s-man-rc
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SYSMERGE]: ../reference/sources.md#s-man-sysmerge
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-MIR-80-AMD64]: ../reference/sources.md#s-mir-80-amd64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-79]: ../reference/sources.md#s-mir-stable-79
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-PORTS-SQLPORTS]: ../reference/sources.md#s-ports-sqlports
[S-SRC-DBUPDATE]: ../reference/sources.md#s-src-dbupdate
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-FTP]: ../reference/sources.md#s-src-ftp
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-PKG-PATH]: ../reference/sources.md#s-src-pkg-path
[S-SRC-PKG-SAMPLE]: ../reference/sources.md#s-src-pkg-sample
[S-SRC-PKG-VSTAT]: ../reference/sources.md#s-src-pkg-vstat
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-REORDER-KERNEL]: ../reference/sources.md#s-src-reorder-kernel
[S-SRC-SIGNIFY]: ../reference/sources.md#s-src-signify
[S-SRC-STAND-BOOT]: ../reference/sources.md#s-src-stand-boot
[S-SRC-SYSMERGE]: ../reference/sources.md#s-src-sysmerge
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
