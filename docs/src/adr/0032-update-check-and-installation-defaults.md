# ADR-0032: Update check and installation defaults

| Field | Value |
|---|---|
| Decision ID | ADR-0032 |
| Title | Update check and installation defaults |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Policy |
| Decision gate | G1 |
| Result of VT-007 | 2026-12-24, on OpenBSD 8.0 in guests of the test rig, first part (record of VT-007). Section 8, item 1: established for the four tools of OpenBSD; the kulea packages and the release descriptor do not exist yet. The check commands are `syspatch -c`, `dbupdate -n`, `pkg_add -u -s -I -x`, and `fw_update -n`. The result of each is in its output and not in its exit status. One complete check received 6.6 to 6.8 million bytes in 3.0 to 3.1 seconds with no update available, and 24.3 to 25.3 million bytes in 6.4 to 6.6 seconds with updates available, in a guest with 237 installed packages and from a copy of the sources; the step of `dbupdate(8)` was measured apart. At every check the requests name installed packages to the mirror, also when nothing is to update. `dbupdate -n` creates a directory. Item 2: the figures are part of the evidence for gate G1. Item 8, 2026-12-27, second part: established for the package steps and the firmware step. A loss of power while packages are replaced, or within a second after the tool has ended, left states that neither a new run nor the repair restored, and in the first case a system that did not start without a person; after `sync(8)` the update was kept (KOS-ARC-06, section 10.5). The rows of VT-007 on a loss of power during `syspatch(8)` are run; their results are withheld for now ([KOS-OPS-05](../operations/maintenance-support.md), section 5.6). |

## 1. Context

A security fix protects a system only after someone has installed it. This decision fixes what an installed kulea OS system does by itself: how often it looks for updates, who is told about them, and whether anything is installed without a person. The mechanisms are specified in [KOS-ARC-06](../architecture/packages-updates.md), section 4. This record decides the defaults.

The following facts bear on the choice.

1. For OpenBSD 8.0, 31 errata were published between 2026-10-20 and 2026-12-03, and on 2026-12-04 the directory of updated packages for amd64 held 386 packages ([S-OB-80-ERRATA], [S-MIR-STABLE-80]).
2. `syspatch(8)` has a mode that lists the patches that are not installed, and its manual describes the mode as suitable for `cron(8)`. `dbupdate(8)` is written to be run regularly from `cron(8)`, and no scheduled job of the base system in the examined tree runs it ([S-MAN-SYSPATCH], [S-MAN-DBUPDATE], [S-SRC-DBUPDATE]).
3. The check modes of `syspatch(8)` and `fw_update(8)` require root ([S-SRC-SYSPATCH], [S-SRC-FW-UPDATE]). The check is therefore an operation of the Privileged Helper: OP-01, a class A operation that changes nothing on the system ([KOS-SEC-03](../security/privilege-trust.md), section 4.3).
4. Installing updates is operation OP-10, a class B operation that an administrator authorizes with their own password. In the operation catalog, every change to the system is authorized by a person at the time of the change (KOS-SEC-03, section 4).
5. An update run can leave work for a person. A base patch that replaces the kernel takes effect after a restart. A running application that was updated is to be restarted. Package operations are not transactional, and an interrupted one is repaired by an operation that an administrator authorizes (KOS-ARC-06, sections 4.5, 10, and 11).
6. A check opens connections to the mirror of `/etc/installurl`, to two further hosts of OpenBSD, and to the kulea package repository. The requirements describe it as the only unsolicited network activity of the product (FR-UPD-002, KOS-ARC-06, section 4.3).
7. The project's initial drafts propose weekly background checks with a notification in the panel, after which the user starts the update tool.
8. FR-UPD-019 lists the automatic installation of routine updates as an optional function of priority P3, without a schedule.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-UPD-002 | The installed system checks once per day when a network is available, notifies the signed-in administrator, and lets the scheduled check be disabled in Settings. |
| FR-UPD-001, FR-FBS-004 | One check covers every update source. The Setup Assistant checks at first sign-in. |
| FR-UPD-005, FR-UPD-006 | Installation requires the authentication of an administrator. The result names the required restart and the applications to restart. |
| FR-UPD-019 | Automatic installation is optional and unscheduled. |
| FR-SEC-001, FR-SEC-007 | The security overview shows the state of updates. Disabling the scheduled check shows an effect statement and requires confirmation. |
| NFR-PRV-001, NFR-PRV-002, NFR-PRV-005 | No usage data is transmitted. Every connection that the system opens without a user action is documented with its control. No identifier of the installation or of the user is created or transmitted. |
| DP-4, DP-5, DP-6, DP-8, DP-12 | One workflow, safe defaults, least privilege, recoverable failure, and privacy by default. |
| RC-5 | The project operates no infrastructure that receives data from installed systems. |

