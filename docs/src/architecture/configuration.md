# Configuration Management and System Information

| Field | Value |
|---|---|
| Document ID | KOS-ARC-08 |
| Version | 1.0.4 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-30 |

## 1. Purpose

This document specifies where the configuration of an installed kulea OS system is stored, which component writes each file, how the defaults of the project reach a system and follow it through updates, how system information is read and reported, and what remains when the kulea packages are removed. It elaborates the decision of [ADR-0017](../adr/0017-configuration-management.md).

Four other documents own neighboring subjects, and this document refers to them without repeating their content:

| Subject | Owner |
|---|---|
| The deviation register: every file of the base system that kulea OS changes or adds, with its justification and its behavior under `sysmerge(8)` and a release upgrade | [KOS-ARC-02](openbsd-integration.md), section 6 |
| The operation catalog of the Privileged Helper: parameters, validation, authorization | [KOS-SEC-03](../security/privilege-trust.md), section 4 |
| The network files and the packet filter ruleset | [KOS-ARC-07](network-services.md), sections 4 and 5 |
| The update and upgrade workflows | [KOS-ARC-06](packages-updates.md), sections 4 and 5 |

Two parts of this document are test references:

| Part | Requirement | Use |
|---|---|---|
| Section 3, locations assigned to the project | NFR-CMP-005 | The removal test and the package checks compare the files of the kulea packages with this list. |
| Section 4, managed configuration files | NFR-REL-002, NFR-CMP-006 | The interruption test and the standard administration test run once for each row. |

## 2. Model and rules

### 2.1 Four kinds of data

| Kind | Where it lives | Who writes it |
|---|---|---|
| **System state.** The configuration that programs of the base system and of official packages read. | Only in the files and databases that OpenBSD documents (AR-3) | The installation script, the tools of the base system, an administrator, and the Privileged Helper through the operations of section 4 |
| **Defaults of the project for system state.** The content that kulea OS chooses for some of those files. | In the same files. Each case is an entry of the deviation register. A copy of every default is part of the default configuration package (KC-12). | The apply script of KC-12, once (section 6) |
| **Settings of kulea OS components.** Values that only software of the project reads. | `/etc/kulea/` for the system, the configuration directory of the user for a person (section 3) | The Privileged Helper for `/etc/kulea/`, the applications for the directory of the user |
| **Records of kulea OS components.** Journals, histories, markers. | `/var/db/kulea/` and `/var/run/kulea/` (section 3) | The component that owns the record |

The fourth kind contains no setting of the system. A record states what a component did, for example that a default was delivered or that an update ran. The state of the system is read from the system.

### 2.2 Rules

1. **One place for each setting.** A setting of the system is stored in the file that the manual of the baseline release names for it, and nowhere else. No kulea OS component holds a second copy from which it could restore or regenerate the file (AR-3).
2. **Read when needed.** A component that displays a setting reads it from the system at that moment. Where the stored value and the running value can differ, as for the packet filter and for system controls, the display is taken from the running system and the difference from the file is shown.
3. **Write through the catalog.** A kulea OS component changes a file of section 4 only by a request to the Privileged Helper for an operation of its catalog (AR-4). The graphical programs write no file outside the home directory of their user.
4. **Use the editor of the base system.** Where the baseline release provides a tool for a file, the operation runs that tool: `rcctl(8)` for service settings, `useradd(8)`, `usermod(8)`, `userdel(8)`, and `passwd(1)` for accounts. The helper writes a file directly only where no such tool exists.
5. **Validate, replace atomically, read back.** Every direct write follows the sequence of section 4.2 (NFR-REL-002).
6. **Recognize or leave.** A file is changed only when its present content has a form that kulea OS itself writes. Any other content is displayed as custom and left unchanged (section 5, NFR-CMP-006).
7. **Deliver defaults once.** A default is applied at installation. Later it is replaced only by a newer default of the project and only while the file still holds an earlier default of the project (section 6).
8. **Separate files before deviations.** A default is supplied as a separate file wherever the base system reads one: a login class file in `/etc/login.conf.d`, a configuration file named by an option of the program, a setting in `/etc/rc.conf.local`. A file of the file sets is replaced only where no such interface exists. Both cases are entries of the deviation register.
9. **No secret outside its documented destination.** No password, passphrase, or network key is written to `/etc/kulea/`, to `/var/db/kulea/`, to a saved copy, or to a log (NFR-SEC-007). Section 4.2 states the consequence for files that contain keys.
10. **Documented by file and command.** Section 4 names, for each file, the operations that write it. The documentation of each tool repeats these names and the commands that KOS-SEC-03 lists for the operation (FR-DOC-002).

## 3. Locations assigned to the project

### 3.1 Locations

The files that kulea packages install, and the files that kulea OS components create at run time, reside in the following locations and in no others. `/usr/local` is the installation prefix of packages on OpenBSD.

