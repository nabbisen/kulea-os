# ADR-0031: Removable media handling

| Field | Value |
|---|---|
| Decision ID | ADR-0031 |
| Title | Removable media handling |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-039 | 2026-12-09, with an addition of 2026-12-12 (record of VT-039). The sources of section 1 that are manual pages, files of the source tree, or files of the ports tree were checked against OpenBSD 8.0, and [KOS-REF-02](../reference/sources.md) states the result for each of them. Fact 8 and the table of section 4.5 were corrected with version 0.3.0: the amd64 and i386 kernels of OpenBSD 8.0 contain read-only NTFS code. |
| Result of VT-013 | 2026-12-16, on OpenBSD 8.0 in guests of the test rig (record of VT-013). The task examined both session variants of fact 9 for the power actions and the lock. It did not choose between them: the choice is a decision of gate G1 under ADR-0009, section 6, rule 5, together with this ADR. The task attached no removable storage. |

## 1. Context

A person attaches a USB drive or a memory card, uses its files in the file manager, and removes it without losing data (UC-09). On OpenBSD this workflow has no ready-made graphical path. This ADR selects the software that mounts and unmounts removable storage on kulea OS, the mount options, and the filesystem types that the product states as supported.

The following facts were verified in the manual pages, the source tree, the ports tree, and the source archive of the packaged automounter. The trees that were read are newer than the 8.0 release. VT-039 checked the facts that were read from the manual pages and the trees against the release, and [KOS-REF-02](../reference/sources.md) states the result for each of these sources. The source archive of the automounter is not among them. The corrections that followed were made with version 0.3.0.

1. **Mounting requires root.** The manual pages of `mount(8)` and of the system controls describe no setting that lets an account without privilege mount a filesystem ([S-MAN-MOUNT], [S-MAN-SYSCTL2]).
2. **Device events.** `hotplugd(8)` is disabled by default. When enabled, it runs `/etc/hotplug/attach` and `/etc/hotplug/detach` as root with the device class and the device name as arguments. The event device has one reader at a time and is readable by root only ([S-MAN-HOTPLUGD], [S-SRC-HOTPLUGD], [S-SRC-HOTPLUG], [S-SRC-MAKEDEV-NODES], [S-SRC-RC-CONF]).
3. **No volume service.** The ports tree contains no udisks2, and the file manager of the default profile has no volume management of its own on OpenBSD ([S-PORTS-TREE]; [KOS-ARC-04](../architecture/desktop.md), sections 2.3 and 5.5).
4. **Two packaged tools for `hotplugd(8)`.** The ports tree contains `toad` 1.15 and `hotplug-diskmount` 1.0.2 ([S-PORTS-TOAD]).
5. **Behavior of `toad`**, read in its source ([S-TOAD-SRC]):
   1. Its package installs the two hook scripts of fact 2 through the sample mechanism and depends on ConsoleKit and a D-Bus binding.
   2. It runs as root. It asks ConsoleKit over the system message bus for the active session, and accepts a session that is active, belongs to an account with a user ID from 1000 to 60000, and has an X display. Without such a session it mounts nothing.
   3. It mounts with the options `nodev`, `nosuid`, and `noexec`, at `/run/media/<login>/<name>`. The mount point belongs to the user and has the mode 0700. It creates `/run` and `/run/media` on the root filesystem and removes them when they are empty.
   4. It handles partitions of the types FAT, NTFS, FFS, ext2fs, ISO 9660, and UDF. For NTFS it uses the program of the `ntfs-3g` package when that program accepts the partition. It contains no handling of exFAT.
   5. When a mount fails with the message that asks for a filesystem check, it runs `fsck -y` on the device as root and tries again. When that fails, it mounts read-only and notifies the user.
   6. For each mount it writes a polkit rule file below `/etc/polkit-1/rules.d` that lets the local active user run `pkexec /sbin/umount` for that mount point. Its documentation states that it does nothing unless ConsoleKit and polkit are set up and running.
   7. Its detach handler removes the rule files and the unused mount directories. It does not unmount.
   8. It does not examine the state of a screen locker.
   9. A separate daemon of the package polls optical drives every 8 seconds.
