# ADR-0029: Backup engine and repository format

| Field | Value |
|---|---|
| Decision ID | ADR-0029 |
| Title | Backup engine and repository format |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |

## 1. Context

kulea OS installs to a whole disk and preselects disk encryption. A current copy of the user's data on separate storage is therefore the only protection against a lost passphrase, a failed disk, and a reinstallation. ADR-0023 proposes that the portability of user data between systems is also provided by encrypted backup and restore. The Backup program (KC-06 in [KOS-ARC-01](../architecture/system.md), section 6) is the graphical front end for this function. This ADR decides which program writes and reads the backup, and in which format.

The following facts bear on the decision.

1. **Base system tools.** The base system contains `dump(8)` and `restore(8)`, which back up a filesystem or files of a single filesystem and whose manuals describe no encryption ([S-MAN-DUMP]). It contains an `rsync(1)` implementation whose option list includes `--delete`, `--exclude`, and `--compare-dest` and includes neither `--link-dest` nor a comparison by checksum ([S-MAN-OPENRSYNC]). An encrypted volume on an external disk is created with the `softraid(4)` CRYPTO discipline through `bioctl(8)`, which requires root ([S-OB-FAQ-DISK]).
2. **Packaged engines.** The OpenBSD 8.0 package set contains restic 0.19.1 for amd64 and arm64, and the updated stable packages for amd64 contain restic 0.20.0 ([S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-MIR-STABLE-80]). The port is a Go program that links only the C library and the thread library, under a BSD license ([S-PORTS-BACKUP]). The package set also contains BorgBackup 1.4.5 and a beta of BorgBackup 2.0 for both architectures. BorgBackup is a Python program under a three-clause BSD license ([S-PORTS-BACKUP], [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64]). Further engines in the package set are rustic, kopia, duplicity, and rdiff-backup ([S-MIR-80-PKG-AMD64]).
3. **Hosted service clients.** The ports tree contains the client of one hosted backup service, Tarsnap. The port carries the statement that the client may not be modified and may be used only with that service, and it is not distributed as a package ([S-PORTS-BACKUP]).
4. **restic.** The design document of restic specifies a repository in which every file is written once and never modified, in which all files except the key files are encrypted with AES-256 in counter mode and authenticated with Poly1305-AES, and in which the key is derived from a password with scrypt. A backup writes data files first, then index files, then the snapshot file, and the design document states that this order keeps the repository correct when the client or the storage is interrupted, including by a power cut ([S-RESTIC-DESIGN]). The manual states that a snapshot is created only at the successful end of a backup, that earlier snapshots stay usable when a run fails for lack of space, and that the `backup` command can be interrupted at any point without damage to the repository ([S-RESTIC-MANUAL]). The project README names OpenBSD among the supported systems ([S-RESTIC-MANUAL]).
5. **BorgBackup.** The README of BorgBackup 1.4.5 describes client-side encryption with 256-bit AES and authentication with HMAC-SHA256, lists OpenBSD as a platform, and announces that compatibility is broken when the major release number changes. An interrupted backup keeps the data up to the last checkpoint ([S-BORG-README]).
6. **Original drafts.** The original project drafts propose a "portable workspace": selected directories of the home directory are synchronized with the base `rsync(1)` into an encrypted container on removable storage, which is a `softraid(4)` CRYPTO partition or an image file attached with `vnconfig(8)`.

No engine has been run by the project on OpenBSD. The behavior of the recommended engine on the baseline release is established by VT-040.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-BKP-001 | The home directory of the signed-in user is copied to removable storage that the user selects. |
| FR-BKP-002, NFR-SEC-007 | The backup is encrypted with a key derived from a passphrase. No file name and no file content is readable without it. The passphrase is not placed in an argument, an environment variable, or a file. |
| FR-BKP-003 | Completion is reported only after the written backup was verified against stored checksums or the source. |
| FR-BKP-004, NFR-REL-001 | An interrupted run leaves the most recent completed backup restorable and is not presented as completed. |
| FR-BKP-005 | Complete and selective restore, with a question before an existing file is overwritten. |
| FR-BKP-006 | Restore on an OpenBSD system of the baseline release with official packages only. |
| FR-BKP-007 | A fixed list of exclusions. |
| FR-BKP-009, FR-UPD-010 | The date of the last completed backup is known to the system. |
| DA-13, DA-14 | Restoring over existing files and deleting backups are destructive actions with explicit confirmation. |
| NFR-LIC-005, NFR-LIC-007 | License of the engine and of anything compiled into Backup. |
| DP-2, DP-6, DP-7, DP-8 | Reuse, least privilege, transparent state, defined outcome of interruption. |

