# ADR-0013: Storage layout and full-disk encryption defaults

| Field | Value |
|---|---|
| Decision ID | ADR-0013 |
| Title | Storage layout and full-disk encryption defaults |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G2 |
| Result of VT-008 | 2026-12-30, in the upgrade from OpenBSD 7.9 to 8.0 in a guest of the test rig, on the automatic layout of the release on a disk of 40 GiB and with a working set of packages (record of VT-008, rows U-1 and S-1 to S-4). Section 8, item 7: `sysupgrade(8)` passed its space check on a system with every base patch of 7.9, with `/usr` at 41 to 47 %; at 92 % it refused. The upgrade used 813,154 KiB of `/home` for the sets and, at its largest, 600,808 KiB of `/usr/local` beside the installed packages. `/usr` held 1,563,596 KiB before the upgrade, 1,937,550 after the first start of 8.0, and 1,694,734 after the completion. What `/` and `/usr` hold while the upgrade environment writes was not measured. |
| Result of VT-010 | 2026-12-28, on OpenBSD 8.0 in a guest of the test rig (record of VT-010, rows I-1 and I-6). Section 6, rule 4, on `/usr/local`: a working set of 337 packages took 4.46 GiB. The automatic layout of the baseline release on a disk of 40 GB gave `/usr/local` 4.67 GiB, so that the installation ended in the space reserved for `root` and an update was refused for lack of space. The template of VT-004 therefore does not take the size of the automatic layout for this partition. |
| Result of VT-001 | 2027-01-01, on OpenBSD 8.0 in guests of the test rig, with a prototype of the installation back end and with one program of the installer file tree replaced (record of VT-001; header of ADR-0012). Section 6, rule 11: both checks are needed. The read-back held for an installation without and with encryption. With encryption selected and a volume assembled, the prototype refused before the run. Started all the same, the script asked nothing about encryption: with the volume on the target disk it wrote a new partition table under the assembled volume and failed; with the volume on another disk it installed without encryption, ended with status 0 and its completion marker, and only the read-back noticed. A volume with a passphrase that an earlier installation had left on the target was not assembled at the start, and the installation on that disk completed; a volume with a key disk, made for the test, was assembled at the start with the key disk attached, and the prototype refused. |

## 1. Context

The Installer creates the storage layout without asking partitioning questions (FR-INS-021) and offers encryption of the installed system (FR-INS-008). This decision fixes the layout, the rules by which it is sized, and the default for disk encryption. The installation workflow that applies it is decided in ADR-0012 and specified in [KOS-ARC-05](../architecture/install-boot-storage.md).

The following verified facts bear on the choice.

