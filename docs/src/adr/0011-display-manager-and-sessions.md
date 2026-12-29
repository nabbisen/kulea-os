# ADR-0011: Display manager and session selection

| Field | Value |
|---|---|
| Decision ID | ADR-0011 |
| Title | Display manager and session selection |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-014 | 2026-12-20, on OpenBSD 8.0 in a guest of the test rig (record of VT-014). Section 8, item 6: shown, also for the fallback session. The session receives the limits and the file creation mask of the class, and of its environment only the variables that the configuration of the display manager exports. |
| Result of VT-015 | 2026-12-15, on OpenBSD 8.0 in a guest of the test rig (record of VT-015). Section 8, items 1 to 3: shown. The default files under `/etc/X11/xenodm` keep the checksums of the file set. Item 1 on a Tier 1 reference machine is not observable in the rig. No result contradicts a fact of section 1. |
| Result of VT-039 | 2026-12-09 (record of VT-039). Section 8, item 9: the sources of section 1 that were read from the manual pages and the trees were checked against OpenBSD 8.0, and [KOS-REF-02](../reference/sources.md) states the result for each of them. Fact 14, the evaluation of alternative D, and the paragraph on session selection (section 4) were reworded with version 0.3.0: one packaged greeter is described as listing X11 and Wayland sessions, and no port documents the configuration. The statement of section 4 on a device access interface for console sessions describes the development tree and is marked so. |
| Result of VT-012 | 2026-12-23, on OpenBSD 8.0 in guests of the test rig (record of VT-012, rows R-1 to R-4). The session record of KOS-SEC-03, section 6.2, exists for the time of the session only, with the programs of the release unchanged. Section 6, rule 9, and section 7, item 6: with automatic sign-in a sign-out signs the named account in again and no sign-in window appears, so that no other account signs in at the display. After an abnormal end of the display manager no sign-in window appears after the sign-out (KOS-ARC-04, section 10, limitations 20 and 21). Both are questions for gate G1. |

## 1. Context

The display manager presents the sign-in screen, verifies the password, and starts the session. It runs as root and receives every password that is typed at sign-in. This decision covers three matters: which program has this role, how its configuration reaches the installed system, and how many session types the sign-in screen offers.

The original project drafts propose `xenodm(1)` for the X11 desktop and state that the login manager supports the selected sessions with a session chooser for two desktops.

The facts that bear on the decision are:

1. **Position in the base system.** `xenodm(1)` is the display manager of the X sets of the base system. The OpenBSD FAQ names it as the recommended way to run X and states that it offers security benefits over starting X with `startx(1)`. The service is off in the default configuration and is turned on by a setting in `/etc/rc.conf.local`, which is what the OpenBSD installer writes when the user chooses it ([S-OB-FAQ-X], [S-SRC-RC-CONF], [S-SRC-INSTALL-SUB]).
2. **Configuration.** The option `-config` names the configuration file that the display manager reads in place of `/etc/X11/xenodm/xenodm-config`. That file names every other file of the configuration: the server list, the resources of the sign-in widget, and the setup, startup, session, and reset programs ([S-MAN-XENODM], [S-XENOCARA-XENODM]). The nine default files under `/etc/X11/xenodm` belong to the configuration set of the X sets, and `sysmerge(8)` compares the installed files with that set after an upgrade ([S-XENOCARA-XENODM], [S-MAN-SYSMERGE]).
3. **Authentication.** The display manager verifies the password through BSD Authentication, with the authentication style of the login class of the account. It refuses an account whose shell is not listed in `/etc/shells`, and it applies the user context of the login class before the session starts. It uses no PAM library ([S-XENOCARA-XENODM]).
4. **Programs and privileges.** The setup program runs as root before the sign-in widget is shown. The startup program runs as root after authentication. The session program runs as the user. The reset program runs as root after the session ([S-MAN-XENODM]).
5. **Sessions.** The display manager starts the X servers of its server list and one X11 session on each. The sign-in widget passes one word to the session program, and a key translation selects the word. The default files bind the key F1 and the combination Ctrl+Return to the word `failsafe`, for which the default session script starts a terminal. If the session program cannot be executed, the display manager starts a fail-safe client, which is a terminal by default. The widget has no list of sessions ([S-MAN-XENODM], [S-XENOCARA-XENODM]).
6. **Network.** The display manager contains no implementation of the remote display protocol and creates no network socket. The resource that makes its X server listen on TCP is false by default ([S-XENOCARA-XENODM-BUILD], [S-MAN-XENODM]).
7. **Sign-in widget.** Prompts, greeting, failure message, typefaces, and colors are resources. The translation table of the widget contains key translations only, and the display manager grabs the keyboard while the account name and the password are read. The widget draws its text with the functions of the font library for strings of eight-bit characters. Its source contains no use of the accessibility interface ([S-MAN-XENODM], [S-XENOCARA-XENODM], [S-MAN-XFT]).
8. **Defaults that a product configuration changes.** Direct sign-in of root is permitted by default. The default setup script starts a window that shows console messages, and the manual states that windows started by this script remain operable with the pointer while the widget holds the keyboard. The built-in translation table of the widget, which the default resource file extends, binds a key combination to an action that disables the access control of the X server. The default resource file names OpenBSD logo files. Automatic sign-in is a resource that is not set by default ([S-MAN-XENODM], [S-XENOCARA-XENODM]).
9. **Keyboard layout.** The X server takes its keyboard layout from the keyboard encoding of the console when it starts ([S-XENOCARA-XSERVER-WSCONS]).
10. **Packaged display managers.** The OpenBSD 8.0 package index contains two other display managers. The GNOME display manager is packaged at version 48.0, from a separate source repository that the port pins to one commit. It authenticates through OpenPAM, links the accounts service and ConsoleKit, and runs a full GNOME session for its sign-in screen according to the port description. `greetd` 0.10.3 is a login daemon that authenticates through OpenPAM and runs a separate greeter program inside a Wayland compositor. Two greeters with GTK interfaces are packaged. A third display manager, OpenSDDM, has a port in the development tree and no package in the 8.0 index. The ports tree contains no other display manager ([S-PORTS-DISPLAY-MANAGERS], [S-MIR-80-PKG-AMD64], [S-PORTS-TREE]).
11. **OpenPAM.** The OpenPAM package installs a module that passes each request to BSD Authentication and a sample service file that uses this module for all four facilities ([S-PORTS-DISPLAY-MANAGERS]).
12. **Start from a text console.** The port documentation of niri describes the start of the compositor from a text console with `xenodm(1)` stopped. The niri documentation states that a compositor started in this way leaves the user at an unlocked shell prompt when it exits or fails. The OpenBSD 6.5 release notes record that the X server is no longer installed with the set-user-ID mode and that `xenodm(1)` should be used to start X ([S-PORTS-NIRI], [S-NIRI-WIKI], [S-OB-65-66]).
13. **Displays without kernel mode setting.** The virtual reference machine and the Tier 3 platforms with a firmware frame buffer have no kernel mode setting driver ([KOS-OPS-03](../operations/hardware-qualification.md), section 3.1, and [KOS-REQ-03](../requirements/hardware.md), section 3). The OpenBSD project paper on its Wayland port lists the direct rendering infrastructure as a requirement of Wayland on OpenBSD ([S-OB-PAPERS-WAYLAND-2023]).
14. **X11 and Wayland sessions on one sign-in screen.** The description of one of the two packaged greeters says that it shows a list of "X11/Wayland sessions", and its port sets the session directories of both kinds. No port documents the configuration of a sign-in screen that offers an X11 session and a Wayland session, and no such sign-in was observed ([S-PORTS-DISPLAY-MANAGERS], [S-PORTS-WAYLAND]).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-DSK-001 | The installed system presents a graphical sign-in screen on which a user signs in with account name and password. |
| FR-DSK-010 | The sign-in screen returns after a failed session start, and a fallback session with a terminal is selectable by a documented method. |
| FR-DSK-014, ADR-0010 | An alternative desktop profile, where one is offered, is selected at sign-in. |
| FR-ACC-006, DA-05 | Automatic sign-in is not configured by default, and turning it on is a confirmed action. |
| AX-020, AX-021 | The sign-in screen is operable with the keyboard, with a contrast ratio of at least 4.5 to 1 and text of at least 18 points. Speech output at the sign-in screen is a requirement with the keyword SHOULD. |
| LN-004, LN-013 | The selected keyboard layout applies to the sign-in screen. Text of the sign-in screen in the installation language is a requirement with the keyword SHOULD. |
| NFR-CMP-001, NFR-CMP-005, NFR-CMP-006 | Files of the base system stay unmodified, the distribution layer is separable, and the standard administration of OpenBSD stays usable. |
| NFR-SEC-001 | No network service is offered by default. |
| NFR-SEC-005 | Code of the project runs as root only where the design names it. |
| ADR-0028, VT-014 | The login class of the account governs the session, and root has no password. |
| KOS-SEC-03, section 6 | The local session user is determined from a session record that programs run by the display manager write and remove. |
| HW-015, KOS-REQ-03 | The sign-in screen operates on the virtual reference machine and on every platform of the tier table. |
| NFR-LIC-006 | Artwork of another project is used only under a recorded permission. |
| DP-1, DP-3, DP-6, NFR-MNT-001 | Reuse of the base system, few parts, least privilege, and a bounded set of maintained parts. |