FR-BKP-008 and FR-BKP-010 concern recovery from installation media and are decided in ADR-0012.

## 3. Alternatives considered

**A. The packaged restic program, operated by Backup.** Backup starts the `restic` program of the official package as a process of the signed-in user. The backup is a restic repository in a directory on the removable storage.

**B. The packaged BorgBackup program, operated by Backup.** As alternative A with `borg` of the official package and a BorgBackup repository.

**C. The base `rsync(1)` into a `softraid(4)` CRYPTO volume.** The proposal of the original drafts. The removable storage, or an image file on it, is an encrypted volume with a filesystem, and files are copied into it.

**D. `dump(8)` and `restore(8)`.** The base tools for filesystem backups, writing to removable storage.

**E. A client of a hosted backup service.** Backups are sent over the network to a service operated by a third party.

## 4. Technical and security evaluation

| Criterion | A restic | B BorgBackup | C rsync into CRYPTO volume | D dump and restore | E hosted service |
|---|---|---|---|---|---|
| Backup of one user's home directory, run by that user (FR-BKP-001) | Yes. The repository is a directory on mounted storage. | Yes | The copy runs as the user. Creating, attaching, and mounting the volume require root. | Operates on a filesystem and reads its device, which is not a per-user operation. | Not to removable storage |
| Encryption with a passphrase-derived key (FR-BKP-002) | Yes: scrypt, AES-256 in counter mode, Poly1305-AES. File names are in encrypted structures. | Yes: 256-bit AES with HMAC-SHA256, on the client | Yes, for the whole volume | None in the tools | Depends on the service |
| Verification against stored checksums (FR-BKP-003) | Yes: `check --read-data` reads the stored data and verifies it | Authentication of stored data with HMAC-SHA256 | No comparison by checksum in the base `rsync(1)`. A separate comparison has to be authored. | None | Depends on the service |
| Interrupted run (FR-BKP-004) | Documented write order. The snapshot is written last. Earlier snapshots stay usable. | Checkpoints keep the data written so far | The single copy is partly overwritten. Keeping the previous state requires a second full copy. | The output of the interrupted run is unusable. The previous output is kept only if it was a separate medium or file. | Depends on the service |
| Several backups on one storage device | Snapshots that share unchanged data | Archives that share unchanged data | One copy. The base `rsync(1)` has no `--link-dest`. | Dump levels | Depends on the service |
| Selective restore (FR-BKP-005) | `restore` with path selection and overwrite modes. No mounting of a repository on OpenBSD. | `extract`, and mounting of archives through FUSE | File copy | Interactive mode of `restore(8)` | Depends on the service |
| Restore on OpenBSD with official packages (FR-BKP-006) | Yes: package for amd64 and arm64 | Yes: package for amd64 and arm64, with the Python runtime | Yes: base system only | Yes: base system only | No official package for the client examined |
| Restore on another operating system | Upstream names Linux, macOS, Windows, FreeBSD, and OpenBSD | Upstream names Linux, macOS, FreeBSD, OpenBSD, and NetBSD | Requires `softraid(4)`, which is an OpenBSD facility | Requires a compatible `restore` program | Depends on the service |
| Run-time dependencies | C library and thread library | Python runtime and Python modules | None | None | Network and an account |
| License of the engine | BSD 2-Clause | BSD 3-Clause | Licenses of the base system | Licenses of the base system | Restrictive for the client examined |
| Root privilege needed for backup or restore | None | None | Volume creation, attach, mount, detach | Access to the disk device | None |
| Code the project authors beyond a front end | None | None | Volume management through the Privileged Helper, snapshot scheme, verification, interruption handling | Encryption layer, verification, per-user selection | None |