6. **Unmounting from the file manager.** The GLib library of the ports tree is patched so that an unmount request of an application runs `pkexec /sbin/umount` for the mount point ([S-PORTS-GLIB2]). The rule of fact 5.6 authorizes that command.
7. **Behavior of `hotplug-diskmount`.** An administrator writes the hook script with a fixed login name. The tool mounts partitions below `/vol` for that account ([S-PORTS-TOAD]). Unmounting remains a root operation (fact 1).
8. **Filesystems of the base system.** FAT is mounted read-write, and the files appear with the owner, group, and permission mask of the mount point ([S-MAN-MOUNT-MSDOS]). The ext2 code mounts read-write only filesystems whose features are limited to a small set, mounts filesystems with extents and related ext4 features read-only, and refuses filesystems with any other incompatible feature ([S-SRC-EXT2FS]). The NTFS code is read-only. In OpenBSD 8.0 the GENERIC kernels of amd64 and i386 are built with it, and the kernel of arm64 is not. The development tree removed the option after the release ([S-MAN-MOUNT-NTFS]). The base system has no exFAT code. The packages `ntfs-3g` and `exfat-fuse` provide both through FUSE ([S-PORTS-FUSE]).
9. **Session design.** KOS-ARC-04, section 5.1, describes two variants of the session: variant A without session tracking, and variant B with ConsoleKit2 and polkit. VT-013 examined both, and the choice between them is made at gate G1. The packages of ConsoleKit2, polkit, and D-Bus are installed in both variants as dependencies of the desktop environment, and the system message bus is enabled in both.

The original drafts contain no proposal for removable storage.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-FIL-002 | A local session user attaches removable storage, accesses it in the file manager, and detaches it so that all data are written before removal is indicated as safe, without administrator authentication. |
| FR-FIL-003, NFR-SEC-010 | Removable storage is mounted with options that prevent device files and set-user-ID programs on it from taking effect. |
| FR-FIL-004, FR-DOC-004 | FAT is supported for reading and writing. For each other filesystem type the documentation states whether it is supported for reading, for reading and writing, or not at all. |
| FR-FIL-005 | Unreadable storage is reported, and a read-only mount is identified. |
| NFR-SEC-005, NFR-SEC-012 | Privileged code is confined, and input is validated at the privilege boundary. |
| NFR-CMP-004 | No kulea package installs a file at a path that an official package owns. |
| NFR-PRF-005 | Background components do not poll with a short period. |
| TB-5 | Removable media cross the boundary between physical access and the system ([KOS-SEC-01](../security/threat-model.md)). |
| AR-10, NFR-MNT-001, DP-2, DP-3 | The component inventory is bounded. Existing software is preferred to new software, and fewer parts to more. |

## 3. Alternatives considered

- **A. `toad` with `hotplugd(8)`.** The packaged automounter is installed, `hotplugd` is enabled, and storage is mounted at attachment for the user of the active session. The file manager unmounts through polkit.
- **B. `hotplug-diskmount` with `hotplugd(8)`.** The other packaged tool, with a hook script that the default configuration writes.
- **C. Mounting through the Privileged Helper.** `hotplugd` is enabled with hook scripts of the project that pass each event to the Session Agent. The Session Agent announces the storage, and on the request of the user asks the helper for operation OP-06, which validates the device and mounts or unmounts it. The local session user is identified by the session record of [KOS-SEC-03](../security/privilege-trust.md), section 6.
- **D. Manual mounting only.** No automation. The user guide documents `mount(8)` and `umount(8)` with `doas(1)`.

## 4. Technical and security evaluation

### 4.1 Comparison