## 3. Alternatives considered

**A. `xenodm(1)` with a configuration supplied by the project.** The display manager of the base system reads a configuration file of the project that the option `-config` names. No file under `/etc/X11/xenodm` is changed.

**B. `xenodm(1)` with changed default files.** The same program, configured by editing the default files under `/etc/X11/xenodm`, as an administrator of an OpenBSD system does.

**C. The GNOME display manager.** The packaged display manager of the GNOME desktop.

**D. `greetd` with a GTK greeter.** The packaged login daemon with one of the two packaged greeters.

**E. OpenSDDM.** The display manager whose port exists in the development tree.

**F. No display manager.** The user signs in at the text console and starts the session with a command or from the startup file of the shell.

Doing nothing corresponds to alternative F, because the display manager is off in the default configuration of the base system (fact 1).

## 4. Technical and security evaluation

The table compares the alternatives on the criteria of this decision. "Not assessed" marks a property that the reviewed sources do not state for OpenBSD.

| Criterion | A and B: `xenodm(1)` | C: GNOME display manager | D: `greetd` with a GTK greeter | E: OpenSDDM | F: text console |
|---|---|---|---|---|---|
| Authentication path | BSD Authentication, called directly | OpenPAM with the module that calls BSD Authentication | OpenPAM with the module that calls BSD Authentication | OpenPAM with the module that calls BSD Authentication | BSD Authentication through `login(1)` of the base system |
| Code added to the sign-in path | None from packages. A: three programs of the project that run as root. B: changed scripts of the base system. | OpenPAM and its service files, the display manager daemon, the accounts service, ConsoleKit, and a GNOME session for the sign-in screen | OpenPAM and its service file, the login daemon, a Wayland compositor, and the greeter | OpenPAM, the display manager, and its interface libraries. No package exists for the baseline release. | None |
| Session types | X11 | X11 sessions in the OpenBSD port. Wayland sessions: not assessed. | Wayland sessions in the example configuration of the port. X11 sessions: not documented. | X11 and Wayland according to the port description. Not assessed. | Either, started by the user |
| Display required by the sign-in screen | Every display on which the X server of the base system runs, including a firmware frame buffer | Not assessed | A display with a kernel mode setting driver, because the greeter runs inside a Wayland compositor (fact 13) | Not assessed | The text console |
| Accessibility of the sign-in screen | Keyboard operation. Text size and contrast are set by resources. No exposure to assistive technology, no speech. | The port sets the location of the accessibility registry program for the display manager. Operation of a screen reader: not assessed. | Not assessed | Not assessed | The text console has no speech output and no braille output (KOS-REQ-04, section 6). |
| Localization of the sign-in screen | Text of eight-bit characters only. Japanese text is not displayed. | Message catalogs of GNOME. The port installs a locale file for the display manager. | Text is drawn by GTK. Catalogs: not assessed. | Not assessed | English |

