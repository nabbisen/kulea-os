# Privilege and Trust Model

| Field | Value |
|---|---|
| Document ID | KOS-SEC-03 |
| Version | 1.0.8 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-01 |

## 1. Purpose

This document specifies who may do what on a kulea OS system. It defines the principals and their roles, the trust boundaries TB-1 to TB-8, the operation classes and the operation catalog of the Privileged Helper (KC-08 in [KOS-ARC-01](../architecture/system.md)), the design of the helper, the determination of the local session user, the privileges of the installation environment, and the code that never runs as root.

The document elaborates two proposed decisions: [ADR-0008](../adr/0008-privilege-elevation-model.md) (privilege elevation model) and [ADR-0028](../adr/0028-administrative-account-model.md) (administrative account model). It describes a specified design. No component described here exists. Where a validation task has observed run-time behavior of the baseline release on which the design depends, the text names the record of the task. Where the behavior is not observed yet, the text names the validation task that establishes it ([KOS-PMG-04](../project/backlog.md)).

The threats that this model addresses are listed in [KOS-SEC-01](threat-model.md). The controls `SCN-NN` are defined in [KOS-SEC-02](security-architecture.md).

## 2. Principals and roles

### 2.1 Principals

| Principal | Identity on the system | Authority |
|---|---|---|
| Root | User ID 0. The root account has no usable password (DEV-08). | Unrestricted. Reached by an administrator through `doas(1)` in a terminal, by the executor process of the Privileged Helper, by the services of the base system, and by a person at the console in single-user mode (section 2.3). |
| Administrator | An account that is a member of the group `wheel`. | Everything a standard account may do. Authorizes class B and class C operations (section 4) with its own password. Runs commands as root through `doas(1)` with its own password. |
| Standard account | An account that is not a member of `wheel`. | Its own files and its own session. Class A operations while it is the local session user. No class B or class C operation. No `doas(1)` rule applies to it. |
| Local session user | The account, administrator or standard, that holds the graphical session on the console (section 6). | A role that an account holds for the duration of its console session. It is the only principal that the Privileged Helper serves. |
| Service account | An account of the base system or of a package whose name begins with an underscore, and the account `_kuleahelper` of the request parser (section 5). | Only what its service requires. No password, no shell, no session. |
| Publisher | The holder of a signing key whose public part is in `/etc/signify`: OpenBSD for the base system, packages, firmware, and base patches, and the kulea OS project for kulea packages and installation media. | Software signed by a publisher is accepted for installation (TB-3). |
| Person with physical access | No account. | Whatever the hardware, the boot loader, and the state of the computer permit (TB-5). |

### 2.2 Roles and group membership

| Role | Primary group | Additional groups | Login class | Home directory |
|---|---|---|---|---|
| Administrator | A group of its own with the same numeric identifier as the account | `wheel`, and `_shutdown` in variant A of item 2 | `kulea` | Mode 0700 |
| Standard account | A group of its own with the same numeric identifier as the account | `_shutdown` in variant A of item 2 | `kulea` | Mode 0700 |

1. The account created during installation is an administrator (FR-INS-010). Every account created later is a standard account until an administrator changes its role (OP-31).
2. The session power design has two variants ([KOS-ARC-04](../architecture/desktop.md), section 5.1). VT-013 examined both, and the choice between them is made at gate G1. In variant A, the preferred variant, every account created by the Installer or by Settings is a member of `_shutdown`. Membership permits an account to run `shutdown(8)`, which is the mechanism for the shut down and restart actions of the session menu (FR-DSK-003). The group is empty in the baseline release, and the program is installed set-user-ID root and executable by that group ([S-MAN-SHUTDOWN], [S-SRC-ETC]). In variant B no account is a member of `_shutdown`, the power actions are authorized by ConsoleKit2 and polkit, and OP-05 is not used.
3. No account is added to the group `operator`. That group has read access to the raw disk devices ([S-SRC-MAKEDEV]).
4. The login class `kulea` is supplied as the file `/etc/login.conf.d/kulea` (DEV-03). It keeps the authentication styles and the password hashing of the default class of the baseline release ([S-MAN-LOGIN-CONF], [S-SRC-LOGIN-CONF]). VT-014 shows that the file governs a session of the display manager and a sign-in on the text console, and that it takes precedence over a class of the same name in `/etc/login.conf`.
   1. **Limits.** Its resource limits are those that VT-014 proposes from the reference workload: the data size of a process 1536 MB, and 512 open files with an upper value of 1024, which are the values of the class `default`; and 192 processes with an upper value of 384, where `default` has 128 and 256. The class sets no stack size and no environment.
   2. **Basis.** Under the workload the highest data size of one process was a third of the limit. The browser holds one process for each site, so the number of processes is the limit that a heavier use approaches first; the value is three times the highest reading, rounded up to a step of 32, and that factor is a judgment, not a measurement (record of VT-014, sections 12 and 16). The values are reviewed with the selection of the default applications (VT-020) and at every adoption of a baseline release.
   3. **Open for gate G1.** A build of a program with the GTK 4 bindings does not pass under this data size: the compiler needed up to 1,704,896 kB for one crate, and the build failed in the class `staff`, which has the same value (record of VT-017, sections 4.11 and 4.13). The builds of the project run on the build host in the class of the ports framework; whether a user of the product can build such software in the class `kulea` is open. The class sets no size for a core file; in VT-017 the core file of a component held the text that a user had typed. The class also has to set `passwordtries`: with the default of the release, 3, `passwd(1)` accepts on the fourth attempt a password that its rules refused three times (record of VT-012, section 6.4). `login.conf(5)` names the value 0 for a check that is always enforced. That value was not tried; it is set with the class at gate G1.
5. The role of an account is read from the group database at the time of each request. No kulea OS component stores a copy of it (AR-3).

### 2.3 Paths to root

The design establishes or relies on the following paths by which a person or a program obtains root privilege or has an operation performed with it.

| Path | Who | Authentication | Purpose |
|---|---|---|---|
| Privileged Helper, class B and class C operations | An administrator who is the local session user | Password of the requesting account through BSD Authentication | Graphical administration (section 4). |
| Privileged Helper, class A operations | The local session user | None | Routine operations with a fixed, narrow effect (section 4). |
| `doas(1)` with the rule `permit persist :wheel` (DEV-04) | An administrator at a terminal | Password of the invoking account. `doas(1)` refuses to authenticate without a terminal. Its `persist` option is bound to the terminal, with a period of five minutes that each use renews ([S-SRC-DOAS], [S-MAN-DOAS]). | Administration with the tools of the base system. |
| `shutdown(8)`, in variant A of section 2.2 | Members of `_shutdown` | None | Shut down and restart only. |
| Single-user mode | A person at the console | None by the operating system: the console is marked `secure` in the terminal configuration of the baseline release, so `init(8)` starts a root shell without asking for a password ([S-MAN-INIT], [S-SRC-ETC]). When disk encryption is in use, the disk passphrase is required at the boot loader before the kernel is loaded ([S-MAN-SOFTRAID]). | Recovery ([KOS-ARC-05](../architecture/install-boot-storage.md), section 7). |
| Services of the base system and package scripts | The system itself | Not applicable | Operation of the system and of package installation. |

The distribution layer adds no other path. In particular:

1. Root has no password, so `su(1)` to root and a root sign-in at the sign-in screen or at a text console do not succeed (DEV-08, ADR-0028).
2. The default configuration contains no `doas.conf(5)` rule with the `nopass` option (NFR-SEC-011).
3. The project installs no set-user-ID and no set-group-ID program.
4. Remote login is off in the default configuration (NFR-SEC-003). When an administrator turns it on (OP-34), the configuration of `sshd(8)` of the baseline release applies, and root sign-in over the network remains unavailable because root has no password and no authorized key.

Software that the project did not write provides further privileged paths, which are part of the installed system and outside the control of the Privileged Helper.