**Alternative A** meets each backup requirement with a function that the engine documents. The repository format is specified in a public design document, the encryption and the integrity check are part of the format, and the order of writes gives interruption a defined outcome. The following limits are part of the evaluation.

1. The key files of a repository contain the host name and the user name in clear text ([S-RESTIC-DESIGN]). File names and file contents are not exposed, so the acceptance criterion of FR-BKP-002 is met, and the two names are visible to anyone who holds the storage.
2. The threat model of the engine assumes a trusted host. It states that the stored data cannot be read or changed unnoticed without the password, that a holder of the storage can attempt to guess the password and can observe sizes, and that the engine does not protect against deletion of the repository. A key that has leaked cannot be revoked without writing a new repository ([S-RESTIC-DESIGN]). The strength of the passphrase is therefore the protection of a lost storage device.
3. The engine carries a version number below 1.0, and its documents contain no commitment on the compatibility of future versions with the current repository format. The manual lists format version 2 as readable by version 0.14.0 and later ([S-RESTIC-MANUAL]). Within OpenBSD 8.0 the package moved from 0.19.1 to 0.20.0 through the updated stable packages, which shows both that the package is maintained and that the engine version changes under an installed system.
4. Mounting a repository as a filesystem is possible only on Linux, macOS, and FreeBSD ([S-RESTIC-MANUAL]). On OpenBSD the content of a snapshot is browsed through the listing commands of the engine.
5. The `backup` command reports with a distinct exit status that some source files could not be read and that a snapshot was nevertheless created ([S-RESTIC-MANUAL]). The front end has to treat that status as its own outcome.
6. A check that reads the data of one snapshot reads every data file that the snapshot references, including files written by earlier runs. The time for verification therefore follows the size of the backup, not the size of the change.
7. The documents of the engine make no statement about the filesystem of the storage that holds a local repository. Removable storage is commonly formatted with FAT.

**Alternative B** offers comparable functions. It differs in three respects that count against it here. It brings the Python runtime and several Python modules as run-time dependencies of a security-relevant function ([S-PORTS-BACKUP]). Its upstream announces that compatibility is broken at a change of the major version, and the package set already carries the 1.4 line and a beta of the 2.0 line side by side ([S-BORG-README], [S-MIR-80-PKG-AMD64]). The updated stable packages of OpenBSD 8.0 contain an update of the 2.0 beta only ([S-MIR-STABLE-80]). Alternative B is the fallback when alternative A fails its validation.

**Alternative C** needs no package, and nothing on the storage is readable without the passphrase, including names and sizes. It moves the difficult parts to the project. Creating, attaching, mounting, and detaching the volume are root operations and add entries to the operation catalog of the Privileged Helper. The base `rsync(1)` keeps one copy, so an interrupted run leaves a mixture of the previous and the new state unless the project authors a scheme with two complete copies. Verification and the handling of a storage device that is removed while its filesystem is mounted are also left to the project. The storage device is dedicated to the encrypted volume or carries a large image file, and the backup is readable only on a system with `softraid(4)`.

**Alternative D** operates on filesystems, not on the home directory of one user, has no encryption, and has no verification step. It would be used only inside a volume as in alternative C and adds nothing to it for this purpose.

**Alternative E** does not meet FR-BKP-001, which names removable storage. It sends user data to a third party and requires an account, and the client that was examined is not available as an official package, so FR-BKP-006 is not met either. Backup to network destinations is not part of the first general release. The recommended engine supports such destinations, so the decision does not exclude them later.

**Other packaged engines.** rustic, kopia, duplicity, and rdiff-backup were examined through their port descriptions only. duplicity and rdiff-backup share the Python dependency of alternative B. None of the four was taken further.

