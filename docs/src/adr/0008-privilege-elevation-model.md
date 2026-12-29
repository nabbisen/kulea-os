# ADR-0008: Privilege elevation model for graphical administration

| Field | Value |
|---|---|
| Decision ID | ADR-0008 |
| Title | Privilege elevation model for graphical administration |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-015 | 2026-12-15, on OpenBSD 8.0 in a guest of the test rig (record of VT-015). Section 8, item 10: the policy and rule files of the packages that the guest holds are listed (row R-6). The inspection itself is not made. |
| Result of VT-013 | 2026-12-16, on OpenBSD 8.0 in guests of the test rig (record of VT-013). Section 8, item 6: not shown through the helper. Suspend and hibernation were requested through a stand-in that runs `zzz(8)` and `ZZZ(8)`; with it the session is locked on resume. The other paths that were run are in the header of ADR-0009; with the power button configured for suspend the session is not locked before the suspend. The request through the helper is examined by VT-012. A suspend that the kernel refuses returns no error to the requester, which the specification of operation OP-05 has to take into account. In a session with ConsoleKit2 the session manager of Xfce runs its own helper as root through `pkexec` for every active local session. |
| Result of VT-012 | 2026-12-23, on OpenBSD 8.0 in guests of the test rig, with a prototype of two process roles written in Rust (record of VT-012). Section 8, item 1: shown. The daemon accepts a request on a local socket, takes the user ID of the peer with `getpeereid(3)`, authenticates the requesting account through `auth_userokay(3)` without a terminal, and parses in a process that holds the promise `stdio` alone. For a login class with another authentication style the call returns false. Item 2: recorded. The four kinds of operation run with the nine promises of the initial set of KOS-SEC-03, section 5.6; none is added and none is unused. Item 3: shown, also with automatic sign-in and after an abnormal end of the session. After an abnormal end of the display manager the record stays as long as the session runs, and the display manager cannot be started again while the X server of the ended one runs. Item 4: shown. `passwd(1)` sets a password from its standard input when it has no controlling terminal. Item 6, the part that VT-013 left open: suspend and hibernation requested through the helper lock the session, in one guest and for a request from the session. The other suspend paths were not run through the helper. A suspend that the kernel does not carry out is answered with `ok`. The three conditions of section 6 are met. Not shown: a record for every request. A record that is written when a request ends is lost when the helper ends during the request. Two findings are questions for gate G1: with automatic sign-in a sign-out signs the same account in again and no sign-in window appears, and after an abnormal end of the display manager no sign-in window appears after the sign-out. |

## 1. Context

The graphical components of kulea OS run without root privilege (AR-4 in [KOS-ARC-01](../architecture/system.md), section 4). Several tasks that they present need it: checking for and installing updates, installing and removing packages, joining wireless networks, suspending the computer, managing accounts, and changing the firewall, remote login, recording, and the disk passphrase. This decision fixes the one mechanism through which a graphical component has such an operation performed. It depends on the account model of [ADR-0028](0028-administrative-account-model.md). The decisions on network configuration, services and firewall, removable media, and updates (ADR-0014, ADR-0015, ADR-0031, ADR-0032) depend on it, because their privileged operations pass through this mechanism.

The following verified facts bear on the choice.