## 3. Alternatives considered

**A. Daily check with notification, installation on approval.** While a user is signed in and a network is available, a check runs once per day. An administrator is notified and installs the updates in the Update Manager after authentication. The check is on by default and has one switch in Settings.

**B. Weekly check with notification, installation on approval.** As alternative A, with an interval of seven days. This is the proposal of the initial drafts.

**C. No scheduled check.** The system looks for updates only when a user starts a check in the Update Manager.

**D. Daily check with automatic installation.** Routine updates are installed without a person, as the default or as an option of the first general release.

**E. Daily check by a system job.** A scheduled job of root, or a timer inside the Privileged Helper, performs the check whether or not a user is signed in. Notification and installation are as in alternative A.

## 4. Technical and security evaluation

| Criterion | A | B | C | D | E |
|---|---|---|---|---|---|
| Longest time from the availability of a fix on the mirror to the notice in the session of an administrator who is signed in | 24 hours and the duration of one check | 7 days and the duration of one check | Unbounded | 24 hours and the duration of one check | 24 hours |
| Installation of the fix | When an administrator approves | When an administrator approves | When an administrator approves | At the next run. A kernel patch still waits for a restart, and a running application for its restart. | When an administrator approves |
| Change to the system without a person | None | None | None | Yes. The catalog has no such operation. | None |
| Network activity that the system starts by itself | One check per day while a session exists | One check per week while a session exists | None | One check per day, and the downloads of the updates | One check per day, also while nobody is signed in |
| Failure of an installation | Reported to the administrator who started it | The same | The same | Occurs with nobody present. A repair waits for an administrator. | As alternative A |
| Additional mechanisms | None beyond OP-01 and the Session Agent | None | None | A standing authorization, conditions for an unattended run, and unattended failure handling | An entry in the crontab of root, which the baseline release installs ([S-SRC-ETC]), or a helper that acts without a request |
| Requests to the mirror and to the kulea package repository | One sequence per day and system | One seventh of alternative A | Only on request | As alternative A, and the downloads | As alternative A, and also from systems without a session |

**Interval.** With the publication rate of fact 1, a weekly check leaves a system up to seven days without notice of a published fix. A daily check bounds this period at 24 hours. The cost is seven times the number of requests to the mirror and to the repository, and a daily observation of the system by those servers. The amount of data of one check is measured in VT-007. FR-UPD-002 requires the daily interval.

**No scheduled check.** Alternative C transmits the least. A person who does not look for updates then receives none, which contradicts FR-UPD-002. The switch of alternative A gives the same behavior to an administrator who chooses it.

**Automatic installation.** Alternative D removes the dependence on an administrator who responds to a notification. This benefit is real for the intended users. It has four costs that the first general release does not carry.

1. Every change in the operation catalog is authorized by an administrator at the time of the change (fact 4). An unattended installation needs a stored authorization, a further operation or class of the Privileged Helper, and a setting that only a class C operation turns on.
2. An unattended run replaces the files of applications that are running in a session. The result names the applications to restart (FR-UPD-006), and nobody is present to act on it.
3. A kernel patch takes effect only after a restart (fact 5). An unattended restart of a desktop computer ends the work of the person who uses it. Automatic installation therefore shortens the delay for packages and for patches of programs, and not for the kernel.
4. An interruption by a shutdown, a closed lid, or a loss of power leaves a package operation that an administrator has to repair (fact 5). The behavior of the manual workflow under interruption is established first, by the proposed extension of VT-007 and by VT-006.

**System job.** Alternative E differs from alternative A only on a system on which nobody is signed in, and on such a system there is nobody to notify. Under alternative A the Session Agent requests a check at the start of a session when the last completed check is older than 24 hours, so the notice follows the sign-in after the duration of one check. Alternative E pays for this small difference with network activity of an unattended system and with one of two additional mechanisms: an entry in the crontab of root, which would be a further entry of the deviation register, or a timer in the helper, which would make the helper act without a request of a client.