**Alternative A.** The sign-in path consists of the base system alone. The password is read by the display manager and verified by BSD Authentication, and no package takes part. The configuration of the project is one directory, and the only change to a file of the base system is the service setting that the OpenBSD installer itself writes (fact 1, deviation DEV-02). The project owns four configuration files and the two session record programs, and it has to follow changes of the default files of the base system (section 5). The limits are those of the widget: one visible session type, text in English, and no exposure to assistive technology. AX-020 is met through the resources for typeface, size, and color. AX-021 and, for Japanese, LN-013 are not met.

**Alternative B.** The program and its limits are those of alternative A. The difference lies in the ownership of the files. The nine default files belong to the X sets (fact 2). Changing them contradicts NFR-CMP-001, adds an entry to the deviation register for each changed file, and makes each changed file a subject of the comparison that `sysmerge(8)` performs on every installed system after an upgrade. Removing the distribution layer would not restore the files (NFR-CMP-005).

**Alternative C.** Authentication passes through an additional library and its service files. The sign-in screen is a GNOME session, so that the shell and the session manager of a second desktop environment become parts of the default installation for the purpose of sign-in (DP-3). The port pins the display manager at version 48.0, while the upstream project released version 51 in September 2026 and removed the X11 code from the display manager with version 50 ([S-GNOME-RELEASES], [S-PORTS-GNOME]). The sign-in path would rest on a version that its upstream no longer develops for the display path in use.

**Alternative D.** Authentication passes through OpenPAM. The greeter needs a Wayland compositor and therefore a display with kernel mode setting (fact 13). A sign-in screen of this kind does not operate on the virtual reference machine, on which every release passes its automated acceptance tests (HW-015), or on the Tier 3 platforms with a firmware frame buffer. The port in the development tree calls a device access interface that entered the base system after the 8.0 release ([S-PORTS-DISPLAY-MANAGERS], [S-SRC-LOGIN-WSCONS]). No port documents the configuration with which this login path starts an X11 session (fact 14), which the default profile requires (ADR-0009). This alternative is the packaged candidate for a later profile with a Wayland session (ADR-0010).

**Alternative E.** No package exists for the baseline release, and ADR-0004 excludes building one. Its port description is the only one among the candidates that names both X11 and Wayland sessions. It is evaluated when a baseline release contains the package.

**Alternative F.** FR-DSK-001 is not met. The session is started by a command. For a compositor started in this way, its documentation states that the end or failure of the compositor leaves an unlocked shell prompt (fact 12). For X, the OpenBSD documentation recommends the display manager over this method (fact 1).

**Session selection.** The widget of `xenodm(1)` can pass one word to the session program, so a second X11 session type can be bound to a key in the way the fallback session is. It cannot start a Wayland session, because it starts an X server on the display and runs the session as a client of that server (fact 5). An alternative profile on Wayland therefore requires a different login path, and no source documents the configuration of one that serves both session types on OpenBSD (fact 14). The first general release contains one profile (ADR-0009), so one session type and the fallback session cover its requirements. FR-DSK-014 is a requirement with the keyword MAY and is not met by this decision for a Wayland profile.

**Security properties of alternative A.**

