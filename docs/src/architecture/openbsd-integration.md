# OpenBSD Integration

| Field | Value |
|---|---|
| Document ID | KOS-ARC-02 |
| Version | 1.0.7 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-01 |

## 1. Purpose

This document specifies how kulea OS is built on OpenBSD: which parts of an installed system come from OpenBSD unmodified, through which documented interfaces the project adds its own content, how a new OpenBSD release is adopted, and where the installed system differs from a standard OpenBSD installation. It owns three registers that other documents refer to: the deviation register (section 6), the upstream interface inventory (section 7), and the re-verification procedure for the platform constraints (section 8).

The document elaborates layer L1 of [KOS-ARC-01](system.md), section 3, and architecture rules AR-1, AR-2, and AR-10. It follows ADR-0001 and ADR-0002, which are Accepted. It describes the specified design, and no part of it has been implemented ([KOS-REF-03](../reference/conventions.md), section 6). Where a validation task has observed a behavior on the baseline release, the text names the record of the task. Where a statement depends on behavior that is not observed yet, the validation task that establishes it is named ([KOS-PMG-04](../project/backlog.md), section 3).

## 2. Integration model

### 2.1 Three classes of content

An installed kulea OS system consists of three classes of content. Each class has one publisher, one signing key family, and one update mechanism.

| Class | Content | Publisher | Verified against | Installed by | Updated by |
|---|---|---|---|---|---|
| Base system | The official file sets of the baseline release, unmodified | OpenBSD | `SHA256.sig` signed with the base key `openbsd-NN-base.pub` | The OpenBSD installation script | `syspatch(8)` within a release, with `dbupdate(8)` for the system databases, and `sysupgrade(8)` between releases |
| Official packages and firmware | Binary packages of the baseline release, including its updated stable packages, and the firmware that OpenBSD distributes outside the file sets | OpenBSD | Package signatures made with `openbsd-NN-pkg.pub`, firmware checksum list signed with `openbsd-NN-fw.pub` | `pkg_add(1)`, `fw_update(8)` | `pkg_add -u`, `fw_update(8)` |
| Distribution layer | kulea packages and the default configuration (KC-12) | kulea OS | Package signatures made with `kulea-NN-pkg.pub` (ADR-0020) | `pkg_add(1)` and the site set of the installation media | `pkg_add -u` from the kulea package repository |

NN is the release number without the dot, for example 80 for OpenBSD 8.0. The key names of the OpenBSD classes are those of the baseline release ([S-SRC-SIGNIFY-KEYS], [S-SRC-INSTALL-SUB], [S-SRC-SYSPATCH], [S-SRC-FW-UPDATE]).

The installation media are a fourth artifact. They carry the three classes in their published form, together with the Installer and the installation back end, and are specified in [KOS-ARC-05](install-boot-storage.md), section 2. The media are signed as a whole with `kulea-NN-media.pub` (ADR-0020).

### 2.2 Reasons for the model

The model follows from four verified properties of OpenBSD.

1. `syspatch(8)` is, in the words of its manual, "designed to work solely on official OpenBSD releases". It reads the version from the kernel, refuses version strings that carry a suffix, fetches patches from the directory `syspatch/<version>/<machine>` of the mirror in `/etc/installurl`, and verifies them with `openbsd-NN-syspatch.pub` ([S-MAN-SYSPATCH], [S-SRC-SYSPATCH]). Binary patches exist for amd64, arm64, and i386 ([S-MIR-SYSPATCH-80]). This is PC-1.
2. `sysupgrade(8)` accepts only file sets whose checksum list is signed with a key named `openbsd-NN-base.pub`, and OpenBSD supports an upgrade only from one release to the next ([S-SRC-SYSUPGRADE], [S-MAN-SYSUPGRADE], [S-OB-80-UPGRADE]). This is PC-2.
3. OpenBSD issued 31 errata for release 8.0 between 2026-10-20 and 2026-12-03 ([S-OB-80-ERRATA]). A base system that cannot receive the corresponding binary patches needs a patch process of its own.
4. Official packages are built by OpenBSD for the baseline release, and updated packages are published for amd64 and i386 only for the most recent release ([S-OB-FAQ-SYSMGMT], [S-OB-FAQ-PORTS], [S-MIR-STABLE-80], [S-MIR-STABLE-79]). This is PC-4.

A base system installed from the official file sets keeps all four mechanisms operative. The alternatives, which are a rebuilt base system and a source fork, are evaluated in ADR-0001.

### 2.3 Baseline release

The baseline release of the first release series is OpenBSD 8.0, published on 2026-10-20 ([S-OB-80]). The selection rule, the release series, and the release alignment objective are decided in ADR-0002.

The source facts of this documentation baseline were read from development trees that are newer than the release: the `src` tree at commit 9720849d of 2026-12-05, the `ports` tree at commit 0d297332, and the `www` tree at commit e5820f5b, all of which are 8.0-current, and Xenocara files read from the public mirror. The stable branch of the release is `OPENBSD_8_0` ([S-OB-FAQ-FLAVORS]). Validation task VT-039 checked the facts taken from the manual pages, the source tree, and the ports tree against the release: of the 254 entries of sections 5 to 7 of the source register, 233 hold, 19 have a claim that does not hold, and 2 describe a program that erratum 005 added (record of VT-039). [KOS-REF-02](../reference/sources.md) states the result for each of these entries, and the statements of the documents that rested on a claim that does not hold were corrected with version 0.3.0.

## 3. What is installed unmodified

### 3.1 File sets

The installation selects every file set that the installation script selects by default: the kernel `bsd`, the multiprocessor kernel `bsd.mp` on machines with more than one processor, the installation kernel `bsd.rd`, and the sets `base`, `comp`, `man`, `game`, `xbase`, `xshare`, `xfont`, and `xserv` ([S-SRC-INSTALL-SUB]). The sets are extracted by the installation script after it has verified them (KOS-ARC-05, section 3).

No set is omitted. `sysupgrade(8)` fetches every kernel and every set named in the checksum list of the target release and installs them, whatever was selected at installation ([S-SRC-SYSUPGRADE]). A system installed without the compiler set or the games set would therefore change its set selection at the first release upgrade. Installing the default selection keeps a newly installed system and an upgraded system identical in this respect and keeps the result equal to a standard OpenBSD installation.

The following items are those of the baseline release, without change by the project:

- the kernel configuration (`GENERIC` and `GENERIC.MP`), with no custom kernel and no kernel configuration changes applied at start;
- the boot loaders, installed by `installboot(8)` as the installation script calls it;
- the base userland, including the package tools, the update tools, and the installer program;
- Xenocara, including `xenodm(1)` and its shipped configuration files;
- the start script `/etc/rc`, the default settings file `/etc/rc.conf`, and the security level.

### 3.2 Changes made by mechanisms of the baseline release