1. **Automatic allocation.** `disklabel(8)` distributes the free space of a disk into a set of partitions. For more than 10 GB of free space the documented set is `/` (150 MB to 1 GB), swap (80 MB to 256 MB), `/usr` (1.5 GB to 30 GB), `/home` (1 GB to 300 GB), `/tmp` (120 MB to 4 GB), `/var` (80 MB to 4 GB), `/usr/X11R6` (384 MB to 1 GB), `/usr/local` (1 GB to 20 GB), `/usr/src` (2 GB to 5 GB), and `/usr/obj` (8 GB to 10 GB). The set is replaced by a template given with the option `-T`. A template line names a mount point or one of the tokens `RAID` and `SWAP`, a size or size range, and a percentage share of the remaining space, and the last partition receives all remaining space up to its maximum ([S-MAN-DISKLABEL]). The built-in set adjusts the swap size to the installed memory, and a template does not ([S-SRC-DISKLABEL]).
2. **Installer interface.** In unattended mode the installation script reads the address of a template from the response file and applies it to the root disk with `disklabel -T` ([S-SRC-INSTALL-SUB], [S-MAN-AUTOINSTALL]).
3. **Mount options.** The installation script mounts every filesystem except `/` with `nodev`, mounts every filesystem except `/`, `/usr`, `/usr/X11R6`, and `/usr/local` with `nosuid`, and adds `wxallowed` to the filesystem on which `/usr/local` resides ([S-SRC-INSTALL-SUB]).
4. **Upgrade constraints.** `sysupgrade(8)` stops when the filesystem that holds `/usr` is 90 % full or more. Its manual states that the accumulation of old files in `/usr` is worse when `/usr/local` is on the same filesystem. It stores the file sets of the next release under `/home/_sysupgrade` ([S-SRC-SYSUPGRADE], [S-MAN-SYSUPGRADE]). The upgrade guide asks for a `/usr` partition of at least 1.1 GB in size ([S-OB-80-UPGRADE]).
5. **Patch storage.** `syspatch(8)` keeps an archive of the replaced files for every installed patch under `/var/syspatch` ([S-SRC-SYSPATCH]).
6. **CRYPTO volumes.** The `softraid(4)` CRYPTO discipline encrypts one chunk and is bootable on amd64 and arm64. Disciplines are not stacked ([S-OB-FAQ-DISK], [S-MAN-SOFTRAID]). A volume is opened with one passphrase or with one key disk. `bioctl(8)` changes the passphrase with the option `-P` and reads passphrases from standard input with the option `-s` ([S-MAN-BIOCTL]). This is platform constraint PC-11.
7. **Encryption in the installer.** The installation script asks "Encrypt the root disk with a (p)assphrase or (k)eydisk?" with the default answer "no". When encryption is selected, it writes a partition table, creates one partition of type RAID that covers the OpenBSD area, creates the CRYPTO volume on it, and continues the installation on the volume. In unattended mode the passphrase comes from the response file as plain text and is passed to `bioctl(8)` on standard input ([S-SRC-INSTALL-SUB], [S-OB-75]). This is PC-8. The script skips the encryption step without an error when a `softraid(4)` volume is already assembled ([S-SRC-INSTALL-SUB]).
8. **Start of an encrypted system.** The boot loader asks for the passphrase and reads the kernel from the opened volume ([S-MAN-BOOT8], [S-OB-FAQ-DISK]). The boot loader resides outside the volume. A search of the baseline sources finds no support for UEFI Secure Boot, so the firmware does not verify the boot loader, and the `tpm(4)` driver is not used for key storage ([S-SRC-TREE], [S-MAN-TPM]).
9. **Hibernation.** Hibernation writes the content of memory to the swap partition. The hibernation code compresses the image and contains no encryption of its own. For a swap partition on a CRYPTO volume the image is written through the `softraid(4)` driver. Hibernation fails when the swap space is insufficient, and the manual states no sizing rule ([S-SRC-HIBERNATE]).
10. **Swap encryption.** Pages written to swap are encrypted by default, controlled by the system control `vm.swapencrypt.enable` ([S-MAN-SYSCTL2]).
11. **Original drafts.** The original project drafts propose a minimum of 20 GB of disk and 2 GB of memory, separate filesystems with a root filesystem of about 1 GB, swap of at least the size of memory, a `/usr` filesystem sized for more than 1.1 GB of free space after installation, and optional encryption with a passphrase or a USB key disk.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-INS-004 to FR-INS-007 | The target disk is selected by the user, nothing is written before confirmation, and only the selected disk is modified. |
| FR-INS-008, FR-INS-009 | Encryption with a passphrase is offered. Root, home, and swap lie inside the encrypted volume. The passphrase screen states that data cannot be recovered without the passphrase. |
| FR-INS-021, FR-INS-022 | The layout of KOS-ARC-05, section 4, is created without partitioning questions. A disk below the minimum size is refused. |
| FR-INS-023, FR-INS-024 | Manual partitioning and installation beside another system are optional functions of priority P3. |
| FR-SEC-002 | An administrator changes the disk passphrase in Settings. |
| NFR-SEC-007, NFR-SEC-008 | Secrets are not written outside their defined destination. With encryption selected, every partition except the one that the firmware reads lies inside the CRYPTO volume, and swap encryption stays enabled. |
| NFR-SEC-010 | The mount options and the scope of `wxallowed` of the baseline release are preserved. |
| NFR-PRF-001 | The minimum disk and memory sizes are measured per release and do not exceed 32 GB and 4 GB. |
| NFR-CMP-003, FR-UPD-009, NFR-REL-005 | The release upgrade with `sysupgrade(8)` must find the space it needs, and the Update Manager checks it beforehand. |
| HW-009, FR-DSK-009 | Hibernation on portable computers, with and without disk encryption. |
| O-3, DP-5 | Disk encryption is offered during installation, and the protective configuration is the default. |
| DA-01, DA-02, DA-10 | Erasing the target disk, installing without encryption, and changing the disk passphrase require the distinct confirmation. |