1. **Set-user-ID and set-group-ID programs of the base system**, for example `passwd(1)`, `su(1)`, and `doas(1)`. They are used as released.
2. **Privileged programs of packages in the default installation.** The Xfce session manager depends on the polkit package, so that package is installed with the default desktop profile whether or not the session uses it (KOS-ARC-04, section 3.2). It contains two set-user-ID root programs, `pkexec` and an authentication helper, and a daemon that runs as a dedicated account ([S-PORTS-SESSION]). `pkexec` executes a program as root for an authorized user, requires administrator authentication by default, and uses a textual authentication agent when the session provides none ([S-POLKIT-DOCS]). The D-Bus package contains a set-user-ID launch helper, executable by the account of the message bus, that starts system services on demand ([S-PORTS-SESSION]). In the guest of VT-015 the packages add these three programs and two set-group-ID programs to those of the base system: `libgtop_server2` (group `kmem`, package `libgtop2`) and `xfce4-screensaver-ask-pass` (group `auth`, package `xfce4-screensaver`). The package set of that guest is not the final default installation (record of VT-015, row R-5).
3. **System services of packages** that perform operations for session programs according to the authorization rules that their packages install, for example the ConsoleKit2 and UPower daemons.

The design does not use the paths of items 2 and 3 for the operations of the catalog. VT-013 and VT-015 record which of these services run in a default session and which authorization rules the default installation contains, and the inspection required by NFR-SEC-011 covers those rules. VT-015 shows that the daemons of ConsoleKit2, polkit, and UPower run in a default session of the Xfce profile that is started without session tracking, and lists the policy and rule files of the installed packages (record of VT-015, section 6.6 and row R-6). In these files the general action of `pkexec` requires the authentication of an administrator. Several files grant a named action without authentication, to an active local session or to the members of a group: power actions of ConsoleKit2, one setting of UPower, and helper programs of the session manager and of the power manager. VT-013 read what polkit answers in each variant of the session (record of VT-013, section 6.4; KOS-ARC-04, section 5.1): for the actions that were read, the power actions of ConsoleKit2 and three helper programs of Xfce, polkit without session tracking answers that an administrator has to authenticate, or refuses; with session tracking the helper programs of the session manager and of the power manager are allowed to every active local session. The code of the helper programs has not been examined. The threat that arises from privileged software outside the helper is T-05 ([KOS-SEC-01](threat-model.md)).

## 3. Trust boundaries

A trust boundary is a place where data or control passes from a party with less authority to a party with more authority, or between parties that do not trust each other. Each boundary is listed with what crosses it, what enforces it, and where its controls and threats are specified.

| ID | Boundary | What crosses | Enforced by | Controls | Threats |
|---|---|---|---|---|---|
| TB-1 | Network to system | Packets addressed to the computer. Replies to connections that the computer opened. Address configuration, name resolution, and time data. | The kernel network stack and `pf(4)` with the default ruleset. The network client daemons of the base system. No listening service on a non-loopback address. | SCN-01, SCN-02, SCN-16, SCN-19, SCN-24 | T-25, T-26, T-27 |
| TB-2 | Session software to Privileged Helper | Requests of the operation catalog and their parameters. Passwords and passphrases for authentication and for operations that set them. | The local socket of the helper, peer credentials, the request parser, the executor, and BSD Authentication (sections 4 and 5). | SCN-10, SCN-11, SCN-12, SCN-13, SCN-14, SCN-21 | T-01, T-02, T-03, T-08, T-09 |
| TB-3 | Publisher to installed system | File sets, base patches, packages, firmware, installation media, and the release descriptor. | `signify(1)` verification by the tools of the base system against the keys in `/etc/signify`. Verification of the installation image by the user before it is written. | SCN-03, SCN-04, SCN-05, SCN-06, SCN-27 | T-10 to T-14, T-31, T-32, T-39 to T-41 |
| TB-4 | Untrusted content to application and user data | Web pages, documents, media, mail, and downloaded files that an application processes with the authority of the account. | The restrictions that an application applies to itself with `pledge(2)` and `unveil(2)`, and the protections of the base system. There is no enforcement from outside the application. | SCN-15, SCN-16, SCN-17, SCN-19 | T-06, T-07, T-28, T-29, T-30 |
| TB-5 | Physical access and removable media to system | Keystrokes at the boot loader and the console. Storage devices and other peripherals. The computer itself. | Disk encryption, the screen lock, and the mount options for removable storage. The boot loader does not authenticate. | SCN-07, SCN-08, SCN-18, SCN-25 | T-20 to T-24, T-33, T-36, T-37, T-38 |
| TB-6 | Installation environment to target disk | The installation plan: target disk, encryption choice, account data, system identity, and secrets. | The separation between the Installer and the installation back end, validation of the plan, and the confirmation of data destruction (section 7). | SCN-03, SCN-04, SCN-14, SCN-23 | T-46, T-47, T-48 |
| TB-7 | Build infrastructure to release artifacts | Source code, dependencies, official file sets and packages collected for the media, and built kulea packages. | Isolated build hosts, offline builds, dependency review, and signing on offline equipment under a two-person procedure ([KOS-SEC-06](supply-chain.md)). | SCN-05, SCN-22 | T-14, T-15, T-16, T-17 |
| TB-8 | Account to account | Files, processes, and sessions of different accounts on one computer. | File permissions, private home directories, separate user IDs, and the access control of the display server. | SCN-09, SCN-10 | T-04, T-05 |

Two properties of the platform bound what these boundaries can achieve.

1. Processes of one account are one principal. OpenBSD provides no mechanism by which one process restricts another process of the same account from outside, and the tree of the baseline release contains no Capsicum, no jails, and no mandatory access control framework ([S-SRC-TREE], [S-MAN-PLEDGE], [S-MAN-UNVEIL]). TB-4 therefore exists only inside applications that restrict themselves.
2. On X11, the clients of one display are not isolated from each other. The core protocol lets a client request the state of the keyboard and the contents of a window, and the restrictions of the X Security extension apply only to clients that connect with an authorization marked as untrusted ([S-X11-PROTOCOL], [S-X11-SECURITY-EXT]). A password typed in a session is therefore observable by other software in that session (T-03).

## 4. Operation classes and operation catalog

### 4.1 Classes

Every privileged operation that a graphical component performs on an installed system is an entry of the catalog in section 4.3. Each entry belongs to one class.

| Class | Who may request | Authentication | Persistence of authorization | Limit | Kind of operation |
|---|---|---|---|---|---|
| A | The local session user | None | Not applicable | A minimum interval between two executions (section 4.2) | Read-only, or limited to the network association and the power state of the computer that the person at the console is using. |
| B | The local session user, if the account is an administrator | Password of the requesting account, verified through BSD Authentication | At most 5 minutes after a successful authentication, for further class B requests of the same account in the same session | Limit on failed authentication attempts (section 5.5) | Administrative changes that keep or raise the level of protection, and software installation. |
| C | The local session user, if the account is an administrator | Password of the requesting account, verified through BSD Authentication, for every request | None | Limit on failed authentication attempts (section 5.5) | Changes that destroy data, reduce protection, or cannot be undone. Each corresponds to an entry of the list of destructive and protection-reducing actions ([KOS-ARC-01](../architecture/system.md), section 7). |

Rules:

1. The helper serves only the local session user. A connection from any other account is closed before a request is read.
2. An administrator authorizes with the password of the requesting account. The helper offers no way to authorize a request of one account with the password of another account. An administrator who wants to change the system from the session of a standard account signs in to their own account.
3. A class C authentication authorizes exactly one request. It does not open a class B authorization period.
4. The class B authorization period is not extended by further requests. It ends after 5 minutes, at the end of the session, when the computer is suspended or hibernated through OP-05, and when the helper restarts. Time during which the computer is suspended counts toward the 5 minutes.
5. The confirmation that NFR-USA-003 requires for destructive and protection-reducing actions is presented by the requesting component before the request is sent. The helper cannot observe that confirmation. Its own contribution to class C is the authentication of every request.
6. The class of an operation is part of the helper and is not configurable. A change of class is a change of this document and of the helper.

### 4.2 Limits for class A operations

| Operation | Minimum interval between two executions for one account |
|---|---|
| OP-01 | 5 minutes. Within the interval the helper answers from the result of the last completed check ([KOS-ARC-06](../architecture/packages-updates.md), section 4.2). |
| OP-02 | 10 seconds for each interface |
| OP-03, OP-04 | At most 10 executions in 5 minutes, counted together |
| OP-05 | 10 seconds |
| OP-07 | At most 30 executions in 1 minute |

The values are constants of the helper. A request that exceeds a limit of the other operations is refused with the time at which the next request is accepted.

### 4.3 Operation catalog

Every log record contains the fields defined in section 5.8. The column "Logged parameters" lists the additional fields of each operation. A secret is never logged.

Parameters that name a program, a file path, a command option, a version, or a download location do not exist in the catalog. Where an operation writes a file, the file is fixed by the operation.

#### Class A

