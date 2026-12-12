# ADR-0023: Live environment and workspace portability scope

| Field | Value |
|---|---|
| Decision ID | ADR-0023 |
| Title | Live environment and workspace portability scope |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Verified |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | None. |
| Result of VT-039 | 2026-12-12: the standard kernel of OpenBSD 8.0 has no union or overlay filesystem. The sentence of fact 3 that the source tree contains none is too wide: the automounter `amd(8)` of the base system has a filesystem type "union", which shows several directories in one through links. It is not a writable layer over a read-only filesystem, so the conclusion of fact 3 is not affected. The type was not run (record of VT-039, section 10). |

## 1. Context

The original project drafts give the installation media three further roles besides installation. The first draft lists a live USB image beside the installation image. The second draft starts a general-purpose desktop session from the media, in which a person tries the hardware before an entry of that session starts the installation. It also proposes a "portable workspace": an encrypted container on a removable drive, which is a `softraid(4)` CRYPTO partition or an image file attached with `vnconfig(8)`. Selected directories of the home directory and the network interface files `/etc/hostname.*` are synchronized into the container with the `rsync(1)` of the base system and restored when the live session starts.

This decision fixes what the installation media start, whether a general-purpose live desktop is part of the first general release, and how the purpose of the portable workspace is served. That purpose is to carry the documents and settings of a person from one computer to another and across a new installation. The decision is taken at gate G0 with the distribution model (ADR-0001), and ADR-0029 depends on it.

The following verified facts bear on the choice. They describe the 8.0-current source tree and are re-verified against the release branch by VT-039.

1. **Media of the baseline release.** The installation guide of OpenBSD describes the installer as a RAM disk kernel "that spawns a live environment running entirely in memory", which "contains the install script and a small number of utilities needed to perform a complete installation". The images of a release are installation images with and without the file sets ([S-OB-FAQ-INSTALL]). The source tree has no build target for a medium that starts a desktop. Every medium that it builds starts the RAM disk kernel ([S-SRC-TREE], [S-SRC-IMG-AMD64]).
2. **Start on a read-only root filesystem.** The start script of the base system remounts the root filesystem for writing and writes to it at every start: a link to the started kernel, the message of the day, the cache of the run-time link editor, and the relinked libraries and kernel ([S-SRC-RC], [S-SRC-REORDER-KERNEL]). A system that starts from a medium which must stay unchanged therefore needs a start configuration that differs from the base system.
3. **No union filesystem.** The standard kernel has the memory filesystem. The source tree contains no union or overlay filesystem, and the `tmpfs` option is disabled in the kernel configuration ([S-SRC-KERNCONF], [S-SRC-TREE]). A writable layer cannot be placed over a read-only root. Every directory that a session writes to is a separate memory filesystem that is filled at start, and its content is held in memory.
4. **Age of the software on a medium.** A medium carries the base system and the packages of the day on which the image was built. Fixes for the base system are delivered by `syspatch(8)` and fixes for packaged software as updated packages for the most recent release (PC-1, PC-4). Both mechanisms change an installed system on a writable disk.
5. **Encrypted container.** A CRYPTO volume is created and attached with `bioctl(8)` by root ([S-OB-FAQ-DISK], [S-MAN-BIOCTL]). It is a format of `softraid(4)` of OpenBSD ([S-MAN-SOFTRAID]).
6. **Synchronization with the base system.** The option list of the `rsync(1)` of the base system includes `--delete`, `--exclude`, and `--compare-dest` and includes neither `--link-dest` nor a comparison by checksum ([S-MAN-OPENRSYNC]). A synchronized directory holds one state of the data, and a run that is interrupted leaves a mixture of the previous and the new state.
7. **Network interface files.** An interface file is named after the network interface, which is the name of the driver with a unit number ([S-MAN-HOSTNAME-IF]). kulea OS stores wireless passphrases only in these files, readable by root only (FR-NET-008).
8. **Hardware information before installation.** The Installer shows a hardware summary before a disk is selected and writes to no disk before the confirmation (FR-INS-003, FR-INS-005). Under ADR-0012 it runs on the standard kernel of the baseline release, so that the summary reflects the drivers of the installed system ([KOS-ARC-05](../architecture/install-boot-storage.md), section 2.2).
9. **Backup engine.** ADR-0029 recommends the packaged restic program, operated by the Backup front end, with encrypted repositories that are restorable without kulea OS.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NG-14 | A general-purpose live desktop with persistent storage is a non-goal of the first general release. |
| UC-01, FR-INS-001 | The media start the Installer without a command. |
| FR-INS-003, FR-INS-005 | Hardware summary before disk selection. No disk is written before confirmation. |
| FR-INS-011, NFR-PRF-003 | Installation without network access from an image of at most 7,000 MiB. |
| FR-INS-018, NFR-SEC-007 | The disk passphrase and the account password are typed in the environment that the media start. |
| FR-BKP-001 to FR-BKP-006, UC-10 | Encrypted, verified backup of user data to removable storage, restorable on the baseline release with official packages. |
| FR-BKP-008 | The media provide a recovery workflow. |
| FR-NET-008 | Wireless passphrases are stored only in the network configuration files of the baseline release. |
| NFR-CMP-001 | The installed base system equals the official file sets. |
| DP-1, DP-2, DP-4, DP-5, DP-6, DP-8, DP-13 | Use of the upstream system, reuse, one workflow per task, safe defaults, least privilege, recoverability, adoption cost. |