NFR-CMP-001 excepts files changed by mechanisms of the baseline release itself. These mechanisms are part of an unmodified system and are not deviations.

| Mechanism | Effect on installed files | Source |
|---|---|---|
| Kernel relinking | The installation script unpacks the kernel objects from the archive `/usr/share/relink/kernel.tgz` of the base set, removes the archive, and relinks the kernel at the end of installation. The system relinks the kernel in the background at the end of every start, and the new kernel is used from the next start. `/bsd` therefore differs from the kernel of the file set on every system. Each relinking also writes files of its own beside the kernel objects and records the checksum of the new kernel in `/var/db/kernel.SHA256`. | [S-SRC-INSTALL-SUB], [S-SRC-REORDER-KERNEL], record of VT-027 |
| Library and program relinking | At every start, the start script relinks, in random order, the dynamic linker, the latest versions of `libc` and `libcrypto`, and every program that has an archive below `/usr/share/relink`. On OpenBSD 8.0 these are 12 programs: `sshd`, `sshd-auth`, `sshd-session`, `ssh-agent`, `smtpd` with its six helper programs, and `httpd`. The start script keeps the previous dynamic linker as `/usr/libexec/ld.so.save`. | [S-SRC-RC], records of VT-027 and VT-044 |
| Installer output | The installation script writes, among others, `/etc/fstab`, the host name and network files, `/etc/installurl`, `/etc/kbdtype`, the time zone link, the account databases, the random seed files, `/etc/rc.conf.local` entries for its own questions, and the checksum records under `/var/db`. Of the files that the sets contain, it changes the access modes of the kernels, the time zone link, and the account files `/etc/group`, `/etc/master.passwd`, `/etc/passwd`, `/etc/pwd.db`, and `/etc/spwd.db`. It also creates the home directory of the user from the skeleton directory, the mail file of the user, `/root/.forward`, and the directories `/usr/obj`, `/usr/xobj`, and `/usr/src`. | [S-SRC-INSTALL-SUB], records of VT-027 and VT-044 |
| Reference configuration | The configuration files of the `etc` sets are extracted at installation, and their reference copies are kept in `/var/sysmerge` for `sysmerge(8)`. | [S-SRC-INSTALL-SUB], [S-MAN-SYSMERGE] |
| Base patches | `syspatch(8)` replaces files of the base system with files of a signed patch and keeps the replaced files for reverting. A patch can also add a file that no file set contains. When a patch changes kernel objects, `syspatch(8)` relinks the kernel. After it has installed patches, it sets owner, group, and mode of the directories of the system as the `mtree(8)` specifications of the release state them. Below `/var/syspatch` it keeps a directory with a signature file and the archive for reverting for each installed patch. A run that failed can leave an empty directory of a patch that is not installed (record of VT-007, row P-4). It does not install the members of a patch that lie in the relinking directory of a kernel that does not run. | [S-MAN-SYSPATCH], records of VT-027 and VT-044 |
| Start script | At every start, the start script replaces the first line of `/etc/motd` with the version line of the running kernel, and writes the random seed files and `/var/run/dmesg.boot`. It creates the host keys of `sshd(8)`, `isakmpd(8)`, and `iked(8)` and the key file `soii.key` when they do not exist, keeps the kernel that runs as `/bsd.booted`, and writes the session record `utmp`, the databases `kvm_bsd.db`, `dev.db`, and `ld.so.hints`, the ACPI tables in `/var/db/acpi`, the directories in `/tmp`, and the run files of `rc.subr(8)` in `/var/run/rc.d`. | [S-SRC-RC], records of VT-027 and VT-044 |
| Programs at run time | Programs of the base system write to files that the file sets deliver empty: `syslogd(8)` writes the log files that `/etc/syslog.conf` names, and the login programs write `/var/log/lastlog` and `/var/log/wtmp`. Running programs also create the sockets of `syslogd(8)`, `sndiod(8)`, `cron(8)`, `ntpd(8)`, and `smtpd(8)`, the process file of `syslogd(8)`, `/var/db/ntpd.drift`, `/var/log/pflog`, the queue directories of `smtpd(8)`, and the lease file of `dhcpleased(8)`, which the installation script moves into the installed system. | Records of VT-027 and VT-044 |
| Device nodes | The installation script runs `MAKEDEV(8)` for all devices and for each disk, and the start script makes the nodes of the root disk. A sign-in changes the owner and the group of the terminal and of the devices that `/etc/fbtab` names. Running programs create sockets and lock files in `/dev`. | [S-SRC-INSTALL-SUB], [S-SRC-RC], record of VT-044 |
| Firmware | `fw_update(8)` adds firmware files that are not part of the file sets. | [S-MAN-FW-UPDATE] |

The base conformance test has two parts. The comparison (VT-027) compares an installed kulea OS system with the official file sets and assigns every differing file to one of three classes: changed by a mechanism of this table, generated by the installer, or an entry of the deviation register. The judgment (VT-044) gives every object that no file set contains one result: written by a mechanism of this table, member of an installed base patch, or an entry of the deviation register. A file or an object that fits no class fails the test. The complete lists of the files and objects of a mechanism are outputs of VT-027 and VT-044 and are maintained with the test. Each entry of a list is a rule that names the file or the objects, the attributes that the mechanism changes or sets, a check, and the place in the release sources that makes the change.

The table has no row for `dbupdate(8)`, and the test has no rule for it yet. An update of the system databases changes `/etc/ssl/cert.pem` and the zone files in content and in mode or group, and the check mode of the tool, `dbupdate -n`, creates `/var/dbupdate` (KOS-ARC-06, sections 4.2 and 4.4; record of VT-007, rows B-1 and B-2).

Validation task VT-027 established the test on OpenBSD 8.0. Every difference of a standard installation from the file sets has a rule, after the first start and after all base patches (record of VT-027, section 6). Three properties of the test follow from that work:

1. The file sets include the archives that the installation script unpacks from them: the two archives of `/etc` and the kernel archive.
2. On a system with base patches, a file fails the test when an installed patch delivers it with other content and it still has the content of the file set.
3. The test judges every object that no file set contains. Validation task VT-044 established this part on OpenBSD 8.0: on a standard installation, after the first start and after all base patches, every such object has a rule or is a member of an installed patch, except `/etc/installurl`, which the procedure of VT-027 wrote and which is registered as a deviation of the test system (record of VT-044). A program, a file, or a device node that is added to a directory of the base system fails the test, and section 6.1 counts a file that the project adds there as a deviation. For some objects the test checks the place, the type, the owner, and the access rights, and not the content. The record lists them (section 8); among them are `/bsd.booted` and `/usr/libexec/ld.so.save`.

## 4. Documented customization interfaces used

The distribution layer reaches the system only through interfaces that the manual of the baseline release documents (DP-1, AR-2). The table lists every such interface, its use, and the specifying document.