**Security.** With alternatives A and B the engine is third-party code that reads every file of the user and handles the passphrase. It runs with the identity of the signed-in user and has no more authority than any application the user starts. It is installed as a package signed by OpenBSD. The project authors no cryptographic code and no storage format under these alternatives, and it cannot restrict the engine with `pledge(2)` or `unveil(2)` from outside. Under alternative C the cryptography is that of the base system, and the project authors privileged code and the consistency scheme. For a function whose failure is discovered only when data is needed, the smaller amount of project-authored logic in alternative A is the decisive property.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The engine is an unmodified official package. No base system file is involved. |
| DP-2 Reuse before authoring | Storage format, encryption, deduplication, and verification are reused. The project authors the front end only. A packaged graphical backup program that drives restic exists in the package set ([S-PORTS-BACKUP]). Repositories written under this decision stay readable by any program that drives restic. |
| DP-3 Fewer parts | One package without a language runtime. No privileged operation, no additional daemon. |
| DP-5 Safe defaults, explicit changes | Encryption is not optional. Restore does not overwrite without a question, and deletion of backups is a destructive action. |
| DP-6 Least privilege | Backup and engine run as the signed-in user. |
| DP-7 Transparent configuration | The backup is a standard repository. Everything Backup records about a run is stored in the repository as snapshot tags, and the repository is restorable without any kulea OS component. |
| DP-8 Fail safe, stay recoverable | A run is reported complete only after verification. An interrupted run leaves earlier snapshots restorable according to the engine's specification, which VT-040 tests on the baseline release. |
| DP-12 Privacy by default | Backups go to local removable storage. The engine opens no network connection in this use. |
| DP-13 Sustainable pace with upstream | The engine arrives with each baseline release. Its interface is re-verified by the baseline conformance suite. |

## 5. Maintenance implications

1. The project maintains no storage format and no cryptographic code. It maintains the front end and a set of engine conformance tests that cover the commands, options, exit statuses, and structured output that the front end uses.
2. The engine version changes with each baseline release and can change within a release through the updated stable packages. The conformance tests run for each baseline adoption (NFR-MNT-002) and whenever the stable package of the engine changes ([KOS-OPS-05](../operations/maintenance-support.md), section 4).
3. The manual of the engine states that its structured output is intended to remain backward compatible ([S-RESTIC-MANUAL]). The front end depends on that output and on the documented exit statuses, and on nothing else of the engine's text output.
4. The restore procedure without kulea OS is part of the user guide and is exercised in the acceptance tests of every release.
5. On arm64, OpenBSD provides no updated stable packages (PC-4). The engine on that architecture stays at the version of the release.

## 6. Selected approach

**Recommendation:** The packaged restic program, operated by the Backup front end, with encrypted repositories that are restorable without kulea OS.

The decision comprises the following rules. The workflow that implements them is specified in [KOS-ARC-05](../architecture/install-boot-storage.md), section 9.

1. **Engine.** Backup starts the `restic` program of the official package as a child process with the identity of the signed-in user. Neither backup nor restore uses the Privileged Helper. Mounting the removable storage follows ADR-0031.
2. **Repository.** A backup is a restic repository of format version 2 in a directory on the storage that the user selects, one repository for each user account. Backup adds no files of its own to the repository. What Backup records about a run, it records as tags of the snapshot.
3. **Passphrase.** The user sets the passphrase when the repository is created, and Backup states at that point that the backup cannot be read without it. Backup hands the passphrase to the engine through the password command interface of the engine, over a pipe. The passphrase appears in no command-line argument, environment variable, or file, and Backup does not store it.
4. **Content.** The engine backs up the home directory of the signed-in user without crossing into other filesystems, with the fixed exclusion list of FR-BKP-007.
5. **Completion.** A run is presented as a completed backup only when the engine reported that every selected file was read, when a check that reads the stored data of the new snapshot succeeded, and when the snapshot carries the completion tag that Backup sets after that check. A snapshot without the tag is shown as not verified and is never the "last completed backup".
6. **Interruption.** After an interrupted run Backup removes stale locks and offers to repeat the run. It performs no repair on the repository. Earlier completed snapshots remain the restorable state.
7. **Restore.** Backup restores a snapshot completely or for selected paths, which it presents from the listing commands of the engine. Existing files are not overwritten unless the user confirms (DA-13).
8. **Removal.** Snapshots and repositories are removed only by an explicit action of the user (DA-14).
9. **Restore without kulea OS.** The user guide documents the restore on an OpenBSD system with the official `restic` package, and names the upstream program for other operating systems.
10. **Stated limits.** The interface and the user guide state that a lost passphrase makes the backup unreadable, that the host name, the user name, the size of the backup, and the times of the runs are visible to a holder of the storage, and that the backup does not protect against loss or deletion of the storage itself.