| Criterion | A | B | C | D |
|---|---|---|---|---|
| FR-FIL-002: attach without administrator authentication | Met when the session is registered with ConsoleKit (fact 5.2). In a session of variant A nothing is mounted. | Met for one fixed account only | Met | Not met |
| FR-FIL-002: detach without administrator authentication | Met through the file manager when polkit runs (facts 5.6 and 6) | Not met | Met through the Session Agent. The unmount control of the file manager is not served without polkit. | Not met |
| FR-FIL-003: mount options | `nodev`, `nosuid`, and in addition `noexec` | Options of the tool, set in the hook script | `nodev` and `nosuid`, fixed in the helper | Whatever the administrator types |
| Privileged code that the project maintains | None | A hook script | The validation of the device and the mount call in the helper, two hook scripts | None |
| Root programs that process data from the device, beyond the kernel | `fsck(8)` with automatic repair, and the FUSE program for NTFS | The tool | None in the default design. The helper runs no filesystem check. | Whatever the administrator runs |
| When a filesystem is mounted | At attachment, while a session is active. The screen locker is not examined (fact 5.8). | At attachment | On the request of the user in the unlocked session | On a command |
| Additional requirements on the session | ConsoleKit registration and polkit (variant B of KOS-ARC-04) | None | The session record of the project | None |
| Files created outside the locations of the project | `/run/media`, polkit rule files, and the hook scripts, all by an official package | `/vol`, the hook script by kulea OS | A mount directory in a location assigned to the project, hook scripts by kulea OS (DEV-07) | None |
| exFAT | Not handled (fact 5.4) | Not examined | Possible with the FUSE package, as a later addition | Manual |

### 4.2 Alternative A

1. **Reuse.** The alternative adds no code of the project. The tool, its hook scripts, and the patched library are maintained in the ports tree, and the packages that the tool depends on are installed in any case (fact 9).
2. **Coupling to the session decision.** The tool acts only for a session that ConsoleKit reports as active, and the file manager unmounts only through polkit. Both hold in variant B of the session design and not in variant A. Alternative A is therefore available only if variant B is chosen. This coupling is the main finding of the evaluation.
3. **Hook scripts.** The scripts of DEV-07 are sample files of the official package. kulea OS installs no file at these paths (NFR-CMP-004) and cannot add an action of its own to them. Notifications are those of the tool, sent through the session bus.
4. **Filesystem check as root.** For a filesystem that is not clean, the tool runs `fsck -y` as root on a device that a person attached (fact 5.5). The check programs parse and rewrite on-disk structures from an untrusted device (TB-5), and the repair changes the device without a question to the user.
5. **Mounting while the screen is locked.** The tool mounts whenever a session is active. A device attached to a locked computer is mounted, which presents its on-disk structures to the filesystem code of the kernel without an action of the signed-in user.
6. **`noexec`.** The tool mounts with `noexec`, which is stricter than FR-FIL-003 requires. Programs and scripts on the storage cannot be started from it.
7. **Polling daemon.** The daemon of fact 5.9 serves optical drives, which no requirement names. It is not enabled (NFR-PRF-005).

### 4.3 Alternatives B and D

1. **B** mounts for one account that is named in the script, whoever is signed in, and gives that account no way to unmount. It does not meet FR-FIL-002 on a computer with more than one account, and not its detach clause on any computer.
2. **D** leaves a routine task of a desktop computer to the terminal and an administrator. It does not meet FR-FIL-002. It remains the documented procedure for filesystems that the selected alternative does not handle.

### 4.4 Alternative C

1. **Independence from the session decision.** The alternative needs neither ConsoleKit nor polkit. It identifies the user by the session record that the Privileged Helper uses for its other class A operations.
2. **Explicit request.** Storage is mounted when the user asks for it in the unlocked session. A device attached to a locked computer is not mounted.
3. **No repair.** The helper mounts and unmounts. A filesystem that the kernel does not mount read-write is mounted read-only where the kernel permits it, and the state is reported (FR-FIL-005). The user guide gives the procedure for a check with `fsck(8)`.
4. **Cost.** The validation of the device is new privileged code: the helper accepts only a device that the kernel reports as attached through a removable bus, that is no part of the installed system, and that carries a filesystem type of the supported list. The operation has no authentication, so this validation is the whole control. The Session Agent needs the list of attached storage and the detach control, because the unmount control of the file manager does not work without polkit (fact 6).
5. **Maintenance.** The alternative adds an operation to the catalog, two hook scripts, user interface in the Session Agent, and their tests, for every release.

