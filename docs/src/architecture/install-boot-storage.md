# Installation, Boot, and Storage

| Field | Value |
|---|---|
| Document ID | KOS-ARC-05 |
| Version | 1.0.9 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-02 |

## 1. Purpose

This document specifies layer L4 of [KOS-ARC-01](system.md): the installation media, the installation workflow, the storage layout, disk encryption, the start of an installed system and its recovery, the first start with the Setup Assistant, and the architecture of backup and restore. It covers the components Installer (KC-01), installation back end (KC-02), Setup Assistant (KC-03), and Backup (KC-06).

The design follows ADR-0023, which is Accepted, and the recommendations of ADR-0012, ADR-0013, and ADR-0029, which are Proposed. It is the specified design and has no implementation ([KOS-REF-03](../reference/conventions.md), section 6). Statements about OpenBSD are taken from its sources and manual and carry a source identifier. They were read in the 8.0-current source tree; VT-039 checked them against the 8.0 release, and [KOS-REF-02](../reference/sources.md) states the result for each source. Where a validation task has observed a behavior on the release, the text names the record of the task. Where the design depends on behavior that is not observed yet, the validation task that establishes it is named ([KOS-PMG-04](../project/backlog.md), section 3).

ADR-0012 states the outcome when validation task VT-001 or VT-002 does not confirm the graphical installation path: the standard installer path of section 10 is then the installation path of the first general release, and sections 2.2 and 3.1 to 3.4 are deferred. VT-001 is complete. It did not confirm the path as ADR-0012 words it, and it showed one way in which the installation script completes (section 3.4, item 10). Whether the design takes that way is matter 15 of [KOS-PMG-02](../project/decisions.md), section 7. Until it is decided, sections 2.2 and 3.1 to 3.4 state the proposed design with that point open.

## 2. Installation media

### 2.1 Form and content

One installation image is published per supported architecture and release, named as ADR-0026 specifies. It is written to a removable drive and is not larger than 7,000 MiB (NFR-PRF-003). The image as a whole is signed with the media key of the release series, and the user verifies it with `signify(1)` before writing it (PC-7, ADR-0020, [KOS-SEC-06](../security/supply-chain.md)).

The amd64 image has the structure of the installation image of the baseline release: a partition table with an EFI system partition that holds the boot loader, and an OpenBSD partition ([S-SRC-IMG-AMD64]). The OpenBSD partition holds two filesystems with the following content.

| Part | Content | Origin | Verified by |
|---|---|---|---|
| EFI system partition | Boot loader of the baseline release | OpenBSD, unmodified | Image signature |
| Environment filesystem | The installation environment of section 2.2, the kernel that starts it, the installation kernel `bsd.rd`, and the boot loader configuration | Official file sets and packages, project content | Image signature |
| Content filesystem: set directory | Kernels and file sets of the baseline release, the files `INSTALL.amd64` and `SHA256`, and the signature file `SHA256.sig`, all as OpenBSD publishes them | OpenBSD, unmodified ([S-MIR-80-AMD64]) | Installation script, with the OpenBSD base key |
| Content filesystem: site set | `siteNN.tgz` with the kulea trust anchors and the script `install.site` | kulea OS | Installation back end, with the media key |
| Content filesystem: packages | The official packages of the default desktop profile and the default application set with their dependencies, and the kulea packages | OpenBSD and kulea OS, as published | `pkg_add(1)`, with the package keys |
| Content filesystem: firmware | The firmware archives that the firmware license review of the release admits (NFR-LIC-003), with the checksum list of the OpenBSD firmware directory and its signature | OpenBSD, unmodified ([S-MIR-FIRMWARE]) | `fw_update(8)`, with the OpenBSD firmware key |
| Content filesystem: records | The checksum list of the project content signed with the media key, the inventory of NFR-LIC-002, license texts, and the source archives that licenses require | kulea OS | Image signature, media key |

The official installation image of OpenBSD carries the file sets without the signature file, so that its installer asks whether to continue without verification ([S-SRC-IMG-AMD64], [S-SRC-ETC-MAKEFILE]). VT-032 observed this question with the image `install80.img` (record of VT-032). The kulea OS image carries the published `SHA256.sig`, so that the installation script verifies every official set (FR-INS-012).

The firmware archives are kept in a directory of their own and not at the top level of the content filesystem. The installation script installs firmware archives that it finds at that top level by naming the files to `fw_update(8)`, and `fw_update(8)` does not verify files named as arguments. With a source directory given by the option `-p`, it verifies the signed checksum list of the directory and each archive ([S-SRC-INSTALL-SUB], [S-SRC-FW-UPDATE]).

The checksum list of the project content covers every file of the content filesystem that is not covered by a signature of OpenBSD. VT-033 assembled a test image of this form with the tools of the base system and started it (record of VT-033). In the disklabel of that test image the environment filesystem is partition `a` and the content filesystem is partition `d`. The prototype left the letter `b` free, because by the convention of OpenBSD the partition `b` of the disk that a system starts from is its swap partition ([S-MAN-DISKLABEL]). This document does not name the letters for the image of the product; that is part of matter 17 of [KOS-PMG-02](../project/decisions.md), section 7. The EFI system partition has the 960 sectors that it has in the installation image of the baseline release. The size of the environment filesystem follows from VT-002, because the test image held no installation environment. The assembly procedure is specified in KOS-OPS-01, section 6.

VT-010 measured the package set with a working set, because the default application set is decided at gate G2 (record of VT-010, rows C-1 to C-3). The working set holds the packages of the profile, one candidate for each open function of ADR-0030, both candidate frameworks of the input method, and three test packages. It is 337 package files of 1,370.6 MiB. With the smallest candidates of the open functions the sum is 1,059.9 MiB, and with the largest 2,069.2 MiB. The file sets of the release are 793.4 MiB. Between 4,137 and 5,147 MiB of the limit therefore remain for the installation environment, the firmware, the kulea packages, and the filesystems of the image, which VT-002 and VT-033 measure. These are sums of package files in the versions that the local copy of the test rig held; an image holds the versions of its acquisition.

VT-033 assembled the working set, the file sets, one firmware archive, and test content into an image of 2,624.5 MiB, which is 4,375.5 MiB below the limit and holds no installation environment. Its content filesystem of 2,560 MiB held 2,172.4 MiB, of which the filesystem itself took 6.1 MiB. Its environment filesystem of 64 MiB held the installation kernel, the boot loader, and the start configuration alone (record of VT-033, row A-4). These are sizes of a test image and no sizes of the product.

### 2.2 Installation environment

The installation environment is the system that the amd64 media start by default. It is single-purpose: it hosts the Installer and nothing else (ADR-0023).

| Property | Specification |
|---|---|
| Kernel | The standard kernel of the baseline release, unmodified. The standard kernel is required because the installation kernel has no kernel mode setting graphics driver and its RAM disk holds no X server and no GUI library ([S-SRC-RAMDISK-AMD64]). |
| Root filesystem | The environment filesystem of the media, used read-only. Directories that must be writable are memory filesystems created at start. The standard kernel has the memory filesystem and no union filesystem ([S-SRC-KERNCONF], [S-SRC-TREE]). |
| Start procedure | A start configuration of the project. The start script of the base system cannot be used unchanged, because it remounts the root filesystem for writing and writes to it at every start ([S-SRC-RC]). The files of the environment that differ from the official file sets and packages are listed by VT-002. |
| Firmware | The environment filesystem holds the admitted firmware in installed form. The Installer operates with a mode setting driver and on the frame buffer of the firmware. Which of the two applies on each reference machine is established by VT-002. |
| Swap | None of its own. Near its end the installation script takes the swap partition of the target disk into use ([S-SRC-INSTALL-SUB]). Swap encryption of the kernel stays enabled in the environment ([S-MAN-SYSCTL2]), and the back end removes the partition from use before it releases the disk. |
| Network | No interface is configured. The Installer needs no network (FR-INS-011). |
| Accounts | One unprivileged account that runs the Installer. No sign-in screen, no password, no other session. |
| Processes | The X server, the Installer with the accessibility services it needs (AX-014, AX-015), the sound server for speech output, and the installation back end. |
| Persistence | None. A session leaves the media bit-identical to the image. |
| Content filesystem | Not mounted by the environment. The installation back end, the installation script, and the site script mount it read-only while they read from it. |

The environment is not an installed kulea OS system. NFR-CMP-001 does not apply to it, and it is not updated: a newer installation environment is obtained by writing a newer image. Its construction, start time, and memory use are established by VT-002.

### 2.3 Boot selection on the media

The boot loader configuration of the amd64 media starts the kernel of the installation environment by default. The standard installer path is started by entering the name of the installation kernel, `bsd.rd`, at the prompt of the boot loader, which waits 5 seconds for a command ([S-MAN-BOOT8]). This is the documented boot selection of FR-INS-020. The user guide and the first screen of the Installer state it.

The arm64 media start the installation kernel directly, as the installation image of the baseline release does ([S-SRC-IMG-ARM64]). arm64 has no installation environment and no graphical Installer (ADR-0003, section 6).

## 3. Installation workflow

### 3.1 Components and trust boundary

The workflow of the graphical path is workflow WF-01. Its model, with state variables, invariants, and assumptions, is in [KOS-SEC-04](../security/formal-methods.md), section 6.2. This section specifies the workflow that the model describes. Three parties take part.