| Interface | Documented in | Use by kulea OS | Specified in |
|---|---|---|---|
| Response file of the installation script | `autoinstall(8)` [S-MAN-AUTOINSTALL] | The installation back end (KC-02) answers the questions of the unmodified installation script from the validated installation plan. | KOS-ARC-05, section 3 |
| Site set `siteNN.tgz` and the script `install.site` | `install.site(5)` [S-MAN-INSTALL-SITE] | Carries the kulea trust anchors and the script that installs packages and applies the default configuration at the end of installation. Used by both installation paths. | KOS-ARC-05, sections 2 and 3 |
| `rc.firsttime` | `rc(8)` [S-MAN-RC], [S-SRC-RC] | One-time commands at the first start of the installed system. The installation script itself schedules `fw_update(8)` and a patch check there. | KOS-ARC-05, section 8 |
| Template for automatic disk allocation | `disklabel(8)`, option `-T` [S-MAN-DISKLABEL] | Defines the storage layout. The template is supplied through the response file. | KOS-ARC-05, section 4 |
| Disk encryption at installation | `autoinstall(8)`, `bioctl(8)` [S-MAN-BIOCTL], [S-OB-75] | The installation script creates the `softraid(4)` CRYPTO volume when the response file selects it. | KOS-ARC-05, section 5 |
| Extraction of the installer RAM disk | `rdsetroot(8)` [S-MAN-RDSETROOT] | The installation back end obtains the unmodified installer file tree from `bsd.rd`. | KOS-ARC-05, section 3 |
| Local service settings | `rc.conf.local(8)` through `rcctl(8)` [S-MAN-RC-CONF], [S-MAN-RCCTL] | Enables and configures the default service set. Entry DEV-02. | [KOS-ARC-07](network-services.md) |
| Login class drop-in file | `login.conf(5)` [S-MAN-LOGIN-CONF] | Supplies the login class `kulea`. Entry DEV-03. | [KOS-SEC-03](../security/privilege-trust.md) |
| `doas.conf(5)` | [S-MAN-DOAS] | Command-line administration for administrators. Entry DEV-04. | KOS-SEC-03 |
| `pf.conf(5)` | [S-MAN-PF-CONF] | Default packet filter ruleset. Entry DEV-01. | KOS-ARC-07 |
| Trust anchors in `/etc/signify` | `signify(1)`, `pkg_add(1)` [S-MAN-SIGNIFY], [S-MAN-PKG-ADD] | Adds the kulea public keys. Entry DEV-05. | [KOS-SEC-06](../security/supply-chain.md) |
| Configuration option of the display manager | `xenodm(1)`, option `-config` [S-MAN-XENODM] | Starts `xenodm(1)` with a configuration file in a location of the project, so that no shipped Xenocara file changes. The option is set through `rcctl(8)` (DEV-02). | [KOS-ARC-04](desktop.md) |
| Power event hooks | `apmd(8)` [S-MAN-APMD] | Hook scripts for suspend, hibernation, and resume. Entry DEV-06. | KOS-ARC-04 |
| Device event scripts | `hotplugd(8)` [S-MAN-HOTPLUGD] | Scripts for attachment and detachment of devices. Entry DEV-07. | ADR-0031 |
| Package tools and package path | `pkg_add(1)`, `packages(7)`, `installurl(5)` [S-MAN-PKG-ADD], [S-MAN-PACKAGES7], [S-MAN-INSTALLURL] | Installation and update of official packages and kulea packages. `/etc/installurl` stays as the installation script writes it. | [KOS-ARC-06](packages-updates.md) |
| Base patch tool | `syspatch(8)` [S-MAN-SYSPATCH] | Operated by the Update Manager through the Privileged Helper. | KOS-ARC-06 |
| Release upgrade tool and its hooks | `sysupgrade(8)`, `install.site(5)` (`upgrade.site`), `sysmerge(8)` [S-MAN-SYSUPGRADE], [S-MAN-SYSMERGE] | Release upgrade of the base system and configuration merge. Entry DEV-09. | KOS-ARC-06 |
| Firmware tool | `fw_update(8)`, option `-p` [S-MAN-FW-UPDATE] | Installs firmware from the installation media and from the OpenBSD firmware site. | KOS-ARC-05, section 3, KOS-ARC-06 |
| Account tools | `useradd(8)` and related programs [S-MAN-USERADD] | Login class, groups, and home directory mode of accounts. | KOS-SEC-03 |
| Boot loader configuration on the media | `boot(8)` [S-MAN-BOOT8] | Selects the kernel that the installation media start by default. No boot configuration file is written to the installed system. | KOS-ARC-05, sections 2 and 7 |

**Guidance:** A design that needs an interface missing from this table adds a row here, and an entry in section 7 when the interface is not documented as stable, before the dependent component is implemented.

## 5. Baseline adoption procedure

A baseline adoption moves the project from OpenBSD release N to release N+1. It takes place twice a year (PC-16) and is bounded by the release alignment objective of ADR-0002: the upgrade path is published within 7 days of the OpenBSD release, and installation media within 21 days. The build and publication steps are specified in [KOS-OPS-01](../operations/build-release.md), section 3. This section specifies the integration steps, which precede them.

| Step | Activity | Output | Blocks the release when |
|---|---|---|---|
| 1 | **Preview on development snapshots.** Before OpenBSD publishes release N+1, the baseline conformance suite (KC-19) runs against OpenBSD development snapshots. Snapshots are used for this test only and are never delivered to users (NG-5). | List of changed interfaces and failed constraints, each with an owner | Not applicable. The step produces early warnings. |
| 2 | **Identify the release.** Record the release number, the publication date, and the announcement. Obtain the file sets, the checksum list, and its signature from the release directory of release N+1, and verify them with the base key of release N+1, which release N already carries in `/etc/signify` ([S-SRC-SIGNIFY-KEYS]). The signature alone does not distinguish a release from a development snapshot, so the origin directory and the version string of the kernel are recorded and checked as well (KOS-OPS-01, section 3.5). | Verified local copy of the release, recorded checksums | Verification fails, or the files are not those of the release. |
| 3 | **Review the published changes.** Read the release announcement, the list of changes, and the upgrade guide of release N+1 for removed functions, changed defaults, and required manual steps. | Change review record, input to the release notes | A required manual step has no place in the upgrade workflow. |
| 4 | **Re-verify the platform constraints.** Execute section 8 for PC-1 to PC-17. | Constraint record for the baseline | A constraint has changed and the dependent design is not updated. |
| 5 | **Run the upstream interface tests.** Execute the conformance test of every entry of section 7 against release N+1. | Interface record for the baseline | Any test fails. |
| 6 | **Review the deviation register.** For every entry of section 6, compare the reference file of release N+1 with that of release N, and repeat the verifying test of the entry. | Updated register, updated default configuration package | A deviation no longer applies cleanly or its test fails. |
| 7 | **Rebuild the distribution layer.** Build the kulea packages on release N+1 with the toolchain of that release (KOS-OPS-01). | Package set for the new release series | A package fails to build or its tests fail. |
| 8 | **Rehearse the upgrade.** Upgrade a system of release series N to N+1 with `sysupgrade(8)`, without and with disk encryption, and run the base conformance test on the result. | Upgrade rehearsal record | The rehearsal or the conformance test fails. |
| 9 | **Rehearse the installation.** Install from candidate media through both installation paths and run the base conformance test and the installation acceptance tests. | Installation rehearsal record | A test fails. |