**What the check transmits.** The tools retrieve files with `ftp(1)` of the base system, whose requests carry the User-Agent "OpenBSD ftp" ([S-SRC-FTP]). No request contains an identifier of the installation or of the user (NFR-PRV-005).

| Destination | Transport | Requested | Visible to the server |
|---|---|---|---|
| Mirror of `/etc/installurl` | HTTPS for the default mirror | The signed patch list, a part of each patch archive that is not installed, the signed patch file of each such patch, the package directory listings, the `quirks` package, and the beginning of the archive of each installed package that `packages-stable` holds, also when no newer version exists. With updates available the requests name further installed packages (record of VT-007, section 6.5) | Network address, time, release, architecture, the patches concerned, and the names of the installed packages that `packages-stable` holds, at every check |
| `firmware.openbsd.org` | HTTP | The signed firmware list, when a device of the computer asks for firmware. Without such a device `fw_update -n` sends no request (record of VT-007, row F-1) | Network address, time, and release. The request is readable on the network path. |
| `ftp.openbsd.org` | HTTPS | The signed list of the system databases, and the archive when the list has changed. While an update is available and not installed, every check retrieves the archive again (record of VT-007, row B-2) | Network address, time, and release |
| kulea package repository | HTTPS | The directory listing, data of kulea packages for which a newer version exists, and the release descriptor | Network address, time, release, architecture, and the kulea packages concerned |

The requests to the hosts of OpenBSD are those that the same tools issue on any OpenBSD installation. The request to the kulea package repository shows that the system runs kulea OS. The repository is a static file service that receives nothing but these requests, and the retention of its logs is limited ([KOS-OPS-01](../operations/build-release.md)). The table is specified in KOS-ARC-06, section 4.3, and is the content of the documented connection list for the update check (NFR-PRV-002).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-3 Fewer parts | No scheduler, no stored authorization, and no unattended failure handling in the first general release. |
| DP-4 One clear workflow for each task | One interval, one switch, and one way to install updates: the Update Manager. |
| DP-5 Safe defaults, explicit changes | The check is on by default. Turning it off is a class C operation with an effect statement and a confirmation. |
| DP-6 Least privilege | The check is a class A operation that changes nothing. No change to the system happens without an administrator. |
| DP-8 Fail safe, stay recoverable | Updates are installed while a person who can respond to a failure is present. |
| DP-12 Privacy by default | The check transmits no identifier, its destinations are documented, and one switch ends it. |

## 5. Maintenance implications

The interval and the conditions of the scheduled check are constants of the Session Agent and of the Privileged Helper. They add no configuration file and no setting beyond the switch.

The kulea package repository receives one sequence of requests per day from every system with a session. Its capacity is planned with the figure that VT-007 measures (KOS-OPS-01).

The requests of the OpenBSD tools can change with a baseline release. The capture of VT-026 is repeated at each baseline adoption, and the connection list of the user guide is corrected when the capture differs.

When the project owner schedules FR-UPD-019, the change affects the operation catalog (KOS-SEC-03), the update workflow and its model (KOS-ARC-06, [KOS-SEC-04](../security/formal-methods.md)), Settings, and this record.

## 6. Selected approach

**Recommendation:** A daily automatic check with notification. Updates are installed when an administrator approves them. Automatic installation is not part of the first general release.

The approach is alternative A. Its rules are:

1. **Scheduled check.** While a user is signed in and a default route exists, the Session Agent requests operation OP-01 with the trigger `scheduled` at the start of the session and every 24 hours afterward, when the last completed check is older than 24 hours (KOS-ARC-06, section 4.2). The time of the last completed check is kept for the whole system.
2. **Requested check.** A check that a user starts in the Update Manager and the check of the Setup Assistant (FR-FBS-004) use the trigger `requested`. They are available whatever the state of the switch.
3. **Class.** The check is a class A operation. It needs no authentication, and it changes nothing on the system.
4. **Notification.** In the session of an administrator, the Session Agent raises a notification when updates are available and the result differs from the one last announced in that session. A status item remains visible while updates are available. In the session of a standard account only the status item is shown, with the statement that an administrator installs updates.
5. **Installation.** Updates are installed only by operation OP-10, which an administrator requests in the Update Manager and authorizes with their own password (class B). The operation installs every available item.
6. **No automatic installation.** No component installs an update, restarts the system, or restarts an application without a request of a person. FR-UPD-019 is not part of the first general release.
7. **Switch.** The scheduled check is on by default. Settings has one system-wide switch for it. Turning it off is operation OP-39 (class C): Settings states the effect and requires a confirmation in addition to the authentication (FR-SEC-007). Turning it on is operation OP-23 (class B). While the switch is off, the Session Agent requests no check, the Privileged Helper refuses a request with the trigger `scheduled`, and the security overview shows the state (FR-SEC-001).
8. **No further setting.** The interval is a constant. Settings offers no choice of interval and no selection of update categories.
9. **Transmission.** The check transmits the requests of section 4 and nothing else. Each destination is listed in the user guide with its purpose, its data, and the switch that controls it (NFR-PRV-002).
10. **Reopening.** When the project owner schedules FR-UPD-019, this record is amended with the default of the function, the conditions of an unattended run, and its failure handling.