| Party | Runs as | Role |
|---|---|---|
| Installer (KC-01) | Unprivileged account of the installation environment | Presents the screens, validates input for the user, builds the installation plan, shows progress and results. It has no access to a disk device. |
| Installation back end (KC-02) | Root in the installation environment | Answers read-only queries about hardware and disks, validates the plan, prepares the changed root, generates the response file and the layout template, runs the installation script, reads back the result, and releases the disk. |
| Installation script of OpenBSD | Root, inside the changed root | Partitions the disk, creates the volume and the filesystems, verifies and extracts the sets, installs the boot loader, and runs `install.site`. It is used unmodified. |

The Installer and the back end are connected by one local channel that the start procedure of the environment creates. The Installer sends three kinds of message: queries that read and never write, the installation plan after the confirmation of state S6, and the request to stop a stalled run (section 3.4). The back end sends answers, progress, and results. The channel is the way to trust boundary TB-6 ([KOS-SEC-03](../security/privilege-trust.md)): the back end treats every field of the plan as untrusted and validates it independently of the Installer.

### 3.2 Installation plan

The installation plan is the complete input of an installation. It has the following fields, and the back end rejects the whole plan when any field violates its rule.

| Field | Rule applied by the back end | Used for |
|---|---|---|
| Language | Member of the list of supported languages of the release | Default language of the installed system (LN-008) |
| Keyboard layout | Member of the list of layouts that the console, the sign-in screen, and the session all support (LN-004) | Console keyboard encoding, layout of the sign-in screen and the session |
| Target disk | Device name of a disk that is present, is not the installation media, has the identity (model, size, and serial number or controller address) recorded at selection, and is not smaller than the minimum disk size | Root disk of the installation |
| Disk encryption | Yes or no | Encryption step of the script |
| Disk passphrase | Present exactly when encryption is selected. Not empty. Only characters of the set that section 5.3 defines for the keyboard layout. No leading or trailing blank. | Passphrase of the CRYPTO volume |
| Computer name | Letters, digits, and hyphens, at most 63 characters, neither beginning nor ending with a hyphen | Host name |
| Account name | Starts with a lower-case letter, continues with lower-case letters, digits, hyphens, or underscores, has at most 31 characters, and is not the name of an account of the base system. This rule includes the rule of the script ([S-SRC-INSTALL-SUB]). | Administrator account |
| Full name | At most 100 characters, without colon, ampersand, comma, or control character. The script rejects the first three and limits the length ([S-SRC-INSTALL-SUB]). | Account description |
| Account password | A bcrypt hash in the form that the script uses unchanged ([S-SRC-INSTALL-SUB]). The Installer computes it in memory with the password hashing function of the base system and sends only the hash. | Password of the account |
| Time zone | Member of the time zone list of the baseline release | Time zone |

No field is free text that reaches the response file without a rule. The response file format has no escape mechanism and drops leading and trailing blanks of an answer ([S-SRC-INSTALL-SUB]), so a value outside these rules could change the meaning of the file. Plan validation and response file generation are pure functions of the core library and are verified at assurance level AL4 (KC-02).

### 3.3 States

The workflow is an explicit state machine (AR-6). The second column gives the phase of the model of WF-01 to which a state belongs. The Installer shows the current step during states S7 to S9 (FR-INS-015).

| State | Phase of the model | Activity | Target disk written | Leaves to |
|---|---|---|---|---|
| S0 Start | Collecting | The environment starts and shows the first screen. The back end begins to verify the content filesystem in the background: the signature file of the sets with the OpenBSD base key, the checksum list of the project content with the media key, and every file against these lists. | No | S1 |
| S1 Language and keyboard | Collecting | The user selects the interface language and the keyboard layout. Both apply at once to all following screens (FR-INS-002). The first screen also offers the controls of AX-014 and shows how to reach the standard installer path and recovery. | No | S2 |
| S2 Hardware summary | Collecting | The Installer shows, for graphics, storage controllers, wired and wireless network adapters, and audio devices, whether a driver is attached, and names devices that need firmware absent from the media (FR-INS-003). It warns when the installed memory is below the minimum memory size (FR-INS-022). | No | S3, or the end of the session when the user stops |
| S3 Target disk | Collecting | The Installer lists every candidate disk with device name, model, capacity, and a description of its present partitions. The device of the installation media is not listed, and a disk below the minimum disk size is listed as not selectable with the reason (FR-INS-004, FR-INS-022). | No | S4 |
| S4 Encryption | Collecting | Disk encryption is selected. The user enters the passphrase twice and can display it. The screen states that data cannot be recovered without the passphrase (FR-INS-008, FR-INS-009). Turning encryption off is action DA-02 and requires the distinct confirmation with the consequences of section 5.4 stated. | No | S5 |
| S5 Account and identity | Collecting | The user enters the computer name, the account name, the full name, the account password twice, and the time zone. The Installer proposes a computer name that contains no part of the account name or of the full name, and states that the networks which the computer joins receive the name (ADR-0027). Every value is validated here, with the reason for a rejection (FR-INS-010). | No | S6 |
| S6 Summary and confirmation | Summary | The summary names the disk to be erased by model and capacity, the encryption choice, whether hibernation is available (section 4.3), the account, and the computer name. The installation starts only by the confirming action, which differs from the action that advanced the earlier screens (FR-INS-006, DA-01). | No | S7 on confirmation. S1 to S5 on going back. |
| S7 Preparation | Validating, Preparing | The back end validates the plan (section 3.2), waits for the result of the media verification, and checks the preconditions: the target disk is unchanged since selection, no `softraid(4)` volume is assembled, and no filesystem of the target disk is mounted. It extracts the installer file tree from the verified `bsd.rd` into a memory filesystem and writes the response file and the layout template there. | No | S8. On a failed check: F1. |
| S8 Installation | Running | The back end runs the installation script in the changed root (section 3.4). The script partitions the disk, creates the CRYPTO volume when selected, creates the filesystems, verifies and extracts the sets, creates the account, installs the boot loader, relinks the kernel, and runs `install.site` (section 3.5). | Yes, from the first step of the script | S9 when the script has ended |
| S9 Check of the result | Checking | The back end overwrites and removes the response file as soon as the script has ended. When the completion marker of the script is absent, the workflow fails. Otherwise the back end sets the default language and the keyboard layout of the installed system by the mechanism of [KOS-ARC-08](configuration.md), and reads the result back: the mounted filesystems equal the layout of section 4, the root filesystem is on a CRYPTO volume of the target disk when encryption was selected and on the target disk itself otherwise, the account exists and is an administrator, the checks of the default configuration pass, and `sshd(8)` is disabled. When every check has passed, it releases the disk for the restart: it removes the swap partition of the target from use, unmounts the filesystems of the target, and discards the memory filesystem. A CRYPTO volume of the target stays assembled until the restart, because a detach clears the mark by which the boot loader starts from the volume (record of VT-001, O-16). | Yes | S10 when every check passes. Otherwise F2. |
| S10 Completed | Complete | The Installer reports completion, asks the user to remove the media, and offers to restart the computer (FR-INS-015). With encryption, the volume of the installed system stays assembled until the computer restarts or is switched off. | No | End of the session |

Failure and cancellation states:

| State | Phase of the model | Entered when | State of the disks | What the Installer offers |
|---|---|---|---|---|
| Cancel | Collecting | The user cancels in S1 to S6. | No disk has been modified (FR-INS-005). | End of the session, or a new start at S1 |
| F1 Rejected before writing | Failed, Released | The media verification, the plan, or a precondition fails in S7. A failed media verification is also shown as soon as it is known. | No disk has been modified. | The reason is named. For a rejected value, return to the state that owns it. For a failed media verification, the failed file is named, the Installer offers no installation, and the user writes the image again after verifying it. |
| F2 Failed after writing started | Failed, Released | The script ends without the completion marker, the user stops a stalled run, or a check of S9 fails. | The target disk has been modified and holds no usable system. No other disk has been modified. | The failed step is named, the state of the target disk is stated, and the installation log can be saved to removable storage (FR-INS-016). The back end releases the disk: it removes the swap partition of the target from use, unmounts the filesystems of the target and what else the script has left mounted in the changed root, detaches the volume, and discards the memory filesystem. A new installation then starts at S3 (FR-INS-017). |

A loss of power or a removal of the media ends the session in any state. The installation environment keeps no state, so the next start begins at S0. Before S8 all disks have their original content. From S8 on the target disk has intermediate content, and a new installation on it completes without manual cleanup. This property, like the other properties of the model, rests on assumptions about the installation script. VT-001 observed it for a failure or a stop in each of five phases of the script, with the replacement of section 3.4, item 10. A loss of power is the subject of VT-006.

### 3.4 Running the unmodified installation script

The back end runs the script in a way that leaves the script and its programs unchanged. VT-001 showed that this alone does not let the script complete (item 10).