### 4.5 Filesystem support

The table is the statement that FR-FIL-004 requires. The column "kulea OS" gives the result that the documentation states, subject to VT-021.

| Filesystem | Base system | Alternative A | kulea OS |
|---|---|---|---|
| FAT (FAT12, FAT16, FAT32) | Read and write. Files appear with the owner and permission mask of the mount point ([S-MAN-MOUNT-MSDOS]). | Mounted read-write | **Read and write** |
| ext2 | Read and write, for the supported feature set ([S-SRC-EXT2FS]) | Mounted | Read and write. Ownership and permissions are those stored on the filesystem. |
| ext3 | As ext2 when the journal needs no recovery. Read-only when it does ([S-SRC-EXT2FS]). | Mounted | Read and write after a clean detach on the other system. Read-only otherwise. |
| ext4 | Read-only when the incompatible features are limited to extents, flexible block groups, and meta block groups. Refused with any other incompatible feature, among them the 64-bit feature ([S-SRC-EXT2FS]). | Mounted read-only, or reported as not mountable | Read-only for the feature set named, not supported otherwise. VT-021 records the result for filesystems created with the default options of current Linux distributions. |
| NTFS | Read-only, in the GENERIC kernels of amd64 and i386 of OpenBSD 8.0 only ([S-MAN-MOUNT-NTFS]) | Mounted through `ntfs-3g` when that package is installed | Not supported in the default configuration. With the `ntfs-3g` package: read and write through FUSE. On amd64 the kernel of OpenBSD 8.0 can mount NTFS read-only; whether the automounter of alternative A does so without `ntfs-3g` is recorded by VT-021 (section 8). |
| exFAT | No code | Not handled | Not supported in the default configuration. With the `exfat-fuse` package: manual mounting. |
| ISO 9660, UDF | Read | Mounted | Read |
| FFS | Read and write | Mounted. Subject to the filesystem check of section 4.2, item 4. | Read and write. Ownership and permissions are those stored on the filesystem. |

Whether the default package set contains `ntfs-3g` is decided with the default application set ([ADR-0030](0030-default-application-set.md)).

### 4.6 Mount options, mount point, and safe removal

These properties are required of whichever alternative is selected.

1. **Options.** Every mount of removable storage has `nodev` and `nosuid` (FR-FIL-003). `noexec` is applied in alternative A because the tool applies it. The project owner decides with this ADR whether `noexec` is also specified for alternative C.
2. **Mount point.** The mount point belongs to the local session user and has the mode 0700, so that other accounts do not read the storage. For FAT, the files then belong to that user (fact 8). For ext2 and FFS, the ownership stored on the filesystem applies, and files of another user ID are not writable. The user guide states this.
3. **One user.** Storage is mounted for the local session user only. An account that is signed in remotely or on another console receives no mount.
4. **Detach.** Removal is indicated as safe only after `umount(8)` has returned without error for every mounted partition of the device, at which point the data are written. When the unmount fails because a file is open, the indication names the reason and the storage stays mounted.
5. **Removal without detach.** Data that were not written are lost, and the filesystem can be left in a state that needs a check. No alternative prevents this. The mount directories and rule files are cleaned up at the detach event.
6. **Read-only and unreadable storage.** A read-only mount is identified in the notification and in the file manager. Storage without a mountable filesystem is reported with its device name (FR-FIL-005).

### 4.7 Security evaluation