1. **`doas(1)` needs a terminal to authenticate.** The password check of `doas(1)` reads from the terminal and ends with the error "a tty is required" when there is none. Its `persist` option keeps an authorization for the terminal for five minutes and renews the period at each use. A rule with the option `nopass` performs no authentication. The baseline release installs no `doas.conf(5)` ([S-SRC-DOAS], [S-MAN-DOAS], [S-SRC-ETC]). This is platform constraint PC-10.
2. **BSD Authentication is usable from a program.** `auth_userokay(3)` verifies a given password without interaction. This mode does not work with challenge-response styles. The authentication program of the password style is set-user-ID root, and the authentication programs can be executed only by root and by members of the group `auth` ([S-MAN-BSDAUTH], [S-SRC-LIBEXEC-LOGIN], [S-SRC-MTREE]). The base system contains no PAM ([S-SRC-TREE]).
3. **The kernel reports the peer of a local socket.** `getpeereid(3)` returns the user ID and group ID of the process at the other end of a local socket ([S-MAN-GETPEEREID]).
4. **Self-restriction.** A process restricts itself with `pledge(2)` and `unveil(2)`. The restrictions are not imposed from outside and are not passed to executed programs unless execution promises are set ([S-MAN-PLEDGE], [S-MAN-UNVEIL], [S-SRC-KERN-EXEC]).
5. **The operations need root.** `syspatch(8)` requires root to check for, install, and revert patches. `fw_update(8)` requires root except for listing. The request socket of `apmd(8)` is accessible to root and the group `wheel`. A new wireless scan and a join are permitted to root only. The control devices of `bioctl(8)` and `pf(4)` are accessible to root only ([S-SRC-SYSPATCH], [S-SRC-FW-UPDATE], [S-SRC-APMD], [S-SRC-NET80211], [S-SRC-MAKEDEV]).
6. **Parameters reach a shell.** `netstart(8)` executes the lines of a `hostname.if(5)` file with the `eval` built-in of the shell ([S-SRC-NETSTART]). The name of a wireless network is chosen by the operator of an access point. Strict validation of parameters is therefore required under every alternative.
7. **Argument lists are public.** The argument list of a process is readable by every account ([S-SRC-KERN-SYSCTL]). A secret cannot be passed to a privileged command as an argument.
8. **polkit on OpenBSD.** polkit is an authorization service for privileged programs, called mechanisms, that serve unprivileged programs. Its authority is a daemon that runs as a dedicated account. Mechanisms, clients, and authentication agents communicate with it over the system message bus. Authentication agents are provided by the user session, and authorization rules are written in JavaScript ([S-POLKIT-DOCS]). The OpenBSD package is built with session tracking through ConsoleKit and with authentication through BSD Authentication, carries local patches for its authentication helper and its session monitor, links a JavaScript engine, and installs two set-user-ID root programs ([S-PORTS-SESSION]). The Xfce session manager depends on the polkit library, so the package is installed with the default desktop profile under every alternative ([KOS-ARC-04](../architecture/desktop.md), section 3.2).
9. **No isolation between X11 clients.** Every client of an X11 display can observe the keyboard input and window contents of that display ([S-X11-PROTOCOL], [S-X11-SECURITY-EXT]). A password typed into any dialog of the session is exposed to other programs of the session, under every alternative that authenticates inside the session.
10. **Original drafts.** The original project drafts propose that software updates, wireless profile changes, and workspace mounts "execute through /etc/doas.conf scoped to explicit administrative helper commands rather than open root shells", with "passwordless elevation" limited to the updater and wireless helpers, and that power actions pass through ConsoleKit2 and polkit, supported by membership of the group `_shutdown`.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-SEC-005 | Code of the project runs as root only in the Privileged Helper, the installation back end, and listed scripts. No graphical process runs as root. |
| NFR-SEC-006 | The privileged component restricts itself with `pledge(2)` and `unveil(2)` before it reads a request. |
| NFR-SEC-007 | No secret in a log, an argument list, an environment, or a temporary file. |
| NFR-SEC-011 | Class B and class C operations require authentication of an administrator through BSD Authentication. No rule grants root privilege without authentication. |
| NFR-SEC-012 | Requests follow a published grammar. Everything else is rejected before any privileged action. Nothing is passed to a command interpreter. |
| FR-SEC-008 | Every privileged operation is recorded with time, account, operation, and result, without secrets. |
| FR-NET-009, FR-DSK-003 | The local session user joins and forgets wireless networks and suspends the computer without administrator authentication. |
| FR-UPD-005, FR-SWM-002, FR-ACC-001 to FR-ACC-006, FR-SEC-002 to FR-SEC-007 | The administrative tasks that the mechanism serves. |
| NFR-USA-001, AX-001, AX-002, LN-002 | Use cases are completed graphically. The authentication prompt is operable by keyboard, exposed to assistive technology, and translatable. |
| NFR-REL-003, AR-8 | The system starts and remains administrable with the tools of the base system when no kulea OS service runs. |
| DP-2, DP-3, DP-6 | Reuse before authoring, fewer parts, least privilege. |
| PC-10 | `doas(1)` requires a terminal. |

## 3. Alternatives considered

**A. A Privileged Helper daemon of the project.** One daemon, started at system start, listens on a local socket. It has an unprivileged process that parses requests and a root process that executes a fixed catalog of operations with the tools of the base system. It identifies the requester through the peer credentials of the socket, limits service to the local session user, and authenticates an administrator through `auth_userokay(3)` for operations that require it. The requesting component displays the authentication dialog.