| ID | Operation | Parameters and their validation | Tool of the base system | State read back | Logged parameters | Requirements |
|---|---|---|---|---|---|---|
| OP-01 | Check for updates | Trigger: `scheduled` or `requested`. A `scheduled` check is refused while the scheduled check is turned off (OP-39). | The check modes of `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, and `fw_update(8)`, in the sequence of KOS-ARC-06, section 4.2, followed by the retrieval of the release descriptor (section 5.1). `syspatch -c` and the dry-run mode of `fw_update(8)` require root ([S-SRC-SYSPATCH], [S-SRC-FW-UPDATE]). `dbupdate(8)` requires root as well, and the dry run of `pkg_add(1)` does not (record of VT-007, rows B-1 and M-3). VT-007 established the invocations (KOS-ARC-06, section 4.2). The result of each tool is taken from its output and not from its exit status. | None. The operation installs nothing. `dbupdate -n` creates the directory `/var/dbupdate` and a file in it (record of VT-007). The operation returns the list of available items and stores the result and its time in the state directory of the helper. | Trigger, number of available items in each category. | FR-UPD-001, FR-UPD-002, FR-UPD-016 |
| OP-02 | Scan for Wi-Fi networks | Interface: the name of an existing wireless interface, compared with the interface list of the system. | `ifconfig <interface> scan`. Only root starts a new scan. Existing scan results are readable without privilege and are read by the components themselves ([S-SRC-NET80211]). | The scan result. | Interface. | FR-NET-002 |
| OP-03 | Join a Wi-Fi network | Interface: as OP-02. Network name: 1 to 32 octets, given as 2 to 64 hexadecimal digits. Security: `open` or `wpa-psk`. Key, for `wpa-psk` only: exactly 64 hexadecimal digits (section 4.5). | Atomic replacement of `/etc/hostname.<interface>` with one added `join` line, then `sh /etc/netstart <interface>` ([S-MAN-HOSTNAME-IF], [S-MAN-IFCONFIG]). | The `join` lines of the file and the output of `ifconfig <interface> joinlist`. | Interface, security. | FR-NET-003, FR-NET-004, FR-NET-008, FR-NET-009 |
| OP-04 | Forget a Wi-Fi network | Interface: as OP-02. Network name: as OP-03, and present in the file. | Atomic replacement of the file without the line, then `ifconfig <interface> -join` with the name in hexadecimal form. | Absence of the network from the file and from the join list. | Interface. | FR-NET-005, FR-NET-009 |
| OP-05 | Suspend or hibernate | Action: `suspend` or `hibernate`. `hibernate` is accepted only on a system whose installation is prepared for hibernation ([KOS-ARC-05](../architecture/install-boot-storage.md), section 4). | `zzz(8)` or `ZZZ(8)`, which pass the request to `apmd(8)`. The socket of `apmd(8)` is accessible only to root and to the group `wheel` ([S-MAN-APMD], [S-SRC-APMD]). The session is locked by the hook scripts of `apmd(8)` (DEV-06). The operation is used in variant A of section 2.2. | The exit status of the command. | Action. | FR-DSK-003, FR-DSK-008, NFR-SEC-009 |
| OP-06 | Attach or detach removable storage | Reserved. The operation is specified only if ADR-0031 selects the helper path. Its parameters and their validation are then added to this table. | `mount(8)` with the options `nodev` and `nosuid`, and `umount(8)`. | Reserved. | Reserved. | FR-FIL-002, FR-FIL-003 |
| OP-07 | Read privileged status | Item: one of `disk-encryption`, `firewall`. | `bioctl(8)` and `pfctl(8)` in its display modes. The control devices `/dev/bio` and `/dev/pf` are accessible only to root ([S-SRC-MAKEDEV]). | The status that the command reports. | Item. | FR-SEC-001, FR-TRB-001 |

#### Class B

| ID | Operation | Parameters and their validation | Tool of the base system | State read back | Logged parameters | Requirements |
|---|---|---|---|---|---|---|
| OP-10 | Install updates | None. The operation installs every available item. Items are not selected individually (KOS-ARC-06, section 4.4). | `syspatch(8)`, `dbupdate(8)`, `pkg_add -u` for the official packages, `pkg_add -u` for the kulea packages, and `fw_update(8)`, in the fixed order of KOS-ARC-06, section 4.4. | After each step, and not from the exit status of the tool (KOS-ARC-06, section 4.4, note 5): the installed patch list; the dry run of the package update; the checks after a package operation (the signer of every installed package, the accounts and groups of the installed kulea packages, and the key files of the project; KOS-ARC-06, section 3.2, rules 5 and 6; KOS-SEC-06, section 3.1, rule 5); and the firmware list. Whether a restart is required. | Result of each step. | FR-UPD-004 to FR-UPD-007, FR-UPD-017, FR-FBS-004 |
| OP-11 | Install packages | Package names: 1 to 20 names. Each name consists of letters, digits, `+`, `.`, `_`, and `-`, begins with a letter or digit, is at most 64 characters long, and is present in the listing of the repository from which it is requested. A name that begins with `kulea-` is requested with the package path of the official repositories followed by the kulea package repository. Every other name is requested with the official repositories only. | `pkg_add(1)`, with the package path that follows from the name (KOS-ARC-06, section 6.3). | The entries of the package database for the requested names, and the checks after a package operation: the signer of every installed package, the accounts and groups of the installed kulea packages, and the key files of the project (KOS-ARC-06, section 3.2, rules 5 and 6; KOS-SEC-06, section 3.1, rule 5). | Names. | FR-SWM-002, FR-SWM-004, FR-SWM-005 |
| OP-12 | Remove packages | Package names: 1 to 20 names of installed packages, with the syntax of OP-11. | `pkg_delete(1)`. | Absence of the names from the package database. | Names. | FR-SWM-003, FR-APP-007 |
| OP-13 | Create an account | Account name: a lower-case letter followed by lower-case letters, digits, `_`, or `-`, at most 31 characters, not in use, and not reserved by the baseline release ([S-SRC-INSTALL-SUB]). Full name: 1 to 100 characters without `:` and without control characters. Initial password: secret, at least 8 characters. | `useradd(8)` with the login class `kulea`, creation of the home directory, and the groups of a standard account. The helper then sets mode 0700 on the home directory and sets the password (section 4.5). | The entry in the account database, the group membership, and the owner and mode of the home directory. | Account name. | FR-ACC-001, FR-ACC-004, NFR-SEC-016 |
| OP-14 | Change the password of another account | Account: an existing standard account with a user ID of 1000 or higher. An administrator account is refused. New password: secret, at least 8 characters. | `passwd(1)` for the named account (section 4.5). | A BSD Authentication check of the named account with the new password succeeds. | Account name. | FR-ACC-001 |
| OP-15 | Configure an interface manually | Interface: the name of an existing interface. Mode: `automatic` or `manual`. For `manual`: address, prefix length, gateway, and up to three name servers, each a numeric IPv4 or IPv6 value. Host names are not accepted. | Atomic replacement of the network configuration files named in [KOS-ARC-07](../architecture/network-services.md), section 4, then `sh /etc/netstart <interface>`. | The content of the files and the addresses of the interface. | Interface, mode. | FR-NET-010 |
| OP-16 | Set time zone and system time | Time zone: a name that exists below `/usr/share/zoneinfo` and consists of letters, digits, `_`, `+`, `-`, and `/`, without `.` components. Time: optional, a number of seconds within the range that the helper accepts. | The symbolic link `/etc/localtime`, which the installer of the baseline release sets in the same way ([S-SRC-INSTALL-SUB]), and `date(1)`. | The target of the link and the system time. | Time zone. | FR-DSK-015 |
| OP-17 | Set system language and keyboard layout defaults | Language: an identifier from the list of languages offered by the release. Keyboard layout: an identifier from the list of layouts offered by the release. | `/etc/kbdtype`, which `rc(8)` applies with `kbd(8)` at startup ([S-SRC-RC]), and the default files assigned in [KOS-ARC-08](../architecture/configuration.md), section 4. | The content of the files. | Language, keyboard layout. | LN-004, LN-008 |
| OP-18 | Set the package mirror | Mirror: an `https` location that is an entry of the mirror list published by OpenBSD and consists of letters, digits, `.`, `-`, `_`, and `/`. | Atomic replacement of `/etc/installurl` ([S-MAN-INSTALLURL]). | The content of the file. | Host name of the mirror. | FR-SWM-007 |
| OP-19 | Turn on the firewall or restore the default ruleset | Action: `enable` or `restore-default`. | `pfctl(8)` and `rcctl enable pf`. For `restore-default`: the packaged default ruleset is checked with `pfctl -nf`, installed as `/etc/pf.conf` by atomic replacement, and loaded ([S-MAN-RCCTL]). | The status of the packet filter and the comparison of the loaded ruleset with the default ruleset. | Action. | FR-SEC-006 |
| OP-20 | Turn off remote login | None. | `rcctl disable sshd`, `rcctl stop sshd`, and removal of the service rule from the ruleset ([KOS-ARC-07](../architecture/network-services.md), section 5). | The service status, and the absence of the rule. | None. | FR-SEC-005 |
| OP-21 | Turn off audio or video recording | Device class: `audio` or `video`. | `sysctl(8)` for `kern.audio.record` or `kern.video.record`, and the corresponding line of `/etc/sysctl.conf` ([S-MAN-SYSCTL2]). | The value of the system control and the line of the file. | Device class. | FR-SEC-004 |
| OP-22 | Turn off automatic sign-in | None. | Removal of the automatic sign-in setting from the display manager configuration of the project ([KOS-ARC-04](../architecture/desktop.md), section 4). | Absence of the setting. | None. | FR-ACC-006 |
| OP-23 | Turn on the scheduled update check | None. | The switch file in the state directory of the helper ([KOS-ARC-08](../architecture/configuration.md), section 3). | The content of the switch file. | None. | FR-UPD-002 |
| OP-24 | Repair the package database | None. The operation is accepted only while the journal of the helper records an interrupted package operation (KOS-ARC-06, section 10). | `pkg_check(8)` in the mode that performs the changes it proposes ([S-MAN-PKG-CHECK]). | The result of `pkg_check(8)` in the mode that changes nothing. | Result. | FR-SWM-006 |
| OP-25 | Install missing firmware | None. | `fw_update(8)`. | The firmware list, and whether a restart is required. | Names of the installed firmware. | FR-FBS-003 |

#### Class C

| ID | Operation | Parameters and their validation | Tool of the base system | State read back | Logged parameters | Requirements and DA entry |
|---|---|---|---|---|---|---|
| OP-30 | Remove an account | Account: an existing account with a user ID of 1000 or higher that is not the requesting account and is not the last administrator. Home directory: `keep` or `delete`. | `userdel(8)`. | Absence of the account. Presence or absence of the home directory as selected. | Account name, home directory choice. | FR-ACC-003. DA-03 |
| OP-31 | Change the role of an account | Account: an existing account with a user ID of 1000 or higher. Role: `standard` or `administrator`. A change to `standard` is refused for the last administrator. | `usermod(8)`, which changes the membership of `wheel` ([S-MAN-USERADD]). | The group membership of the account. | Account name, role. | FR-ACC-005. DA-04 |
| OP-32 | Turn on automatic sign-in | Account: an existing account with a user ID of 1000 or higher. | The automatic sign-in setting of the display manager configuration of the project ([S-MAN-XENODM]). | The setting. | Account name. | FR-ACC-006. DA-05 |
| OP-33 | Turn off the firewall | None. | `pfctl -d` and `rcctl disable pf`. | The status of the packet filter. | None. | FR-SEC-006, FR-SEC-007. DA-06 |
| OP-34 | Turn on remote login | None. | Addition of the service rule to the ruleset, checked with `pfctl -nf` and loaded, then `rcctl enable sshd` and `rcctl start sshd`. | The service status and the presence of the rule. | None. | FR-SEC-005, FR-SEC-007. DA-07 |
| OP-35 | Turn on audio or video recording | Device class: `audio` or `video`. | As OP-21, with the value 1. | The value of the system control and the line of the file. | Device class. | FR-SEC-004, FR-SEC-007. DA-08 |
| OP-36 | Change the disk passphrase | Current passphrase and new passphrase: secrets. The new passphrase meets the rules of FR-INS-008 for length and characters. The operation has no parameter that names a volume. The helper determines the CRYPTO volume that holds the root filesystem. | `bioctl -s -P`, with both passphrases on standard input ([S-SRC-BIOCTL]). The input sequence is established by VT-005. | The exit status of `bioctl(8)`. The new passphrase cannot be tested against the volume while the system runs from it. | None. | FR-SEC-002. DA-10 |
| OP-37 | Start a release upgrade | Form: `start` or `continue`. `continue` is accepted only while the state of the upgrade workflow records an incomplete upgrade (KOS-ARC-06, section 5.6). The request carries no version and no location. The target is the release that follows the installed one: the helper computes it, compares it with the accepted release descriptor, and names it to `sysupgrade(8)` (KOS-ARC-06, section 5.3). | `sysupgrade(8)`, after the prerequisites of KOS-ARC-06, section 5.2, have been checked. The helper then appends the start of the completion script to `/etc/rc.firsttime` (KOS-ARC-06, section 5.4). The workflow is WF-06 ([KOS-SEC-04](formal-methods.md), section 6). | The staged upgrade, before the restart. The state of the upgrade workflow. | Form. | FR-UPD-008 to FR-UPD-013. DA-11 |
| OP-38 | Revert a base patch | None. The operation reverts the most recently installed base patch. | `syspatch -r` ([S-MAN-SYSPATCH]). | The installed patch list, and the reappearance of the patch in the list of available patches. | Name of the reverted patch. | FR-UPD-018. DA-12 |
| OP-39 | Turn off the scheduled update check | None. | The switch file in the state directory of the helper. | The content of the switch file. | None. | FR-UPD-002, FR-SEC-007. DA-15 |

Notes on the catalog:

1. OP-13 creates a standard account. When the administrator role is selected for a new account, the component requests OP-31 after OP-13, so that giving the administrator role is always a class C operation (DA-04).
2. Each change that reduces protection has a counterpart that restores it, and the counterpart is a class B operation: OP-19 for OP-33, OP-20 for OP-34, OP-21 for OP-35, OP-22 for OP-32, and OP-23 for OP-39.
3. OP-39 is a change that reduces protection under FR-SEC-007 and is therefore a class C operation. It is action DA-15 of the list of destructive and protection-reducing actions (KOS-ARC-01, section 7).
4. OP-15, OP-18, and OP-38 serve requirements of priority P2. They are specified here so that the catalog is complete for the specified product, and they are implemented with the requirements they serve.
5. DA-01 and DA-02 belong to the Installer (section 7). DA-09, DA-13, and DA-14 are actions of the session user on their own session and their own backup and need no privilege (section 4.4).
6. The helper records each run of OP-10, OP-11, OP-12, OP-37, and OP-38 in the update history, and each operation that changes the base system or the package database in its journal (KOS-ARC-06, section 10).
7. OP-14 is limited to standard accounts, so that a class B authorization never gives access to another administrator account. An administrator changes their own password without the helper (section 4.4). The password of an administrator who has lost it is replaced after another administrator has changed the role of the account (OP-31), or through the recovery procedure of [KOS-ARC-05](../architecture/install-boot-storage.md), section 7.

### 4.4 Operations outside the catalog

The following tasks need no operation of the helper, because a mechanism of the base system already permits them to the account concerned.

| Task | Mechanism | Requirement |
|---|---|---|
| Change the password of one's own account | Settings starts `passwd(1)` as the session user in a child process without a controlling terminal and writes the current and the new password to its standard input. `passwd(1)` verifies the current password and applies the password rules of the login class ([S-SRC-PASSWD], [S-MAN-READPASSPHRASE]). VT-012 shows this use (record of VT-012, section 6.4). `passwd(1)` ends with status 0 also when it changed nothing, so Settings does not take the exit status for the result and verifies the new password afterwards. | FR-ACC-002 |
| Shut down and restart | In variant A, `shutdown(8)` through membership of `_shutdown` (section 2.2). | FR-DSK-003 |
| Lock, sign out, idle lock delay | Functions of the desktop profile in the session of the user. | FR-DSK-002, FR-SEC-003 |
| Back up and restore user data | The backup engine runs as the session user (ADR-0029). | FR-BKP-001, FR-BKP-005 |
| Read state that is readable without privilege | The components read it themselves through the platform library, for example the installed patch list, the package database, the firmware list, cached scan results, and battery state. The listing modes of `syspatch(8)` and `fw_update(8)` need no privilege ([S-SRC-SYSPATCH], [S-SRC-FW-UPDATE]). | AR-3 |

### 4.5 Parameters that reach a file or a tool

**Network names and keys.** `netstart(8)` reads each line of a `hostname.if(5)` file, builds a command line from it, and executes that command line with the `eval` built-in of the shell. A line that begins with `!` is executed as a shell command ([S-SRC-NETSTART], [S-MAN-HOSTNAME-IF]). A network name is chosen by whoever operates an access point, and OP-03 is available without authentication. The encoding of the two values that OP-03 writes is therefore the most sensitive validation rule of the catalog. The executor writes the network name and the key only in the hexadecimal forms that `ifconfig(8)` documents for the `join` and `wpakey` parameters, so that the written line consists of the fixed words `join` and `wpakey`, the characters `0x`, and hexadecimal digits ([S-MAN-IFCONFIG]). No character of a network name or of a key reaches the shell in another form. The requesting component derives the 256-bit key from the passphrase and the network name with the function that `ifconfig(8)` uses for the same purpose, `pkcs5_pbkdf2(3)` with 4096 rounds ([S-SRC-NET80211]). The passphrase does not cross TB-2 and is stored nowhere.

**Account passwords.** A password is never placed in an argument list or in the environment of a process (NFR-SEC-007). The argument list of a process is readable by every account of the system, and its environment by the same account and by root ([S-SRC-KERN-SYSCTL]). The executor creates an account with `useradd(8)` without a password and then sets the password by starting `passwd(1)` for that account, without a controlling terminal, with the new password on standard input. `passwd(1)` reads a password from standard input when it has no terminal, hashes it according to the login class, and updates the password database with the functions of the base system ([S-SRC-PASSWD], [S-MAN-READPASSPHRASE]). VT-012 shows this use: `passwd(1)` reads the new password twice from its standard input, writes the lock file of the password database, and has `pwd_mkdb(8)` write the databases ([S-MAN-PW-LOCK]). It ends with status 0 also when it changed nothing, so the result of the operation is the read-back, a BSD Authentication check with the new password (record of VT-012, section 6.4).

**Package names.** A package name is passed to `pkg_add(1)` or `pkg_delete(1)` as one argument of an argument vector, after the syntax check and the comparison with the repository listing or the package database. The repository from which a name is requested follows from the name and is not a parameter (ADR-0005). VT-009 observed the mechanics. The order of the path does not protect an installed official package against a dependency (KOS-ARC-06, section 6.3).

**Interface names, account names, and time zones.** Each value is compared with the corresponding list of the running system (interfaces, account database, time zone directory) after its syntax check. A value that is not in the list is refused.

## 5. Privileged Helper design

### 5.1 Processes

The helper is one system service with two process roles. Its service script is `kulea_helperd` ([KOS-ARC-07](../architecture/network-services.md), section 2.3). The service account `_kuleahelper` and its group have the identifier 60100, which the packaging rules allocate from the block of the project and which stays subject to the decision on that block (ADR-0021, section 6, rule 7).

| Process | Number | Identity | Task |
|---|---|---|---|
| Executor | One | Root | Owns the listening socket. Accepts connections and takes the peer credentials. Decides eligibility, class, authentication, and limits. Validates parameters against the state of the system. Starts the tools of the base system. Reads back state. Writes log records. |
| Request parser | One for each accepted connection | The service account `_kuleahelper`, which has no password, no shell, and no files | Reads the octets that the client sends, checks them against the request grammar, and passes each well-formed request to the executor as a typed message of fixed layout. Passes the responses of the executor to the client. |

```text
 session component --(local socket)--> request parser --(typed messages)--> executor --> tools of the base system
   session user                         _kuleahelper                          root