| Location | Content | Created by | Mode and owner |
|---|---|---|---|
| `/usr/local/bin/kulea-*` | Programs that a user starts | Packages | Files of the package |
| `/usr/local/libexec/kulea/` | Programs that other programs start: the Privileged Helper, the apply script and the completion script of KC-12, the session programs of the profiles, the programs that write the session record | Packages | Files of the package |
| `/usr/local/share/kulea/` | Data that does not change at run time. `release` is the release file of [ADR-0026](../adr/0026-versioning-and-release-identification.md). `defaults/` holds a copy of every default of section 6 and the list of earlier defaults. `xdg/` is the defaults directory of the installed profile (section 8). | Packages | Files of the package. No component writes here at run time. |
| The standard directories of `/usr/local` for manual pages, documentation, examples, desktop entries, icons, and message catalogs | Files whose names, or whose directory names, begin with `kulea` | Packages | Files of the package |
| `/etc/kulea/` | Settings of kulea OS components for the whole system. `xenodm/` holds the display manager configuration of the project ([KOS-ARC-04](desktop.md), section 4). `language` and `keyboard` hold the default language of sessions and the keyboard layout of the sign-in screen and of sessions. `xdg/` is reserved for system-wide defaults of an administrator (section 8). | Packages, through the sample mechanism (section 6.2). The Privileged Helper for the files that section 4 lists. | Directory root:wheel 0755 |
| `/etc/rc.d/kulea_*` | Service scripts of kulea OS daemons. The names use an underscore because the service name rule of the base system admits letters, digits, and underscores ([S-SRC-RC-SUBR]). | Packages, through the service script annotation | Files of the package |
| `/etc/xdg/autostart/kulea-*.desktop` | Start entries of the Session Agent and the Setup Assistant (section 8) | Packages, through the sample mechanism | Files of the package |
| `/var/db/kulea/helper/` | State directory of the Privileged Helper: the journal, the record of the last update check, the update history, the state of the upgrade workflow, the accepted values of the release descriptor, the switch file of the scheduled update check, and the bounded record of tool output (KOS-ARC-06, sections 4, 5, 7, and 10; operations OP-23 and OP-39; KOS-SEC-03, section 5.8) | The helper | Directory root:wheel 0755. The update history and the switch file are readable by all accounts. The journal is readable by root, and the tool output by root and the group `wheel`. |
| `/var/db/kulea/defaults/` | The record of delivered defaults (section 6.3) | The apply script | root:wheel, readable by all accounts |
| `/var/db/kulea/saved/` | Copies of files that an explicit replacement removed (section 4.2) | The helper | Directory root:wheel 0700 |
| `/var/run/kulea/` | The socket of the Privileged Helper and the session record (KOS-SEC-03, sections 5.2 and 6). The directory is empty after each system start. | The service script and the helper | As KOS-SEC-03 specifies |
| The directory `kulea` below the configuration directory of the user, which is `$XDG_CONFIG_HOME` or `.config` in the home directory ([S-XDG-BASEDIR]) | Settings of kulea OS applications for one person, among them the language of the session and the completion of the Setup Assistant | The applications, as the user | Owned by the user |
| The directory `kulea` below the cache directory of the user | Data that an application can create again | The applications | Owned by the user |
| A file named `.kulea-` followed by a random suffix, in the directory of a file of section 4 | The new content of that file during an atomic replacement. The file exists only during the operation. The helper removes a file of this form that an interruption left behind when it starts. | The helper | The owner and mode of the target file |

kulea OS components write no log file. They log through `syslog(3)` under program names that begin with `kulea-`. The Privileged Helper logs under the name `kulea-helperd` with the facility `authpriv` (KOS-SEC-03, section 5).

The system account of the Privileged Helper is created through the package tools and is an entry of the account database, not a file of this table (KOS-SEC-03, section 5.1).

### 3.2 Files outside these locations

The files that kulea OS places where a program of the base system reads them are not locations of this table. They are the entries DEV-01 to DEV-09 of the deviation register, and no other file of this kind exists. Section 6.4 states how each entry is delivered.

### 3.3 Rules for the locations

1. A kulea package installs no file outside section 3.1 and the entries of the deviation register that section 6.4 assigns to a package. The package checks of the build compare every packing list with this rule ([KOS-OPS-01](../operations/build-release.md)).
2. No kulea package installs a file at a path that the base system or an official package owns (NFR-CMP-004).
3. `/etc/kulea/` contains settings that only software of the project reads. The one file there that a program of the base system reads is the display manager configuration, which `xenodm(1)` reads because its documented option names it ([S-MAN-XENODM]).
4. A location is added to section 3.1 before a component uses it.

## 4. Managed configuration files

### 4.1 Files and operations

The table lists every configuration file that a kulea OS component changes on an installed system after installation. OP numbers are those of KOS-SEC-03, section 4.3. "Installation" in the third column means that the default configuration also writes the file once (section 6).

| File | Purpose | Written by | Validation before activation | Activation | Rollback |
|---|---|---|---|---|---|
| `/etc/hostname.<interface>` | Address configuration of the interface, remembered wireless networks and their keys ([S-MAN-HOSTNAME-IF]) | OP-03, OP-04, OP-15. Installation. | The present file is recognized (section 5). The new file contains only the line forms of KOS-ARC-07, section 4.2. Mode 0600. | `sh /etc/netstart <interface>`, or `ifconfig <interface> -join` for OP-04 | The previous content is written back by the same sequence and applied. It is held in memory only (section 4.2). |
| `/etc/mygate` and the lines of `/etc/resolv.conf` that `resolvd(8)` does not manage | Gateway and name servers of manual addressing ([S-MAN-MYGATE], [S-MAN-RESOLVD]) | OP-15 | Numeric addresses only. The present lines are recognized. | As KOS-ARC-07, section 4.5, specifies | The previous files are written back and applied. |
| `/etc/pf.conf` | Packet filter ruleset ([S-MAN-PF-CONF]) | OP-20 and OP-34 for the service rule. OP-19 with the action `restore-default`. Installation. | The present file is recognized, except for `restore-default`. The new file passes `pfctl -nf` ([S-MAN-PFCTL-OPTS]). | `pfctl -f /etc/pf.conf` | The previous file is written back and loaded. `restore-default` first saves the replaced file in `/var/db/kulea/saved/`. |
| `/etc/rc.conf.local` | State and flags of services ([S-MAN-RC-CONF]) | Only through `rcctl(8)`: OP-19 with the action `enable`, OP-20, OP-33, OP-34. Installation. | The service name is fixed by the operation. No operation takes a service name or flags as a parameter. | `rcctl start` or `rcctl stop`, `pfctl -e` or `pfctl -d` | The inverse `rcctl(8)` command |
| `/etc/sysctl.conf` | Persistent value of `kern.audio.record` and of `kern.video.record` ([S-MAN-SYSCTL-CONF]) | OP-21, OP-35 | The line of the variable is recognized. Every other line is kept byte for byte. | `sysctl(8)` for the running value | The previous file is written back and the previous value is set. |
| `/etc/installurl` | Package mirror ([S-MAN-INSTALLURL]) | OP-18 | The location is an entry of the mirror list. The present file is recognized. | None. The tools read the file when they run. | The previous file is written back when the read-back fails. |
| `/etc/localtime` | Time zone, a symbolic link | OP-16 | The target exists below `/usr/share/zoneinfo`. | None. Programs read the link when they start. | The previous link is restored. |
| `/etc/kbdtype` | Keyboard layout of the text console ([S-MAN-KBD]) | OP-17 | The layout is an entry of the layout list of the release. | `kbd(8)` | The previous file is written back and applied. |
| `/etc/kulea/language`, `/etc/kulea/keyboard` | Default language of sessions. Keyboard layout of the sign-in screen and of sessions. One line each. | OP-17. The installation back end, through the same code, in state S9 of [KOS-ARC-05](install-boot-storage.md), section 3.3. | The value is an entry of the list of the release ([ADR-0025](../adr/0025-localization-and-input-methods.md)). | Read at the next start of the sign-in screen and of a session | The previous file is written back. |
| `/etc/kulea/xenodm/xenodm-config` | The automatic sign-in setting of the display manager configuration | OP-32, OP-22 | The account exists. The present file is recognized. Only the line of the setting changes. | The next end of a session, or the next start of the display manager: `xenodm(1)` reads a changed file again when a session ends (record of VT-012, section 6.6) | The previous file is written back. |
| The account database: `/etc/master.passwd`, `/etc/group`, and the files generated from them | Accounts, passwords, roles | Only through `useradd(8)`, `usermod(8)`, `userdel(8)`, and `passwd(1)`: OP-13, OP-14, OP-30, OP-31 ([S-MAN-USERADD]) | The parameters, as the catalog specifies | Immediate | The tools replace the databases themselves. The helper reads back the result and reports a difference. |