**B. polkit with D-Bus system services and an authentication agent.** The project writes one or more system services that run as root and are reached over the system message bus. Each service asks the polkit authority whether a request is authorized. polkit decides from its rules and from the session state reported by ConsoleKit2 and, where authentication is required, has the authentication agent of the session ask for a password, which a set-user-ID helper of polkit verifies through BSD Authentication. The profile adds an authentication agent.

**C. `doas(1)` started by graphical tools.** A graphical component starts a command as root through `doas(1)`. Two forms exist. In form C1 the rule requires authentication. In form C2, which is the proposal of the original drafts, `doas.conf(5)` contains rules with `nopass` that permit named helper commands, and each helper command performs one kind of operation.

**D. A terminal window that runs `doas(1)`.** A graphical component opens a terminal emulator that runs the required command through `doas(1)`. The user types the password in the terminal.

**E. Per-operation set-user-ID programs.** The project installs a small set-user-ID root program for each operation or group of operations. Each program authenticates and validates by itself.

**F. No graphical administration.** Administrative tasks are performed in a terminal with the tools of the base system, as on a standard OpenBSD installation. The graphical components display state only.

## 4. Technical and security evaluation

### 4.1 Comparison

| Criterion | A. Helper daemon | B. polkit and D-Bus | C2. `doas` with `nopass` rules | D. Terminal with `doas` | E. Set-user-ID programs |
|---|---|---|---|---|---|
| Trusted code that the project writes | One daemon. Its root process receives typed messages only. | The root services. Each parses D-Bus messages in a root process through a D-Bus library. | One helper command for each operation, run as root. | None. | One root program for each operation. |
| Trusted code of other origin in the path | Tools of the base system, BSD Authentication | The same, and the message bus daemon with its set-user-ID launch helper, the polkit authority with its JavaScript engine, the set-user-ID authentication helper of polkit, ConsoleKit2, and the authentication agent. These are packages. | `doas(1)` of the base system | `doas(1)` and the terminal emulator | The base libraries that each program links |
| Authentication path | Dialog of the component, local socket, `auth_userokay(3)` | Dialog of the agent, message bus, set-user-ID helper of polkit, BSD Authentication | None. The rules grant the commands without authentication. | Terminal prompt of `doas(1)` | A prompt implemented in or for each program |
| Local session user without authentication (FR-NET-009) | Yes, through the session record of [KOS-SEC-03](../security/privilege-trust.md), section 6 | Yes, when the session is registered with ConsoleKit2 | By group membership only. A process of the group in any session is served. | Not applicable | Each program would implement the determination |
| Meets NFR-SEC-011 | Yes | Yes, with rules written accordingly | No. The rules grant root execution without authentication. | Yes | Depends on each program |
| Meets NFR-SEC-012 | Yes: one grammar, one validator | Typed messages. Validation in each service. | Arguments are checked by each helper command. A `doas.conf(5)` rule matches an argument list exactly or not at all. | No interface to validate | Validation in each program |
| Secrets (NFR-SEC-007) | Typed fields on the socket | Message bus messages | Not through arguments. Each helper needs its own input channel. | Typed at the terminal | Each program needs its own input channel |
| Record of operations (FR-SEC-008) | One format, one record for each request | Records of each service, in addition to those of polkit | `doas(1)` logs the command | `doas(1)` logs the command | Each program logs for itself |
| Accessibility and localization of the prompt | The dialog is part of the component and follows [KOS-REQ-04](../requirements/accessibility-localization.md) | That of the agent, which another project maintains | No prompt | A text prompt in English in a terminal window | That of each program |
| Works without a running service of a package | Yes | No. It needs the message bus, the polkit authority, and ConsoleKit2. | Yes | Yes | Yes |
| Graphical completion of use cases (NFR-USA-001) | Yes | Yes | Yes, for operations without authentication only | No | Yes |

Form C1 is not listed, because it cannot work: a graphical component has no terminal, and `doas(1)` refuses to authenticate without one (fact 1). Alternative F is not listed, because it does not provide the graphical completion of the use cases that NFR-USA-001 requires.

### 4.2 Assessment

**Alternative A** concentrates the privileged code of the project in one place with one interface. The code that reads client input holds no privilege, and the code that holds privilege reads typed messages only. Authentication uses the framework of the base system directly, without a package in the path. The cost is that the project authors and maintains a root daemon. This daemon is new code that no one outside the project has reviewed, and a defect in its root process yields root privilege. The design answers this with a small interface, the highest assurance target of the component inventory (AL3, with AL4 for the parser and the validators), and self-restriction, and it does not remove the risk ([KOS-SEC-01](../security/threat-model.md), T-02). The daemon identifies accounts and not sessions: a process of the local session user outside the console session is served like the session (KOS-SEC-03, section 6.3).