1. **File tree.** The installer file tree is taken from the `bsd.rd` of the set directory after its checksum has been compared with the signed checksum list. Its RAM disk image is extracted with `rdsetroot(8)` and copied, with its device nodes, into a memory filesystem ([S-MAN-RDSETROOT]). The back end adds the two working directories that the profile of the RAM disk creates before it starts the script, the response file, and the layout template ([S-SRC-DOT-PROFILE]). It changes no file of the tree; item 10 states what VT-001 found.
2. **Invocation.** The script is started in a changed root with its unattended option and the response file. In this form it copies the response file to its working directory, performs the installation, creates its completion marker, and returns to the caller. The restart that follows an unattended installation belongs to another form of invocation and does not occur ([S-SRC-INSTALL-SUB]).
3. **Response file.** The response file answers every question explicitly. The table lists the answers by source. The question texts are those of revision 1.1294 of the script, which revision 1.1292 of the release has unchanged, and of its amd64 part ([S-SRC-INSTALL-SUB], [S-SRC-INSTALL-MD-AMD64]). VT-001 observed 28 questions. Each was answered by a line of the response file and none by a default, and no question was asked that the table does not hold (record of VT-001, section 6.5). The list is maintained with entry UI-01 of the upstream interface inventory ([KOS-ARC-02](openbsd-integration.md), section 7).

| Subject of the question | Answer | Source |
|---|---|---|
| Keyboard layout | Console encoding of the selected layout | Plan |
| Host name | Computer name | Plan |
| Network interface to configure | `done`, so that the script configures no interface | Fixed |
| DNS domain name, DNS name servers | The defaults of the script for a system without network, `my.domain` and `none` | Fixed |
| Password for the root account | The value of 13 asterisks, which disables password login (DEV-08) | Fixed |
| Public SSH keys for root and for the user | `none` | Fixed |
| Start of `sshd(8)` | `no` (FR-INS-019). The default of the script is `yes`. | Fixed |
| Use of the X Window System | `no`. See item 4. | Fixed |
| Start of X by `xenodm(1)` | `no`. The default configuration enables the display manager (DEV-02). | Fixed |
| Change of the default console | `no` | Fixed |
| User to set up, full name, password | Account name, full name, bcrypt hash | Plan |
| Time zone | Time zone | Plan |
| Root disk | Device name of the target disk | Plan |
| Encryption of the root disk, new passphrase | `p` and the passphrase, or `no` | Plan |
| Partition table of the disk, and of the volume when encryption is selected | Whole disk with a GUID partition table. The question has two texts, depending on whether the disk already carries an OpenBSD partition, and the file answers both. | Fixed |
| Template for automatic allocation | Location of the template in the changed root. The script reads it with its file transfer program as an unprivileged user, so the template is readable by all and contains no secret. | Generated |
| Further disks to initialize | `done` | Fixed |
| Location of the sets | `disk`, not mounted, the device and partition of the content filesystem, the set directory | Detected |
| Set names | The default selection and the site set | Fixed |
| Checksum question and verification question for the site set | `yes`, with the name of the site set in the key | Fixed |

4. **Question about the X Window System.** The script asks whether the X Window System is expected to run when the kernel messages contain a notice that the graphics device needs the aperture driver, and the answer `yes` writes the setting `machdep.allowaperture=2` to the installed system. That notice is printed by RAM disk kernels only, for graphics devices other than those of the Intel and AMD mode setting drivers ([S-SRC-INSTALL-SUB], [S-SRC-VGA-APERTURE]). The setting gives the X server access to the first megabyte of physical memory, and the manual of the driver states that this can cause security problems ([S-MAN-XF86]). kulea OS keeps the setting at its default of 0 in both installation paths: under the standard kernel of the installation environment the question does not arise, as VT-001 observed in its environment guest, and the documented answer of the standard installer path is `no`. A graphics device without a mode setting driver operates on the frame buffer of the firmware ([KOS-OPS-03](../operations/hardware-qualification.md)).
5. **Verification behavior.** The file contains no answer to the questions that the script asks when the signature file is absent, when its verification fails, or when the checksum of an official set differs. In unattended mode the script then stops ([S-SRC-INSTALL-SUB]). The two answers for the site set match only questions that name the site set, and the back end has verified the site set before the run.
6. **Supervision.** The back end captures the output of the script, derives the current step from it, and forwards the step to the Installer. It treats the run as completed only when the script has ended and its completion marker exists. The log that the Installer offers to save is this output. For password and passphrase questions the script prints a fixed word in place of the answer ([S-SRC-INSTALL-SUB]).
7. **Stalled run.** The back end does not end a running script on its own. When the script has produced no output for longer than the limit of the current step, the Installer says so and offers to stop the installation. On that request the back end ends the script and its child processes, and the workflow continues as a failure (F2). The Installer offers no other cancellation in S8 and S9. VT-001 recorded the duration of each step in the test rig as a basis for the limits (record of VT-001, section 6.6). The limits are not set yet.
8. **Secrets.** The response file and the template exist only on the memory filesystem of the changed root. The script removes each answer from its working copy when it uses it. It leaves a second file with the answers that remain, and a copy of the template (record of VT-001, O-7 and O-10). When the script has ended, in every outcome, the back end overwrites and removes all five files: the response file, the two files `ai.conf` and `ai.conf.tmp` of the script, the template, and its copy `disklabel.auto`. While a volume stays assembled after a completed installation (state S9), the memory filesystem can stay busy. The prototype of VT-001 then unmounted it by force, when no process held a file of it, and the volume was unharmed (record of VT-001, O-34). How the back end discards the memory filesystem in that state is decided with matter 15 of KOS-PMG-02, section 7. The passphrase reaches `bioctl(8)` on standard input, and the account password exists outside the Installer only as a hash (FR-INS-018, NFR-SEC-007).
9. **Assumptions of the script.** The script was written for the RAM disk environment. It unmounts all filesystems except the root filesystem when it starts, uses fixed paths, sets the host name of the running system, changes the keyboard encoding of the console, configures the loopback interface, creates device nodes, takes hardware information from the messages of the running kernel, and takes the swap partition of the target into use ([S-SRC-INSTALL-SUB], [S-MAN-UMOUNT]). The record of VT-001, section 6.4, lists every such point with its effect inside and outside the changed root. The design requires that none of them changes a filesystem outside the changed root or a disk other than the target, and ADR-0012 makes this a condition of the graphical path. VT-001 observed it, with the replacement of item 10: no other disk was written, and no path outside the changed root differed except the system log of the environment, which received the lines of the kernel on the new volume. Two settings of the running environment change and stay after the run: its host name, and the keyboard encoding of its console when the plan names a layout other than the default. A later run sets the host name again, and the encoding only when its plan names such a layout. Whether the back end restores the two values is not decided (matter 15 of KOS-PMG-02, section 7). The script lists every disk of the computer and proposes the first one; the response file names the target disk. The script also tries to end the processes of two unprivileged accounts. The file tree holds no program for that, and no process was ended.
10. **Device nodes: an open point.** The script makes the device nodes of each disk, of the volume, and of the installed system with `MAKEDEV`, which calls the program `mknod` of the tree. The kernel refuses `mknod(2)` for a device node to every process whose root directory was changed. With the tree unchanged the script therefore ends when it makes the nodes of the root disk: with status 1, without a message, and before it writes to the target (record of VT-001, sections 6.1 and 6.2). ADR-0012 and this section did not take this into account. In the prototype of VT-001, by a decision of the project owner of 2026-12-30, the name `sbin/mknod` of the tree was a program of the prototype. It passes each call to the back end outside the changed root, which makes the node only in the two device directories of the tree, refuses every other request, and records each request. Nothing else of the tree was changed. With this replacement the script completed without and with encryption, with 15 and 17 requests, and the device directory of each installed system equals that of a standard installation. The replacement contradicts item 1. It is a second way across the boundary of the changed root, and it is a program that the project maintains in the place of one of OpenBSD. Whether the design takes it over, or the outcome of ADR-0012, section 6, rule 12, is taken, is matter 15 of KOS-PMG-02, section 7.

**Guidance:** The back end contains no knowledge of how OpenBSD is installed beyond the response file, the template, and the read-back. When a requirement appears to need a step that the installation script does not perform, the step belongs in `install.site` or in the default configuration, not in the back end.

### 3.5 The site script

`install.site` is the single place in which an installation becomes a kulea OS installation. The installation script runs it as root with its root changed to the installed system, after it has created the account, installed the boot loader, and relinked the kernel ([S-MAN-INSTALL-SITE], [S-SRC-INSTALL-SUB]). Both installation paths run the same script. Its steps are idempotent (NFR-REL-004).

| Step | Activity | Failure outcome |
|---|---|---|
| 1 | Mount the content filesystem of the media read-only at a temporary directory. The filesystem is identified by the disklabel identifier that the media builder (KC-17) recorded in the script. The installation script has unmounted it before this point ([S-SRC-INSTALL-SUB]). | Error |
| 2 | Install the default package set with `pkg_add(1)` from the package directories of the media, which the script names in `PKG_PATH`. `pkg_add(1)` verifies each package against the package keys in `/etc/signify`: the OpenBSD key of the base system and the kulea key that the site set installed (FR-INS-013). Then compare the installed packages and their signers with the package set of the media. | Error. The packages of the set that are not installed are named. |
| 3 | Install firmware for the detected devices with `fw_update -p` from the firmware directory of the media (FR-INS-014), and copy the firmware directory to the installed system for the first start (section 8.1). | Error when the verification of the directory or of an archive fails. A device without matching firmware on the media is not an error. |
| 4 | Apply the default configuration through the script of the default configuration package (KC-12): the entries of the deviation register (KOS-ARC-02, section 6), including the disabling of `sshd(8)`, whatever the installer was answered. | Error |
| 5 | Create the interface files that [KOS-ARC-07](network-services.md), section 4.2, specifies, for each Ethernet and wireless interface that the installing kernel has attached. A file that the installer wrote keeps its content and receives the specified mode. | Error |
| 6 | Adjust the account that the installer created: login class `kulea`, the groups of an administrator, and home directory mode 0700 ([KOS-SEC-03](../security/privilege-trust.md), NFR-SEC-016). Disable the root password (DEV-08). When the installer created no account, the root password is left as entered, and a notice is written to the output. | Error |
| 7 | Schedule the first-start script of section 8.1 in `rc.firsttime` and unmount the content filesystem. | Error |