The baseline release installs no `/etc/sysctl.conf`. It installs an example below `/etc/examples` ([S-SRC-ETC-DIST]). OP-21 and OP-35 create the file when it is absent.

The following files are written by the delivery of defaults only and by no operation: `/etc/doas.conf`, `/etc/login.conf.d/kulea`, the trust anchors in `/etc/signify`, `/etc/sysmerge.ignore`, and the hook scripts (section 6.4). Settings displays the content of further files, among them `/etc/resolv.conf` and `/etc/ntpd.conf`, and changes none of them.

### 4.2 Write sequence

Every direct write of the helper to a file of section 4.1 follows one sequence (NFR-REL-002, AR-6).

1. The helper validates the parameters of the request (KOS-SEC-03, section 4).
2. It reads the present file and decides whether the content is recognized (section 5). The decision is made by the executor at this moment, not by the program that sent the request.
3. It writes the new content to a temporary file in the same directory, named as section 3.1 specifies, with the owner and mode of the target.
4. It checks the temporary file with the checking mode of the base tool where one exists: `pfctl -nf` for a ruleset.
5. It writes the file to stable storage with `fsync(2)` and replaces the target with `rename(2)`.
6. It activates the change with the command of the table.
7. It reads the result back from the file and from the running system.
8. When step 6 or step 7 fails, it writes the previous content back by steps 3 to 6 and reports the failure with the name of the step.

An interruption before step 5 leaves the previous file. An interruption after step 5 leaves the new file, which passed validation, and the base system applies it at the next start. No interruption leaves a partial file.

Two rules protect secrets and replaced content.

1. **Files with keys.** The previous content of `/etc/hostname.<interface>` is kept in the memory of the executor until step 7 and is never written to another file (NFR-SEC-007). The temporary file of step 3 has the mode 0600 from its creation. Its name does not begin with `hostname.`, so that `netstart(8)` does not read it as an interface file ([S-SRC-NETSTART-FILES]).
2. **Explicit replacement.** The one operation that replaces a file whose content is not recognized is OP-19 with the action `restore-default`. It copies the replaced file to `/var/db/kulea/saved/`, with the time in the name, before step 5. The helper keeps the three most recent copies of a file. An administrator restores a copy with `cp(1)` and `pfctl(8)`.

## 5. The recognize-or-leave rule

### 5.1 Rule

Before a kulea OS component changes a configuration file, it reads the complete file. When every part of the content has a form that kulea OS itself writes, the content is **recognized** and the change is made. In every other case the content is **custom**:

1. Settings shows the item as configured by hand and shows its state as read from the running system.
2. Settings offers no control that would change the file, and the helper refuses a request that would.
3. No update, upgrade, or background component changes the file.
4. A person returns the item to the managed state by editing the file back to a recognized form, or, for the ruleset only, by the explicit restoration of OP-19.

The rule is the implementation of NFR-CMP-006 and of the last sentence of FR-SEC-006. It rests on the observation that a program which writes a few fixed forms can decide with certainty whether a file consists of those forms, and cannot decide what any other file means.

### 5.2 Properties

1. **Strict comparison.** Recognition compares complete lines with the forms that the helper writes, after the removal of trailing white space. A comment or a reordered option makes a line unrecognized. The cost of a false "custom" is a control that is not offered. The cost of a false "recognized" is a lost change of an administrator.
2. **Decision at the privilege boundary.** The executor decides at the time of the operation (section 4.2, step 2). The display of Settings uses the same code of the platform library without privilege, so that both agree.
3. **Custom is not an error.** A custom file is a supported state of an OpenBSD system. Settings marks it without a warning. The security overview shows a warning only where the running state differs from the protected default, for example when the packet filter is disabled.
4. **Single values.** A file that holds one value has no custom state: `/etc/localtime`, `/etc/kbdtype`, `/etc/kulea/language`, and `/etc/kulea/keyboard`. Settings displays the value as read, including a value outside the list that it offers, and an operation replaces it as a whole. The selection of a new value is the action of the user that NFR-CMP-006 requires.

### 5.3 Examples