## 7. Consequences

1. A system in daily use shows a published fix within 24 hours of its availability on the mirror, and the duration of one check.
2. A fix is installed only when an administrator acts. A system whose administrator does not respond stays without the fix, and the first general release does not prevent this. The status item and the security overview keep the state visible.
3. On a computer whose daily users have standard accounts, the notice reaches them as a status item, and the installation waits until an administrator signs in to their own account (KOS-SEC-03, section 4.1).
4. A system on which nobody is signed in performs no check. The first sign-in after 24 hours starts one.
5. Every kulea OS system with a session contacts the mirror, `ftp.openbsd.org`, and the kulea package repository once per day, and `firmware.openbsd.org` when a device of the computer asks for firmware. The operators of these servers, and for the firmware list an observer of the network path, can see what section 4 lists.
6. With the switch off, the system opens no connection to the update sources by itself and learns of updates only when a user starts a check.
7. The catalog of the Privileged Helper contains no operation that changes the system without an administrator.
8. The weekly interval of the initial drafts is not adopted.

## 8. Verification requirements

1. VT-007 MUST establish the invocations of the check modes of `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, and `fw_update(8)`, their output and exit status with and without available updates and under each failure, and the duration and the amount of transferred data of one complete check on a default installation.
2. The measured duration and amount of data of a check MUST be part of the evidence that is presented with this decision at gate G1.
3. A test MUST show that, with a pending patch on a test mirror, a notification appears in the session of an administrator within 24 hours of network availability, and that in the session of a standard account the status item appears and the installation is refused (FR-UPD-002, FR-UPD-005).
4. A test MUST show that turning the switch off presents the effect statement and requires the confirmation, that a capture of an idle system with a session over 48 hours then contains no connection to the update sources, and that a requested check still runs (FR-UPD-002, FR-SEC-007).
5. The capture of VT-026 MUST contain the connections of section 4 and no other connection of the update check, and the requests of two separately installed systems MUST differ only in the fields that NFR-PRV-005 names.
6. An inspection of every release candidate MUST confirm that no component installs updates, restarts the system, or requests OP-10 without an action of a user in the Update Manager, and that the operation catalog contains no operation for automatic installation.
7. An inspection of every release candidate MUST confirm that the user guide lists the four destinations with their purpose, their data, and the switch (NFR-PRV-002).
8. The behavior of the update workflow under interruption SHOULD be established by the proposed extension of VT-007 before FR-UPD-019 is scheduled.

## 9. Supporting references

- [S-OB-80-ERRATA], [S-MIR-STABLE-80], [S-MAN-SYSPATCH], [S-SRC-SYSPATCH], [S-MAN-DBUPDATE], [S-SRC-DBUPDATE], [S-SRC-FW-UPDATE], [S-SRC-FTP], [S-SRC-ETC]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-ARC-06](../architecture/packages-updates.md), sections 2.2, 4, 10, and 11
- [KOS-SEC-03](../security/privilege-trust.md), sections 4.1 to 4.3
- [KOS-ARC-04](../architecture/desktop.md), section 7 (Session Agent)
- ADR-0004 (package sources), ADR-0008 (privilege elevation model), ADR-0027 (privacy and telemetry)

<!-- source-links -->
[S-MAN-DBUPDATE]: ../reference/sources.md#s-man-dbupdate
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-SRC-DBUPDATE]: ../reference/sources.md#s-src-dbupdate
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-FTP]: ../reference/sources.md#s-src-ftp
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