The site script does not write the interface files of step 5 and does not disable the root password of step 6 by commands of its own. Both are work of the apply script that it runs in step 4, in the mode `install` ([KOS-ARC-08](configuration.md), section 6.4), and both therefore take place in step 4, before the account is adjusted. The condition of the apply script for the root password can be evaluated then: the installation script creates the account, as a member of `wheel`, before it runs the site script (ADR-0028, section 1, fact 2).

On an error the site script ends with a non-zero status. The installation script then stops with the message that the site script failed and does not create its completion marker ([S-SRC-INSTALL-SUB]). In the graphical path this is failure F2. In the standard installer path the user sees the message of the installer.

VT-010 installed a working set of 337 packages as step 2 does, on an installed system without a network and in one run of `pkg_add(1)`: the two directories of a medium named in `PKG_PATH`, no listing file, every signature verified, and the installed packages exactly the set that was computed before (record of VT-010, row I-1). The run from the site script in the installation environment is established by VT-003. VT-001 did not examine it: its site script installs no package. Four results shape step 2 (rows I-2 to I-4).

1. The result of the step is the comparison, and not the exit status or the output of `pkg_add(1)`. With the package `quirks` missing from the medium, the run ended with status 0 and printed nothing about it. After a package with changed content, the run ended at that package and did not name the packages that it had not installed.
2. A package with changed content was never installed as a whole. Of a changed official package the run left an entry `partial-` in the package database, with files that equal those of the unchanged package and one empty file. The script treats such an entry as an error of the step.
3. `pkg_add(1)` reported the changed package as an archive that it could not read, and did not name the signature. Whether the Installer can say more than that the package could not be verified or read is open (FR-INS-013).
4. Without `PKG_PATH`, a request for a package file asked the address of `/etc/installurl` for the dependencies and did not look beside the file. With `PKG_PATH` of the two directories, the guest asked for no address.

Before it runs the site script, the installation script calls `fw_update(8)` once itself, without a source directory ([S-SRC-INSTALL-SUB]). Without a network this call installs nothing. VT-001 observed that it adds nothing (record of VT-001, section 6.4). Its duration and the package installation from the site script are established by VT-003 for the RAM disk kernel. Under the standard kernel they are not examined yet.

For step 3, VT-007 shows that `fw_update(8)` ends with status 1 when the signed list fails its verification, and with status 0 when a firmware package fails its checksum or cannot be retrieved; in both cases it says so in its output (record of VT-007, row F-3). After a loss of power within one second after the tool had ended, the entry of the firmware in the package database was damaged; a new run wrote the files, printed that it could not register the firmware, and ended with status 0 (row XF-3). The exit status alone therefore does not tell the script that an archive failed its verification.

## 4. Storage layout

### 4.1 Principles

The layout is decided in ADR-0013. It is derived from the automatic allocation of `disklabel(8)` of the baseline release ([S-MAN-DISKLABEL]) with two changes: the filesystems for `/usr/src` and `/usr/obj` are omitted, and the sizes come from a template that the project derives from measurement. Mount points and mount options are those of the baseline release.

The graphical Installer always installs to one whole disk and asks no partitioning question (FR-INS-021). On an amd64 computer with UEFI firmware, the disk receives a GUID partition table with an EFI system partition and one OpenBSD partition, written by the installation script with the `fdisk(8)` call it uses for a whole disk ([S-SRC-INSTALL-MD-AMD64], [S-MAN-FDISK]).

### 4.2 Partitions and mount options

The following partitions are created in the OpenBSD partition of the disk or, with disk encryption, in the CRYPTO volume. All filesystems are FFS2, created by the installation script.

| Mount point | Purpose | Mount options written by the installation script |
|---|---|---|
| `/` | Kernels, boot files, `/etc`, `/root` | `rw` |
| swap | Paging and the hibernation image | Not applicable |
| `/tmp` | Temporary files, emptied at start | `rw,nodev,nosuid` |
| `/var` | Package database, logs, patch archives, spool | `rw,nodev,nosuid` |
| `/usr` | Base system | `rw,nodev` |
| `/usr/X11R6` | X Window System | `rw,nodev` |
| `/usr/local` | Packages | `rw,wxallowed,nodev` |
| `/home` | User data, and the file sets of a release upgrade | `rw,nodev,nosuid` |

The options follow from the rule of the installation script: every filesystem except `/` is mounted `nodev`, every filesystem except those that hold system programs is mounted `nosuid`, and the filesystem on which `/usr/local` resides is mounted `wxallowed` ([S-SRC-INSTALL-SUB]). kulea OS changes none of them (NFR-SEC-010). The options are entry UI-06 of the upstream interface inventory.

The EFI system partition is outside this table. It is created and filled by the installation script and `installboot(8)` and is not mounted on the running system. The installation script creates the directories `/usr/src`, `/usr/obj`, and `/usr/xobj` on the `/usr` filesystem in every installation ([S-SRC-INSTALL-SUB]). They stay empty.

### 4.3 Sizing rules

The template has one line per partition with a minimum size, a maximum size, and a share of the remaining space, in the format of `disklabel(8)`. `/home` is the last line and receives all remaining space. When the template cannot be applied to the disk, the installation script stops with an error ([S-SRC-INSTALL-SUB]). The values are derived under the following rules.

| Partition | Rule |
|---|---|
| `/` | Holds the kernels of the file sets, the relinked kernel, and the upgrade kernel during a release upgrade, with margin. |
| `/usr` | After installation, after all base patches of the maintenance period, and after one release upgrade, its use stays below 90 %. `sysupgrade(8)` stops at 90 % ([S-SRC-SYSUPGRADE]). The partition holds the extracted kernel objects that kernel relinking needs (NFR-SEC-010). On a disk of 16 GB, the automatic layout of the baseline release gave `/usr` too little space for them, and the relinking failed at the installation and at every start (record of VT-032). |
| `/usr/X11R6` | Holds the X sets with margin for one release upgrade. |
| `/usr/local` | Holds the default package set and one generation of package updates, with a share of the remaining space for software that the user adds. In VT-010 a working set of 337 packages took 4.46 GiB of `/usr/local`. The automatic layout of the baseline release on a disk of 40 GB gave this filesystem 4.67 GiB: the installation ended in the space that the filesystem reserves for `root`, and `pkg_add -u` then refused an update for lack of space (record of VT-010, rows I-1 and I-6). The template therefore does not take the size of the automatic layout for this partition. |
| `/var` | Holds the package database, logs, and one patch archive per installed base patch over the maintenance period ([S-SRC-SYSPATCH]). |
| `/tmp` | Holds the temporary files of the default session with the reference workload. |
| swap | On a computer with a battery: not smaller than the installed memory, so that hibernation has space for its image. On other computers: the range of the template. A template has no adjustment for installed memory ([S-SRC-DISKLABEL]), so the back end computes the swap line. |
| `/home` | All remaining space. It must be able to hold the file sets of one release, which `sysupgrade(8)` stores in `/home/_sysupgrade` ([S-SRC-SYSUPGRADE]). |

When a disk cannot hold a swap partition of the hibernation size beside the minimum sizes of the filesystems, the swap partition has the size of the template range, and the Installer states in the summary of state S6 that hibernation is not available on this installation.

A system is prepared for hibernation when its swap partition is not smaller than the size that the swap rule gives for the memory then installed. The Privileged Helper evaluates this condition when hibernation is requested (operation OP-05), so that a later change of the installed memory is taken into account.

### 4.4 Size table

The size table gives, for each partition, the minimum size, the maximum size, and the share of the remaining space, together with the minimum disk size, the minimum memory size, and the disk size classes for which FR-INS-021 is tested.

The values of the size table are not part of this version of the document. They are the result of validation task VT-004, which measures the disk use per filesystem of the default installation after the initial update and the memory use of the default session, and derives the template under the rules of section 4.3. The margin of the swap rule is established by VT-005. VT-008 measured the space that a release upgrade used for the sets and for the packages, and not what `/` and `/usr` hold while the upgrade environment writes (header of ADR-0013). The table is entered here when these tasks are complete, and it is measured again for every baseline release. The limits within which the result must lie are fixed: the minimum disk size is at most 32 GB and the minimum memory size at most 4 GB (NFR-PRF-001).

**Guidance:** The layout arithmetic that turns the template, the disk size, the installed memory, and the presence of a battery into the lines given to `disklabel(8)` is a pure function of the core library. Its properties are stated in ADR-0013, section 8.

## 5. Disk encryption

### 5.1 Arrangement