1. No code from a package handles the password at sign-in.
2. Three programs of the project run as root: the setup script and the two session record programs. They take no input from the user, and they are part of the code that is reviewed as privileged code ([KOS-SEC-03](../security/privilege-trust.md), sections 6.2 and 8).
3. The resource file of the project defines the translation table of the widget in full. The action that disables the access control of the X server is not bound to a key (fact 8).
4. The setup script starts no window, so the sign-in screen shows no console messages and offers no window that is operable with the pointer (fact 8).
5. Direct sign-in of root is refused by a resource of the widget and, independently, by the disabled root password (ADR-0028).
6. The display manager opens no network socket, and its X server does not listen on TCP (fact 6).
7. Automatic sign-in is not set. When an administrator sets it (operation OP-32), the named account is signed in without a password after every start, which is why the action is destructive action DA-05.
8. The session that follows sign-in is an X11 session, in which programs are not separated from each other (ADR-0009, section 4).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The display manager and its scripts are those of the base system. They are configured through an option that the program documents. |
| DP-2 Reuse before authoring | No sign-in program is written. The project writes configuration files and two short programs. |
| DP-3 Fewer parts | No display manager package, no PAM library, and no second desktop environment are installed. |
| DP-5 Safe defaults, explicit changes | No automatic sign-in, no root sign-in, no network listener, and no additional window at the sign-in screen. |
| DP-6 Least privilege | The code that runs as root at sign-in is the display manager of the base system and three programs of the project that take no user input. |
| DP-7 Transparent configuration | The configuration is a directory of text files that an administrator can read. The default files of OpenBSD stay in place and unmodified. |
| DP-8 Fail safe, stay recoverable | A failed session returns to the sign-in screen. The fallback session and the fail-safe client provide a terminal. |
| DP-10 Evidence before claims | The limits of the sign-in screen are stated as limits. Operation of the configuration is established by VT-015. |
| DP-11 Accessibility and localization from the start | Met in part. Keyboard operation, text size, and contrast are provided. Speech output and Japanese text at the sign-in screen are not, and the conformance statement and the release notes say so. |
| DP-13 Sustainable pace with upstream | The work per baseline adoption is a comparison of nine default files. |

## 5. Maintenance implications

**Alternative A.** The project maintains four configuration files and two programs. At each baseline adoption the default files of the new baseline are compared with those of the previous baseline, and a change is carried into the files of the project where it concerns an entry that the project copies (entry UI-21 of the upstream interface inventory, [KOS-ARC-02](../architecture/openbsd-integration.md), section 7). The startup and reset programs of the base system are named and not copied, so their changes take effect without work. In the development tree as read on 2026-12-08, three of the nine default files carry a revision date after the 8.0 release: the default session script and the two programs that assign the console ([S-XENOCARA-XENODM]). The sign-in tests of the acceptance suite are repeated at each adoption.

**Alternative B.** The comparison of alternative A is needed in the same way. In addition, every installed system meets a merge for each changed file after each upgrade, which the upgrade workflow of the product would have to resolve without the user.

**Alternative C.** The project would follow a pinned development line of the display manager, maintain PAM service files, and carry the GNOME session components as dependencies of sign-in.

**Alternative D.** The project would maintain PAM service files, the configuration and appearance of a greeter, and the configuration of the compositor in which it runs, and it would re-validate device access at each baseline adoption.

**Alternative E.** None until a package exists.

**Alternative F.** No configuration is maintained. The user guide would have to describe the manual start of the session, and no automated test of a graphical sign-in would exist.

## 6. Selected approach

**Recommendation:** `xenodm(1)` from the base system, configured through its own configuration option without changing files of the base system. One session type at sign-in in the first general release.

The rules of the decision are:

1. **Program.** The display manager is `xenodm(1)` of the baseline release, unmodified.
2. **Configuration.** The configuration is the directory `/etc/kulea/xenodm` with the four files of [KOS-ARC-04](../architecture/desktop.md), section 4.2, delivered by the default configuration package. The service flags name its configuration file and are written through `rcctl(8)` (deviation DEV-02). No file under `/etc/X11/xenodm` is changed or removed.
3. **Named, not copied.** An entry that the project has no reason to change keeps the value of the default configuration file of the baseline release and names the file of the base system. The startup and reset programs of the base system are executed unchanged by the session record programs.
4. **Authentication.** Sign-in uses BSD Authentication with the login class of the account. No program of the sign-in path uses a PAM library.
5. **Sign-in screen.** The sign-in screen has the properties of KOS-ARC-04, section 4.5: an account name field and a password field, keyboard operation, text of at least 18 points, a contrast ratio of at least 4.5 to 1, text in English, and no artwork of another project. The setup script applies the system keyboard layout before the widget is shown (LN-004).
6. **Changed defaults.** Direct sign-in of root is refused. The translation table is defined in full and does not contain the action that disables the access control of the X server. The setup script starts no window. The X server does not listen on TCP.
7. **Session types.** The sign-in screen offers one session type, the session of the default profile. A `.xsession` file in the home directory of a user takes its place for that user, as on OpenBSD (NFR-CMP-006).
8. **Fallback session.** The key F1 and the combination Ctrl+Return start a session with one terminal window. The greeting line of the sign-in screen and the user guide state the key (FR-DSK-010).
9. **Automatic sign-in.** The delivered configuration does not set it. It is set and removed only through operations OP-32 and OP-22 of the Privileged Helper.
10. **Session record.** The startup and reset entries of the console display name the session record programs, and the setup script removes the record (KOS-SEC-03, section 6.2).
11. **One display.** The display manager is configured for the console display and one session at a time.
12. **Further session types.** A profile that needs a session type which `xenodm(1)` cannot start is offered only after a revision of this ADR has selected its login path. The revision evaluates the candidates on the criteria of section 4 and on the session record, and it keeps the properties of rules 4 to 6 and 9 or states the difference.
13. **Review triggers.** This ADR is reopened if `xenodm(1)` leaves the base system, if its configuration option or its authentication path changes, if a baseline release contains a display manager that provides speech output and Japanese text at the sign-in screen and authenticates without an additional library, or if VT-015 shows that the configuration of rule 2 does not operate.

Acceptance at gate G1 follows the results of VT-015 and VT-019.

## 7. Consequences

1. Sign-in depends on the base system only. Its code changes with a base patch or a release upgrade and not with a package update.
2. The project maintains the four files and the two programs and compares the default files at each baseline adoption.
3. The text of the sign-in screen is English in the first general release, and the release notes state this (LN-013).
4. The sign-in screen has no speech output and is not exposed to assistive technology. AX-021 is not met, and the accessibility conformance statement says so (AX-016). ADR-0024 states how a user who relies on a screen reader reaches the session.
5. The sign-in screen offers no list of sessions. A second profile on Wayland requires a revision of this ADR, which is condition 3 of the niri profile (KOS-ARC-04, section 8.3).
6. One user is signed in at the display at a time. Changing the user means signing out. While automatic sign-in is turned on, a sign-out signs the named account in again (header, result of VT-012).
7. A user who maintains a `.xsession` file keeps the documented OpenBSD behavior. A session started in that way is outside the profile (KOS-ARC-04, section 4.4).
8. An administrator who prefers the default configuration of OpenBSD removes the service flags. The default files are in place and unmodified.

## 8. Verification requirements