**Alternative B** uses packaged software that the project does not have to write. It does not remove the need for root code of the project: polkit decides whether a request is authorized, and the service that performs the operation is still authored by the project (fact 8). That service receives messages from the message bus in its root process. The authentication and authorization path then contains the message bus, the polkit authority and its rule interpreter, ConsoleKit2, a set-user-ID helper, and an agent. These are packages with local patches, and OpenBSD states that packages are not audited to the standard of the base system ([S-MAN-PACKAGES7]). The determination of the active local session depends on starting the session through ConsoleKit2. The prompt is the dialog of an agent that another project maintains, so its accessibility, its text, and its translations are outside the control of the project. Administration through the graphical tools stops when one of the services does not run. The packages are present on the system under every alternative (fact 8). The difference is whether the administrative operations of the product depend on them.

**Alternative C2** needs the least new code and reuses `doas(1)`. It grants the execution of root commands without authentication to every process of the permitted group, in every session, which NFR-SEC-011 excludes. `doas.conf(5)` restricts arguments only by exact match, so parameters such as a network name cannot be constrained by the rule, and each helper command becomes an independent root program that validates its own input. Secrets cannot be passed as arguments (fact 7). Operations that require authentication cannot be served, because of fact 1.

**Alternative D** adds no trusted code. Each administrative action opens a terminal with a text prompt in English. The graphical components cannot validate, confirm, read back, or record the operation, and the defined failure outcomes of the update and upgrade workflows cannot be provided. It does not serve standard accounts for wireless networks and suspend.

**Alternative E** multiplies the number of programs that run as root on input from a user and that are exposed to the environment of the caller. Each needs its own authentication, validation, and logging. It reverses the rule that the project installs no set-user-ID program.

A variant of alternative A was considered in which a standard account requests a class B or class C operation and an administrator types their password into the dialog in that session. It is not selected. The password of the administrator would be typed in a session in which software of another account runs, and that software can observe it (fact 9).

### Review against the design principles

| Principle | Assessment of the selected approach |
|---|---|
| DP-2 Reuse before authoring | Not met in full. The project authors a daemon although packaged authorization software exists. The operations themselves are performed by the tools of the base system, and authentication by BSD Authentication. The deviation is justified by DP-6 and by the dependencies of alternative B. |
| DP-3 Fewer parts | One daemon and one interface for all privileged operations of the graphical components. No message bus service and no agent is required for administration. |
| DP-5 Safe defaults, explicit changes | Operations that reduce protection are class C and are authenticated on every request. |
| DP-6 Least privilege | Root privilege is held by one process that reads typed messages only. Graphical processes hold none. |
| DP-7 Transparent configuration | Every operation is performed with a documented tool of the base system on the standard configuration files. The system remains administrable without the helper. |
| DP-8 Fail safe, stay recoverable | Requests are refused on any doubt. Without the helper the components are read-only and the system operates. |
| DP-9 Specify before implementing | The catalog, the grammar principles, and the authorization protocol are specified before code exists. |
| DP-10 Evidence before claims | The feasibility is not shown. VT-012 and VT-013 are required before the decision is accepted. |
| DP-11 Accessibility and localization from the start | The authentication dialog is a component of the project and is subject to the accessibility and localization requirements. |
| DP-13 Sustainable pace with upstream | The helper depends on the command-line interfaces of base tools, which are entered in the upstream interface inventory and re-verified at each baseline adoption. |

## 5. Maintenance implications

| Alternative | Recurring work |
|---|---|
| A | Maintenance of the daemon, its interface specification, its model, its verification harnesses, and its tests. At each adoption of a baseline release: re-verification of the options, output, and exit statuses of every tool of the catalog, of the `pledge(2)` and `unveil(2)` sets, and of the session record mechanism ([KOS-ARC-02](../architecture/openbsd-integration.md), sections 7 and 8). Each new privileged function is a change of the catalog and of [KOS-SEC-03](../security/privilege-trust.md). |
| B | Maintenance of the root services, of the action definitions with their translated texts, and of the rules. Tracking of the polkit, message bus, ConsoleKit2, and agent packages and of their OpenBSD patches, including the changes that updated packages bring within a release. The tool interfaces are re-verified as under A. |
| C2 | Maintenance of one helper command for each operation and of the rule file. The tool interfaces are re-verified as under A. |
| D | None for the mechanism. The user guide documents the commands. |
| E | Maintenance and security review of each program. The tool interfaces are re-verified as under A. |