1. **Common exposure.** In every alternative the filesystem code of the kernel reads structures from a device that a person attached. A crafted filesystem that exploits a defect of that code is outside what a mount option prevents. The alternatives differ in when the code is reached: at attachment in A and B, on a request in the unlocked session in C.
2. **Additional root code in A:** the automounter itself, written in Perl and run as root for every disk event, and `fsck(8)` with automatic repair. The automounter takes its input from the kernel event, the disklabel of the device, and ConsoleKit.
3. **Additional root code in C:** the validation and the mount call of the helper, inside its `pledge(2)` and `unveil(2)` confinement.
4. **Authorization.** In A, the polkit rule of a mount permits one command for the local active user and is removed at detach. In C, the helper checks the session record for every request.
5. **Not covered.** Devices that present themselves as keyboards or network adapters, and devices with direct memory access, are subjects of KOS-SEC-01 and not of this decision.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | Both A and C use `hotplugd(8)` and `mount(8)` as shipped. A uses an official package unchanged. |
| DP-2 Reuse before authoring | A reuses a packaged tool. C authors a helper operation and user interface for a function that a packaged tool provides. |
| DP-3 Fewer parts | A adds no component of the project and depends on ConsoleKit and polkit at run time. C adds project code and removes that dependency. |
| DP-5 Safe defaults, explicit changes | `nodev` and `nosuid` in both. A mounts without a user action, C on request. |
| DP-6 Least privilege | A runs a root program and a repairing filesystem check for each attachment. C confines the privileged step to the helper. |
| DP-8 Fail safe, stay recoverable | Removal is indicated as safe only after a successful unmount. |
| DP-10 Evidence before claims | The filesystem table states only what the code shows, and VT-021 observes each row before publication. |

## 5. Maintenance implications

1. **Alternative A.** Each baseline adoption checks the version of the tool, repeats VT-021 as a conformance test, and repeats the test of the hook interface (entry UI-23 of the upstream interface inventory, [KOS-ARC-02](../architecture/openbsd-integration.md), section 7). Defects of the tool are reported to its maintainers. The project has no control over its release schedule.
2. **Alternative C.** The project maintains the operation, its validator, the hook scripts, and the user interface, and reviews the validator as privileged code at each release.
3. **Both.** The filesystem table is verified against the code of each new baseline release, because the feature masks of the ext2 code and the kernel configuration change between releases.
4. **Documentation.** The user guide carries the filesystem table, the ownership rule for ext2 and FFS, the consequence of `noexec`, and the manual procedure for filesystems outside the table (FR-DOC-004).

## 6. Selected approach

**Recommendation:** The packaged automounter for `hotplugd(8)`, with restrictive mount options, subject to validation. The alternative is mounting through the Privileged Helper.

1. Alternative A is the proposed approach: the `toad` package in the default package set, `hotplugd` enabled (DEV-02), the hook scripts of the package in place (DEV-07), and the polling daemon of the package not enabled.
2. The approach is conditional. It is adopted only if all of the following hold at the decision gate:
   1. Gate G1 selects the session variant with ConsoleKit registration and polkit, for reasons of its own.
   2. VT-021 shows attach, use, and detach of FAT storage for the local session user without administrator authentication, with `nodev` and `nosuid` in effect.
   3. VT-021 shows that removal is indicated as safe only after the unmount.
   4. The project owner accepts the two properties of section 4.2 that the project cannot configure: the automatic filesystem check as root, and mounting while the screen is locked.
3. If a condition does not hold, alternative C is specified: operation OP-06 is defined in the catalog of KOS-SEC-03, the mount directory is added to [KOS-ARC-08](../architecture/configuration.md), section 3, and the hook scripts of DEV-07 become files of a kulea package.
4. In both cases the mount options, the mount point rule, and the removal rule of section 4.6 apply, and the filesystem table of section 4.5 is published with the results of VT-021.
5. Alternative D is the documented procedure for filesystems that the table lists as not supported in the default configuration.

Condition 1 is the point at which the evidence of this ADR bears on the recommendation. KOS-ARC-04 prefers the session without session tracking, and in that session the packaged automounter mounts nothing. The decisions of this ADR and of [ADR-0009](0009-default-desktop-profile-xfce.md) are therefore taken together, and VT-013 and VT-021 are evaluated together.

## 7. Consequences