1. VT-015 MUST show that `xenodm(1)`, started with the service flags of rule 2, presents the sign-in screen and starts the session of the default profile on the virtual reference machine and on a Tier 1 reference machine.
2. VT-015 MUST show the fallback session for each documented key, the return of the sign-in screen after a session that fails to start, and the fail-safe client when the session program is absent (FR-DSK-010).
3. VT-015 MUST show that the key combination of the access control action has no effect, that sign-in as root is refused, and that the sign-in screen contains no window other than the sign-in widget.
4. The base conformance suite MUST confirm for every release that each file under `/etc/X11/xenodm` is identical to the file of the baseline release (NFR-CMP-001).
5. The socket conformance suite MUST confirm that neither the display manager nor its X server holds a listening network socket (NFR-SEC-001).
6. VT-014 MUST confirm that the login class of the account, supplied in `/etc/login.conf.d`, governs a session started by the display manager.
7. VT-019 MUST confirm on the baseline release that the sign-in widget does not display Japanese text (fact 7), and MUST record for each selectable keyboard layout that the sign-in screen uses it (LN-004).
8. The acceptance tests MUST measure the text size and the contrast ratio of the sign-in screen against AX-020, and MUST show that the session record exists during a session and is absent at the sign-in screen (KOS-SEC-03, section 6.2).
9. The facts of section 1 that were read from the development branch of the X sets MUST be confirmed against the OpenBSD 8.0 release (VT-039).
10. The comparison of the default files at each baseline adoption MUST be recorded with the adoption (KOS-ARC-02, section 5).

A result of VT-015 or VT-019 that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-MAN-XENODM], [S-XENOCARA-XENODM], [S-XENOCARA-XENODM-BUILD], [S-MAN-XFT], [S-XENOCARA-XSERVER-WSCONS]
- [S-OB-FAQ-X], [S-OB-65-66], [S-SRC-RC-CONF], [S-SRC-INSTALL-SUB], [S-MAN-SYSMERGE], [S-SRC-LOGIN-WSCONS]
- [S-PORTS-DISPLAY-MANAGERS], [S-PORTS-GNOME], [S-GNOME-RELEASES], [S-PORTS-NIRI], [S-PORTS-WAYLAND], [S-NIRI-WIKI], [S-OB-PAPERS-WAYLAND-2023], [S-PORTS-TREE], [S-MIR-80-PKG-AMD64]
- [KOS-ARC-04](../architecture/desktop.md), sections 4, 8.3, and 10; [KOS-ARC-02](../architecture/openbsd-integration.md), sections 4 to 7 (DEV-02, UI-21)
- [KOS-SEC-03](../security/privilege-trust.md), sections 4, 6, and 8 (OP-22, OP-32); [KOS-REQ-04](../requirements/accessibility-localization.md), section 6
- [KOS-OPS-03](../operations/hardware-qualification.md), section 3.1; [KOS-REQ-03](../requirements/hardware.md), section 3
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-014, VT-015, VT-019, VT-039)
- ADR-0004 (package sources), ADR-0009 (default profile), ADR-0010 (alternative profile), ADR-0024 (accessibility), ADR-0025 (localization), ADR-0028 (administrative account model)

<!-- source-links -->
[S-GNOME-RELEASES]: ../reference/sources.md#s-gnome-releases
[S-MAN-SYSMERGE]: ../reference/sources.md#s-man-sysmerge
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-MAN-XFT]: ../reference/sources.md#s-man-xft
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-OB-65-66]: ../reference/sources.md#s-ob-65-66
[S-OB-FAQ-X]: ../reference/sources.md#s-ob-faq-x
[S-OB-PAPERS-WAYLAND-2023]: ../reference/sources.md#s-ob-papers-wayland-2023
[S-PORTS-DISPLAY-MANAGERS]: ../reference/sources.md#s-ports-display-managers
[S-PORTS-GNOME]: ../reference/sources.md#s-ports-gnome
[S-PORTS-NIRI]: ../reference/sources.md#s-ports-niri
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-WAYLAND]: ../reference/sources.md#s-ports-wayland
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-LOGIN-WSCONS]: ../reference/sources.md#s-src-login-wscons
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-XENOCARA-XENODM]: ../reference/sources.md#s-xenocara-xenodm
[S-XENOCARA-XENODM-BUILD]: ../reference/sources.md#s-xenocara-xenodm-build
[S-XENOCARA-XSERVER-WSCONS]: ../reference/sources.md#s-xenocara-xserver-wscons