```

1. The executor starts a request parser by creating a new process that executes the program file of the helper again. The parser therefore shares no memory contents with the executor.
2. One parser serves one connection and ends with it. Input from one client is never processed in a process that also handles the data of another connection.
3. A parser holds two descriptors: the connection to the client and a channel to the executor. It has no access to the filesystem, to the network, or to other processes (section 5.6).
4. The executor never reads octets from a client. It reads only typed messages from parsers, and it checks each message again: the operation identifier, the field types, the lengths, and every rule of section 4.3 that depends on the state of the system.
5. The executor takes the identity of the client from the kernel and never from a message (section 5.3).

A defect in the request parser that a client can trigger yields the abilities of the parser process: it can send well-formed requests in the name of its own connection and observe the secrets of its own connection. It does not yield root privilege, and it does not reach another connection.

**Release descriptor.** The release descriptor is the only content from the network that code of the project reads ([KOS-ARC-06](../architecture/packages-updates.md), section 7). It is handled under the same rule as client input. During OP-01 the executor starts a descriptor process in the way it starts a request parser. That process runs as `_kuleahelper`, retrieves the signed file with `ftp(1)`, verifies it with `signify(1)` and the explicitly named key of the installed series, parses the verified content with the descriptor parser of the core library, and passes the result to the executor as a typed message of fixed layout. The executor applies the acceptance rules of KOS-ARC-06, section 7.3, to the typed values and stores the accepted descriptor. No process that holds root privilege opens the network connection or reads the octets of the file. VT-012 ran the descriptor process in its prototype: a file signed with the named key was accepted, and a file signed with another key and a signed file whose text was changed were not (record of VT-012, section 6.7).

Every process of the helper other than the executor is started by executing the program file of the helper again, and gives up root privilege before it reads any data.

### 5.2 Socket

| Property | Value |
|---|---|
| Type | Local stream socket (`unix(4)`) |
| Path | `/var/run/kulea/helper.sock` |
| Directory | `/var/run/kulea`, owner root, group `wheel`, mode 0755, created by the executor at start. `rc(8)` empties `/var/run` at startup ([S-SRC-RC]). |
| Mode of the socket | 0666. The decision whether a peer is served is made from the peer credentials, not from file permissions. |
| Simultaneous connections | At most 4. Further connections are closed immediately. |
| Idle time | A connection without a pending operation is closed after 30 seconds. An authentication step is abandoned after 120 seconds. |

The helper opens no network socket. It is reachable only by processes of the same computer.

### 5.3 Peer credentials and eligibility

1. For each accepted connection the executor obtains the user ID of the peer with `getpeereid(3)` ([S-MAN-GETPEEREID]).
2. The executor compares the user ID with the user ID of the local session user (section 6). If they differ, or if there is no local session user, the executor closes the connection. No parser is started and no octet is read.
3. For a class B or class C request the executor additionally reads the group database and requires that the account is a member of `wheel`.

### 5.4 Request grammar principles

The request grammar is published with the helper (NFR-SEC-012) and follows the principles below. The prototype of VT-012 used a binary encoding for four operations: a length, a kind, and fields of tag, length, and value in a fixed order (`validation/vt-012/grammar.md`). It met the principles and is an input for the encoding of the helper. It is not that encoding.

1. **One request, one response.** A connection carries a strict alternation of requests and responses. The first exchange states the protocol version. A version other than that of the helper is refused.
2. **Bounded size.** A message is at most 4096 octets long. Every field has a fixed maximum length. The parser allocates no memory in proportion to a length that it has not yet checked.
3. **Closed vocabulary.** An operation is named by its catalog identifier. Each operation has a fixed list of fields, and each field has one type from a small set: enumeration, bounded unsigned integer, identifier with a stated character set, hexadecimal string of stated length, numeric network address, and secret. A message with an unknown operation, an unknown field, a missing field, or a repeated field is refused.
4. **One encoding.** Each request has exactly one valid encoding. The parser accepts a message only if encoding the parsed request again yields the same octets. This property is the subject of the randomized tests and of the bounded verification of the parser (NFR-SEC-012, [KOS-SEC-04](formal-methods.md)).
5. **No interpretation.** No field is a file path, a command, a command option, a format string, or a location on the network. The helper passes no part of a request to a command interpreter. A value that becomes an argument of a tool is passed as one element of an argument vector.
6. **Secrets are typed.** A secret field is never logged, never returned in a response, and overwritten in memory after use (section 5.7).
7. **Closed responses.** A response carries a result code from the list of section 5.9 and the state read back. Text that originates from a tool is passed as a length-limited diagnostic field from which control characters are removed. The components display it as plain text.
8. **Fail closed.** After the first message that violates the grammar, the parser reports the violation to the executor and the connection is closed.

### 5.5 Authentication

1. A class B or class C request is sent without a password. If authentication is needed, the executor keeps the request pending and answers `authentication-required`.
2. The requesting component displays the authentication dialog, which names the operation and its effect, and sends the password in an authentication message on the same connection. The dialog is part of the component, runs as the session user, and follows the accessibility and localization requirements ([KOS-REQ-04](../requirements/accessibility-localization.md)). The helper displays nothing.
3. The executor verifies the password of the requesting account with `auth_userokay(3)` in its non-interactive mode. BSD Authentication is the authentication framework of the baseline release, which contains no PAM ([S-MAN-BSDAUTH], [S-SRC-TREE]). The verification is performed by the authentication program of the base system, which only root and members of the group `auth` can execute ([S-SRC-LIBEXEC-LOGIN], [S-SRC-MTREE]).
4. On success the pending request, and only that request, is performed. For class B the authorization period of section 4.1 starts.
5. On failure the executor answers `authentication-failed` and keeps the request pending for at most two further attempts. After 5 consecutive failures for one account, the executor refuses authentication for that account for 5 minutes. The account itself is not locked, so that this limit cannot be used to prevent sign-in.
6. The non-interactive mode of `auth_userokay(3)` does not work with challenge-response styles ([S-MAN-BSDAUTH]). An account whose login class requires such a style cannot authorize operations through the helper in the first general release. Its holder uses `doas(1)` in a terminal.

VT-012 shows the use of BSD Authentication from a daemon without a terminal. The library runs the authentication program of the login class. For a class with another style it runs that program and returns false, which the helper cannot tell from a wrong password (record of VT-012, section 6.2).

### 5.6 Self-restriction

| Process | `pledge(2)` | `unveil(2)` and other restrictions |
|---|---|---|
| Request parser | `stdio` | The parser changes its root directory to `/var/empty` and its identity to `_kuleahelper` before it pledges and before it reads from the client. With the promise `stdio` it cannot open files, create sockets, or create processes ([S-MAN-PLEDGE]). |
| Descriptor process | `stdio` while it parses. Before that, the promises needed to run `ftp(1)` and `signify(1)`. | The process changes its identity to `_kuleahelper` before it starts either program. Its view of the filesystem is limited to the two programs, the public key file, and a private directory for the retrieved file. |
| Executor | File access, process creation and execution, local sockets, and account database lookups. The initial set is `stdio rpath wpath cpath fattr proc exec getpw unix`. | Execute permission for its own program file, for the tools named in section 4.3, and for the authentication programs. Read permission for the account, login class, and time zone data. Write permission for `/etc`, because the configuration files of the catalog are replaced atomically in that directory, for `/var/run/kulea`, and for the state directory of the helper ([KOS-ARC-08](../architecture/configuration.md), section 3). |

1. The executor holds none of the promises `inet`, `dns`, `mcast`, `bpf`, `pf`, `route`, `wroute`, `settime`, `audio`, `video`, `tty`, `dpath`, `prot_exec`, `sendfd`, and `recvfd`. The code of the helper cannot open a network connection. Network access happens only inside the tools of the base system that it starts.
2. VT-012 recorded the promise and path sets that the prototype needs for its four operations: the initial set of promises is sufficient, and none of its promises is unused (record of VT-012, section 6.3). The sets of the other operations are recorded with the implementation. The recorded sets are part of the specification of the helper, and a difference between the recorded sets and the source code is a defect (NFR-SEC-006).
3. A tool that the executor starts runs as root without the restrictions of the executor. `pledge(2)` promises do not pass to an executed program unless execution promises are set, and the unveiled view is discarded at execution in the same case ([S-MAN-PLEDGE], [S-SRC-KERN-EXEC]). The tools of the base system are not written to run under promises imposed by a caller. The restrictions of the executor therefore limit what a defect in the code of the helper can reach directly. They do not limit what the executor can do through the tools, and a compromised executor has the authority of root.
4. Several tools of the catalog are shell scripts of the base system, among them `syspatch(8)`, `fw_update(8)`, `sysupgrade(8)`, and `netstart(8)`. The shell is therefore among the programs that the executor may execute. The helper starts these scripts with fixed argument vectors and never starts the shell with text from a request (NFR-SEC-012).

### 5.7 Secrets in the helper

1. A secret enters the helper only in a secret field of a request or of an authentication message.
2. A secret is held in a buffer that is overwritten when the operation ends, in the parser and in the executor.
3. A secret leaves the helper only to the destination that [KOS-SEC-02](security-architecture.md), section 6, lists for it, and only through the standard input of a tool or through a library call. It is never written to an argument list, an environment, a log, or a file other than that destination.
4. Core dumps of the helper processes are disabled. VT-012 found no core file after the kernel had ended a process of either role, with the limit of the core file size at zero and with `kern.nosuidcoredump=1`; it does not show which of the two prevented the file. After a panic the hook of the prototype ends the process by `exit`, which writes no core file in any case (record of VT-012, section 6.2).
5. The buffers of secrets are not locked in memory. `mlock(2)` ends a process that has called `pledge(2)`, in the parser and in the executor (record of VT-012, section 6.3; record of VT-017, section 4.15). Whether the buffers are locked before a process restricts itself was not tried and is an open question for gate G1.

### 5.8 Log records

The executor records every request that reaches it, whether it is performed, refused, or failed (FR-SEC-008): one record when it accepts the request and one with the result (condition 1 below). Records are written with `syslog(3)` under the program name `kulea-helperd` and the facility `authpriv`, which `doas(1)` also uses. The default configuration of the baseline release writes this facility to `/var/log/secure`, which only root can read ([S-SRC-DOAS], [S-SRC-SYSLOG-CONF]).

Each record contains: the operation identifier, the user ID and the account name of the requester, the class, the kind of authorization (`none`, `password`, or `period`), the result code, and the logged parameters of section 4.3. Failed authentication attempts and refused connections from accounts other than the local session user are recorded with a higher priority than performed operations.

VT-012 found three conditions for these records (record of VT-012, sections 6.1, 6.2, and 6.5):

1. A record that is written when a request ends is lost when the helper ends during the request. The executor therefore writes a record when it accepts a request, before it waits for an authentication or acts, and another record with the result.
2. `syslogd(8)` writes equal records that follow each other once, with a count. Each record therefore carries a sequence number.
3. A process that the kernel ends writes nothing. The executor therefore records the abnormal end of a request parser.

The helper keeps three further records in its state directory. None of them contains a secret.

| Record | Content | Readable by |
|---|---|---|
| Update history | One entry for each run of OP-10, OP-11, OP-12, OP-37, and OP-38 (KOS-ARC-06, section 10.3). | Every local account, as the package database is. |
| Journal | The operation in progress that changes the base system or the package database (KOS-ARC-06, section 10.1). | Root |
| Tool output | The output of the tools of the last operations, bounded in size, for diagnosis. The output of a tool that received a secret is not kept. | Root and the group `wheel` |

### 5.9 Results and failure behavior

| Result code | Meaning |
|---|---|
| `ok` | The operation was performed and the state read back equals the requested state. |
| `authentication-required` | The request is pending until the requester authenticates. |
| `authentication-failed` | The password was not accepted, or the limit of section 5.5 applies. |
| `refused-not-administrator` | The operation is of class B or C and the requester is not an administrator. |
| `refused-invalid` | A parameter failed validation. The response names the parameter. |
| `refused-precondition` | A rule of the operation forbids it in the current state, for example the removal of the last administrator. |
| `refused-limit` | A limit of section 4.2 applies. The response states when the next request is accepted. |
| `refused-busy` | Another operation is running. |
| `failed` | A tool reported an error. The response carries its exit status and the state read back. |
| `failed-verification` | The tool reported success and the state read back differs from the requested state. |

1. **One operation at a time.** The executor performs one operation at a time. A request that arrives while an operation runs is refused with `refused-busy`, except OP-07, which is answered. OP-05 is therefore not performed while an update or a package operation runs.
2. **Validation before action.** Every check of sections 4 and 5 precedes the first action that changes the system. A request that fails a check changes nothing.
3. **Atomic configuration changes.** A configuration file is replaced by writing a new file in the same directory and renaming it. Where a tool of the base system can check the new content, the check precedes the replacement. If applying the new file fails, the previous file is restored and applied again (NFR-REL-002, WF-10).
4. **Success only after read-back.** The executor reports `ok` only when the state read back equals the requested state (NFR-REL-006). For OP-05 the state read back is the exit status of the tool. `ok` then says that the request was passed on, not that the computer slept: VT-012 and VT-013 observed a suspend that the kernel did not carry out and that returned no error. A component does not tell the user more than that.
5. **Interrupted operations.** An operation continues to a defined end state when the client disconnects. The update, upgrade, and package operations are never terminated by the helper while a tool is changing the system. Their interruption behavior is specified by the workflows WF-04 to WF-06 ([KOS-SEC-04](formal-methods.md), section 6).
6. **Internal errors.** If the executor detects an inconsistency in its own state or in a message from a parser, it refuses the request and closes the connection. It never continues with an unchecked value.
7. **Absence of the helper.** When the helper is not running, the components show the state of the system read-only and state that administrative changes are unavailable. The system starts and operates without the helper, and the tools of the base system remain usable (AR-8, NFR-REL-003).
8. **Start.** At start the executor removes a socket left from an earlier run, holds no authorization period, reads the session record anew, and examines its journal for an interrupted operation (KOS-ARC-06, section 10.1).

The authorization protocol of this section is the workflow WF-08. Its state machine, its invariants, and its verification are specified in KOS-SEC-04. The request parser and the parameter validators are verified at assurance level AL4, the helper as a whole at AL3 ([KOS-ARC-01](../architecture/system.md), section 6).

## 6. Determination of the local session user

### 6.1 Definition

The local session user is the account whose graphical session is running on the display that the display manager operates on the console of the computer. There is at most one local session user at a time. A sign-in at a text console and a remote login session do not make an account the local session user.

### 6.2 Mechanism

The local session user is determined from a session record that programs run by the display manager, as root, write and remove.

1. **Points of control.** The display manager of the Xfce profile is `xenodm(1)` (ADR-0011). After a successful authentication `xenodm(1)` runs a startup program as root, passes it the account name and the display name in its environment, and waits for it to end before it starts the session. After the session has ended it runs a reset program as root. Before it offers the sign-in window it runs a setup program as root ([S-MAN-XENODM]).
2. **Session record.** The record is the file `/var/run/kulea/session`, owner root, mode 0644, in the directory of section 5.2. It contains the numeric user ID of the account, the display name, and the time of the sign-in. It is written by atomic replacement.
3. **Writing.** A program of the project, run as the startup program of the console display, writes the record and then executes the startup program that the default configuration of the baseline release names for that display ([S-XENOCARA-XENODM]). The program of the base system runs unchanged and with the same environment.
4. **Removal.** A program of the project, run as the reset program of the console display, removes the record and then executes the reset program of the base system in the same way. The setup program of the display manager configuration also removes the record. No record exists while the sign-in window is displayed, including after a session that ended without the reset program.
5. **Restart.** `rc(8)` empties `/var/run` at startup ([S-SRC-RC]). A record does not survive a restart or a loss of power.
6. **Use.** The executor reads the session record when a connection is accepted and again for every request that it receives on that connection, so that a connection which stays open does not outlast the session (workflow WF-08, invariant I1, in [KOS-SEC-04](formal-methods.md), section 6.9). The peer is the local session user if a record exists and its user ID equals the user ID of the peer. The class B authorization period is bound to the sign-in time of the record. A new record ends it.
7. **Failure.** The two programs take no input other than the environment that `xenodm(1)` provides. A failure to write the record does not prevent the session. The program continues with the program of the base system, and the session starts without a record. The helper then serves nobody, and the components show the state of the system read-only (section 5.9).
8. **Single source.** The record is the only statement of the console session in the distribution layer. A program of the project that needs the console session, such as the hook scripts that lock the session before suspend ([KOS-ARC-04](../architecture/desktop.md), section 5.2), reads the record and does not determine the session by other means.

The mechanism requires that the display manager configuration of the project (KOS-ARC-04, section 4.2) names the two programs in the startup and reset entries of the console display, and that its setup program removes the record. Automatic sign-in (OP-32) starts the session through the same sequence. VT-012 shows this, with one difference: the setup program does not run when the account is signed in automatically.

A desktop profile with another display manager provides the same session record through programs that its display manager runs as root. This is a condition for offering such a profile ([KOS-ARC-01](../architecture/system.md), section 8).

**Video devices.** ADR-0016, section 6, rule 6, gives the local session user access to the video devices while video recording is turned on, and gives it to no other account. VT-039 found that on OpenBSD 8.0 only root can open the device nodes (record of VT-039, section 6.4). The startup program therefore gives the device nodes to the account of the session when `kern.video.record` has the value 1, the reset program and the setup program return them to root, and OP-35 and OP-21 with the device class `video` change the ownership for the running session, in the way the scripts of the base system treat the console and the graphics devices ([S-XENOCARA-XENODM]). Items 3 and 4 of this section and the rows of OP-21 and OP-35 in section 4.3 are extended accordingly before gate G1. Until then FR-SEC-004 is not shown to be met for cameras.

### 6.3 Limits

1. **The principal is the account.** The peer credentials identify an account, not a process and not a session. A process of the same account that runs outside the graphical session, for example in a remote login session after remote login has been turned on, is served like the session itself. Refusing it by its terminal or its process ancestry would not be a boundary, because a process can detach from both. The requirement that a request from a session other than the console session is refused (FR-NET-009) is met for every other account and for every time at which the account holds no console session.
2. **Locked sessions.** The helper has no trustworthy knowledge of the lock state. The account remains the local session user while its session is locked.
3. **Abnormal termination of the display manager.** If `xenodm(1)` itself ends without running the reset program, the X server and the session go on, and the record remains until the session is signed out or the computer is restarted. During that time the recorded account keeps its eligibility. The effect is limited to class A operations and to operations that the same account can authorize with its own password. VT-012 observed that the display manager cannot be started again while the X server of the ended one runs, and that no sign-in window appears after the sign-out. What ends the remaining server is an open question for gate G1.
4. **Text console and remote sessions.** An account that is signed in only at a text console or through remote login is not the local session user and is not served. An administrator in such a session uses `doas(1)` and the tools of the base system.

### 6.4 Mechanisms not used

| Mechanism | Reason |
|---|---|
| Login records of `utmp(5)` | The file is writable by the group `utmp` and is therefore not under the sole control of root ([S-SRC-RC]). The scripts of the display manager register the session with the option that writes no `utmp(5)` entry ([S-XENOCARA-XENODM]). |
| Ownership of the console device | The scripts of the display manager in the development tree after the baseline release contain no command that changes the ownership of a device ([S-XENOCARA-XENODM]). A determination based on device ownership would not carry over to the next baseline release. |
| Process ancestry of the peer | A session program that detaches from its parent loses the ancestry, and the process layout of the display manager is not a documented interface. |
| Session tracking by ConsoleKit2 | It requires the system message bus and a session started through its launcher ([S-PORTS-SESSION]). It is considered only if variant B of the session power design is chosen at gate G1. VT-013 shows that ConsoleKit2 holds no session for a session started without its launcher. |

The development tree after the baseline release contains a login context flag by which the display manager gives the processes of its session an additional group, `wscons` ([S-SRC-LOGIN-CAP], [S-XENOCARA-XENODM]). A group of this kind is a property of the session and not only of the account, and access to a socket can be restricted to it by file permissions. It is not part of the baseline release. Its use for this determination, which would remove limit 1 of section 6.3, is examined when the next baseline release is adopted ([KOS-ARC-02](../architecture/openbsd-integration.md), section 8).

VT-012 showed the mechanism of section 6.2 on the baseline release (record of VT-012, sections 6.2 and 6.6): the environment that the programs receive, the order of their execution, their execution with automatic sign-in, the behavior at abnormal termination, and the result of `getpeereid(3)` for session processes.

## 7. Privileges in the installation environment

The installation environment is the system that the amd64 media start by default and that hosts the graphical Installer ([KOS-ARC-05](../architecture/install-boot-storage.md), section 2.2, ADR-0012). It has no stored state and no user accounts of the installed system. The same media carry the installer environment of the baseline release as a separate system. The privilege structure is as follows.

| Element | Identity | Task |
|---|---|---|
| Installer (KC-01) | An unprivileged account that exists only in the installation environment | Presents the graphical workflow, collects the choices, and builds the installation plan. |
| Installation back end (KC-02) | Root | Validates the plan, obtains the recorded confirmation, prepares the disk, runs the unmodified installation script of the baseline release with a response file, and reports the result. |
| Installer environment of the baseline release | Root | A separate system, started from the media by the documented boot selection. It runs the unmodified installation script for the standard installer path (FR-INS-020) and provides the recovery functions, including a shell (FR-BKP-008, KOS-ARC-05, sections 7.5 and 10). |

1. **One channel.** The Installer and the back end are connected by one local channel. The Installer sends three kinds of message: queries that read and never write, the installation plan, and the request to stop a stalled run (KOS-ARC-05, section 3.1). The plan is the only message that leads to a change of a disk (TB-6). The back end accepts one plan, in a grammar that follows the principles of section 5.4, and no message that names a command.
2. **Separation of parsing.** The back end reads the plan in a process that has given up root privilege and holds only the promise `stdio`, in the same arrangement as the request parser of the helper. The root process receives the plan as a typed message.
3. **Validation against the machine.** The back end compares the target disk named in the plan with the disks it finds itself, by device name, size, and identifier. It changes nothing on any disk before the plan carries the confirmation of data destruction (FR-INS-005, FR-INS-006, DA-01). The choice to install without disk encryption is part of the plan and is confirmed separately (DA-02).
4. **Untrusted data.** Data read from existing disks is untrusted in the installation environment as on the installed system. It is displayed by the Installer and reaches the back end only as validated fields of the plan.
5. **Secrets.** The disk passphrase and the account password are held in memory only (FR-INS-018). The response file is written to memory-backed storage, because the unattended mode of the installation script reads the disk passphrase from it as plain text and passes it to `bioctl(8)` on standard input ([S-SRC-INSTALL-SUB], PC-8). The account password is written to the response file as a password hash, which the installation script accepts in place of a password, and the entry for the root password is the value that disables password sign-in ([S-SRC-INSTALL-SUB], [S-MAN-AUTOINSTALL]). The plain account password is therefore not contained in the response file.
6. **No authentication.** The installation environment authenticates nobody. Whoever starts a computer from the installation media has full control of that computer. The separation between the Installer and the back end limits the consequences of a defect in the graphical program. It is not a protection against the person at the keyboard.
7. **Network.** No network interface is configured in the installation environment, and it runs no network service (KOS-ARC-05, section 2.2). On the standard installer path, the installer of the baseline release configures a network when the user chooses so.

VT-001 examined the feasibility of this structure for the back end and the installation script. The script did not complete with its file tree unchanged. It completed with one program of the tree replaced, through which the back end makes device nodes on request (KOS-ARC-05, section 3.4, item 10). That is a way from the changed root to the root process of the back end which the structure above does not have, and whether the design takes it over is matter 15 of [KOS-PMG-02](../project/decisions.md), section 7. The installation environment is the subject of VT-002.

## 8. What never runs as root

The following rules hold for the installed system. They are verified by inspection of the packages and of the process table during the acceptance tests (NFR-SEC-005).

1. **No graphical program of the project.** No process of a kulea OS component that holds a connection to the display server runs as root. This includes every graphical component of the project, the toolkit, and the authentication dialog (AR-4). The display manager of the base system is outside this rule: `xenodm(1)` presents the sign-in widget from a process that runs as root, and it runs the setup script of the profile as root before the widget is shown ([S-XENOCARA-XENODM], [S-MAN-XENODM]). The setup script starts programs of the base system that set the background and the keyboard layout, and it starts no window ([KOS-ARC-04](../architecture/desktop.md), section 4.2).
2. **No parsing of client input.** Octets from a client of the helper are parsed only by the request parser, which runs as `_kuleahelper`.
3. **No network code of the project.** No code of the project opens a network connection as root. Downloads for updates are performed by `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, `fw_update(8)`, and `sysupgrade(8)`, which use unprivileged accounts for retrieval where the baseline release provides them ([KOS-ARC-06](../architecture/packages-updates.md), section 3.1). The release descriptor is retrieved by `ftp(1)` under the account `_kuleahelper` (section 5.1).
4. **No verification code of the project.** Signatures are verified by `signify(1)`, run by the tools of the base system and, for the release descriptor, by the descriptor process. The helper parses no package, no patch, no file set, and no firmware file. The release descriptor is parsed by a process without root privilege.
5. **No desktop software.** The desktop environment, its session services, the Session Agent, and all applications run as the session user.
6. **No backup engine.** Backup runs as the session user and reads only what that account can read (ADR-0029).
7. **No report generation.** The Hardware Report runs as the invoking user. The one item that needs privilege, the state of disk encryption, is obtained through OP-07 (KOS-ARC-08, section 7.2), or by an administrator who runs the command-line form with `doas(1)` at a text console (FR-TRB-004).
8. **No program with elevated file mode.** The project installs no set-user-ID and no set-group-ID file. The files of this kind on an installed system belong to the base system and to official packages (section 2.3).