The procedure of step 8 was first exercised by validation task VT-008, from OpenBSD 7.9 to OpenBSD 8.0. The upgrade completed without and with disk encryption. The base conformance test did not pass on the upgraded systems: of 39 differences from the file sets 11 had no rule, 88 files and directories of the previous release stayed below `/usr` and in `/etc/signify`, the test has no rules for the objects of packages and of deviations, and two of its rules take the root disk for `sd0`, so that three more objects had no rule on the encrypted system (record of VT-008, rows U-12 and E-3). What the test requires of an upgraded system is not decided (matter 14 of [KOS-PMG-02](../project/decisions.md), section 7). VT-027 and VT-044 established the base conformance test of steps 8 and 9 on a standard installation of OpenBSD 8.0 (section 3.2). NFR-MNT-002 requires steps 4 and 5 for every baseline release and requires every failure to be resolved before a release on that baseline.

**Guidance:** Steps 4 to 6 are automated wherever the check is mechanical, because every manual step adds to the time between an OpenBSD release and the upgrade path, during which the previous release series receives no application security updates (PC-4, DP-13).

## 6. Deviation register

### 6.1 Rules

A deviation is a file of the base system whose installed content differs from the official file set by a decision of the project, or a file that the project adds to a directory of the base system ([KOS-REF-01](../reference/glossary.md)). The following rules apply.

1. Every deviation has an entry in section 6.2 before it is implemented. An entry names the file, the change, the justification, the owning ADR, the verifying test, and the behavior of `sysmerge(8)` and of a release upgrade.
2. A file in a location assigned to the project by [KOS-ARC-08](configuration.md), section 3, is not a deviation. A file is a deviation when the project places it where a program of the base system reads it.
3. No deviation changes a file that the `base` set or an X set installs. A release upgrade replaces those files unconditionally, and a base patch can replace them at any time. The deviations are limited to files of the `etc` sets, files that the baseline release leaves to the administrator, and files added to directories that the baseline release provides for that purpose.
4. A file that an administrator's action creates or changes through Settings, for example a network interface file, is system state under AR-3 and is not a deviation.
5. A deviation is preferred to no mechanism only when the baseline release offers no separate file for the setting. The alternatives considered are named in the justification.
6. The base conformance test (VT-027 and VT-044) fails when an installed system contains a difference from the official file sets, or an object that no file set contains, that is neither a mechanism of section 3.2 nor an entry of this register.

### 6.2 Entries

| ID | File | Change | Justification | Owning ADR | Verifying test |
|---|---|---|---|---|---|
| DEV-01 | `/etc/pf.conf` | Content replaced by the kulea default ruleset. | The shipped ruleset passes inbound connections ([S-SRC-PF-CONF]). O-3 and ADR-0015 require that unsolicited inbound traffic is blocked. `pf.conf(5)` is the only file from which the start script loads the ruleset ([S-SRC-RC]). | ADR-0015 | The ruleset loads without error, and the inbound and outbound probes of VT-024 give the specified results. |
| DEV-02 | `/etc/rc.conf.local` | Service settings written with `rcctl(8)` at installation: the default service set of KOS-ARC-07 and the flags of `xenodm(1)`. | The file is the place that the baseline release documents for local service settings, and `rcctl(8)` is its documented editor ([S-MAN-RC-CONF], [S-MAN-RCCTL]). The installation script writes the same file for its own questions ([S-SRC-INSTALL-SUB]). | ADR-0015 | `rcctl ls on` equals the specified default service set, and `rcctl get xenodm flags` equals the specified value. |
| DEV-03 | `/etc/login.conf.d/kulea` | File added. It defines the login class `kulea`. | A class file in this directory takes precedence over the same class in `/etc/login.conf`, and the directory is part of the `base` set ([S-MAN-LOGIN-CONF], [S-SRC-LOGIN-CONF]). `/etc/login.conf` itself stays unchanged. VT-014 observed both: the file governs the session, and it decides when `/etc/login.conf` holds a class of the same name. | ADR-0028 | An account of class `kulea` receives the limits of the file ([KOS-SEC-03](../security/privilege-trust.md), section 2.2). `/etc/login.conf` is identical to the reference file. |
| DEV-04 | `/etc/doas.conf` | File created with the rule `permit persist :wheel`. | The baseline release installs no `doas.conf` and ships an example only ([S-SRC-ETC]). Administrators need a command-line path to root privilege because the root password is disabled (DEV-08). | ADR-0028 | The file contains exactly the specified rule, an administrator obtains root privilege with `doas(1)` after authentication, and a standard account does not. |
| DEV-05 | `/etc/signify/kulea-NN-pkg.pub`, `/etc/signify/kulea-NN-media.pub` | Files added for the current release series and for the series that follows. | `pkg_add(1)` verifies packages against the keys of this directory, and `signify(1)` looks for keys there ([S-SRC-PKG-ADD], [S-MAN-SIGNIFY]). | ADR-0020 | The key files equal the published keys of the release series. A kulea package with a valid signature installs, and one altered by one byte is rejected. |
| DEV-06 | `/etc/apm/suspend`, `/etc/apm/hibernate`, `/etc/apm/resume` | Hook scripts added. | `apmd(8)` runs these files when they exist and are executable. The directory does not exist in the file sets ([S-MAN-APMD]). The hooks lock the session before the system suspends or hibernates and repeat the lock request after resume (KOS-ARC-04, section 5.2). | ADR-0008 | On every path of the default configuration that suspends or hibernates the system, the session is locked before the system sleeps. KOS-ARC-04, sections 5.1 and 5.2, state what VT-013 observed. |
| DEV-07 | `/etc/hotplug/attach`, `/etc/hotplug/detach` | Scripts added. Subject to the selection of ADR-0031. | `hotplugd(8)` executes these two scripts, and the directory is part of the `base` set ([S-MAN-HOTPLUGD]). | ADR-0031 | Attachment and removal of removable storage produce the specified events, established by VT-021. |
| DEV-08 | `/etc/master.passwd` and the databases generated from it | The password field of `root` holds a value that matches no password. | The response file interface documents the value of 13 asterisks for disabling password logins of an account ([S-MAN-AUTOINSTALL]). ADR-0028 selects administration through the first account. | ADR-0028 | No password authenticates as `root` at the console, at the sign-in screen, or through `su(1)`. Single-user mode gives a root shell at the console (KOS-ARC-05, section 7). |
| DEV-09 | `/etc/sysmerge.ignore` | File created. It lists `/etc/pf.conf`. VT-008 saw its effect in a constructed case only. The entry stays in the register, and gate G1 decides it with ADR-0017 (header of the ADR). | `sysmerge(8)` leaves the files named in this file out of its comparison ([S-MAN-SYSMERGE]). Without the entry, every release upgrade that changes the shipped ruleset leaves a pending merge on every installed system. The project merges such a change once, in step 6 of section 5. | ADR-0017 | After an upgrade rehearsal, `/etc/pf.conf` is the kulea ruleset of the new release series and `sysmerge(8)` does not report it as pending. VT-008 observed both, with a test ruleset; the run reported another file, which a base patch had replaced (KOS-ARC-06, section 5.5). |