## 3. Alternatives considered

**A. Defaults of the baseline release.** The automatic allocation of `disklabel(8)` is used unchanged, including the filesystems for the system source and its build output. Encryption is offered, and the preselected answer is "no", as in the installation script.

**B. Layout of the baseline release without the source and object filesystems, sized from measurement, with encryption preselected.** A template defines the filesystems `/`, swap, `/tmp`, `/var`, `/usr`, `/usr/X11R6`, `/usr/local`, and `/home`. Its sizes come from measurement of the default installation. Encryption with one passphrase is preselected, and installing without it is a protection-reducing action.

**C. One filesystem and swap.** The whole system and the user data share the root filesystem. Encryption is preselected.

**D. Layout and encryption of the original project drafts.** Separate filesystems with the fixed targets of fact 11, and encryption as an option with a passphrase or a USB key disk.

**E. Mandatory encryption.** The layout of alternative B, and no installation without encryption.

## 4. Technical and security evaluation

### 4.1 Layout

| Criterion | A. Baseline defaults | B. Template from measurement | C. One filesystem | D. Draft targets |
|---|---|---|---|---|
| Space on a small disk | The minimum sizes of `/usr/src` and `/usr/obj` reserve 10 GB for building the system from source, which kulea OS does not do (NG-1). | All space serves the installed system and user data. | All space is shared. | Comparable to B. |
| Mount options (fact 3) | As specified by the baseline release. | Identical to A for every filesystem that both have. | `nodev` and `nosuid` apply to no filesystem, and `wxallowed` applies to the filesystem that also holds user data and temporary files. This weakens protections that NFR-SEC-010 preserves. | As B. |
| Release upgrade (fact 4) | `/usr` is separate from `/usr/local`. | The same, with the `/usr` size chosen so that use stays below 90 % over the maintenance period. | The 90 % check measures the whole disk, so a disk filled with user data blocks the upgrade. | The draft sizes `/usr` by free space at installation. The check of `sysupgrade(8)` is a percentage of the filesystem, and the 1.1 GB of the upgrade guide is a partition size, not free space. |
| Effect of a full `/home` or `/tmp` | The system filesystems stay writable. | The same. | Logs, package operations, and patches fail together with user data. | As B. |
| Swap and hibernation (fact 9) | Sized by the built-in rule of `disklabel(8)`, which is not documented as a hibernation rule. | Sized by a rule of the Installer that takes installed memory and the presence of a battery into account, confirmed by test. | As B. | At least the size of memory, on every computer. |
| Basis of the sizes | Table of the baseline release, intended for general use including source builds. | Measurement of the default installation and its growth (VT-004). | Not applicable. | Fixed numbers without measurement. |
| Similarity to a standard OpenBSD installation | Identical. | Same mount points and options, two filesystems fewer, other sizes. | Different. | As B. |

### 4.2 Encryption

| Criterion | Not preselected (A, D) | Preselected with opt-out (B, C) | Mandatory (E) |
|---|---|---|---|
| Outcome of accepting every default | Data, including saved credentials and network keys, is readable by anyone who obtains the computer or its disk. | Data at rest is protected by the passphrase. | As preselected. |
| Unattended start | Possible. | Not possible with encryption: the passphrase is typed at every start. A user who needs unattended start turns encryption off explicitly. | Not possible on any installation. |
| Loss of the passphrase | Not applicable. | Data is lost. A CRYPTO volume has one passphrase and no second key (fact 6). The Installer states this (FR-INS-009), and the backup workflow is the remedy. | As preselected, for every user. |
| Entry of the passphrase | Not applicable. | At the boot loader, in English, without speech output, before the selected keyboard layout is in effect ([KOS-REQ-04](../requirements/accessibility-localization.md), section 6). | The same limits apply to every user, including users who cannot read the prompt. |
| Single-user mode | Gives a root shell to anyone at the console, because the console is marked secure ([S-MAN-INIT]). | The same shell, reachable only after the volume has been opened. | As preselected. |
| Hibernation image (fact 9) | Written to disk without encryption. | Written inside the CRYPTO volume. | As preselected. |