Disk encryption uses the `softraid(4)` CRYPTO discipline of the baseline release, created by the installation script ([S-MAN-SOFTRAID], [S-SRC-INSTALL-SUB]). With encryption selected, the script creates the partition table, one partition of type RAID that covers the OpenBSD area, and the CRYPTO volume on it. It then treats the volume as the root disk: it partitions the volume as it partitions a disk and creates the partitions of section 4.2 inside it.

| Location | Content | Encrypted |
|---|---|---|
| Partition table and EFI system partition | Boot loader | No |
| RAID partition, metadata area | Parameters of the volume and the key material protected by the passphrase | Protected by the passphrase |
| RAID partition, data area (the volume) | `/`, swap, and every other filesystem of section 4.2, including the kernel | Yes |

The disklabel of the physical disk contains only the EFI system partition and the RAID partition (NFR-SEC-008). Swap lies inside the volume, and swap encryption stays enabled in addition ([S-MAN-SYSCTL2]). The hibernation image is written to swap through the `softraid(4)` driver and therefore lies inside the volume ([S-SRC-HIBERNATE]). Hibernation and resume on an encrypted system are established by VT-005.

### 5.2 Passphrase

A CRYPTO volume is opened with one passphrase. There is no second passphrase and no recovery key ([S-MAN-BIOCTL]). The consequences are part of the design:

1. The Installer states on the passphrase screen, in every supported language, that the data cannot be recovered without the passphrase (FR-INS-009).
2. No key disk is offered in the graphical Installer (ADR-0013).
3. The passphrase is changed in Settings by an administrator who enters the current passphrase (FR-SEC-002). The change is workflow WF-02 (KOS-SEC-04, section 6.3) and operation OP-36 of the Privileged Helper, which passes both passphrases to `bioctl(8)` on standard input ([S-MAN-BIOCTL]). It is action DA-10. The change replaces the protection of the volume keys and does not encrypt the data again.
4. Encryption cannot be turned on or off on an installed system. The choice is changed by installing again and restoring user data from a backup.

### 5.3 Passphrase entry at start

The boot loader asks for the passphrase before it can read the kernel ([S-MAN-BOOT8], [S-OB-FAQ-DISK]). The prompt is a text prompt in English without speech output, and the keyboard layout selected in kulea OS is not in effect there ([KOS-REQ-04](../requirements/accessibility-localization.md), section 6).

To keep a passphrase from being set that cannot be typed at this prompt, the Installer and Settings accept for the disk passphrase only characters that are produced by the same keys at the boot loader prompt and in the selected keyboard layout, and name a rejected character. The set of such characters for each supported layout is established by VT-005. The set excludes the blank unless VT-005 shows that the response file passes blanks inside an answer unchanged. VT-001 did not examine it.

### 5.4 Installing without encryption

Installing without encryption is action DA-02. The Installer requires the distinct confirmation and states the consequences beforehand:

1. All data on the disk, including saved passwords and network keys, is readable by anyone who has the computer or the disk.
2. The hibernation image is written to the disk without encryption, because the hibernation code does not encrypt it ([S-SRC-HIBERNATE]).
3. Anyone at the keyboard can start the system in single-user mode and obtains a root shell (section 7.3).

### 5.5 Preconditions and read-back

The installation script skips the encryption step without an error when a `softraid(4)` volume is already assembled ([S-SRC-INSTALL-SUB]). The back end therefore requires in state S7 that no volume is assembled, and verifies in state S9 that the root filesystem resides on a CRYPTO volume whose chunk is on the target disk. VT-001 showed that both checks are needed. Started all the same while a volume is assembled, the script asks nothing about encryption. With the volume on the target disk it writes a new partition table under the assembled volume and then fails. With the volume on another disk it installs without encryption, ends with status 0, and creates its completion marker, so that only the read-back notices (record of VT-001, O-27 and O-28). The precondition is what protects the partition table of the target. The read-back comes after the data are written.

When a volume is assembled in the installation environment before an installation, the graphical Installer offers no installation, states the reason, and refers to the standard installer path. It does not detach a volume that it did not create (FR-INS-007). The script creates the new volume with the option that forces creation over the metadata of an earlier volume ([S-SRC-INSTALL-SUB]). VT-001 observed two cases. A volume with a passphrase that an earlier installation had left on the target disk is not assembled when the environment starts, and the installation on that disk completes. A volume with a key disk, made for the test, is assembled when the key disk is attached, and the prototype refuses the installation (record of VT-001, O-29 and O-30).

### 5.6 What disk encryption does not provide

Disk encryption protects the data of a computer that is switched off or hibernated. It does not protect a running or suspended system. The boot loader and the EFI system partition are neither encrypted nor verified by the firmware, and a search of the baseline sources finds no support for UEFI Secure Boot ([S-SRC-TREE]). A person with repeated physical access can replace the boot loader and capture the passphrase. The `tpm(4)` driver is not used for keys ([S-MAN-TPM]). These limits are part of the threat model ([KOS-SEC-01](../security/threat-model.md)).

## 6. Coexistence with other operating systems and platform-specific disk arrangements

### 6.1 amd64

The graphical Installer supports whole-disk installation only. The selected disk receives a new partition table, and every existing partition on it, including an EFI system partition of another operating system, is destroyed (DA-01). The summary of state S6 says so.

| Situation | Behavior |
|---|---|
| Another operating system on the selected disk | Erased with the disk. |
| Another operating system on a different disk of the same computer | Its disk is not modified (FR-INS-007). The firmware boot settings are modified when `installboot(8)`, as the installation script calls it, records a boot entry for the kulea OS disk and places it in the boot order ([S-MAN-INSTALLBOOT]). The text below the table states when it does. The other system remains startable through the boot menu of the firmware. kulea OS provides no boot menu for other operating systems. |
| Installation into free space or beside another system on the same disk | Not offered by the graphical Installer. FR-INS-024 is an optional requirement of priority P3 and is not scheduled. |
| Computer that starts only through legacy BIOS firmware | Not served by the graphical path, which is specified for UEFI firmware (HW-001), and not qualified in any tier (ADR-0003). The installation image of the baseline release also carries the boot programs for legacy BIOS firmware ([S-SRC-IMG-AMD64]). In the test rig the test image of VT-033 started through legacy BIOS firmware and reached the first question of the installer of the baseline release (record of VT-033, rows M-2 and S-2). No physical computer was tried, and nothing was installed in that way. The project makes no further statement about such computers. |

The text installer of the standard installer path offers what the OpenBSD installer offers, including the use of an existing OpenBSD partition and manual editing of the partition table ([S-SRC-INSTALL-MD-AMD64]). An installation made with these functions is outside the qualified configurations of the first general release.

The change of firmware boot variables is state outside the target disk. It is recorded as entry UI-09 of the upstream interface inventory and is stated in the user guide, because a later removal of the disk leaves a boot entry without a target.

At a securelevel above 0, `installboot(8)` writes no boot entry and prints no message. VT-001 read this in its source and observed it: the environment guest ran at securelevel 1, as an installed system does, and no boot variable was written (record of VT-001, section 6.4). The installed disks started all the same in the virtual machine. Without an entry, firmware finds a disk only through the path that it tries for any disk, `efi/BOOT/BOOTX64.EFI`, which the script also writes. At which securelevel the installation environment runs is examined with VT-002. Whether the firmware of a real computer starts the installed disk without a boot entry was not examined, and a virtual machine does not show it (matter 16 of KOS-PMG-02, section 7).

### 6.2 arm64 on Apple Silicon

arm64 is limited to Tier 3 and to the standard installer path (ADR-0003). On Apple Silicon computers the platform itself requires coexistence.

1. Before OpenBSD can start, a UEFI environment has to be installed with a separate installer that is not part of OpenBSD or kulea OS, and the supported models are those that the OpenBSD arm64 platform page lists ([S-OB-ARM64]). This is platform constraint PC-15.
2. The OpenBSD installer does not recreate the existing EFI system partition on this hardware, because it contains boot firmware. It keeps the partitions of the Apple system and gives the space that they leave free to OpenBSD ([S-SRC-INSTALL-MD-ARM64], [S-MAN-FDISK]).
3. kulea OS adds nothing to this arrangement. The documented answers of the standard installer path for this hardware are those of the OpenBSD installer, and the prerequisite is described in the user guide with a reference to the OpenBSD documentation.

### 6.3 arm64 on Raspberry Pi 4

On this hardware the OpenBSD installer copies the files that the board firmware loads to the boot partition ([S-SRC-INSTALL-MD-ARM64]). kulea OS uses the installer unchanged and adds no step. The whole storage device is used.

## 7. Boot and recovery

### 7.1 Start sequence of an installed system

| Step | Actor | Behavior | Source |
|---|---|---|---|
| 1 | Firmware | Starts the OpenBSD boot loader from the EFI system partition. | [S-MAN-INSTALLBOOT] |
| 2 | Boot loader | With disk encryption, asks for the passphrase and opens the volume. | [S-MAN-BOOT8] |
| 3 | Boot loader | Waits 5 seconds at its prompt and then loads the kernel. When an upgrade kernel `/bsd.upgrade` is present and executable, it loads that kernel once (section 7.4). | [S-MAN-BOOT8], [S-SRC-STAND-BOOT] |
| 4 | Kernel and `init(8)` | Start the system and run the start script. | [S-MAN-INIT] |
| 5 | Start script | Checks the filesystems, mounts them, loads the packet filter rules, starts the network, runs `rc.firsttime` once when present, and starts the services, ending with the display manager. | [S-SRC-RC] |
| 6 | Display manager | Shows the sign-in screen. | [KOS-ARC-04](desktop.md) |