| File | Recognized content | Example of custom content | Behavior with custom content |
|---|---|---|---|
| `/etc/pf.conf` | The default ruleset of the installed release with service rules from the fixed list (KOS-ARC-07, section 5.7) | An added `pass in` rule. The ruleset of the baseline release. | Settings shows "custom ruleset". OP-33 and the action `enable` of OP-19 operate, because they do not write the file. OP-20 and OP-34 change the service and leave the ruleset, and Settings says so. `restore-default` replaces the file after a confirmation and saves it. |
| `/etc/hostname.<interface>` | Only lines of the forms of KOS-ARC-07, section 4.2 | A network joined with the passphrase in text form, as the manual shows it. A line that begins with `!`. A fixed hardware address. | The adapter is shown as configured by hand, with its addresses and its network. Joining, forgetting, and manual addressing are not offered for it. Other adapters are not affected. |
| `/etc/sysctl.conf` | For the variable of the operation: no line, or one line of the form `kern.audio.record=0` or `kern.audio.record=1`. Other lines are not examined and are kept. | Two lines for the variable. A line with a comment after the value. | Settings shows the running value and names the file. OP-21 and OP-35 change nothing for that variable and report the reason. |
| `/etc/rc.conf.local` | Not parsed by kulea OS. The state is read and written through `rcctl(8)`. | Flags that an administrator set for `sshd`. A service that an administrator enabled. | The operations change the status of their fixed service and no flags. A service outside the catalog is neither shown as managed nor changed. |
| `/etc/resolv.conf` | The lines that `resolvd(8)` manages, and up to three `nameserver` lines of manual addressing | A `search` or `lookup` line | Settings shows the name servers in effect. Manual name servers are not offered. |
| `/etc/installurl` | One line with an `https` location | Two locations. A local path. | Settings shows the content. OP-18 is refused. |
| `/etc/kulea/xenodm/xenodm-config` | The file of the installed profile, with or without the automatic sign-in line | Any other difference from the packaged file | Automatic sign-in is shown as read and cannot be changed in Settings. |

### 5.4 Services and files that Settings does not manage

Settings manages the status of two services, `sshd` and `pf`. Every other service is administered with `rcctl(8)`, and no kulea OS component changes its state after installation (KOS-ARC-07, section 2.4). The same holds for every configuration file that section 4.1 does not list. A new managed file or service is added to section 4.1 and to the operation catalog together.

## 6. Delivery of defaults

### 6.1 Carriers

| Carrier | Content | When it acts |
|---|---|---|
| Site set of the installation media | The kulea trust anchors and the script `install.site` (KOS-ARC-05, section 3.5) | At the end of the installation, inside the installed system ([S-MAN-INSTALL-SITE]) |
| Default configuration package (KC-12) | The copies of the defaults, the list of earlier defaults, the apply script, the completion script of release upgrades, the release file, and the trust anchors | When the package is installed or updated, and when the apply script is started |
| Profile package (KC-13) | The display manager configuration, the defaults directory, the session programs of the profile | When the package is installed or updated |
| Packages of the components | Service scripts, start entries, hook scripts | When the package is installed or updated |

### 6.2 Package mechanisms

kulea packages use the mechanisms of the package tools as official packages use them ([S-MAN-PKG-CREATE]).

1. **Files below `/usr/local`** are installed, replaced on update, and removed with the package.
2. **The sample mechanism** is used for every file that a package places below `/etc`. The package holds the file below `/usr/local/share/examples` and copies it to its target when no file exists there. A target that exists is not changed. At removal, and in the removal phase of an update, a target that is identical to the packaged file is removed, and a changed target is kept ([S-SRC-PKG-SAMPLE]). A file that an administrator edited therefore survives updates, and an unedited file follows the package.
3. **Service scripts** are installed by the service script annotation. The package tools report a new script and do not enable or start the service ([S-SRC-PKG-RCSCRIPT]).
4. **Commands of a package.** The package of KC-12 starts the apply script in the mode `update` at the end of an update of the package. No kulea package runs a command at its first installation that changes a file outside section 3.1. Installing the kulea packages on an existing OpenBSD system therefore changes no configuration file of that system. An administrator who wants the defaults on such a system starts the apply script in the mode `install`.

### 6.3 The apply script

The apply script is a shell script of KC-12 in `/usr/local/libexec/kulea/`. It runs as root, uses programs of the base system only, takes no input from a user or from the network, and is idempotent (NFR-REL-004). It has three modes.

| Mode | Started by | Effect |
|---|---|---|
| `install` | `install.site`, step 4 of KOS-ARC-05, section 3.5. An administrator, on a system that was installed without the site set. | Applies every default of section 6.4 and records each applied entry. |
| `update` | The package of KC-12 after its update. The completion script of a release upgrade, in step U8 of KOS-ARC-06, section 5.3. The Privileged Helper after OP-10. | For each recorded entry, replaces an earlier default of the project by the present one. Applies an entry that is new in this version of the package. Changes nothing else. |
| `check` | The read-back of the installation (state S9), the conformance tests, an administrator | Reports for each entry whether the file holds the present default, an earlier default, or other content. Changes nothing. |

The rules of the mode `update` implement rule 7 of section 2.2.

1. The package contains, for each default file, the present content and a checksum of every content that the project published for it in earlier versions.
2. A file whose content equals the present default is left.
3. A file whose content equals an earlier default is replaced by the present default, through the sequence of section 4.2. For `/etc/pf.conf` the comparison sets aside the service rules of the fixed list, and the replacement keeps them.
4. A file with any other content is left. When the default changed in this version, the script enters the file in its report, with the paths of both default copies, and the Update Manager lists it for the administrator (FR-UPD-014).
5. A service setting is written once. The script enables a service that is not in the record and records it. It never changes a service that is in the record, whatever its present state.
6. An entry that was never applied on this system is not applied by the mode `update`.

The record of delivered defaults is the file `/var/db/kulea/defaults/applied`. It contains one line for each applied entry, with the identifier of the entry and the version of the package that applied it. It contains no value of a setting. Rule 5 and rule 6 need it, because the state of the system does not show whether a disabled service was never enabled or was turned off by an administrator.

### 6.4 Delivery of each default

"Register" refers to KOS-ARC-02, section 6.2. The behavior of `sysmerge(8)` and of a release upgrade for each entry is specified in KOS-ARC-02, section 6.3, and is not repeated here.