1. With alternative A, removable storage appears in the file manager at attachment and is unmounted from the file manager. The product depends on ConsoleKit and polkit for this function, and programs on the storage cannot be executed from it.
2. With alternative A, the directory `/run/media` and rule files below `/etc/polkit-1/rules.d` exist while storage is mounted. Both are created by a program of an official package.
3. With alternative C, the project maintains one more privileged operation, and the detach control is in the Session Agent and not in the file manager.
4. exFAT storage, which cameras and large memory cards use, is not attached automatically in the first general release under either alternative. The documentation states this at a prominent place (FR-DOC-004).
5. ext4 storage from a current Linux installation is read-only or not mountable.
6. `hotplugd` joins the default service set under A and under C (KOS-ARC-07, section 2).

## 8. Verification requirements

VT-021 MUST show, on the baseline release and on at least one Tier 1 reference machine, with USB storage and with a memory card reader where the machine has one:

1. For each row of section 4.5: whether the storage is mounted, in which mode, with which options as `mount(8)` reports them, and with which owner and permissions of the mount point and of the files.
2. That a device file and a set-user-ID program placed on the storage do not take effect (FR-FIL-003).
3. That the local session user attaches and detaches FAT storage without administrator authentication, and that an account that is not the local session user receives no mount (FR-FIL-002).
4. That the indication of safe removal follows the successful unmount, and what is indicated while a file on the storage is open.
5. The state of the filesystem, of the mount directory, and of applications with open files after removal without detach.
6. The behavior for storage with a filesystem that is not clean, including whether a filesystem check runs, as which user, and what it changes.
7. The behavior when storage is attached while the screen is locked, and when no user is signed in.
8. The behavior in a session without ConsoleKit registration and without polkit.
9. The behavior for storage with several partitions and for storage without a partition table.
10. The messages for unreadable storage and for read-only mounts (FR-FIL-005).

The acceptance tests of FR-FIL-002 to FR-FIL-005 MUST run for every release candidate on each Tier 1 reference machine. The comparison of the filesystem table with the kernel sources MUST be part of each baseline adoption. If alternative C is specified, its device validator MUST be covered by property-based tests and by the review of privileged code ([KOS-SEC-05](../security/verification-testing.md)).

Validation tasks required before acceptance: **VT-021**, evaluated together with **VT-013**.

## 9. Supporting references

- [S-MAN-MOUNT], [S-MAN-SYSCTL2], [S-MAN-HOTPLUGD], [S-MAN-MOUNT-MSDOS], [S-MAN-MOUNT-NTFS]
- [S-SRC-HOTPLUGD], [S-SRC-HOTPLUG], [S-SRC-MAKEDEV-NODES], [S-SRC-RC-CONF], [S-SRC-EXT2FS]
- [S-PORTS-TREE], [S-PORTS-TOAD], [S-TOAD-SRC], [S-PORTS-GLIB2], [S-PORTS-FUSE]
- KOS-ARC-04, sections 2.3, 5.1, and 5.5; [KOS-ARC-07](../architecture/network-services.md), section 2; KOS-ARC-08, sections 3 and 6; KOS-SEC-03, sections 4 and 6; KOS-ARC-02, sections 6 and 7; ADR-0009; [ADR-0008](0008-privilege-elevation-model.md)

<!-- source-links -->
[S-MAN-HOTPLUGD]: ../reference/sources.md#s-man-hotplugd
[S-MAN-MOUNT]: ../reference/sources.md#s-man-mount
[S-MAN-MOUNT-MSDOS]: ../reference/sources.md#s-man-mount-msdos
[S-MAN-MOUNT-NTFS]: ../reference/sources.md#s-man-mount-ntfs
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-PORTS-FUSE]: ../reference/sources.md#s-ports-fuse
[S-PORTS-GLIB2]: ../reference/sources.md#s-ports-glib2
[S-PORTS-TOAD]: ../reference/sources.md#s-ports-toad
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-SRC-EXT2FS]: ../reference/sources.md#s-src-ext2fs
[S-SRC-HOTPLUG]: ../reference/sources.md#s-src-hotplug
[S-SRC-HOTPLUGD]: ../reference/sources.md#s-src-hotplugd
[S-SRC-MAKEDEV-NODES]: ../reference/sources.md#s-src-makedev-nodes
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-TOAD-SRC]: ../reference/sources.md#s-toad-src