kulea OS adds nothing to steps 1 to 5. No boot configuration file is written to the installed system, and the boot loader shows its text output. A graphical start screen is not part of the design, because it would require a change to the base system (ADR-0001). The model of the start and of its failure points is workflow WF-03 (KOS-SEC-04, section 6.4).

### 7.2 Boot prompt

The prompt of the boot loader accepts commands from anyone at the keyboard. The manual documents no authentication for it. Among the commands are the start of another kernel file, such as the installation kernel, and the start in single-user mode ([S-MAN-BOOT8]). kulea OS does not claim to protect this prompt.

The installation writes the installation kernel `bsd.rd` to the root filesystem of every installed system. It is one of the default sets, and the installation script copies it there together with the other kernels ([S-SRC-INSTALL-SUB]). On a system without disk encryption, the boot prompt therefore starts the installer environment, with its shell, without any media.

With disk encryption, the kernels and every other file of the installed system are inside the volume, so the boot loader starts them only after the passphrase has been entered. A kernel on another device can still be started. Without disk encryption, the prompt gives control of the system to anyone with physical access. This is a stated limitation (section 11).

### 7.3 Single-user mode

In single-user mode the start script is not run, and a root shell is started on the console. A password is requested only when the console is not marked secure in `/etc/ttys`, and the shipped entry is marked secure ([S-MAN-INIT], [S-SRC-ETC]). The system also enters single-user mode when the start script fails. kulea OS does not change `/etc/ttys`. Single-user mode is therefore the recovery path for a system whose root password is disabled (DEV-08), and it is reachable without any password by a person at the console of a system without disk encryption.

### 7.4 Recovery cases

| Case | Behavior of the system | Recovery | Effect on user data |
|---|---|---|---|
| Unclean shutdown | The start script checks the filesystems before it mounts them. The fast file system of the baseline release has no journal ([S-SRC-RC], [S-SRC-KERNCONF]). | None needed when the check repairs the filesystems. | None for data that had reached the disk. Files written shortly before the interruption can be lost or damaged (records of VT-032 and VT-007). |
| Automatic filesystem check fails | The start script prints "Automatic file system check failed; help!" and stops, and the system enters single-user mode ([S-SRC-RC], [S-MAN-INIT]). In a guest of the test rig, VT-007 observed this case in every repetition in which the power was removed while the packages of an update were replaced (rows XK-2 and XK-3), and in one repetition of three with the filesystems mounted `sync` (row XS-1; KOS-ARC-06, section 10.5). | The documented console procedure: run the check manually on the named filesystem and continue. Otherwise reinstall and restore from backup. | Depends on the damage. |
| Forgotten account password of the only administrator | Sign-in fails. | Single-user mode, with the disk passphrase first when the disk is encrypted. The documented procedure sets a new password (ADR-0028). | None. |
| Forgotten disk passphrase | The volume cannot be opened. | None. Reinstall and restore from backup (UC-10, flow A2). | All data on the disk is lost. |
| Session does not start | The sign-in screen returns. | The fallback session (FR-DSK-010), or sign-in on a text console and administration with `doas(1)`. The sign-in screen does not depend on a daemon of the project (NFR-REL-003). | None. |
| System fails to start after a base patch | Depends on the patch. | Single-user mode and `syspatch -r`, which reverts the most recently installed patch ([S-MAN-SYSPATCH]). On a system that starts, the same is available in the Update Manager (operation OP-38, DA-12). | None. |
| Interrupted release upgrade | The boot loader removes the execute permission of `/bsd.upgrade` when it loads it, so an interrupted upgrade is not repeated automatically. The upgrade environment removes the upgrade kernel and its response file from the disk after it has mounted the filesystems and before it extracts the sets ([S-SRC-STAND-BOOT], [S-SRC-INSTALL-SUB]). An interruption during the extraction leaves files of two releases on the disk. | Repeat the upgrade of the base system from an installation kernel of the target release (section 7.5). | None expected. The upgrade mode mounts the existing filesystems and extracts the file sets over them ([S-SRC-INSTALL-SUB]). A backup before the upgrade is offered (FR-UPD-010). |
| Interrupted installation | The target disk holds no usable system. | Start the media and install again (FR-INS-017). | The previous content of the target disk was given up at confirmation. |
| Boot entry lost or not written (section 6.1), or disk moved to another computer | The firmware may not start the system automatically. In the virtual machine of VT-001 the disks started without an entry. | Select the disk in the boot menu of the firmware. The boot loader is also installed at the default path of the EFI system partition ([S-MAN-INSTALLBOOT]). | None. |

The outcomes of interruption for installation and upgrade, and the recovery procedure for each point of interruption, are established by fault injection in VT-006. The steps of a release upgrade that follow the base system upgrade are resumable under FR-UPD-013 and are specified in [KOS-ARC-06](packages-updates.md), section 5.6.

### 7.5 Recovery from the installation media

The recovery workflow of FR-BKP-008 is the installer environment of the baseline release, which the media carry as `bsd.rd` and which is started by the documented boot selection (section 2.3). It provides the three required functions and writes to no disk before the user selects one of them.

| Function | How | Notes |
|---|---|---|
| Repeat an interrupted base system upgrade | The upgrade mode of the OpenBSD installer. The sets are those that `sysupgrade(8)` left in `/home/_sysupgrade`, or those of the media. | The installation kernel and the sets must be of the release that the interrupted upgrade was installing. The upgrade mode is the mechanism that the upgrade guide of OpenBSD documents for an upgrade without `sysupgrade(8)` ([S-OB-80-UPGRADE]). |
| Reinstall the system | The graphical Installer, or the install mode of the text installer | `/home` is erased with the disk. User data is restored from backup (section 9). A reinstallation that keeps `/home` is optional requirement FR-BKP-010 and is not scheduled. |
| Shell of the installer environment | The shell option of the OpenBSD installer | For an administrator. The environment contains the tools of the RAM disk only. |

A person who repeats an upgrade needs an installation kernel of the target release. The media that installed the system carry the previous release. The sources are the kulea OS media of the target release, the upgrade kernel on the disk when the interruption occurred before its removal, and the kernel file `bsd.rd` among the sets in `/home/_sysupgrade`. Which of these start and repeat the upgrade at each point of interruption is established by VT-006, and the user guide documents the procedure that VT-006 confirms.

On a system with disk encryption, the installer does not open an existing volume by itself ([S-SRC-INSTALL-SUB]). When the installation kernel is started from the media, the documented procedure opens the volume with `bioctl(8)` from the shell of the installer environment before the upgrade mode is started. When it is started from the disk, the boot loader has asked for the passphrase first. Both procedures are established by VT-006.

The recovery workflow is a text workflow in English. The first screen of the Installer and the user guide describe it in the supported languages. A graphical recovery workflow is not part of the first general release.

## 8. First start and Setup Assistant

### 8.1 First start of the installed system

At the first start, the start script runs `rc.firsttime` once, after the network has been started and before the package daemons and the display manager, and mails its output to root ([S-SRC-RC]). The installer forwards the mail of root to the account that it created ([S-SRC-INSTALL-SUB]). The file contains, in this order:

1. the commands that the unmodified installation script schedules: `fw_update(8)`, a check for base patches with `syspatch -c` on a release kernel, and the mailing of the list of installer answers, which contains no password and no passphrase ([S-SRC-INSTALL-SUB]);
2. the first-start script of the default configuration package, scheduled by the site script.

The first-start script performs three steps: a second firmware detection under the installed kernel with `fw_update -p` against the firmware copy on the disk, the creation of interface files for network interfaces that have none (KOS-ARC-07, section 4.2), and the removal of the firmware copy. The second firmware detection exists because the detection during installation uses the kernel messages of the installing kernel, and the installation kernel of the standard installer path attaches fewer devices than the standard kernel ([S-SRC-RAMDISK-AMD64], [S-SRC-FW-UPDATE]).

The start script runs `rc.firsttime` once and does not repeat a run that was interrupted ([S-SRC-RC]). The first-start script therefore schedules its own next run before its first change and removes that schedule after its last step, and each of its steps produces the same result when it runs again (NFR-REL-004). This is invariant I4 of workflow WF-03. VT-007 shows a limit for the firmware step: after a loss of power within one second after `fw_update(8)` had ended, a new run wrote the files and left a damaged entry in the package database (section 3.5).

The site script has created interface files with automatic configuration. When a network cable is attached at the first start, the system therefore has a connection before `rc.firsttime` runs, and the commands of item 1 contact the firmware host of OpenBSD and the configured mirror. Without a connection they end without result. These connections are entries of the connection list that ADR-0027 requires (NFR-PRV-002), and the duration of the first start with and without a network is measured by VT-003.

### 8.2 Setup Assistant

The Setup Assistant (KC-03) is a graphical program that runs as the session user. It starts automatically in the first session of the administrator account that was created at installation, and it does not start automatically again once it has been completed (FR-FBS-001). When the first session ends before completion, it starts again at the next sign-in. Completion is recorded in the configuration of the account.