Code of the project runs as root only in the following places:

- the executor of the Privileged Helper;
- the installation back end and the site script of the installation (section 7);
- the scripts of the default configuration package (KC-12): the apply script, the first-start script, and the completion script of a release upgrade ([KOS-ARC-08](../architecture/configuration.md), section 6, and KOS-ARC-06, section 5.4), and the commands that kulea packages run when they are updated or removed;
- the programs that the display manager runs as root: the setup script and the two session record programs of section 6.2;
- the hook scripts that `apmd(8)` runs before suspend and after resume (DEV-06, KOS-ARC-04, section 5.2);
- the hook scripts that `hotplugd(8)` runs, if ADR-0031 leads to mounting through the helper (DEV-07). With the packaged automounter, these scripts are files of an official package.

The scripts of the default configuration package, the commands of the packages, and the display manager programs take no input from users or from the network. The hook scripts of `apmd(8)` read the session record, which only root writes.

<!-- source-links -->
[S-MAN-APMD]: ../reference/sources.md#s-man-apmd
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-BSDAUTH]: ../reference/sources.md#s-man-bsdauth
[S-MAN-DOAS]: ../reference/sources.md#s-man-doas
[S-MAN-GETPEEREID]: ../reference/sources.md#s-man-getpeereid
[S-MAN-HOSTNAME-IF]: ../reference/sources.md#s-man-hostname-if
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-INIT]: ../reference/sources.md#s-man-init
[S-MAN-INSTALLURL]: ../reference/sources.md#s-man-installurl
[S-MAN-LOGIN-CONF]: ../reference/sources.md#s-man-login-conf
[S-MAN-PKG-CHECK]: ../reference/sources.md#s-man-pkg-check
[S-MAN-PLEDGE]: ../reference/sources.md#s-man-pledge
[S-MAN-PW-LOCK]: ../reference/sources.md#s-man-pw-lock
[S-MAN-RCCTL]: ../reference/sources.md#s-man-rcctl
[S-MAN-READPASSPHRASE]: ../reference/sources.md#s-man-readpassphrase
[S-MAN-SHUTDOWN]: ../reference/sources.md#s-man-shutdown
[S-MAN-SOFTRAID]: ../reference/sources.md#s-man-softraid
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-UNVEIL]: ../reference/sources.md#s-man-unveil
[S-MAN-USERADD]: ../reference/sources.md#s-man-useradd
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-POLKIT-DOCS]: ../reference/sources.md#s-polkit-docs
[S-PORTS-SESSION]: ../reference/sources.md#s-ports-session
[S-SRC-APMD]: ../reference/sources.md#s-src-apmd
[S-SRC-BIOCTL]: ../reference/sources.md#s-src-bioctl
[S-SRC-DOAS]: ../reference/sources.md#s-src-doas
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERN-EXEC]: ../reference/sources.md#s-src-kern-exec
[S-SRC-KERN-SYSCTL]: ../reference/sources.md#s-src-kern-sysctl
[S-SRC-LIBEXEC-LOGIN]: ../reference/sources.md#s-src-libexec-login
[S-SRC-LOGIN-CAP]: ../reference/sources.md#s-src-login-cap
[S-SRC-LOGIN-CONF]: ../reference/sources.md#s-src-login-conf
[S-SRC-MAKEDEV]: ../reference/sources.md#s-src-makedev
[S-SRC-MTREE]: ../reference/sources.md#s-src-mtree
[S-SRC-NET80211]: ../reference/sources.md#s-src-net80211
[S-SRC-NETSTART]: ../reference/sources.md#s-src-netstart
[S-SRC-PASSWD]: ../reference/sources.md#s-src-passwd
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-SYSLOG-CONF]: ../reference/sources.md#s-src-syslog-conf
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
[S-X11-PROTOCOL]: ../reference/sources.md#s-x11-protocol
[S-X11-SECURITY-EXT]: ../reference/sources.md#s-x11-security-ext
[S-XENOCARA-XENODM]: ../reference/sources.md#s-xenocara-xenodm