The work that is common to A, B, C2, and E is the dependency on the interfaces of the base tools. It follows from performing administration with those tools and not from the elevation mechanism.

## 6. Selected approach

**Recommendation:** A single privilege-separated Privileged Helper daemon with a fixed operation catalog, three authorization classes, and authentication through BSD Authentication.

The approach is alternative A, with these rules. The full specification is [KOS-SEC-03](../security/privilege-trust.md), sections 4 to 6.

1. **Catalog.** The helper performs the operations of the catalog in KOS-SEC-03, section 4, and nothing else. It has no operation that runs a command, writes a file, or installs a package that the request names by path.
2. **Classes.** Class A operations are performed for the local session user without authentication, within rate limits. Class B operations require the password of the requesting administrator, and the authorization persists for at most 5 minutes in the same session. Class C operations require the password for every request.
3. **Requester.** The helper serves the local session user only. An administrator authorizes with the password of their own account, in their own session.
4. **Processes.** Requests are parsed by a process without root privilege that holds the promise `stdio`. The root process accepts typed messages, takes the identity of the requester from the kernel, and restricts itself with `pledge(2)` and `unveil(2)`.
5. **Authentication.** The root process verifies passwords through `auth_userokay(3)`. The requesting component displays the dialog.
6. **Validation.** Every parameter is validated against a closed grammar and against the state of the system before any action. Nothing reaches a command interpreter. Values written to files that a shell reads are written in hexadecimal form.
7. **Record.** Every request is recorded in the system log without secrets.
8. **Terminal administration.** `doas(1)` is configured with the rule `permit persist :wheel` (DEV-04) for administrators who work in a terminal. No rule with `nopass` is installed.
9. **Scope.** polkit is not used by any kulea OS component. Whether the session power actions of the Xfce profile use ConsoleKit2 and polkit is decided separately at gate G1, under ADR-0009, section 6, rule 5, together with ADR-0031. VT-013 examined both variants ([KOS-ARC-04](../architecture/desktop.md), section 5.1). If the power actions use ConsoleKit2 and polkit, operation OP-05 is not used, removable storage is handled by the packaged automounter, which authorizes unmounting through polkit (ADR-0031), and the rest of this decision is unchanged. If they do not, removable storage is mounted through an operation of the catalog (OP-06).

If VT-012 shows that a daemon cannot authenticate through BSD Authentication, cannot identify its peer, or cannot determine the local session user as specified, this decision is not accepted in its present form, and alternative B is evaluated again with the results.

## 7. Consequences

1. The project owns a daemon whose root process is the most security-critical code it writes. Its specification, model, and verification precede its implementation.
2. Every program in the session of the local session user can request class A operations without authentication (T-01).
3. An administrator password typed in an X11 session can be observed by other programs of that session (T-03). This holds for every alternative that authenticates inside the session.
4. A standard account cannot have an administrative change authorized in its own session. An administrator signs in to their own account for it. On a computer that several people use, this means a change of session for each administrative task.
5. An account whose login class requires a challenge-response authentication style cannot authorize operations through the helper. Its holder uses `doas(1)` in a terminal.
6. The polkit, ConsoleKit2, and message bus packages remain installed as dependencies of the desktop environment, with their privileged programs (T-05). Two authorization systems exist on the installed system. The administrative operations of the product use one of them. The other is used by packaged software only, and only in the session variant with ConsoleKit. Packaged applications that request privilege through polkit find no authentication agent in the default profile.
7. The helper adds one service account and one system service to the default configuration (KC-12).
8. Each new privileged function of the product requires a change of the operation catalog and a review of the threat model ([KOS-SEC-01](../security/threat-model.md), section 7).

## 8. Verification requirements