## 3. Alternatives considered

**A. Single-purpose installation environment.** The media start an environment that runs the Installer and the services it needs, and nothing else. It keeps nothing between two starts and configures no network. Recovery uses the installer environment of the baseline release on the same media. User data moves between computers through Backup (ADR-0029).

**B. General-purpose live desktop without persistence.** The media start the default desktop profile with the default applications. A person uses the desktop, and an entry of the session starts the Installer. Nothing is kept between two starts. This is the live session of the original drafts without the portable workspace.

**C. Persistent live desktop with the portable workspace.** As alternative B, with the encrypted container of the second draft on removable storage, into which directories of the home directory and the network interface files are synchronized and from which they are restored at the start of the live session.

**D. No project environment on the media.** The media start only the text installer of the baseline release. This is alternative A of ADR-0012 as the only installation path.

## 4. Technical and security evaluation

### 4.1 Comparison

| Criterion | A. Installation environment | B. Live desktop | C. Live desktop with workspace | D. Text installer only |
|---|---|---|---|---|
| What the project builds and qualifies in addition to the installed system | One environment that runs one program | A second configuration of the complete desktop, started from a read-only root | As B, with the handling of the container, the synchronization, and the restore at start | Nothing |
| Start configuration that differs from the base system (facts 2 and 3) | For the X server and one program | For the session and for every default application that writes outside its memory filesystems | As B, with a writable, encrypted area attached at start | None |
| Data written during a session | The response file and the working files of the installation, in memory | Everything that the applications write, in memory, on a system without swap | In memory, and in the container | The working files of the installer, in memory |
| Software exposed to a network | None. No interface is configured. | The applications of the day on which the image was built, including the web browser (fact 4) | As B. Updates of an installed kind would need a writable system on the medium. | The installer, when the user configures a network |
| Environment in which the disk passphrase is typed | A session with one program and no network | A session that also runs general applications and network clients | As B | The text installer |
| Default applications on the media | Once, as packages | Twice: in installed form for the live session, and as packages, because the installation is performed by the installation script and `pkg_add(1)` (ADR-0001, ADR-0012) | As B | Once, as packages |
| Hardware information before installation | Hardware summary of the Installer under the standard kernel (fact 8) | Use of the desktop | Use of the desktop | Kernel messages on the text console |
| Graphical installation (FR-INS-001) | Yes | Yes | Yes | No |
| Carrying user data to another computer | Backup and restore (ADR-0029) | Backup and restore | Container of the workspace | Backup and restore |
| Privileged operations added | None | None | Creating, attaching, mounting, and detaching the container, which are operations of root (fact 5) | None |

### 4.2 The portable workspace

The purpose of the portable workspace is met by its mechanism only in part.

1. **One state, no history.** The container holds the last synchronized state. A file that was damaged or deleted before the last synchronization is lost in the container as well. An interrupted synchronization leaves a mixture of two states, and the tool has no comparison by checksum with which the result could be verified (fact 6). FR-BKP-003 and FR-BKP-004 require verification and an intact previous backup.
2. **Privilege.** The container is created, attached, and mounted by root (fact 5). The function would add privileged operations to a workflow that a user otherwise performs without privilege. ADR-0029 evaluates the same container as its alternative C and reaches the same finding.
3. **Format.** The container is a volume format of OpenBSD (fact 5). The data is read on a computer that runs OpenBSD, by a person with root privilege there.
4. **Network interface files.** An interface file applies to another computer only when that computer has a network adapter with the same driver name and unit number (fact 7). Copying the files also places a second copy of the wireless passphrases on removable storage, outside the files in which FR-NET-008 keeps them.
5. **Restore at the start of a live session.** The restore depends on alternative C as a whole. Without a live desktop the workspace has no place in which it is used.