| Default | Carrier and mechanism | Mode `install` | Mode `update` |
|---|---|---|---|
| DEV-01 `/etc/pf.conf` | Copy in `defaults/`. The apply script replaces the file, because the sample mechanism does not replace an existing file. | Replaced when the content equals the ruleset of the baseline release, after `pfctl -nf` | Rules 2 to 4 of section 6.3 |
| DEV-02 `/etc/rc.conf.local` | `rcctl(8)` commands of the apply script | `sshd` disabled. `apmd`, `xenodm`, `messagebus`, and the service of the Privileged Helper enabled. `hotplugd` enabled when ADR-0031 selects an alternative that uses it. The flags of `xenodm` and, on a computer with a battery, of `apmd` set as KOS-ARC-04, sections 4.1 and 5.1, specify. | Rule 5 |
| DEV-03 `/etc/login.conf.d/kulea` | Copy in `defaults/`, installed by the apply script. Not a sample file, because accounts keep the class after the package is removed. | Installed when absent | Rules 2 to 4 |
| DEV-04 `/etc/doas.conf` | Copy in `defaults/`, installed by the apply script. Not a sample file, because administrators depend on it while the root password is disabled. | Installed when absent | Rules 2 to 4 |
| DEV-05 trust anchors in `/etc/signify` | The site set at installation. Sample files of the package of KC-12 afterward ([KOS-SEC-06](../security/supply-chain.md), section 3). | Not handled by the script | Not handled by the script. The package tools add the keys of the following series and remove unchanged keys that the package no longer contains. |
| DEV-06 hook scripts in `/etc/apm` | Sample files of the package of the Session Agent (KOS-ARC-04, section 5.2) | Not handled by the script. `check` reports an existing hook of another origin. | Not handled by the script |
| DEV-07 scripts in `/etc/hotplug` | As [ADR-0031](../adr/0031-removable-media-handling.md) selects: sample files of the official package of the automounter, or sample files of a kulea package | Not handled by the script | Not handled by the script |
| DEV-08 root password | The response file of the graphical installation path. The apply script on the standard installer path, under the condition of KOS-ARC-05, section 3.5, step 6. | Disabled when an administrator account exists | Never changed |
| DEV-09 `/etc/sysmerge.ignore` | Written by the apply script | Created with the line `/etc/pf.conf` when the file is absent. An existing file is left, and `check` reports the missing line. | Never changed |
| Interface files `/etc/hostname.<interface>` | Written by the apply script (KOS-ARC-07, section 4.2) | Created with automatic configuration for each Ethernet and wireless interface that is present and has no file. A file that the installer wrote keeps its content and receives the mode 0600 (KOS-ARC-07, section 4.2; KOS-ARC-05, section 3.5, step 5). The step is repeated once at the first start of the installed system for interfaces that the installing kernel did not attach. | Never changed |
| `/etc/kulea/xenodm/`, start entries, service scripts | Sample files and service scripts of the packages | Not handled by the script | Not handled by the script |
| Release file | A file of the package of KC-12 below `/usr/local/share/kulea/` | Not handled by the script | Not handled by the script |

The apply script disables `sshd` and replaces the ruleset whatever the installation script was answered. On the graphical path the response file already answers "no" to the start of `sshd` (KOS-ARC-05, section 3.4).

In VT-008 a prototype of the apply script handled the entry DEV-08 and the interface files on an installed system of OpenBSD 7.9. It disabled the root password on the condition that an account of the group `wheel` other than `root` had a password. It kept the content of the interface file of the installer and set the mode 0640, which the file had already, and not the mode 0600 that KOS-ARC-07, section 4.2, specifies (record of VT-008, row P-2). [KOS-SEC-03](../security/privilege-trust.md), section 2.1, defines an administrator as a member of `wheel`. What the prototype required beyond that, an account other than `root` and with a password, is not specified for the entry DEV-08 (matter 14 of [KOS-PMG-02](../project/decisions.md), section 7).

### 6.5 Order at installation and at first start

1. The defaults are applied inside the installed system before the installation ends, by step 4 of the site script. The default ruleset and the disabled state of `sshd(8)` are therefore in place when the installed system starts for the first time.
2. `rc.firsttime` is not used for these two defaults. The start script runs it after the interfaces are configured, after `/etc/pf.conf` is loaded, and after the daemons of the base system, among them `sshd`, are started ([S-SRC-RC]). A default applied there would leave the ruleset and the service of the baseline release active during the first start.
3. The read-back of the installation runs the apply script in the mode `check` and fails the installation when an entry is not in place (KOS-ARC-05, section 3.3, state S9).
4. The commands that the site script schedules in `rc.firsttime` include the repetition of the interface file step and the mode `check` (KOS-ARC-05, section 8.1). After the step has created an interface file it applies the file with `sh /etc/netstart <interface>`.

### 6.6 Updates and release upgrades

1. **Routine updates.** `syspatch(8)` replaces files of the base sets. No entry of the register is such a file (KOS-ARC-02, section 6.1, rule 3). An update of the kulea packages runs the apply script in the mode `update`.
2. **Release upgrade.** The upgrade extracts the file sets and schedules `sysmerge -b` for the next start ([S-SRC-INSTALL-SUB]). The completion script of KC-12 then updates the packages and runs the apply script of the target series in the mode `update` (KOS-ARC-06, section 5.3, steps U6 to U8). The apply script is the mechanism that carries the defaults of the project to the target series.
3. **The ruleset and `sysmerge(8)`.** The comparison of `sysmerge(8)` is specified for each entry in KOS-ARC-02, section 6.3. Entry DEV-09 removes `/etc/pf.conf` from that comparison. The reason was verified in the script. When the reference file of a new release differs from that of the previous release, `sysmerge -b` reports an installed file with local changes as unhandled. It runs at the first start, before `rc.firsttime` and therefore before the apply script can replace the default, and it keeps a file that it once reported in the comparison of every later run until an administrator disposes of it in an interactive run ([S-SRC-SYSMERGE-RUN], [S-SRC-RC]). Without DEV-09, every installed system would carry this pending state after the first change of the reference ruleset.
4. **Consequence of DEV-09 for a custom ruleset.** With the exclusion in place, `sysmerge(8)` does not tell the administrator of a custom ruleset that the ruleset of the baseline release changed. Rule 4 of section 6.3 takes over this notice: the Update Manager lists `/etc/pf.conf` when the default of the project changed and the installed ruleset is custom. An administrator who prefers the comparison of `sysmerge(8)` removes the line from `/etc/sysmerge.ignore`. The apply script does not restore it.
5. **The identifier line.** The first line of the default ruleset is the revision identifier of the reference file from which the ruleset of that series was derived (KOS-ARC-07, section 5.2). The review of the deviation register at each baseline adoption compares it with the identifier of the new reference file (KOS-ARC-02, section 5, step 6). On a system without the exclusion, `sysmerge(8)` skips an installed file whose identifier line equals that of a changed reference file, and offers a merge otherwise ([S-MAN-SYSMERGE], [S-SRC-SYSMERGE-RUN]).
6. **Other files.** The files of the base system that the upgrade could not merge, because an administrator edited them or a base patch replaced them (KOS-ARC-06, section 5.5, item 3), are taken from the report of `sysmerge -b` by the completion script and listed by the Update Manager with the documented procedure (KOS-ARC-06, section 5.5, FR-UPD-014). A file that the apply script recognizes as a default of the project is not listed.
7. **Settings are kept.** `/etc/rc.conf.local` belongs to no file set, and neither `syspatch(8)` nor `sysmerge(8)` replaces it (KOS-ARC-02, section 6.3). The disabled state of `sshd` therefore persists through updates and upgrades (NFR-SEC-003).