A key disk (alternative D) replaces the passphrase by key material on a second device. In the graphical workflow it requires the identification and modification of a second disk, which FR-INS-007 excludes, and it introduces a loss case, the key disk itself, that needs its own backup procedure. Whoever holds the computer and the key disk opens the volume without further knowledge.

No alternative protects against a person who modifies the boot loader on the unencrypted part of the disk and then lets the user type the passphrase (fact 8). Disk encryption as selected here protects data on a computer or disk that is lost, stolen, or discarded while switched off or hibernated. It does not protect a running or suspended system, and it does not authenticate the start of the system. These limits are stated in the threat model ([KOS-SEC-01](../security/threat-model.md)).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | B uses the documented template interface and the encryption step of the unmodified installation script. Mount points and mount options are those of the baseline release. |
| DP-3 Fewer parts | B removes two filesystems that the product has no use for and offers one way to open the volume. |
| DP-4 One clear workflow for each task | The user answers one question about storage, whether to encrypt, and is not asked about partitions. |
| DP-5 Safe defaults, explicit changes | With B, accepting every default yields an encrypted system. Installing without encryption is DA-02 and requires the distinct confirmation with the consequence stated. |
| DP-8 Fail safe, stay recoverable | The sizes are chosen so that base patches and the release upgrade find their space over the maintenance period. Loss of the passphrase is not recoverable, which the Installer states before the passphrase is set. |
| DP-10 Evidence before claims | Sizes and minimum resources are published from measurement, not from estimates. The limits of the encryption are stated with it. |
| DP-11 Accessibility and localization from the start | The passphrase prompt of the boot loader is outside the reach of the project. The opt-out of B keeps the product installable for users who cannot use that prompt, at a stated cost. E would exclude them. |

## 5. Maintenance implications

The template and the minimum sizes are re-measured for every baseline release, because the sizes of the file sets and of the default package set change. The measurement is automated as part of the installation rehearsal ([KOS-ARC-02](../architecture/openbsd-integration.md), section 5, step 9). The layout arithmetic of the installation back end is a pure function of disk size, installed memory, battery presence, and the template values, and is verified at assurance level AL4 (KC-02).

The decision depends on four upstream interfaces that are not documented as stable: the template format, the mount options written by the installer, the `bioctl(8)` options and output, and the `fdisk(8)` calls of the installation script. They are entries UI-05 to UI-08 of the upstream interface inventory and are tested for every baseline.

A change of the automatic allocation table in a later OpenBSD release does not change the kulea OS layout by itself. It is reviewed in the baseline adoption, and the template follows it where the reasons of this decision still hold.

## 6. Selected approach

**Recommendation:** Separate filesystems following the layout of the baseline release without the source and object filesystems, sized from measurement. Disk encryption with a passphrase is preselected.

The approach is alternative B, with these rules:

1. **Whole disk.** The graphical Installer installs to one whole disk that the user selects and confirms (DA-01). It creates a GUID partition table with an EFI system partition and one OpenBSD partition, as the installation script does for a whole disk on a UEFI computer. Platform-specific arrangements are specified in KOS-ARC-05, section 6.
2. **Filesystems.** The OpenBSD partition, or the CRYPTO volume when encryption is selected, holds `/`, swap, `/tmp`, `/var`, `/usr`, `/usr/X11R6`, `/usr/local`, and `/home`. No filesystem is created for `/usr/src` and `/usr/obj`. The mount options are those that the installation script assigns (fact 3).
3. **Template.** The sizes are defined by one `disklabel(8)` template per supported architecture, generated by the installation back end and supplied through the response file. `/home` is the last line of the template and receives all remaining space.
4. **Sizing rules.** The template values are derived from measurement under these rules:
   - `/usr` is sized so that its use stays below 90 % after installation, after all base patches of the maintenance period, and after one release upgrade, with the margin that VT-004 and VT-008 establish.
   - `/usr/local` holds the default package set and its updates, with a share of additional space for software that the user installs.
   - `/var` holds the package database, logs, and the archives that `syspatch(8)` keeps for every installed patch.
   - `/` holds the kernels of the file sets, the relinked kernel, and the upgrade kernel `/bsd.upgrade` during a release upgrade, with the margin that VT-004 and VT-008 establish.
   - `/home` must be able to hold the file sets of one release in addition to user data. The Update Manager checks this before an upgrade (FR-UPD-009).