DEV-09 is added by this document to the eight entries that the documentation baseline assigned in advance.

### 6.3 Behavior under sysmerge and release upgrade

`sysmerge(8)` compares the configuration files of the system with the reference copies of the `etc` sets. In its default mode it upgrades a file automatically when the file has no local change, and installs files that are missing. In batch mode, which the upgrade schedules for the first start after a release upgrade, it saves differing files for later processing by the administrator. It never processes `/etc/master.passwd`, `/etc/passwd`, `/etc/group`, `/etc/pwd.db`, `/etc/spwd.db`, `/etc/localtime`, `/etc/motd`, and a small number of further files, and it creates missing users and groups ([S-MAN-SYSMERGE], [S-SRC-INSTALL-SUB]).

| ID | Part of a reference set | Behavior of `sysmerge(8)` | Behavior of a release upgrade |
|---|---|---|---|
| DEV-01 | Yes (`etc` set) | With DEV-09 the file is left out of the comparison. Without DEV-09 the file counts as locally changed, is not upgraded automatically, and stays pending in batch mode when the reference file changed. | The upgrade does not extract the file. The default configuration package of the new release series supplies the ruleset for that series. |
| DEV-02 | No | Not compared. | Kept. No file set contains the file. |
| DEV-03 | No | Not compared. The directory belongs to the `base` set. | Kept. Extraction of the directory entry does not remove files in it. |
| DEV-04 | No | Not compared. | Kept. |
| DEV-05 | No | Not compared. | Kept by the upgrade of the base system. The update of the default configuration package then removes the unchanged keys of the previous series and adds those of the series after the next (KOS-SEC-06, section 3.1). The OpenBSD keys of earlier releases stay, and the upgrade adds those of the release after the new one: after the upgrade of VT-008 to 8.0 the directory held the keys of 7.2 to 8.1 (row U-13). `sysupgrade(8)`, `syspatch(8)`, and `fw_update(8)` select their keys by the names `openbsd-NN-base.pub`, `openbsd-NN-syspatch.pub`, and `openbsd-NN-fw.pub` and do not read the kulea keys ([S-SRC-SYSUPGRADE], [S-SRC-SYSPATCH], [S-SRC-FW-UPDATE]). |
| DEV-06 | No | Not compared. | Kept. |
| DEV-07 | No | Not compared. The directory belongs to the `base` set. | Kept. |
| DEV-08 | Excluded by `sysmerge(8)` | Never processed. | Kept. New system accounts of the release are added by `sysmerge(8)`. |
| DEV-09 | No | Read as the exclusion list. | Kept. |

The statements of this table follow from the manual and the sources. VT-008 observed the behavior of every entry in the upgrade from 7.9 to 8.0, with test content in the place of the product's, and found it as the table states after the correction of the row DEV-05 (record of VT-008, row M-3). What DEV-09 does was seen in a constructed case only, because the reference of `/etc/pf.conf` is the same file in both releases (KOS-ARC-06, section 5.5). FR-UPD-014 specifies what the Update Manager does with files that remain pending.

The security consequence of DEV-05 is recorded here because it follows from a property of the package tools: `pkg_add(1)` accepts a package signed with any package key present in `/etc/signify`, for any repository ([S-SRC-PKG-ADD]). The kulea package key therefore has the same authority on an installed system as the OpenBSD package key. Its protection is specified in ADR-0020 and KOS-SEC-06.

## 7. Upstream interface inventory

### 7.1 Scope

AR-2 requires that every dependency on an OpenBSD interface that is not documented as stable is listed with the test that detects a change. Three kinds of interface fall under this rule: the text and order of questions and messages of programs, the output format and exit status of command-line tools, and conventions that are visible in the sources and absent from the manual. Library and system calls that the manual documents are outside this inventory.

Each entry names the interface, the component that depends on it, the source in which the present behavior was verified, and the conformance test of the baseline conformance suite (KC-19) that fails when the behavior changes. The tests run in step 1 and step 5 of section 5.

### 7.2 Installation and storage