1. VT-012 MUST show, on the baseline release, a two-process daemon that accepts a request on a local socket, obtains the user ID of the peer with `getpeereid(3)`, authenticates the requesting account through `auth_userokay(3)` without a terminal, and runs with the promise `stdio` in its parsing process.
2. VT-012 MUST record the `pledge(2)` promises and the `unveil(2)` paths that the root process needs for one operation of each kind: a tool that is a compiled program, a tool that is a shell script, an atomic replacement of a configuration file, and a password change.
3. VT-012 MUST show that the session record is written and removed by the programs that `xenodm(1)` runs, including with automatic sign-in and after an abnormal end of the session, and MUST record the behavior when the display manager itself ends abnormally.
4. VT-012 MUST show whether `passwd(1)` sets the password of an account from standard input when started without a controlling terminal. If it does not, the result MUST state the method that replaces it.
5. VT-023 MUST show that a `hostname.if(5)` line with the network name and the key in hexadecimal form is applied by `netstart(8)` and joins the network.
6. VT-013 MUST show suspend and hibernation requested through the helper, and the session locked on resume on every suspend path.
7. The acceptance tests MUST show that each class B and class C operation is refused and logged when requested without authentication, with a wrong password, and by an account that is not an administrator, and that a connection from an account other than the local session user is closed (NFR-SEC-011, FR-NET-009).
8. The request parser and the parameter validators MUST be fuzzed and verified within stated bounds, and the authorization protocol (WF-08) MUST be model-checked, as [KOS-SEC-04](../security/formal-methods.md) specifies for AL4 and AL3.
9. Inspection MUST find no process of a kulea OS component with a display connection and effective user ID 0, and no secret of a test in a log, an argument list, or an environment (NFR-SEC-005, NFR-SEC-007).
10. Inspection MUST list the authorization rules that the packages of the default installation contain, with the result of VT-015, and MUST find none that grants the execution of arbitrary commands as root without authentication.

## 9. Supporting references

- Sources: [S-SRC-DOAS], [S-MAN-DOAS], [S-SRC-ETC], [S-MAN-BSDAUTH], [S-SRC-LIBEXEC-LOGIN], [S-SRC-MTREE], [S-SRC-TREE], [S-MAN-GETPEEREID], [S-MAN-PLEDGE], [S-MAN-UNVEIL], [S-SRC-KERN-EXEC], [S-SRC-SYSPATCH], [S-SRC-FW-UPDATE], [S-SRC-APMD], [S-SRC-NET80211], [S-SRC-MAKEDEV], [S-SRC-NETSTART], [S-SRC-KERN-SYSCTL], [S-POLKIT-DOCS], [S-PORTS-SESSION], [S-X11-PROTOCOL], [S-X11-SECURITY-EXT], [S-MAN-PACKAGES7].
- [KOS-SEC-03](../security/privilege-trust.md): operation catalog, helper design, local session user.
- [KOS-SEC-01](../security/threat-model.md): T-01, T-02, T-03, T-05, T-08.
- [KOS-SEC-02](../security/security-architecture.md): SCN-10 to SCN-13, section 6.
- [KOS-ARC-04](../architecture/desktop.md), section 5.1: session power variants.
- [ADR-0028](0028-administrative-account-model.md), ADR-0009, ADR-0014, ADR-0015, ADR-0031, ADR-0032.
- Validation tasks VT-012, VT-013, VT-015, VT-023 ([KOS-PMG-04](../project/backlog.md)).

<!-- source-links -->
[S-MAN-BSDAUTH]: ../reference/sources.md#s-man-bsdauth
[S-MAN-DOAS]: ../reference/sources.md#s-man-doas
[S-MAN-GETPEEREID]: ../reference/sources.md#s-man-getpeereid
[S-MAN-PACKAGES7]: ../reference/sources.md#s-man-packages7
[S-MAN-PLEDGE]: ../reference/sources.md#s-man-pledge
[S-MAN-UNVEIL]: ../reference/sources.md#s-man-unveil
[S-POLKIT-DOCS]: ../reference/sources.md#s-polkit-docs
[S-PORTS-SESSION]: ../reference/sources.md#s-ports-session
[S-SRC-APMD]: ../reference/sources.md#s-src-apmd
[S-SRC-DOAS]: ../reference/sources.md#s-src-doas
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-KERN-EXEC]: ../reference/sources.md#s-src-kern-exec
[S-SRC-KERN-SYSCTL]: ../reference/sources.md#s-src-kern-sysctl
[S-SRC-LIBEXEC-LOGIN]: ../reference/sources.md#s-src-libexec-login
[S-SRC-MAKEDEV]: ../reference/sources.md#s-src-makedev
[S-SRC-MTREE]: ../reference/sources.md#s-src-mtree
[S-SRC-NET80211]: ../reference/sources.md#s-src-net80211
[S-SRC-NETSTART]: ../reference/sources.md#s-src-netstart
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
[S-X11-PROTOCOL]: ../reference/sources.md#s-x11-protocol
[S-X11-SECURITY-EXT]: ../reference/sources.md#s-x11-security-ext