5. **Swap.** Swap is a partition of the same disk or volume. On a computer with a battery, its size is not smaller than the installed memory, so that hibernation has space for its image. On other computers it has the size that the template range gives. The exact rule, including the margin over installed memory, is fixed by VT-004 and VT-005. When the disk cannot hold a swap partition of that size beside the minimum sizes of the filesystems, the Installer creates the smaller swap partition and states that hibernation is not available.
6. **Minimum resources.** The minimum disk size and the minimum memory size of a release are the results of VT-004 for that release, published with it, and at most 32 GB and 4 GB (NFR-PRF-001). No size appears in this decision. The size table of KOS-ARC-05, section 4, is completed from the measurement.
7. **Encryption preselected.** The storage step of the Installer has disk encryption selected. The user sets one passphrase, entered twice (FR-INS-008). The installation script creates the CRYPTO volume. No key disk is offered in the graphical Installer. The standard installer path offers what the installation script offers.
8. **Installing without encryption.** Turning encryption off is action DA-02. The Installer requires the distinct confirmation and states beforehand that all data on the computer, including saved passwords and the hibernation image, is then readable by anyone who has the computer or its disk.
9. **Passphrase.** The Installer states that data cannot be recovered without the passphrase and lets the user display the typed text (FR-INS-009). It accepts for the passphrase only characters that are typed with the same keys at the boot loader prompt and in the selected keyboard layout. The set of such characters per layout is established by VT-005. The passphrase is changed later in Settings through operation OP-36 (FR-SEC-002, DA-10).
10. **No change after installation.** `bioctl(8)` creates a CRYPTO volume as a new, empty volume (fact 6). The choice between an encrypted and an unencrypted system is therefore made at installation, and changing it means installing again and restoring user data from a backup.
11. **Read-back.** After the installation script has finished, the installation back end reads the resulting state and reports success only when the mounted filesystems equal the specified layout and, with encryption selected, the root filesystem resides on a CRYPTO volume whose chunk is on the selected disk (NFR-REL-006). Before it starts the script, it verifies that no `softraid(4)` volume is assembled, because the script would otherwise skip the encryption step (fact 7).
12. **Platform protections.** Swap encryption stays enabled in every configuration. No mount option of the baseline release is relaxed (NFR-SEC-008, NFR-SEC-010).

## 7. Consequences

1. A user who accepts the defaults types the disk passphrase at every start and resume from hibernation, and loses access to the data when the passphrase is lost. Backup is the only remedy, and the Setup Assistant and the user guide say so ([KOS-ARC-05](../architecture/install-boot-storage.md), section 9).
2. The passphrase prompt is the text prompt of the boot loader. It is not localized, has no speech output, and uses the key positions of the boot loader. Users who cannot use it install without encryption, with the consequence stated in rule 8. This limitation is published with every release.
3. The boot loader and the EFI system partition are unencrypted and unauthenticated. A person with repeated physical access can replace the boot loader. The product makes no claim against this attack.
4. The graphical Installer erases the whole selected disk. Installation beside another operating system on amd64 and manual partitioning are available only through the standard installer path until FR-INS-023 and FR-INS-024 are scheduled.
5. The published minimum disk and memory sizes can change with every release, within the limits of NFR-PRF-001.
6. On a computer with a small disk and large memory, the swap rule consumes a visible share of the disk, or hibernation is unavailable. The Installer shows which of the two applies before confirmation.
7. A computer on which a `softraid(4)` volume is assembled when the installation environment starts cannot be installed through the graphical Installer. The Installer states the reason and refers to the standard installer path (KOS-ARC-05, section 5.5).
8. The two filesystems that the baseline layout provides for building OpenBSD from source are absent. A user who builds the system from source creates the space under `/home` or reinstalls with the standard installer path.