| Step | Content | Performed through | Requirement |
|---|---|---|---|
| 1 Language and keyboard | Shown only when the installation recorded no language choice, which is the case after the standard installer path. The user selects the language and the keyboard layout. | Settings mechanisms ([KOS-ARC-08](configuration.md)) | UC-02, LN-004, LN-008 |
| 2 Network | Offers to connect to a network when none is connected, with the workflow of FR-NET. | Privileged Helper | FR-FBS-002 |
| 3 Firmware | When a network is connected and a detected device needs firmware that is not installed, offers to download and install it with `fw_update(8)`, and states whether a restart is needed. | Privileged Helper | FR-FBS-003 |
| 4 Updates | When a network is connected, checks for updates and offers to install them. | Update Manager (KC-04) | FR-FBS-004 |
| 5 Privacy and security | Presents the state of automatic update checks, audio recording, and video recording as read from the system, and names the Settings panel for each. | Reading only | FR-FBS-005 |
| 6 Completion | Points to the built-in documentation and to Backup, and states that a backup is the only protection against the loss of the disk passphrase. States that the Setup Assistant can be started again from Settings. | None | FR-FBS-006 |

Every step can be skipped, and a system on which every step was skipped is fully usable (FR-FBS-007). The Setup Assistant performs no privileged action itself (AR-4), stores no state of the system (AR-3), and repeats no question of the Installer. A step that was interrupted is repeated from its start and produces the same result (NFR-REL-004). For steps 3 and 4, which install firmware and updates, this does not hold after a loss of power while the firmware package is installed or packages are replaced, or within one second after the tool has ended (KOS-ARC-06, section 10.5).

## 9. Backup and restore architecture

### 9.1 Elements

Backup protects the data of a user against loss of the computer, the disk, or the disk passphrase, and it is the way in which user data moves to another computer (ADR-0023). The engine and the repository format are decided in ADR-0029. This section specifies the workflow that implements that decision. It is workflow WF-09 of KOS-SEC-04.

| Element | Specification |
|---|---|
| Front end | Backup (KC-06), a graphical program that runs as the session user. Neither backup nor restore uses the Privileged Helper. |
| Engine | The program `restic` of the official package, started by Backup as a child process with the identity of the signed-in user ([S-PORTS-BACKUP]). The project authors no backup format and no encryption. |
| Storage | Removable storage that the user selects, attached and mounted by the removable media handling of ADR-0031. The filesystems on which a repository is offered are those for which VT-040 passed. |
| Repository | A repository of the engine in a directory of the storage, one for each user account. Backup adds no files of its own. What it records about a run, it records as tags of the snapshot. |
| Content | The home directory of the signed-in user, without crossing into other filesystems and without the fixed exclusions, which are limited to caches, temporary files, and trash and are shown in the interface (FR-BKP-001, FR-BKP-007). |
| Encryption | The engine encrypts and authenticates the repository with keys that are protected by a passphrase of the user ([S-RESTIC-DESIGN]). |
| Passphrase | Set by the user when the repository is created, entered for every run, and not stored. Backup hands it to the engine through the password command interface of the engine over a pipe, so that it appears in no command argument, environment variable, or file (NFR-SEC-007). |
| Not included | System configuration, installed software, data of other accounts, and network keys stored in system files. After a reinstallation these are set up again. |

### 9.2 Backup run

| Stage | Activity | Outcome on failure or interruption |
|---|---|---|
| B1 Storage | The user selects the storage. Backup checks that the filesystem is one that is offered and that the free space suffices for the run (NFR-REL-005). | Nothing has been written. |
| B2 Repository | On first use the user sets the passphrase twice, Backup states that the backup cannot be read without it (FR-BKP-002), and the engine creates the repository. On later runs the user enters the passphrase. | A wrong passphrase is asked for again. Nothing has been written. |
| B3 Writing | The engine writes the data of the run and writes the snapshot last. A snapshot is created only at the successful end of a run ([S-RESTIC-DESIGN], [S-RESTIC-MANUAL]). | No new snapshot exists. Earlier snapshots stay restorable. Backup removes a stale lock at the next run and offers to repeat the run. It performs no repair of the repository. |
| B4 Result of the engine | Backup evaluates the exit status of the engine. The engine reports with a distinct status that a snapshot was created although some files could not be read ([S-RESTIC-MANUAL]). | With that status, Backup names the files and presents the run as not complete. With a failure status, the outcome is that of B3. |
| B5 Verification | The engine checks the new snapshot by reading its stored data and comparing it with the checksums of the repository ([S-RESTIC-MANUAL]). | The snapshot is shown as not verified. The previous completed backup remains the last completed backup. |
| B6 Completion | Backup sets the completion tag on the snapshot and reports completion with the date and the size (FR-BKP-003). | A snapshot without the tag is shown as not verified. |

A run is presented as a completed backup only when it has passed B6 (FR-BKP-003, FR-BKP-004). The Session Agent (KC-09) reminds the user when the last completed backup is older than the period that the user set (FR-BKP-009).

### 9.3 Restore

| Stage | Activity | Outcome on failure or interruption |
|---|---|---|
| R1 Open | The user selects the storage and enters the passphrase. Backup lists the snapshots and marks those that are not verified. | Nothing has been changed. |
| R2 Selection | The user selects a snapshot and either the complete content or files and folders, which Backup presents from the listings of the engine. The engine cannot mount a repository as a filesystem on OpenBSD ([S-RESTIC-MANUAL]). | Nothing has been changed. |
| R3 Overwrite question | Backup determines which existing files the restore would replace and asks before any of them is overwritten (FR-BKP-005). Restoring over existing files is action DA-13. | Nothing has been changed. |
| R4 Restore | The engine restores the selection into the home directory. | The selected paths hold a mixture of previous and restored files. Repeating the restore completes it. No file outside the selection is changed. |
| R5 Report | Backup reports the restored and the skipped files. | Not applicable |

Removing a repository or snapshots happens only by an explicit action of the user and is action DA-14.

The outcomes of interruption are those that NFR-REL-001 requires for WF-09: an interrupted backup leaves the previous completed backup restorable and is not presented as completed, and an interrupted restore is completed by repeating it. The behavior of the engine at each stage, on each offered filesystem, and when the storage is removed or full is established by VT-040.

### 9.4 Restore without kulea OS and on another computer

The repository is readable with the engine alone. The user guide documents the commands that restore a repository on an OpenBSD system of the baseline release with the official package (FR-BKP-006), and names the upstream program for other operating systems.

Moving user data to another computer is a restore on that computer. Settings in the home directory travel with the data. System settings do not (ADR-0023, ADR-0029).

### 9.5 Stated limits

The interface and the user guide state the following limits of a backup (ADR-0029, section 6):

1. A lost passphrase makes the backup unreadable.
2. The host name, the user name, the size of the backup, and the times of the runs are visible to a holder of the storage.
3. The backup does not protect against loss or deletion of the storage itself.
4. Every run reads the whole backup once for verification. The time is measured in VT-040 and stated in the user guide.

### 9.6 Relation to system recovery

The system itself is not backed up. It is restored by installing again from the media, and its state after installation is defined by the release. The recovery of a computer is therefore: reinstall (section 7.5), sign in, and restore the user data with Backup. The Update Manager shows the date of the last completed backup before a release upgrade and offers to start Backup (FR-UPD-010).

## 10. Standard installer path

### 10.1 Role

The standard installer path is the installation of kulea OS with the text installer of the baseline release from the kulea OS media, followed by the same site script and first start as the graphical path. It is present on every image (FR-INS-020). It is the installation path on arm64, the path for amd64 computers that the graphical path does not serve, the recovery environment of section 7.5, and the path of the first general release when ADR-0012 is not confirmed by its validation tasks.

### 10.2 Procedure

1. The user starts the media and selects the installation kernel (section 2.3).
2. The user selects the install mode and answers the questions of the installer with the documented answers of the user guide. The documented answers configure no network, decline the start of `sshd(8)`, answer the question about the X Window System with "no" where it is asked (section 3.4, item 4), create one user, select encryption with a passphrase, use the whole disk, and take the sets from the media.
3. At the set selection the user adds the site set and confirms the two questions that the installer asks about it, because the site set is not part of the checksum list signed by OpenBSD ([S-SRC-INSTALL-SUB]).
4. The installer extracts the sets and runs `install.site` (section 3.5). When the site script fails, the installer stops with a message and reports no completion.
5. The user restarts. The first start completes the installation (section 8.1), and the Setup Assistant starts at the first sign-in (section 8.2).

The list of questions and documented answers is an output of VT-003 and is maintained with entry UI-01 of the upstream interface inventory.

A user who departs from the documented answers and configures a network at the installer causes two requests of the installation script to the mirror list host of OpenBSD: one for the list of mirrors, and, when that request succeeded, one at the end of the installation that carries the time zone, the installation method, and the location of the file sets when they were retrieved over HTTP ([S-SRC-INSTALL-SUB]). With the documented answers neither request is made (ADR-0027, section 7, consequence 8).

The text installer runs the same script. By its source the script does not ask about encryption while a `softraid(4)` volume is assembled. VT-001 observed what follows, with the script in the changed root of its prototype and not in the text installer: with the volume on another disk the script installs without encryption and reports success, and with the volume on the target disk it writes a new partition table and fails (section 5.5). The procedure of the user guide therefore says two things. A key disk is removed before the computer is started from the installation media: with it attached, its volume is assembled at the start (section 5.5). And when the installer does not ask about encryption, the installation is not continued, because the disk would not be encrypted. The procedure does not tell the user to detach a volume: a detach clears the mark by which a system on that volume starts (section 3.3).