| ID | Interface | Depends on it | Verified in | Conformance test |
|---|---|---|---|---|
| UI-01 | Text of the questions of the installation script and the form of their answers, including the questions of the machine-dependent part. The response file is matched against the question text. | KC-02, documented answers of the standard installer path | [S-SRC-INSTALL-SUB] revision 1.1292 of the release, [S-SRC-INSTALL-MD-AMD64], [S-SRC-INSTALL-MD-ARM64], [S-MAN-AUTOINSTALL] | The question strings are extracted from the script of the new baseline and compared with the recorded list. An unattended installation with each reference response file completes in a virtual machine, and the answer log of the script shows the expected sequence with no question answered by default unintentionally. |
| UI-02 | Invocation of the script in unattended mode with a response file, its working paths (`/tmp/ai`, `/tmp/i`, `/mnt`, `/mnt2`), its completion marker, its exit behavior, its effects on the running system (host name, console keyboard encoding, loopback interface, swap partition of the target, device nodes, and the attempt to end the processes of two unprivileged accounts), and the hardware information that it takes from the messages of the running kernel. | KC-02 | [S-SRC-INSTALL-SUB], [S-SRC-DOT-PROFILE], [S-SRC-VGA-APERTURE] | A run with a valid response file ends with the marker present and control returned to the caller. A run with an injected failure ends without the marker. The list of effects on the running system recorded by VT-001 (its record, section 6.4) is compared with the script of the new baseline. |
| UI-03 | Content of the installer RAM disk: the file tree obtained from `bsd.rd` with `rdsetroot(8)` and the programs that the script calls from it. In a changed root the program `mknod` of the tree cannot make a device node, because the kernel refuses it (KOS-ARC-05, section 3.4, item 10). | KC-02 | [S-MAN-RDSETROOT], [S-SRC-RAMDISK-AMD64] | The tree is extracted from the `bsd.rd` of the new baseline, and the list of its files is compared with the recorded list. |
| UI-04 | Site set handling: the set name `siteNN.tgz`, its extraction after all other sets, the execution of `/install.site` in the installed system, the failure of the installation when that script ends with a non-zero status, and the questions asked for a set that the signed checksum list does not contain. | KC-02, KC-12, KC-17 | [S-SRC-INSTALL-SUB], [S-MAN-INSTALL-SITE] | An installation with the site set runs `install.site` exactly once after the sets, and the two answers that admit the site set match no question about an official set. An installation whose site script ends with a non-zero status ends without the completion marker. |
| UI-05 | Template format of `disklabel -T`, the options `-w`, `-A`, and `-F`, and the built-in automatic allocation table. | KC-02 (layout arithmetic) | [S-MAN-DISKLABEL], [S-SRC-DISKLABEL] | For each disk size class, the template applied to a virtual disk of that size yields the partition sizes that the layout arithmetic of the core library predicts. |
| UI-06 | Mount options that the installation script writes to `/etc/fstab`. | KOS-ARC-05, section 4, NFR-SEC-010 | [S-SRC-INSTALL-SUB] | The generated `/etc/fstab` of a default installation equals the recorded option table. |
| UI-07 | `bioctl(8)`: creation of a CRYPTO volume as the script performs it, the options `-s` and `-P`, and the status output from which volume and chunk are read. | KC-02, operation OP-36 of the Privileged Helper | [S-MAN-BIOCTL], [S-SRC-BIOCTL], [S-SRC-INSTALL-SUB] | A volume is created and its passphrase changed with input on standard input only. The status output is parsed by the platform library. |
| UI-08 | `fdisk(8)` calls of the script for a whole disk, including the size of the EFI system partition. | KOS-ARC-05, sections 4 and 6 | [S-MAN-FDISK], [S-SRC-INSTALL-MD-AMD64], [S-SRC-INSTALL-MD-ARM64] | The partition table of a default installation equals the recorded table. |
| UI-09 | `installboot(8)` as the script calls it: the files written to the EFI system partition and the firmware boot variables set. At a securelevel above 0 it sets no boot variable (KOS-ARC-05, section 6.1). | KOS-ARC-05, sections 6 and 7 | [S-MAN-INSTALLBOOT] | After a default installation on a UEFI virtual machine, the files of the EFI system partition and the boot variables equal the recorded state. |
| UI-10 | Boot loader behavior: the commands of the boot prompt, the passphrase prompt for an encrypted volume, and the handling of `/bsd.upgrade`. | KOS-ARC-05, section 7, release upgrade workflow | [S-MAN-BOOT8], [S-SRC-STAND-BOOT] | The recovery procedures of KOS-ARC-05, section 7, are executed on the new baseline. |
| UI-11 | Order of the start script: filesystem check, mounting, packet filter, network, `rc.sysmerge`, base daemons, `rc.firsttime`, package daemons, and the display manager. | KC-12, KOS-ARC-05, section 8 | [S-SRC-RC] | A marker command in `rc.firsttime` runs once, before the package daemons and before the display manager. |

### 7.3 Updates and trust anchors

| ID | Interface | Depends on it | Verified in | Conformance test |
|---|---|---|---|---|
| UI-12 | `syspatch(8)`: the options `-c`, `-l`, and `-r`, the form of their output, the exit status, and the refusal on kernels that are not release kernels. | Update Manager (KC-04), Privileged Helper | [S-MAN-SYSPATCH], [S-SRC-SYSPATCH] | Against a local mirror with known patches, the list of available patches, the installation, and the reverting give the recorded output and status. |
| UI-13 | `pkg_add(1)`, `pkg_info(1)`, and `pkg_delete(1)`: non-interactive options, output form, exit status, and the handling of an update that cannot be completed. | KC-04, Privileged Helper, `install.site` | [S-MAN-PKG-ADD], [S-SRC-PKG-ADD] | Against a local repository with known packages, installation, update, and removal give the recorded output and status. |
| UI-14 | Trust rule of the package tools: a package is accepted when its signature verifies against any key of `/etc/signify` whose name ends in `-pkg.pub`. | ADR-0020, KOS-SEC-06 | [S-SRC-PKG-ADD] | A package signed with a key outside the directory is rejected, and one signed with either present package key is accepted. |
| UI-15 | `fw_update(8)`: detection of devices from the kernel messages, the options `-p`, `-n`, and `-l`, verification of a source directory through its signed checksum list, and the absence of verification for firmware files named as arguments. | `install.site`, KC-03, KC-04 | [S-MAN-FW-UPDATE], [S-SRC-FW-UPDATE] | With a local source directory, an archive altered by one byte is not installed. The detection output for the reference machines equals the recorded output. |
| UI-16 | `sysupgrade(8)`: its options, the directory `/home/_sysupgrade`, the response file `/auto_upgrade.conf`, the kernel file `/bsd.upgrade`, the refusal when `/usr` is 90 % full, and the key name pattern. | KC-04, KOS-ARC-05, section 4 | [S-MAN-SYSUPGRADE], [S-SRC-SYSUPGRADE] | The upgrade rehearsal of section 5, step 8. |
| UI-17 | `sysmerge(8)`: batch mode after an upgrade, the list of files that it never processes, the exclusion file, and the location of saved files. | KC-04, DEV-09 | [S-MAN-SYSMERGE], [S-SRC-SYSMERGE] | The upgrade rehearsal records the result for every entry of section 6. |
| UI-18 | Names of the public keys in `/etc/signify` (`openbsd-NN-base.pub`, `-pkg.pub`, `-fw.pub`, `-syspatch.pub`) and the presence of the keys of the next release. | KC-02, KC-04, KOS-SEC-06 | [S-SRC-SIGNIFY-KEYS] | The key files of the new baseline are listed and compared with the expected names for releases N+1 and N+2. |
| UI-19 | `/etc/installurl`: one mirror address per line, read by `syspatch(8)`, `sysupgrade(8)`, and `pkg_add(1)`. | KC-04 | [S-MAN-INSTALLURL], [S-SRC-SYSPATCH] | The tools of UI-12, UI-13, and UI-16 reach a local mirror named in the file. |
| UI-20 | Kernel version string: the forms of `kern.version` and `kern.osrelease` from which `syspatch(8)`, `pkg_add(1)`, `fw_update(8)`, and `sysupgrade(8)` derive the release and the package directory. | KC-04, KC-16, ADR-0026 | [S-SRC-SYSPATCH], [S-SRC-PKG-ADD], [S-SRC-FW-UPDATE], [S-SRC-SYSUPGRADE] | The strings of the release kernel are parsed by the platform library and give the release number of the baseline. |