## 8. Verification requirements

1. Validation task VT-004 MUST deliver, for the baseline release on amd64: the disk use per filesystem of the default installation after the initial update, the template derived from it under the rules of section 6, the memory use of the default session with the reference workload, and the proposed minimum disk and memory sizes. The minimum sizes MUST NOT exceed 32 GB and 4 GB. When the measurement exceeds a limit, the default application set is reduced or the owner changes NFR-PRF-001 before this decision is accepted.
2. Validation task VT-005 MUST show, on the baseline release: a passphrase change through `bioctl(8)` with all input on standard input, hibernation and resume on an encrypted system with the swap size of rule 5, and, for every supported keyboard layout, the characters that the boot loader prompt accepts identically.
3. The layout arithmetic MUST be specified as a pure function and verified by property-based tests and bounded verification for these properties: the sum of all partition sizes never exceeds the disk, every filesystem receives at least its minimum, a disk below the published minimum is rejected, and the result is identical for identical inputs.
4. An installation test MUST show, for each disk size class that VT-004 defines, that partitions, filesystems, and mount options equal the specified layout (FR-INS-021).
5. An installation test with encryption MUST show that the disklabel of the physical disk contains only the EFI system partition and the RAID partition, that the system starts only with the correct passphrase, and that `vm.swapencrypt.enable` has the value 1 (FR-INS-008, NFR-SEC-008).
6. A test MUST show that the back end does not report success when the encryption step was skipped, by starting an installation with encryption selected while a `softraid(4)` volume is assembled.
7. The upgrade rehearsal (VT-008) MUST show that `sysupgrade(8)` passes its space check on a default installation that carries every base patch of the previous release, and MUST record the space used in `/usr` and `/home`.
8. A search of the target disk, the installation media, and the saved log after an installation with a marker passphrase MUST find no occurrence of the marker (FR-INS-018).

VT-004 and VT-005 are conditions of acceptance of this decision.

## 9. Supporting references

- [S-MAN-DISKLABEL], [S-SRC-DISKLABEL], [S-SRC-INSTALL-SUB], [S-MAN-AUTOINSTALL], [S-SRC-SYSUPGRADE], [S-MAN-SYSUPGRADE], [S-OB-80-UPGRADE], [S-SRC-SYSPATCH], [S-OB-FAQ-DISK], [S-MAN-SOFTRAID], [S-MAN-BIOCTL], [S-OB-75], [S-MAN-BOOT8], [S-SRC-TREE], [S-MAN-TPM], [S-SRC-HIBERNATE], [S-MAN-SYSCTL2], [S-MAN-INIT]
- [KOS-PMG-02](../project/decisions.md), section 5.3 (register entry)
- [KOS-ARC-05](../architecture/install-boot-storage.md), sections 4 to 7
- [KOS-ARC-02](../architecture/openbsd-integration.md), section 7 (UI-05 to UI-08)
- [KOS-ARC-01](../architecture/system.md), section 7 (DA-01, DA-02, DA-10)
- [KOS-PMG-04](../project/backlog.md), section 3 (VT-004, VT-005, VT-008)
- ADR-0001, ADR-0012, ADR-0029

<!-- source-links -->
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-BIOCTL]: ../reference/sources.md#s-man-bioctl
[S-MAN-BOOT8]: ../reference/sources.md#s-man-boot8
[S-MAN-DISKLABEL]: ../reference/sources.md#s-man-disklabel
[S-MAN-INIT]: ../reference/sources.md#s-man-init
[S-MAN-SOFTRAID]: ../reference/sources.md#s-man-softraid
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-MAN-TPM]: ../reference/sources.md#s-man-tpm
[S-OB-75]: ../reference/sources.md#s-ob-75
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-FAQ-DISK]: ../reference/sources.md#s-ob-faq-disk
[S-SRC-DISKLABEL]: ../reference/sources.md#s-src-disklabel
[S-SRC-HIBERNATE]: ../reference/sources.md#s-src-hibernate
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