The behavior described in items 3 and 5 was read in a revision of the script that is later than the 8.0 release. VT-039 compared it with the release: the script differs, and the claims hold ([KOS-REF-02](../reference/sources.md)). VT-008 observed every entry through the upgrade (record of VT-008, row M-3), and the report on `/etc/pf.conf` with the exclusion entry and without it (rows M-1 and M-2); the two differed in a constructed case only (KOS-ARC-06, section 5.5).

### 6.7 Failure

A step of the apply script that fails ends the script with an error that names the entry. The entries applied before it stay applied and recorded, and a later run continues with the remaining entries. The site script records the result in its result marker, and the first start repeats the check (KOS-ARC-05, sections 3.5 and 8.1).

## 7. System information and the Hardware Report

### 7.1 Reading system state

Each item is read from the system when it is displayed (FR-SEC-001, rule 2 of section 2.2). The table lists the source and the privilege that the source requires.

| Item | Source | Privilege |
|---|---|---|
| Packet filter: enabled or disabled, loaded ruleset | Operation OP-07 with the item `firewall`. The control device of the packet filter is accessible to root only ([S-SRC-MAKEDEV-NODES]). | Helper, class A |
| Disk encryption of the root filesystem | Operation OP-07 with the item `disk-encryption` ([S-SRC-MAKEDEV-NODES]) | Helper, class A |
| Remote login | `rcctl get sshd status`, which does not require root ([S-SRC-RCCTL]), and the process list | None |
| Audio and video recording | `sysctl(8)` for `kern.audio.record` and `kern.video.record` | None |
| Updates | The record of the last check and the update history in the state directory of the helper. The list of installed base patches from `syspatch -l` ([S-MAN-SYSPATCH]). | None |
| Network | The sources of KOS-ARC-07, section 4.3 | None |
| Release | The release file `/usr/local/share/kulea/release`, the kernel version from `sysctl(8)`, and the list of installed base patches | None |

The security overview of Settings is composed of the first five rows. FR-SEC-001 also names the scheduled update check, automatic sign-in, and the idle screen lock of the signed-in user; their sources are not in this table yet. The date and result of the last update are read from the update history, and Backup shows the date and result of its last run from the record in the configuration directory of the user (FR-TRB-003).

### 7.2 Hardware Report

The Hardware Report (KC-07) produces one text document about the computer for a person who asks for help or reports a hardware result (UC-11). It has a graphical form and a command-line form with the same content, and the command-line form runs on a text console without a graphical session (FR-TRB-004). Both run with the privileges of the invoking user.

Every section that FR-TRB-001 requires is taken from a source that an account without privilege reads, so that the report is complete when the Privileged Helper does not run.

| Section | Source | Note |
|---|---|---|
| Kernel message buffer | The kernel message buffer, which is readable without privilege, and the boot messages that the start script saves in `/var/run/dmesg.boot` ([S-SRC-KERN-INFO], [S-SRC-RC]) | The console buffer is readable by root only and is not used ([S-SRC-KERN-INFO]). |
| Attached devices with their drivers | The attachment lines of the kernel messages | Parsed by the platform library (KC-11) |
| Devices without a driver | The lines that the kernel marks "not configured" ([S-SRC-KERN-INFO]) | |
| Firmware status | The firmware packages recorded in the package database, and the kernel message lines in which a driver reports a firmware file that it did not load | `fw_update(8)` is not started, so that the report opens no network connection. |
| Installed release and patch level | The kernel version, the release file of section 7.1, and `syspatch -l` | |
| Graphics driver in use | The attachment lines of the graphics driver in the kernel messages. The log of the X server, `/var/log/Xorg.n.log`, when the invoking user can read it ([S-MAN-XORG]). | The report states when the log was not readable. |
| Hardware summary | The hardware values of `sysctl(8)`: machine, model, processor, memory | Serial number and identifier values are redacted (section 7.3). |
| Disk encryption | Operation OP-07 when the helper runs | The line is omitted with a note when the helper does not run. |

The detailed list of PCI devices requires access to device nodes that only root opens ([S-SRC-MAKEDEV-NODES]). It is not part of the report. A person who needs it runs the documented command with `doas(1)`.

### 7.3 Redaction and review

1. **Default.** By default the report replaces hardware addresses, serial numbers, hardware identifiers, the computer name, account names, and wireless network names with placeholders. It contains no password, no key, no credential, and no content of a file from a home directory, with or without redaction (FR-TRB-002, NFR-PRV-004).
2. **Method.** Redaction has two stages. The first replaces every occurrence of a value that the tool reads from the system when it runs: the computer name, the names of the accounts of people, the hardware addresses of the present interfaces, the names of the remembered and visible wireless networks, and the serial number and identifier values of the hardware. The second replaces text that has the form of a hardware address or follows a serial number label in a device line.
3. **Placeholders.** A placeholder names the kind of value and carries a number that is the same for every occurrence of the same value within one report, for example `<hardware-address-2>`. Lines that refer to the same device stay related.
4. **Choice of the user.** The user can include a category of values. The choice applies to one report and is not stored.
5. **Review.** The complete report is displayed before it is saved. It is written only to the file that the user names.
6. **No transmission.** The tool contains no network function. Its process restricts itself with `pledge(2)` to promises that do not include network access ([S-MAN-PLEDGE]).
7. **Implementation.** Redaction is a function of the core library (KC-10) from the collected text and the list of known values to the report text. Property-based tests show that no known value occurs in its output.