### 7.4 Session, power, devices, and network

| ID | Interface | Depends on it | Verified in | Conformance test |
|---|---|---|---|---|
| UI-21 | `xenodm(1)`: the option `-config`, the configuration resources, and the scripts that the shipped configuration names. | KC-12, KC-13, KOS-ARC-04 | [S-MAN-XENODM], [S-XENOCARA-XENODM] | The shipped configuration files of the new baseline are compared with those of the previous one, and a sign-in through the kulea configuration reaches the session. |
| UI-22 | `apmd(8)`: the hook file names under `/etc/apm` and the requests accepted from `apm(8)`. | DEV-06, Privileged Helper (OP-05) | [S-MAN-APMD], [S-SRC-APMD] | A suspend request on a reference machine runs the suspend hook before the system sleeps and the resume hook afterward. |
| UI-23 | `hotplugd(8)`: the script names and the two arguments, device class and device name. | DEV-07, ADR-0031 | [S-MAN-HOTPLUGD] | Attaching a storage device to a virtual machine calls the attach script with the recorded arguments. |
| UI-24 | `ifconfig(8)`: the output of a wireless scan and the status lines from which interface type, address, and association are read. | Settings (KC-05), Privileged Helper, KOS-ARC-07 | [S-MAN-IFCONFIG] | Recorded outputs of the reference adapters are parsed by the platform library, and a scan on a reference machine parses without error. |
| UI-25 | `hostname.if(5)`: the file naming and the directives that kulea OS writes for wired and wireless connections. | KC-05, Privileged Helper | [S-MAN-HOSTNAME-IF] | A generated file brings up a connection through the network start script on a reference machine. |
| UI-26 | Routing socket messages from which the Session Agent reads changes of interface and address state. | KC-09 | [S-MAN-ROUTE4] | Link changes in a virtual machine produce the recorded message types. |
| UI-27 | `rcctl(8)`: the subcommands and the output of `get` and `ls`, and the variables that it writes to `rc.conf.local`. | KC-12, Privileged Helper, DEV-02 | [S-MAN-RCCTL], [S-SRC-RC-CONF] | Each service operation of the operation catalog is executed and read back. |
| UI-28 | `xidle(1)`: started without a corner position and without an inactivity timeout, it runs its program only when it receives the signal SIGUSR1. | Lock before suspend ([KOS-ARC-04](desktop.md), section 5.2), DEV-06 | [S-MAN-XIDLE] | The signal sent to the lock request receiver of a session starts the lock command once, and the program is not started without the signal. |
| UI-29 | System controls `kern.audio.record` and `kern.video.record`: their names, the default value 0, and the silence or blank frames that a recording program receives at that value. | Default configuration, operations OP-21 and OP-35 of the Privileged Helper, FR-SEC-004, NFR-PRV-003 | [S-MAN-SYSCTL2], [S-MAN-AUDIO-VIDEO] | On a default installation both controls read 0. On a reference machine a recording program receives silence and a capture program receives blank frames until the control is set to 1. |
| UI-30 | Keyboard layout of the X server: the server maps the keyboard encoding of the console to a layout of the X keyboard configuration when it starts. | System keyboard layout ([KOS-ARC-08](configuration.md), section 8), ADR-0011, ADR-0025 | [S-XENOCARA-XSERVER-WSCONS], [S-MAN-KBD] | For every selectable keyboard layout, the layout that the X server reports after a start with that console encoding equals the recorded value. |

### 7.5 Maintenance of the inventory

1. A component may depend only on entries of this inventory and on documented library and system calls. A review that finds another dependency adds the entry and its test before the component is released.
2. All parsing of tool output and all generation of files in upstream formats is placed in the platform library (KC-11), so that a changed interface is corrected in one place (AR-5).
3. A conformance test compares with a recorded expectation. When a test fails on a new baseline, the expectation is not updated until the dependent component has been reviewed.
4. The inventory above lists the interfaces known at the documentation baseline. Entries UI-21 to UI-30 are owned by the documents named in their rows and are refined there.

## 8. Re-verification of platform constraints per baseline

The platform constraints PC-1 to PC-17 are defined in [KOS-FND-04](../foundation/principles.md), section 3. They are facts about OpenBSD on which the architecture rests, and each of them can change with a release. Step 4 of section 5 re-verifies them for every baseline release. Three methods are used: a test executed on the new baseline (T), a review of the named primary source (R), and an inspection of the published mirror content (M).

| Constraint | Subject | Method | Re-verification |
|---|---|---|---|
| PC-1 | `syspatch(8)` on official releases, architectures with binary patches | T, M | The conformance test of UI-12. The patch directories of the mirror are listed per architecture. |
| PC-2 | `sysupgrade(8)` and signed sets, one release step | T, R | The upgrade rehearsal. The upgrade guide of the new release is read for the supported starting release. |
| PC-3 | Base fixes for the two most recent releases | R, M | The support statement of the FAQ is read. The errata pages of releases N and N-1 are checked for entries after the publication of N+1. |
| PC-4 | Package fixes for the most recent release, architectures with updated packages | R, M | The FAQ statement is read. The directories of updated packages of releases N and N+1 are listed per architecture with their last change. |
| PC-5 | No development ports tree on a release | R | The ports FAQ is read. |
| PC-6 | Installer on a RAM disk kernel, customization interfaces | T | The conformance tests of UI-01 to UI-04. |
| PC-7 | Verification of sets by the installer, unsigned sets on official images | T, R | An installation with an altered set stops. The image makefile of the new baseline is read for the signature file. |
| PC-8 | Passphrase in the response file as plain text | R | The installation script and `autoinstall(8)` are read for the passphrase question. A change that permits another form is an improvement to adopt. |
| PC-9 | Firmware outside the file sets, behavior of firmware on the media | T, R | The conformance test of UI-15. The installation FAQ is read. |
| PC-10 | `doas(1)` requires a terminal for password authentication | R, T | The source of `doas(1)` is read. A request without a terminal is refused. |
| PC-11 | CRYPTO discipline, bootable platforms, no stacking | T, R | An encrypted installation starts on amd64. The disk FAQ and `softraid(4)` are read. |
| PC-12 | Audio and video recording off by default | T | The two system controls are read on a new installation. |
| PC-13 | X in the base system, Wayland through ports | R, M | The release announcement and the package directory are checked. |
| PC-14 | `vmd(8)` guests without a graphics device | R | The virtualization FAQ and `vmd(8)` are read. |
| PC-15 | Apple Silicon prerequisites and model list | R | The arm64 platform page is read. |
| PC-16 | Release interval | R | The publication dates of the last four releases are recorded. |
| PC-17 | License policy for contributions | R | The policy page is read. |