### 10.3 Differences from the graphical path

| Subject | Graphical path | Standard installer path |
|---|---|---|
| Language and accessibility | Supported languages, keyboard operation, enlarged text, high contrast, speech where available | English text console without assistive functions (KOS-REQ-04, section 6). The language of the system is chosen in the Setup Assistant. |
| Storage layout | Template of section 4 | Automatic layout of the baseline release, which includes filesystems for `/usr/src` and `/usr/obj`, because the template interface exists only in unattended mode ([S-SRC-INSTALL-SUB]). FR-INS-021 applies to the graphical Installer. |
| Minimum disk size | Published value of section 4.4 | A separate value, because the automatic layout reserves space for the two additional filesystems. It is measured with the automatic layout in VT-004, and it is not smaller than the size at which kernel relinking succeeds with that layout (record of VT-032). On a disk of 40 GB, `/usr/local` of that layout did not hold the working set of VT-010 with room for an update (section 4.3). What follows for this path is not decided. |
| Hibernation | Swap sized by the rule of section 4.3 | Swap sized by the automatic layout. Whether the system is prepared for hibernation follows from the condition of section 4.3. |
| Disk encryption | Preselected, passphrase only | Offered by the installer with the default "no". The documented answer selects it. A key disk is offered by the installer and is outside the documented answers. |
| Passphrase | Held in the response file in memory. Character set checked. | Typed at the prompt of the installer, never stored. No check of the character set. |
| Confirmation of data destruction | One summary and a distinct confirming action | The questions of the installer |
| Verification of the site set | By the installation back end, with the media key | None at installation. It rests on the verification of the image before writing. |
| Root password | Disabled from the start | Entered at the installer, then disabled by the site script when a user account exists |
| Remote login | Never enabled | Disabled by the site script, whatever was answered |
| Verification of the result | Read-back by the back end before completion is reported | The exit status of the site script, reported by the installer |
| Other operating systems on the disk | Not supported | Functions of the OpenBSD installer, outside the qualified configurations (section 6) |

An installation through the standard installer path with the documented answers produces a system that the base conformance test and the post-installation checks treat like one installed through the graphical path, with the storage layout as the stated exception.

## 11. Limitations

The following limitations are properties of the specified design. They are published with every release.

1. **No verified start.** The firmware does not verify the boot loader, and the boot loader does not verify the kernel. UEFI Secure Boot has to be turned off in the firmware settings before installation (HW-001).
2. **Unauthenticated boot prompt.** The boot prompt accepts commands from anyone at the keyboard (section 7.2).
3. **Single-user mode without password.** On a system without disk encryption, physical access gives a root shell (section 7.3).
4. **One passphrase, no recovery key.** A lost disk passphrase means the loss of all data on the disk (section 5.2).
5. **Passphrase prompt of the boot loader.** The prompt is English text without speech output and without the selected keyboard layout (section 5.3). Users who cannot use it install without encryption, with the consequences of section 5.4.
6. **Whole disk only.** The graphical Installer erases the selected disk. It does not install beside another operating system and does not partition manually (section 6.1).
7. **UEFI only for the graphical path.** The graphical path is specified for amd64 computers with UEFI firmware. All arm64 computers use the standard installer path. amd64 computers that start only through legacy BIOS firmware are not qualified in any tier (section 6.1, ADR-0003).
8. **Firmware boot variables.** An installation changes the boot settings of the firmware when `installboot(8)` records a boot entry. When it records none, the computer finds the disk only through the path that firmware tries for any disk, which was not examined on a real computer (section 6.1).
9. **Plain-text passphrase in the response file.** The upstream interface requires it (PC-8). The design confines the file to memory and removes it.
10. **Use of the installation script outside its environment.** The graphical path depends on behavior that OpenBSD does not document, recorded as entries UI-01 to UI-04 of the upstream interface inventory. VT-001 showed that the unchanged script does not complete in a changed root, and that it completes with one program of its file tree replaced (section 3.4, item 10).
11. **Site set outside the OpenBSD signature.** The site set is verified by project means in the graphical path and by the image verification alone in the standard installer path.
12. **No encryption change after installation.** Turning disk encryption on or off requires a new installation.
13. **Text recovery.** Recovery from the media and from a failed filesystem check uses a text console in English (sections 7.4 and 7.5). Repeating an interrupted release upgrade requires an installation kernel of the target release.
14. **Filesystem check after power loss.** The fast file system has no journal. A start after an unclean shutdown includes a filesystem check, and a check that cannot repair a filesystem ends in single-user mode.
15. **No aperture access for the X server.** Graphics devices without a mode setting driver operate on the frame buffer of the firmware (section 3.4, item 4).
16. **Connections at the first start.** With a cable attached, the first start contacts hosts of OpenBSD before any user action (section 8.1).
17. **Existing softraid volumes.** A computer on which a `softraid(4)` volume is assembled when the installation environment starts is installed through the standard installer path (section 5.5). On that path the installer does not offer encryption while the volume is assembled, and a detach is not the remedy (section 10.2).
18. **Backup covers user data only.** System configuration and installed software are not part of a backup (section 9.1).
19. **Sizes pending measurement.** The size table and the minimum resources are established by VT-004 (section 4.4).

## 12. Traceability

| Requirement | Section |
|---|---|
| FR-INS-001, FR-INS-020 | 2.2, 2.3, 10 |
| FR-INS-002 to FR-INS-010 | 3.2, 3.3 |
| FR-INS-011 to FR-INS-014 | 2.1, 3.4, 3.5 |
| FR-INS-015 to FR-INS-017 | 3.3, 3.4 |
| FR-INS-018, NFR-SEC-007 | 3.2, 3.4, 5.2, 9.1 |
| FR-INS-019 | 3.4, 3.5 |
| FR-INS-021, FR-INS-022, NFR-PRF-001 | 3.3, 4 |
| FR-INS-023, FR-INS-024 | 6.1 (not scheduled) |
| FR-FBS-001 to FR-FBS-007 | 8 |
| FR-BKP-001 to FR-BKP-007, FR-BKP-009 | 9 |
| FR-BKP-008 | 7.5 |
| FR-BKP-010 | 7.5 (not scheduled) |
| FR-SEC-002 | 5.2 |
| NFR-SEC-008, NFR-SEC-010 | 4.2, 5.1 |
| NFR-REL-001, NFR-REL-006 | 3.3, 7.4, 9.3 |
| NFR-PRF-003 | 2.1 |
| NFR-CMP-001 to NFR-CMP-003 | 2.1, 3.4, 4.3, with KOS-ARC-02 |
| AX-014, AX-015 | 2.2, 3.3 |

<!-- source-links -->
[S-MAN-BIOCTL]: ../reference/sources.md#s-man-bioctl
[S-MAN-BOOT8]: ../reference/sources.md#s-man-boot8
[S-MAN-DISKLABEL]: ../reference/sources.md#s-man-disklabel
[S-MAN-FDISK]: ../reference/sources.md#s-man-fdisk
[S-MAN-INIT]: ../reference/sources.md#s-man-init
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-INSTALLBOOT]: ../reference/sources.md#s-man-installboot
[S-MAN-RDSETROOT]: ../reference/sources.md#s-man-rdsetroot
[S-MAN-SOFTRAID]: ../reference/sources.md#s-man-softraid
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-TPM]: ../reference/sources.md#s-man-tpm
[S-MAN-UMOUNT]: ../reference/sources.md#s-man-umount
[S-MAN-XF86]: ../reference/sources.md#s-man-xf86
[S-MIR-80-AMD64]: ../reference/sources.md#s-mir-80-amd64
[S-MIR-FIRMWARE]: ../reference/sources.md#s-mir-firmware
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-ARM64]: ../reference/sources.md#s-ob-arm64
[S-OB-FAQ-DISK]: ../reference/sources.md#s-ob-faq-disk
[S-PORTS-BACKUP]: ../reference/sources.md#s-ports-backup
[S-RESTIC-DESIGN]: ../reference/sources.md#s-restic-design
[S-RESTIC-MANUAL]: ../reference/sources.md#s-restic-manual
[S-SRC-DISKLABEL]: ../reference/sources.md#s-src-disklabel
[S-SRC-DOT-PROFILE]: ../reference/sources.md#s-src-dot-profile
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-ETC-MAKEFILE]: ../reference/sources.md#s-src-etc-makefile
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-HIBERNATE]: ../reference/sources.md#s-src-hibernate
[S-SRC-IMG-AMD64]: ../reference/sources.md#s-src-img-amd64
[S-SRC-IMG-ARM64]: ../reference/sources.md#s-src-img-arm64
[S-SRC-INSTALL-MD-AMD64]: ../reference/sources.md#s-src-install-md-amd64
[S-SRC-INSTALL-MD-ARM64]: ../reference/sources.md#s-src-install-md-arm64
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERNCONF]: ../reference/sources.md#s-src-kernconf
[S-SRC-RAMDISK-AMD64]: ../reference/sources.md#s-src-ramdisk-amd64
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-STAND-BOOT]: ../reference/sources.md#s-src-stand-boot
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
[S-SRC-VGA-APERTURE]: ../reference/sources.md#s-src-vga-aperture