**Guidance:** Redaction removes known values and known forms. An identifier in a form that neither stage covers stays in the text. The review of item 5 is therefore part of the control, and the user guide asks the reader to read the report before sharing it.

## 8. User-level defaults

### 8.1 Search order

Applications that follow the base directory specification read a configuration file from the first directory of an ordered list that contains it, and the directory of the user precedes the list ([S-XDG-BASEDIR]). The session start file of a profile sets the list as follows (KOS-ARC-04, section 3.3).

| Order | Directory | Content | Maintained by |
|---|---|---|---|
| 1 | `$XDG_CONFIG_HOME`, by default `.config` in the home directory | The settings of the user | The user, through the applications |
| 2 | `/etc/kulea/xdg` | Empty on a new installation. System-wide defaults of an administrator. | An administrator |
| 3 | `/usr/local/share/kulea/xdg` | The defaults of the installed profile | The profile package |
| 4 | `/etc/xdg` | The defaults that official packages install | The official packages |

1. The defaults of the profile precede `/etc/xdg`, because the first directory that contains a file decides, and official packages install files of the same names there. No file of an official package below `/etc/xdg` is replaced or edited (NFR-CMP-004).
2. The directory of the administrator precedes the defaults of the profile. Without it, a system-wide setting that an administrator places in `/etc/xdg` would be hidden by a default of the profile for the same file.
3. A user returns a setting to the default by removing the file from the directory of order 1.
4. VT-015 shows that the settings store of the desktop environment applies defaults from a directory that precedes `/etc/xdg` (record of VT-015, sections 6.2 and 6.6). The settings store does not follow item 1 file by file. It reads the file of a channel from every directory of the search path and merges them property by property, and the directory that comes first decides a property that several of them name. A default of the profile therefore replaces a default of a package only for the properties that it names.

### 8.2 New accounts and home directories

1. `/etc/skel`, from which `useradd(8)` fills a new home directory, is not changed ([S-MAN-USERADD]).
2. No package and no script of the project writes into a home directory. A session without any file of the project in the home directory starts with the defaults of section 8.1.
3. Applications store a setting of a user when the user changes it. A later change of a default therefore reaches every user who did not change that setting.

### 8.3 Start entries and personal settings

1. The start entries of the Session Agent and the Setup Assistant are installed in `/etc/xdg/autostart`, the system directory for start entries, with names that begin with `kulea-`. They are found by every session that reads that directory, whatever defaults directory the profile uses.
2. The language of a session is the value in the directory `kulea` of the configuration directory of the user. Where the user has set none, it is the value of `/etc/kulea/language` (LN-008). A user changes the own value in Settings without a request to the helper.
3. The keyboard layout of the sign-in screen and of sessions is the value of `/etc/kulea/keyboard`, and the layout of the text console is that of `/etc/kbdtype`. OP-17 writes both from one selection (LN-004). The correspondence between the identifiers of the two files is data of the core library (ADR-0025).

## 9. Removal property

### 9.1 Procedure

An administrator removes kulea OS from an installed system by removing every package whose name begins with `kulea-` with `pkg_delete(1)`. The profile package and the package of the Privileged Helper run two commands when they are removed and not updated:

1. `rcctl set xenodm flags`, when the flags hold the value that the project wrote. The command resets the flags to their default value ([S-MAN-RCCTL]), so that the display manager starts with the configuration of the base system.
2. `rcctl disable` for the service of the Privileged Helper, which removes the service from the list of package services ([S-MAN-RCCTL]).

### 9.2 Result

| Item | State after removal |
|---|---|
| Files below `/usr/local`, service scripts, start entries | Removed |
| Files below `/etc/kulea/`, hook scripts, trust anchors | Removed when unchanged. A file that an administrator edited is kept and reported by `pkg_delete(1)` ([S-SRC-PKG-SAMPLE]). |
| `/var/run/kulea/` | Empty after the next start |
| `/var/db/kulea/` | Kept: update history, saved files, record of delivered defaults. An administrator removes the directory. |
| Entries of the deviation register that are not package files: `/etc/pf.conf`, `/etc/sysmerge.ignore`, the settings in `/etc/rc.conf.local`, `/etc/doas.conf`, `/etc/login.conf.d/kulea`, the disabled root password | Kept. The acceptance criterion of NFR-CMP-005 excepts the entries of the register. |
| The running Privileged Helper | Runs on until it is stopped or the system is started again: `pkg_delete(1)` does not stop a daemon (record of VT-009, row A-4). The removal procedure of the administrator guide states how it is stopped before the removal. |
| The service account `_kuleahelper` and its group | Kept. `pkg_delete(1)` removes the accounts and groups of a package only with its clean-up option `-c` ([S-MAN-PKG-DELETE]). The removal procedure of the administrator guide names the option and, for a removal without it, the commands that remove the account and the group. |
| Accounts of users, home directories, network files, and every other file of system state | Unchanged |
| Official packages, among them the desktop environment | Unchanged |

The system that remains is an OpenBSD installation with the same official packages and with the configuration of the kept entries:

1. It starts, and `xenodm(1)` presents the sign-in screen of the base system.
2. A user who signs in receives the session that the configuration of the base system starts: the file `.xsession` of the home directory when it exists, and the default session of the base system otherwise ([S-XENOCARA-XENODM]). The removal procedure of the user guide contains the step that makes the desktop environment the session of a user.
3. Administrators use `doas(1)`. `syspatch(8)`, `pkg_add(1)`, `sysupgrade(8)`, and `sysmerge(8)` operate.
4. The packet filter keeps the kulea ruleset, remote login stays disabled, and the network configuration is unchanged.