The result of each row is recorded for the baseline with the date, the revision of the source, and the person or job that executed it. A changed constraint is reported to the owner of every ADR that cites it, and the ADR is reviewed before the release on the new baseline ([KOS-PMG-02](../project/decisions.md)). For the first baseline, the rows marked T are executed for the first time by validation tasks: VT-027, VT-007, VT-008, and VT-001, which are complete. The rows marked R were executed during the preparation of this documentation baseline against 8.0-current, and VT-039 checked those of their sources that are manual pages, files of the source tree, or files of the ports tree against the release (section 2.3).

## 9. Upstream relations and contributions

kulea OS is an independent project and is not affiliated with OpenBSD. The integration model keeps the relation narrow.

1. Defects found in the base system, in Xenocara, or in an official package are reported to OpenBSD through its documented reporting channels, with a reproduction on an unmodified OpenBSD installation of the baseline release. A defect is not corrected by a private patch (section 10).
2. A correction that the project prepares for OpenBSD is written in C under the ISC license and follows the coding style of OpenBSD (PC-17, ADR-0006, ADR-0022). The language and contribution rules are specified in [KOS-ARC-03](languages-toolchain.md), section 5.
3. A contribution is submitted for the development branch of OpenBSD. The project does not ship the contribution before it is part of a baseline release.
4. Hardware that the baseline release does not support is recorded as unsupported in the qualified hardware list and reported upstream. The project develops no device drivers (RC-6).
5. Statements about OpenBSD in project communication are limited to verified facts and use the names of OpenBSD only to identify its software ([KOS-OPS-06](../operations/licensing.md)).

## 10. What the project does not do

The following exclusions bound the integration. Each one is a non-goal of [KOS-FND-02](../foundation/vision.md) or follows from an architecture rule.

| Exclusion | Basis |
|---|---|
| No fork of the OpenBSD source and no private patch to the kernel, the base userland, or Xenocara. | NG-1, AR-1, ADR-0001 |
| No rebuilt base system: the project builds no kernel, no file set, and no base patch. | NG-1, PC-1, PC-2 |
| No custom kernel configuration and no change of the security level or of the mount option scope of the baseline release. | NFR-SEC-010 |
| No replacement of a base tool by an implementation of the project: no package manager, service manager, configuration database, network management daemon, or display server. | NG-3, AR-10 |
| No rebuilt or independently updated third-party package, and no package overlay built from the development ports tree. | NG-4, PC-5, ADR-0004 |
| No delivery of development snapshots. | NG-5, ADR-0002 |
| No device driver development and no distribution of drivers or firmware whose license prohibits redistribution. | RC-6, NG-9, ADR-0022 |
| No execution environment for software built for other operating systems. | NG-10 |

The last exclusion rests on a verified property of the baseline: its kernel source contains no binary compatibility layer for other operating systems, and its kernel configurations contain no option for one ([S-SRC-TREE], [S-SRC-KERNCONF]). Emulators and virtual machine monitors exist as official packages and are installable like any official package. kulea OS neither installs them by default nor qualifies them, and it presents no software of another operating system as supported.

<!-- source-links -->
[S-MAN-APMD]: ../reference/sources.md#s-man-apmd
[S-MAN-AUDIO-VIDEO]: ../reference/sources.md#s-man-audio-video
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-BIOCTL]: ../reference/sources.md#s-man-bioctl
[S-MAN-BOOT8]: ../reference/sources.md#s-man-boot8
[S-MAN-DISKLABEL]: ../reference/sources.md#s-man-disklabel
[S-MAN-DOAS]: ../reference/sources.md#s-man-doas
[S-MAN-FDISK]: ../reference/sources.md#s-man-fdisk
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-HOSTNAME-IF]: ../reference/sources.md#s-man-hostname-if
[S-MAN-HOTPLUGD]: ../reference/sources.md#s-man-hotplugd
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-INSTALLBOOT]: ../reference/sources.md#s-man-installboot
[S-MAN-INSTALLURL]: ../reference/sources.md#s-man-installurl
[S-MAN-KBD]: ../reference/sources.md#s-man-kbd
[S-MAN-LOGIN-CONF]: ../reference/sources.md#s-man-login-conf
[S-MAN-PACKAGES7]: ../reference/sources.md#s-man-packages7
[S-MAN-PF-CONF]: ../reference/sources.md#s-man-pf-conf
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MAN-RC]: ../reference/sources.md#s-man-rc
[S-MAN-RC-CONF]: ../reference/sources.md#s-man-rc-conf
[S-MAN-RCCTL]: ../reference/sources.md#s-man-rcctl
[S-MAN-RDSETROOT]: ../reference/sources.md#s-man-rdsetroot
[S-MAN-ROUTE4]: ../reference/sources.md#s-man-route4
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-SYSMERGE]: ../reference/sources.md#s-man-sysmerge
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-MAN-USERADD]: ../reference/sources.md#s-man-useradd
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-MAN-XIDLE]: ../reference/sources.md#s-man-xidle
[S-MIR-STABLE-79]: ../reference/sources.md#s-mir-stable-79
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-MIR-SYSPATCH-80]: ../reference/sources.md#s-mir-syspatch-80
[S-OB-75]: ../reference/sources.md#s-ob-75
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-FAQ-FLAVORS]: ../reference/sources.md#s-ob-faq-flavors
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-SRC-APMD]: ../reference/sources.md#s-src-apmd
[S-SRC-BIOCTL]: ../reference/sources.md#s-src-bioctl
[S-SRC-DISKLABEL]: ../reference/sources.md#s-src-disklabel
[S-SRC-DOT-PROFILE]: ../reference/sources.md#s-src-dot-profile
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-INSTALL-MD-AMD64]: ../reference/sources.md#s-src-install-md-amd64
[S-SRC-INSTALL-MD-ARM64]: ../reference/sources.md#s-src-install-md-arm64
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERNCONF]: ../reference/sources.md#s-src-kernconf
[S-SRC-LOGIN-CONF]: ../reference/sources.md#s-src-login-conf
[S-SRC-PF-CONF]: ../reference/sources.md#s-src-pf-conf
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-RAMDISK-AMD64]: ../reference/sources.md#s-src-ramdisk-amd64
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-SRC-REORDER-KERNEL]: ../reference/sources.md#s-src-reorder-kernel
[S-SRC-SIGNIFY-KEYS]: ../reference/sources.md#s-src-signify-keys
[S-SRC-STAND-BOOT]: ../reference/sources.md#s-src-stand-boot
[S-SRC-SYSMERGE]: ../reference/sources.md#s-src-sysmerge
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
[S-SRC-VGA-APERTURE]: ../reference/sources.md#s-src-vga-aperture
[S-XENOCARA-XENODM]: ../reference/sources.md#s-xenocara-xenodm
[S-XENOCARA-XSERVER-WSCONS]: ../reference/sources.md#s-xenocara-xserver-wscons