Backup under ADR-0029 serves the same purpose with the properties that the workspace lacks: the repository is encrypted and authenticated by the engine, keeps earlier snapshots, is verified after every run, is written and read by the user without privilege, and is restorable on an OpenBSD system without kulea OS. Settings that are stored in the home directory travel with the data. System settings, among them the network interface files, do not.

### 4.3 Security evaluation

1. **Exposure.** In alternative A the environment that receives the disk passphrase and writes the target disk has no network connection and runs no application that processes content from other sources. In alternatives B and C the same passphrase is typed in a session that runs a web browser and other applications in the state of the day on which the image was built (fact 4). The age of that software grows over the time in which a medium is in use.
2. **Trust boundary.** The boundary between the installation environment and the target disk (TB-6) has one input in alternative A, the installation plan (ADR-0012). In alternatives B and C everything that the live session processes is on the near side of that boundary.
3. **Persistence.** Alternative C stores user data and wireless passphrases on removable storage and attaches that storage as root at every start. A removable drive that was prepared by another person becomes input to privileged code at start (TB-5).
4. **Limits of alternative A.** The single-purpose environment is not authenticated at start. A person who alters the media after their verification controls the installation. The verification of the image before writing is the control ([KOS-SEC-06](../security/supply-chain.md)).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The baseline release has no live desktop medium (fact 1). Alternatives B and C add a product form that OpenBSD does not provide and that departs from the start procedure of the base system for a complete desktop (facts 2 and 3). Alternative A departs from it for one program. |
| DP-2 Reuse before authoring | Alternative A reuses the Backup function for portability. Alternative C authors a container workflow, a synchronization scheme, and a restore step. |
| DP-4 One clear workflow for each task | With alternative A, user data is protected and moved by one workflow, Backup. Alternative C adds a second workflow for an overlapping purpose. |
| DP-5 Safe defaults, explicit changes | Alternative A configures no network and starts no general application in the environment that handles the disk passphrase. |
| DP-6 Least privilege | Alternative C adds privileged operations for the container. Alternatives A, B, and D add none. |
| DP-8 Fail safe, stay recoverable | Recovery is provided by the installer environment of the baseline release on the media in every alternative (FR-BKP-008). A live desktop is not required for it. |
| DP-13 Sustainable pace with upstream | Alternatives B and C add a second desktop configuration to qualify for every baseline and every reference machine. Alternative A adds the start configuration of one program. |

## 5. Maintenance implications

Under alternative A the project maintains the start configuration of the installation environment and reviews it against the start script of every new baseline, as ADR-0012, section 5, describes. The environment contains the X server, the GUI toolkit, the accessibility services, and the two programs of the installation. Its qualification is part of the installation acceptance tests.

Under alternatives B and C the project would qualify the complete default desktop in a second form for every release: the session, every default application, and the hardware functions of every reference machine, each on a read-only root with memory filesystems. A change in any package that writes outside the home directory can break that form without affecting the installed system. Alternative C adds the container workflow with its privileged operations and its own interruption cases to the workflows that require a model and fault injection ([KOS-SEC-04](../security/formal-methods.md)).

The decision is independent of the outcome of ADR-0012. When the graphical installation path is not confirmed by its validation tasks, the media start the installer environment of the baseline release, which is single-purpose by its nature (fact 1), and this decision holds unchanged.

## 6. Selected approach

**Decision:** Installation media carry a single-purpose installation environment. A persistent live desktop is not part of the first general release. Portability of user data is provided by encrypted backup and restore.

The approach is alternative A, with these rules:

1. **Single purpose.** The environment that the amd64 media start by default runs the Installer, the installation back end, and the services that these two need. It contains no desktop profile and no application of the default application set.
2. **No persistence.** A session writes nothing to the media and keeps nothing between two starts (KOS-ARC-05, section 2.2).
3. **No network.** The environment configures no network interface. Network access is set up after the first sign-in (FR-FBS-002).
4. **Hardware information.** The purpose of trying the hardware before installation is served by the hardware summary of the Installer and by the property that canceling before the confirmation leaves every disk unmodified (FR-INS-003, FR-INS-005).
5. **Recovery.** Recovery from the media uses the installer environment of the baseline release (FR-BKP-008, KOS-ARC-05, section 7.5). The media carry no rescue desktop.
6. **Portability of user data.** A person moves their data to another computer, or keeps it across a new installation, with Backup: a backup to removable storage on the first system and a restore on the second (ADR-0029, KOS-ARC-05, section 9). The repository is restorable on an OpenBSD system without kulea OS.
7. **What does not travel.** System settings are not part of a backup. Network interface files, wireless passphrases, accounts, and installed software are set up on the new system. No kulea OS component copies a network interface file to removable storage.
8. **Scope.** A general-purpose live desktop, with or without persistent storage, is not part of the first general release (NG-14). A later proposal for one is a new decision that addresses the start on a read-only root, the age of the software on the medium, the memory use of a session without swap, and the qualification of the second configuration (facts 2 to 4).
9. **Independence from ADR-0012.** When the standard installer path becomes the installation path of the first general release, rules 1 to 3 describe the installer environment of the baseline release, and rules 4 to 8 apply unchanged. The hardware information of rule 4 is then the output of the text installer.

## 7. Consequences

1. A person cannot use the kulea OS desktop on a computer before installing it. The hardware summary of the Installer and the published qualification records of [KOS-OPS-03](../operations/hardware-qualification.md) are the information that is available before an installation.
2. The media offer no graphical environment for repairing a system or for reaching the data of a system that does not start. The means are the text installer environment and a backup made beforehand. The text environment is in English and has no assistive functions (KOS-ARC-05, section 11).
3. The default applications are on the media once, as packages. The image size is bounded by NFR-PRF-003.
4. Moving to another computer is an installation followed by a restore. Wireless networks are joined again, and system settings are made again. The user guide describes the procedure and names what does not travel.
5. The project qualifies each desktop profile in one form, the installed one.
6. The "portable workspace" of the original drafts is not built. Its purpose is served by Backup, whose repository format is not specific to kulea OS.
7. The decision records non-goal NG-14 for the first general release. It does not exclude a live desktop for a later release.

## 8. Verification requirements

No validation task decides this ADR. The following requirements apply to the implementation and to every release.

1. The inventory of each installation image MUST show that the installation environment contains no desktop profile package and no package of the default application set.
2. The installation acceptance tests MUST show for every release that a session of the installation environment, with and without an installation, leaves every partition of the media bit-identical to the image.
3. The installation acceptance tests MUST show that no network interface is configured in the installation environment and that the environment opens no network connection.
4. A test MUST show the move of user data for every release: a backup on one installation, a restore on a second installation on a different machine, and equal content of the restored home directory.
5. An inspection of the Backup front end MUST show that the content of a backup is limited to the home directory of the signed-in user and contains no file of `/etc`.
6. The user guide MUST document the move to another computer, the restore on an OpenBSD system without kulea OS, and the list of settings that do not travel.
7. Facts 1 to 3 of section 1 MUST be re-verified in the baseline adoption procedure of every baseline release. A change is recorded as input for a later decision on a live desktop.

## 9. Supporting references

- [S-OB-FAQ-INSTALL], [S-SRC-TREE], [S-SRC-IMG-AMD64], [S-SRC-RC], [S-SRC-REORDER-KERNEL], [S-SRC-KERNCONF], [S-OB-FAQ-DISK], [S-MAN-BIOCTL], [S-MAN-SOFTRAID], [S-MAN-OPENRSYNC], [S-MAN-HOSTNAME-IF]
- [KOS-PMG-02](../project/decisions.md), sections 5.3 and 5.4 (register entry and dependencies)
- [KOS-FND-02](../foundation/vision.md) (NG-14)
- [KOS-ARC-05](../architecture/install-boot-storage.md), sections 2, 7.5, and 9
- ADR-0001, ADR-0012, ADR-0029

<!-- source-links -->
[S-MAN-BIOCTL]: ../reference/sources.md#s-man-bioctl
[S-MAN-HOSTNAME-IF]: ../reference/sources.md#s-man-hostname-if
[S-MAN-OPENRSYNC]: ../reference/sources.md#s-man-openrsync
[S-MAN-SOFTRAID]: ../reference/sources.md#s-man-softraid
[S-OB-FAQ-DISK]: ../reference/sources.md#s-ob-faq-disk
[S-OB-FAQ-INSTALL]: ../reference/sources.md#s-ob-faq-install
[S-SRC-IMG-AMD64]: ../reference/sources.md#s-src-img-amd64
[S-SRC-KERNCONF]: ../reference/sources.md#s-src-kernconf
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-REORDER-KERNEL]: ../reference/sources.md#s-src-reorder-kernel
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