### 9.3 What removal ends, and how the kept entries are undone

1. Graphical administration, the scheduled update check, the Setup Assistant, and the Hardware Report are no longer present.
2. The hook that locks the session before the system sleeps is removed with its package. Locking at suspend then depends on the settings of the desktop environment. The removal procedure states this.
3. Each kept entry is undone with a documented command of the base system: copying `/etc/examples/pf.conf` to `/etc/pf.conf` and loading it, removing `/etc/sysmerge.ignore`, `rcctl(8)` for the services, `passwd root` for the root password, and `usermod(8)` for the login class of each account before `/etc/login.conf.d/kulea` is removed. The administrator guide lists the commands (FR-DOC-002).

### 9.4 Verification

The removal test installs kulea OS, records the list and the checksums of all files, removes the kulea packages, and compares. It passes when the system meets the acceptance criterion of NFR-CMP-005: the system starts to a sign-in screen, a user signs in to a session, `syspatch(8)` and `pkg_add(1)` operate, and every differing file is inside the locations of section 3.1 or is an entry of the deviation register. The test is performed without and with the clean-up option of `pkg_delete(1)` and records the state of the service account of the Privileged Helper in both cases.

## 10. Limitations

1. **The exclusion entry changes the behavior of a base tool for one file.** With DEV-09, `sysmerge(8)` does not compare `/etc/pf.conf`. The notice for custom rulesets is given by the Update Manager and not by the tool that the OpenBSD upgrade guide names (section 6.6, item 4).
2. **Recognition is strict.** A harmless edit, such as an added comment, turns a managed file into a custom one, and the controls of Settings for it are withdrawn until the edit is undone (section 5.2).
3. **Defaults reach only unchanged files.** A correction of a default by the project does not reach a system whose administrator changed the file. The Update Manager lists the file.
4. **The record of delivered defaults is a file of the project.** A system whose record was deleted is treated as one on which no default was applied: the mode `update` changes nothing until an administrator runs the mode `install`.
5. **Redaction is not complete by construction** (section 7.3).
6. **Report content depends on message formats.** The attachment lines, the "not configured" lines, and the firmware messages are formats of the kernel that the manual does not describe as stable. They are entered in the upstream interface inventory (KOS-ARC-02, section 7) with a conformance test before the component is released, as section 7.5 of that document requires.
7. **Removal keeps the entries of the deviation register** and ends the lock before suspend (section 9).
8. **Applications that do not follow the base directory specification** do not read the defaults directories of section 8.1. Their defaults are those of their packages.
9. **An interrupted change is not rolled back.** The previous content of a managed file is held in memory during the write sequence of section 4.2. After a loss of power between the replacement and the read-back, the file holds the new content, which passed its check, and the read-back and the rollback of that sequence do not take place. The model of the sequence is workflow WF-10 ([KOS-SEC-04](../security/formal-methods.md), section 6.11).

## 11. Traceability

| Requirement | Section |
|---|---|
| NFR-CMP-001, NFR-CMP-004 | 3.2, 3.3, 6.4 |
| NFR-CMP-005 | 3, 9 |
| NFR-CMP-006, FR-SEC-006 | 2.2, 5 |
| NFR-REL-002, NFR-REL-004 | 4.2, 6.3 |
| NFR-SEC-003 | 6.5, 6.6 |
| NFR-SEC-007 | 2.2, 4.2 |
| FR-UPD-014 | 6.3, 6.6 |
| FR-SEC-001, FR-TRB-003 | 7.1 |
| FR-TRB-001, FR-TRB-002, FR-TRB-004, NFR-PRV-004 | 7.2, 7.3 |
| FR-DOC-002 | 2.2, 4.1, 9.3 |
| LN-004, LN-008 | 4.1, 8.3 |

<!-- source-links -->
[S-MAN-HOSTNAME-IF]: ../reference/sources.md#s-man-hostname-if
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-INSTALLURL]: ../reference/sources.md#s-man-installurl
[S-MAN-KBD]: ../reference/sources.md#s-man-kbd
[S-MAN-MYGATE]: ../reference/sources.md#s-man-mygate
[S-MAN-PF-CONF]: ../reference/sources.md#s-man-pf-conf
[S-MAN-PFCTL-OPTS]: ../reference/sources.md#s-man-pfctl-opts
[S-MAN-PKG-CREATE]: ../reference/sources.md#s-man-pkg-create
[S-MAN-PKG-DELETE]: ../reference/sources.md#s-man-pkg-delete
[S-MAN-PLEDGE]: ../reference/sources.md#s-man-pledge
[S-MAN-RC-CONF]: ../reference/sources.md#s-man-rc-conf
[S-MAN-RCCTL]: ../reference/sources.md#s-man-rcctl
[S-MAN-RESOLVD]: ../reference/sources.md#s-man-resolvd
[S-MAN-SYSCTL-CONF]: ../reference/sources.md#s-man-sysctl-conf
[S-MAN-SYSMERGE]: ../reference/sources.md#s-man-sysmerge
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-USERADD]: ../reference/sources.md#s-man-useradd
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-MAN-XORG]: ../reference/sources.md#s-man-xorg
[S-SRC-ETC-DIST]: ../reference/sources.md#s-src-etc-dist
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERN-INFO]: ../reference/sources.md#s-src-kern-info
[S-SRC-MAKEDEV-NODES]: ../reference/sources.md#s-src-makedev-nodes
[S-SRC-NETSTART-FILES]: ../reference/sources.md#s-src-netstart-files
[S-SRC-PKG-RCSCRIPT]: ../reference/sources.md#s-src-pkg-rcscript
[S-SRC-PKG-SAMPLE]: ../reference/sources.md#s-src-pkg-sample
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-RC-SUBR]: ../reference/sources.md#s-src-rc-subr
[S-SRC-RCCTL]: ../reference/sources.md#s-src-rcctl
[S-SRC-SYSMERGE-RUN]: ../reference/sources.md#s-src-sysmerge-run
[S-XDG-BASEDIR]: ../reference/sources.md#s-xdg-basedir
[S-XENOCARA-XENODM]: ../reference/sources.md#s-xenocara-xenodm