## 7. Consequences

1. The backup format is not specific to kulea OS. A user can read their backup with the engine alone, on OpenBSD and on the other systems that the engine supports.
2. The project depends on an engine below version 1.0 whose version changes under installed systems. The conformance tests and the package monitoring are the controls for this dependency. They detect a change. They do not prevent it.
3. Every run reads the whole backup once for verification. The time is measured in VT-040 and stated in the user guide. If it is not acceptable for the reference data set, the verification scope is the subject of a change to this ADR, not of a silent reduction.
4. Backup needs the passphrase for every run, because it is not stored.
5. A run during which a file could not be read ends as a backup that is not complete. Files that change while the session is in use make this outcome possible, and its frequency is observed in VT-040.
6. Browsing a snapshot uses listings instead of a mounted filesystem.
7. The filesystems of removable storage on which a repository is supported are those for which VT-040 passed. Others are not offered as backup storage.
8. With ADR-0023, moving user data to another computer is a restore on that computer. Settings in the home directory travel with the data. System settings do not.

## 8. Verification requirements

VT-040 decides this ADR. It is performed with the packaged engine on the baseline release, with the reference data set, and with removable storage in each filesystem that the product offers for backups.

1. VT-040 MUST show a backup, a verification, a complete restore, and a selective restore, with restored content identical to the source.
2. VT-040 MUST interrupt a second run at each stage, by removing the storage and by removing power: while data files are written, after the data files and before the snapshot file, during the verification, and while the completion tag is set. After each interruption the first snapshot MUST restore completely without a repair of the repository, and only the first run MUST be listed as complete.
3. VT-040 MUST show that a storage device which corrupts one written block leads to a failed verification.
4. VT-040 MUST show a restore on an OpenBSD installation without kulea packages and a restore on a second operating system with the upstream build of the engine.
5. VT-040 MUST record the time for backup and for verification, the behavior when the storage becomes full, the exit status when files change or disappear during a run in an active session, and the result of an inspection that finds the passphrase in no argument list, environment, or file.
6. The engine conformance tests MUST be part of the baseline conformance suite and MUST run when the stable package of the engine changes.
7. The model of workflow WF-09 MUST include the stages of rule 5 of section 6 and MUST show that no reachable state presents an unverified snapshot as a completed backup.

A negative result for item 1, 2, 3, or 4 leads to the evaluation of alternative B with the same task. If both fail, alternative C is designed with the additional privileged operations it needs. A result under item 5 that is not acceptable to the project owner is handled as a change to the rules of section 6.

## 9. Supporting references

- [S-RESTIC-DESIGN], [S-RESTIC-MANUAL], [S-BORG-README]
- [S-PORTS-BACKUP], [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-MIR-STABLE-80]
- [S-MAN-OPENRSYNC], [S-MAN-DUMP], [S-OB-FAQ-DISK]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-REQ-01](../requirements/functional.md), section 12 (FR-BKP)
- [KOS-ARC-05](../architecture/install-boot-storage.md), section 9 (backup and restore architecture)
- ADR-0012 (installation architecture), ADR-0023 (portability of user data), ADR-0031 (removable media)
- [KOS-PMG-04](../project/backlog.md), VT-040

<!-- source-links -->
[S-BORG-README]: ../reference/sources.md#s-borg-readme
[S-MAN-DUMP]: ../reference/sources.md#s-man-dump
[S-MAN-OPENRSYNC]: ../reference/sources.md#s-man-openrsync
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-FAQ-DISK]: ../reference/sources.md#s-ob-faq-disk
[S-PORTS-BACKUP]: ../reference/sources.md#s-ports-backup
[S-RESTIC-DESIGN]: ../reference/sources.md#s-restic-design
[S-RESTIC-MANUAL]: ../reference/sources.md#s-restic-manual
