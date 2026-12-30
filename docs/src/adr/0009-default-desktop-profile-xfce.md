# ADR-0009: Default desktop profile: Xfce on X11

| Field | Value |
|---|---|
| Decision ID | ADR-0009 |
| Title | Default desktop profile: Xfce on X11 |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | Accepted on condition of VT-015. A result of VT-013 or VT-015 that contradicts a fact of section 1 reopens this ADR (section 8). The session power design follows section 6, rule 5, on the result of VT-013, which is recorded in this header before gate G1. |
| Result of VT-015 | 2026-12-15, on OpenBSD 8.0 in a guest of the test rig (record of VT-015). Section 8, item 1: shown, with three exceptions. A displayed notification is not logged with the log enabled and the other settings at their defaults; the setting that logs it was examined afterwards (row of VT-013). The indicator of the network state is supplied by a component that does not exist yet. The battery indicator is not observable in the rig. Item 2: recorded, as figures of one guest and no budget. The daemons of ConsoleKit2, polkit, and UPower run in a default session without session tracking. No result contradicts a fact of section 1. The condition of acceptance stays open for the log of notifications. |
| Result of VT-013 | 2026-12-16, on OpenBSD 8.0 in guests of the test rig, with an ACPI table, a disk controller, and a keyboard of the rig that let a guest suspend, hibernate, and keep its session (record of VT-013). Section 8, item 3: recorded. The session is locked on resume, in both configurations, on the paths `zzz(8)`, `ZZZ(8)`, the entries of the profile, and the entries of Xfce; with session tracking also on the idle suspend of the power manager, which suspends nothing without it. With the power button configured for suspend the kernel suspends without `apmd(8)`, and the session is not locked before the suspend; the path is not offered (section 6, rule 5). The sentence of section 4 that every suspend path passes through `apmd(8)` and its hook scripts does not hold for this path. With the lock request receiver stopped the session stays unlocked. The lid and the critical battery level are not observable in the rig. Item 4: shown. Section 6, rule 5: shut down and restart operate for a member of `_shutdown`; the entries of the profile operate with a stand-in for OP-05 (the request through the helper: row of VT-012); the paths that the rig cannot present stay for hardware qualification. The choice of the variant is made at gate G1. The log of notifications is shown with a default of the profile (record of VT-015, sections 6.7 and 6.8). No result contradicts a fact of section 1. |
| Result of VT-039 | 2026-12-09, with an addition of 2026-12-12 (record of VT-039). Section 8, item 7: the sources of section 1 that were read from development trees were checked against OpenBSD 8.0, and [KOS-REF-02](../reference/sources.md) states the result for each. No result contradicts a fact of section 1. One sentence of section 4 holds for the development tree only: the package of OpenBSD 8.0 is LXQt 2.4.0, and the upstream release was 2.5.0 (KOS-ARC-04, section 2.2). |
| Result of VT-012 | 2026-12-23, on OpenBSD 8.0 in guests of the test rig, with a prototype of the helper (record of VT-012, row K-1). Section 6, rule 5: suspend and hibernation requested through the helper lock the session, in one guest and for a request from the session. A suspend that the kernel does not carry out is answered with `ok`. |
| Result of the condition | 2026-12-29, stated by the project owner: the condition of acceptance is met for what the test rig can show. Two elements of FR-DSK-004 stay open and do not hold the decision: the indicator of the network state, until the Session Agent exists, and the battery indicator, until hardware qualification. |

## 1. Context

kulea OS is published as one operating system with one default desktop profile ([KOS-ARC-01](../architecture/system.md), section 8). The profile determines the display path, the desktop environment, the session services, and the amount of integration work that the project owns. The project does not develop a desktop environment, a window manager, or a compositor (NG-2). It selects one from the official packages of the baseline release and configures it.

The original project drafts propose Xfce 4.20 on the X server of the base system as the default desktop of the first release, with a second, optional profile that ADR-0010 treats.

The decision is needed at gate G0, because the validation work of Phase 1 is carried out with one profile, and the toolkit, session, and accessibility decisions refer to it.

The facts that bear on the choice are recorded with their sources in [KOS-ARC-04](../architecture/desktop.md), section 2. No candidate was installed or run for that evaluation. The facts that determine the recommendation are:

1. **Packaged desktops.** The OpenBSD 8.0 package index contains meta-packages for Xfce 4.20, MATE 1.28, LXQt 2.4, GNOME 49, and KDE Plasma 6.7, and the compositor niri 26.04. The ports tree contains no port of Cinnamon or COSMIC ([S-MIR-80-PKG-AMD64], [S-PORTS-TREE]).
2. **Display path of the base system.** The X server is part of the base system as Xenocara. Wayland is provided through packages (PC-13).
3. **Xfce.** 4.20 is the current stable series, released on 2024-12-15. Pre-releases of 4.22 are scheduled for December 2026 and January 2027, and 4.22 stays on GTK 3. Upstream states the intention to "Keep X11 compatibility for the foreseeable future", keeps its X11 window manager X11-only, and develops a separate Wayland compositor that has preview releases and no OpenBSD port ([S-XFCE-RELEASES], [S-XFCE-WAYLAND-ROADMAP], [S-PORTS-TREE]). The OpenBSD port builds the mixer for `sndio(7)` and the screen locker with a password helper that uses BSD Authentication, and documents the session start from a session of `xenodm(1)` ([S-PORTS-XFCE]).
4. **Session actions of Xfce on OpenBSD.** The port documentation states that shutdown and restart work for members of the `_shutdown` group, and otherwise require ConsoleKit2, polkit, and the system message bus. It ties suspend from the session dialog to ConsoleKit2 and polkit. The power manager is a separate package outside the meta-package and requires the system message bus and the UPower daemon. The polkit package is a library dependency of the session manager ([S-PORTS-XFCE], [S-PORTS-SESSION]).
5. **GNOME and KDE Plasma.** Both upstream projects ended their X11 sessions: GNOME with release 50, KDE Plasma with release 6.8. The OpenBSD ports keep the last series with an X11 session, and the port files record that the later versions cannot be adopted in their present form ([S-GNOME-RELEASES], [S-KDE-ANNOUNCE], [S-PORTS-GNOME], [S-PORTS-KDE]).
6. **Wayland sessions on OpenBSD 8.0.** niri requires kernel mode setting with hardware acceleration. The project paper of 2026 on input handling lists device ownership as a current issue of Wayland sessions, and the base system changed its device access model for such sessions after the 8.0 release ([S-NIRI-WIKI], [S-OB-PAPERS-INPUT-2026], [S-SRC-LOGIN-WSCONS]). The port documentation of Xfce describes its Wayland support as initial, and upstream lists the screen locker, the keyboard layout plugin, and the key handling of the power manager among the components that are not ready on Wayland ([S-PORTS-XFCE], [S-XFCE-WAYLAND-ROADMAP]).
7. **Functions that no candidate provides.** No packaged desktop brings a graphical network configuration tool on OpenBSD ([S-PORTS-TREE]). These functions are kulea OS components with any profile.
8. **Separation inside a session.** In an X11 session, a client connected to the X server can read which keys are pressed ([S-MAN-XQUERYKEYMAP]). The niri documentation states that programs running without a sandbox are trusted, and that a program with access to the compositor socket can record the screen, emulate input, and read the clipboard ([S-NIRI-WIKI]).
9. **Resource use.** No measurement of any candidate on OpenBSD exists in the reviewed sources.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| O-1, UC-05, FR-DSK-001 to FR-DSK-015 | The profile provides the desktop workflows: sign-in, session menu, panel elements, audio control, display settings, keyboard layout, suspend, battery behavior, fallback session, and notifications. |
| NFR-SEC-009, FR-DSK-002, FR-SEC-003 | The session locks on request, after an idle period, and before suspend and hibernation. |
| FR-DSK-003, ADR-0008 | Lock, sign out, suspend, restart, and shut down are available to the local session user without administrator authentication. |
| NFR-CMP-001, NFR-CMP-004, NFR-CMP-005 | Base system files stay unmodified, official packages are installed as published, and the distribution layer is separable. |
| NG-2, NG-4, NG-6, ADR-0004 | No desktop software is developed, no third-party package is built by the project, and no editions are published. |
| AX-002, AX-006 to AX-008, ADR-0024 | The profile provides the accessibility interface, a screen reader, magnification, and keyboard assistance. |
| LN-004, LN-005, ADR-0025 | The profile provides keyboard layouts and the input method interface. |
| HW-003, HW-008, HW-015 | The profile operates on machines with a kernel mode setting driver and on the virtual reference machine, and takes part in suspend and resume. |
| NFR-PRF-002, NFR-PRF-004 | Memory and processor use of the default session are measured indicators with budgets approved by the project owner. |
| NFR-MNT-001, O-7, RC-1, DP-13 | The set of maintained parts is bounded, and a small team follows each OpenBSD release within the release alignment objective. |
| AR-7, AR-9 | Components of the distribution layer use a profile only through the profile interface contract. A component is added only by an accepted ADR. |
| PC-13 | The X server is part of the base system. Wayland compositors are packages. |

## 3. Alternatives considered

**A. Xfce 4.20 on X11.** The Xfce meta-package and individually named additional packages from the official packages, started by `xenodm(1)`, with a default configuration that the project supplies. This is the default proposed by the original drafts.

**B. MATE 1.28 on X11.** The MATE meta-package, started through ConsoleKit as its port documentation describes.

**C. LXQt on X11.** The LXQt meta-package with the Qt 6 libraries.

**D. GNOME on X11.** The GNOME meta-package with the GNOME display manager, which the port requires.

**E. KDE Plasma on X11.** The Plasma meta-package of the 6.7 series.

**F. A Wayland session as the default.** Either niri with a set of session programs that the project assembles, or the Xfce components on one of the Wayland compositors that the port documentation names.

**G. Cinnamon or COSMIC.** A desktop for which the project would create and maintain the OpenBSD ports.

**H. No default profile.** The Installer offers several desktops, and the user chooses.

Doing nothing is not an alternative. Without a default profile there is no object for the validation tasks of Phase 1 and no session for the kulea OS components.

## 4. Technical and security evaluation

**Alternative A.** Every program of the session is an official package of the baseline release, and the display path depends only on the base system. The port documentation describes the configuration that the profile uses: a session started from `xenodm(1)`, audio through `sndio(7)`, and password verification of the screen locker through BSD Authentication (fact 3). The upstream series, the packaged version, and the port documentation agree. The limits are stated in facts 4 and 8. The session actions for suspend depend on ConsoleKit2 and polkit unless the project supplies them through the Privileged Helper, and the polkit package with two set-user-ID root programs is installed in either case. The programs of an X11 session are not separated from each other. The run-time behavior of the integrated session has not been observed and is the subject of VT-013 and VT-015.

**Alternative B.** MATE is packaged and starts from `xenodm(1)`. ConsoleKit and the system message bus are fixed parts of its session according to the port documentation, so the design without session tracking that alternative A permits is not available. The three latest stable series were released in February 2020, August 2021, and February 2024 ([S-MATE-SITE], [S-PORTS-MATE]). Its accessibility and localization on OpenBSD were not assessed. No verified fact excludes MATE. It is the first recorded alternative if a fact about Xfce changes.

**Alternative C.** LXQt is packaged, and its ports tree version is the current upstream release. It uses Qt 6, while the kulea OS components use GTK 4 (ADR-0007). The default session would load two toolkit stacks, and text scaling, themes, and the accessibility interface would have to be configured and tested for both. The upstream release notes of 2.5.0 record that a KDE library on which its monitor settings depend ended its X11 support ([S-LXQT-RELEASES]). Its accessibility and localization on OpenBSD were not assessed. LXQt is the second recorded alternative.

**Alternatives D and E.** Both packaged desktops are the last upstream series with an X11 session (fact 5). A default profile built on either would rest on a version that its upstream no longer develops on the display path in use. GNOME in addition requires its own display manager, which authenticates through OpenPAM, and the port holds that display manager and the session manager at earlier versions ([S-PORTS-GNOME], [S-PORTS-DISPLAY-MANAGERS]). The Plasma screen locker depends on OpenPAM, and the port documentation lists the network applet as not ported ([S-PORTS-KDE], [S-PORTS-DISPLAY-MANAGERS]).

**Alternative F.** A Wayland session requires kernel mode setting with hardware acceleration for niri and is therefore not available on platforms whose display is a firmware frame buffer, which [KOS-REQ-03](../requirements/hardware.md), section 3, lists in Tier 3. The project paper lists the ownership of the input devices as an open issue of such sessions, and the mechanism that addresses it entered the base system after the 8.0 release (fact 6). niri is a compositor: panel, notifications, portals, idle handling, and the login path are separate programs that the port does not depend on, and the port documentation describes the start from a text console (KOS-ARC-04, section 8). The Xfce components on a Wayland compositor lack the screen locker and the keyboard layout plugin according to upstream (fact 6). The reviewed sources do not establish that a Wayland session would give kulea OS a boundary between the programs of one session (fact 8). This alternative does not meet FR-DSK-001, FR-DSK-002, and FR-DSK-007 on the baseline release without integration work whose result is not yet known. ADR-0010 treats it as a later, optional profile.

**Alternative G.** Neither desktop has a port. The project would become the maintainer of at least ten ports for Cinnamon, or of ports for about 30 component repositories for COSMIC, and the publisher of their packages (KOS-ARC-04, section 2.7). ADR-0004 and ADR-0005 exclude this. Both upstream designs assume PAM, and COSMIC assumes Wayland with further Linux-specific services ([S-CINNAMON-REPO], [S-COSMIC-REPO]).

**Alternative H.** Every offered desktop needs its own session configuration, its own validation of the session services, and its own accessibility and localization evaluation. The workflows of the product then differ between installations, which DP-4 excludes, and the product approaches a set of editions (NG-6).

**Session power design.** Two variants are specified for alternative A in KOS-ARC-04, section 5.1. In the first, session actions do not depend on ConsoleKit2 and polkit: shutdown and restart are authorized by membership in `_shutdown`, suspend and hibernation by the operation catalog of the Privileged Helper (OP-05), and the session is locked by hook scripts of `apmd(8)`. In the second, the session is started under ConsoleKit, and polkit authorizes the power actions of Xfce. In the first variant the authorization lies in two mechanisms that the project specifies and tests, and it is the same for every profile. In the second it lies in the rules that the official packages ship. The source of the base system shows that every suspend path passes through `apmd(8)` and its hook scripts when `apmd(8)` runs ([S-MAN-ACPIBTN], [S-SRC-APMD]). Whether the Xfce session presents and performs its actions in the first variant is not stated by any source and is examined by VT-013.

**Security summary for alternative A.**

1. Sign-in and unlocking use BSD Authentication without a PAM layer (ADR-0011).
2. The profile adds privileged code that the project does not write: two set-user-ID root programs of polkit, the launch helper of the message bus, and the daemons of UPower, ConsoleKit2, and polkit that the system message bus starts on demand ([S-PORTS-SESSION]). The system message bus is part of the default service set because the power manager requires it. This is recorded in [KOS-SEC-03](../security/privilege-trust.md), section 2.3.
3. The programs of one session can observe each other's keyboard input (fact 8). A password that a user types in a session, including the password for an administrative operation, is exposed to hostile software that already runs in that session. The threat model records this residual risk, and the confinement of the default browser limits the software to which it applies (FR-APP-004).
4. In the first power variant, membership in `_shutdown` permits `shutdown(8)` from every context in which the account runs commands ([S-MAN-SHUTDOWN]).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The display server, the display manager, the audio system, and the power daemon are those of the base system. The desktop is the official package. |
| DP-2 Reuse before authoring | The project authors session scripts, default settings, two lock scripts, and hook scripts. It authors no desktop program. The lock request receiver is a program of the base system. |
| DP-3 Fewer parts | One profile, one display path, one toolkit family in the session. The extended Xfce meta-package is not installed. |
| DP-4 One clear workflow for each task | Each desktop task has one place: the Xfce settings for session matters and Settings for system matters (KOS-ARC-01, section 5.4). |
| DP-5 Safe defaults, explicit changes | The session locks after 10 minutes and before suspend. Turning the idle lock off is a confirmed action (DA-09). |
| DP-6 Least privilege | The preferred power variant needs no additional privileged path for session actions. The privileged content of the dependencies is listed and not hidden. |
| DP-8 Fail safe, stay recoverable | A session that does not start returns to the sign-in screen, and a fallback session with a terminal is selectable there (FR-DSK-010). |
| DP-10 Evidence before claims | No session function is described as supported before VT-013 and VT-015 are complete. No resource figure is stated. |
| DP-11 Accessibility and localization from the start | The profile is evaluated against AX-006 to AX-008 and LN-005 in Phase 1 (VT-018, VT-019). |
| DP-13 Sustainable pace with upstream | The profile uses the Xfce version of each baseline release. The project carries no patch against it. |

## 5. Maintenance implications

**Alternative A.** The project maintains the profile package with the session start file, the default settings, the lock command, and the lock configuration command, and, in the default configuration package, the display manager configuration and the hook scripts (KOS-ARC-04, sections 3 to 5 and 9). At each baseline adoption the profile is tested again with VT-013 and VT-015 as regression suites, the default configuration files of `xenodm(1)` are compared with those of the previous baseline (entry UI-21 of [KOS-ARC-02](../architecture/openbsd-integration.md), section 7), and the candidate table of KOS-ARC-04, section 2, is reviewed (RSK-04 in [KOS-PMG-03](../project/risks.md)). A new Xfce series reaches the product when OpenBSD packages it in a release. The default settings are then checked against the new series. The listing of updated stable packages for OpenBSD 8.0 dated 2026-12-04 contains no Xfce package. It contains dependencies of the profile, among them polkit, GLib, and HarfBuzz, so that the profile changes between releases through its dependencies ([S-MIR-STABLE-80]).

**Alternatives B and C.** The same items as alternative A. LXQt adds a second toolkit stack to every accessibility and localization test.

**Alternatives D and E.** In addition to the items of alternative A, the project would depend at each baseline on the outcome of the OpenBSD porting work for upstream versions without an X11 session.

**Alternative F.** In addition to the items of alternative A, the project would own the integration set of KOS-ARC-04, section 8.2, and its re-validation at each baseline adoption.

**Alternative G.** The project would maintain ports and publish packages of third-party software for every release series, which ADR-0004 and ADR-0005 exclude.

**Alternative H.** The items of alternative A are multiplied by the number of offered desktops.

## 6. Selected approach

**Decision:** Xfce 4.20 on X11 from official packages, with default configuration supplied by the project.

The rules of the decision are:

1. **Composition.** The default profile consists of the Xfce base meta-package, the individually named packages of KOS-ARC-04, section 3.2, and the selections of ADR-0024, ADR-0025, ADR-0030, and ADR-0031. The power manager is named explicitly, because it is part of no Xfce meta-package. The extended meta-package is not a dependency.
2. **Version.** The profile uses the Xfce version that the baseline release packages: 4.20 for OpenBSD 8.0. A later series is adopted with the baseline release that packages it.
3. **Display path.** The session is an X11 session on the X server of the base system, started by `xenodm(1)` (ADR-0011). The first general release contains no Wayland session.
4. **Unmodified packages.** The default configuration is delivered in a directory of the profile package that precedes `/etc/xdg` in the configuration search path of the session. No file of an official package is replaced or edited (NFR-CMP-004).
5. **Session power design.** The preferred design is the first variant of section 4: `_shutdown` membership, operation OP-05, and the hook scripts of `apmd(8)`. It is adopted when VT-013 shows, in a session without ConsoleKit session tracking, that shut down and restart operate from the session menu, that the suspend and hibernate entries of the profile operate through OP-05, and that the session is locked on resume on every suspend path. If the session actions of Xfce cannot be provided in this way, ConsoleKit2 and polkit are used for the session actions only, and the hook scripts remain. A suspend path on which VT-013 does not show the session locked on resume is disabled in the default configuration (NFR-SEC-009). The result is recorded in the header of this ADR and in ADR-0008 before gate G1.
6. **Services.** `apmd(8)` and the system message bus are part of the default service set of the profile ([KOS-ARC-07](../architecture/network-services.md), section 2).
7. **One profile.** The Installer installs the default profile and offers no choice of desktop (NG-6). A further profile is the subject of ADR-0010.
8. **Recorded alternatives.** MATE and LXQt remain the recorded alternatives. Their evaluation is completed only if a review trigger of rule 9 occurs.
9. **Review triggers.** This ADR is reopened if Xfce or a required session component is removed from the OpenBSD ports tree, if upstream ends the X11 session of the series that OpenBSD packages, if the X server leaves the base system, or if VT-013 or VT-015 shows that a requirement of section 2 with the keyword MUST cannot be met.

Acceptance at gate G0 selects the profile with which Phase 1 is carried out and carries the condition that VT-015 confirms the integration.

## 7. Consequences

1. The Phase 1 validation tasks for the session, the toolkit, accessibility, and localization are carried out on Xfce 4.20 with X11 (VT-013, VT-015, VT-017, VT-018, VT-019).
2. The project specifies and maintains the profile package and its scripts. This is distribution integration, not desktop development.
3. The network page of Settings and the network status item are developed as kulea OS components (BL-029 and BL-030 in [KOS-PMG-04](../project/backlog.md)).
4. The system message bus runs in the default configuration, and the polkit and ConsoleKit2 packages are installed, in both power variants. The privileged content of these packages is part of the installed system and is listed in KOS-SEC-03, section 2.3.
5. The programs of a session are not separated from each other on X11. The limitation is published in the user guide and in the threat model.
6. The default session is not available as a Wayland session. A user who requires one waits for the profile of ADR-0010 or installs a compositor from the official packages without support by the project.
7. The product depends on the continued packaging of Xfce by OpenBSD and on the X11 commitment of the Xfce project (DEP-10 and DEP-06 in KOS-PMG-03). The profile interface contract limits the cost of a replacement to the profile package and its validation.
8. No statement about the memory or processor use of the default session is published before the measurements of VT-015 and VT-041 exist.

## 8. Verification requirements

1. VT-015 MUST show a session started by `xenodm(1)` through the kulea configuration, with the panel elements of FR-DSK-004, notifications with their log, the power manager, the mixer, and the screen locker in operation, and with the default settings read from the directory of the profile.
2. VT-015 MUST record the memory in use after sign-in and the processor time of an idle session on the virtual reference machine, and the list of processes and system services that a default session starts.
3. VT-013 MUST record, for each suspend path (session menu, lid, power button configured for suspend, `zzz(8)`, the idle suspend setting of the power manager, and the automatic action at the critical battery level), whether the session is locked on resume, in a configuration without ConsoleKit session tracking and in a configuration with it, and MUST include a run with the lock request receiver stopped.
4. VT-013 MUST record whether shut down and restart operate from the session menu for a member of `_shutdown` without ConsoleKit session tracking.
5. The package conformance suite MUST confirm for every release that each installed file of an official package of the profile is identical to the packaged file (NFR-CMP-004).
6. The acceptance tests of the group AT-DSK MUST pass on the virtual reference machine and on every Tier 1 reference machine before a general release ([KOS-REQ-05](../requirements/acceptance.md)).
7. The facts of section 1 that were taken from the development trees MUST be confirmed against the OpenBSD 8.0 release (VT-039).
8. The review of the candidate table at each baseline adoption SHOULD record the sources examined and the date.

A result of VT-013 or VT-015 that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-XFCE-RELEASES], [S-XFCE-WAYLAND-ROADMAP], [S-PORTS-XFCE], [S-PORTS-SESSION], [S-PORTS-TREE]
- [S-MATE-SITE], [S-PORTS-MATE], [S-LXQT-RELEASES], [S-PORTS-LXQT], [S-GNOME-RELEASES], [S-PORTS-GNOME], [S-KDE-ANNOUNCE], [S-PORTS-KDE], [S-CINNAMON-REPO], [S-COSMIC-REPO]
- [S-NIRI-WIKI], [S-OB-PAPERS-INPUT-2026], [S-SRC-LOGIN-WSCONS], [S-PORTS-DISPLAY-MANAGERS]
- [S-MAN-XQUERYKEYMAP], [S-MAN-SHUTDOWN], [S-MAN-ACPIBTN], [S-SRC-APMD]
- [S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80]
- [KOS-ARC-04](../architecture/desktop.md), sections 2 to 5 and 9; [KOS-ARC-01](../architecture/system.md), section 8
- [KOS-SEC-03](../security/privilege-trust.md), sections 2.3, 4, and 6; [KOS-ARC-02](../architecture/openbsd-integration.md), sections 6 and 7
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-013, VT-015, VT-039, VT-041); [KOS-PMG-03](../project/risks.md) (RSK-04, DEP-06, DEP-10)
- ADR-0004 (package sources), ADR-0007 (toolkit), ADR-0008 (privilege elevation), ADR-0010 (alternative profile), ADR-0011 (display manager), ADR-0016 (audio), ADR-0024 (accessibility), ADR-0025 (localization), ADR-0030 (applications), ADR-0031 (removable media)

<!-- source-links -->
[S-CINNAMON-REPO]: ../reference/sources.md#s-cinnamon-repo
[S-COSMIC-REPO]: ../reference/sources.md#s-cosmic-repo
[S-GNOME-RELEASES]: ../reference/sources.md#s-gnome-releases
[S-KDE-ANNOUNCE]: ../reference/sources.md#s-kde-announce
[S-LXQT-RELEASES]: ../reference/sources.md#s-lxqt-releases
[S-MAN-ACPIBTN]: ../reference/sources.md#s-man-acpibtn
[S-MAN-SHUTDOWN]: ../reference/sources.md#s-man-shutdown
[S-MAN-XQUERYKEYMAP]: ../reference/sources.md#s-man-xquerykeymap
[S-MATE-SITE]: ../reference/sources.md#s-mate-site
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-OB-PAPERS-INPUT-2026]: ../reference/sources.md#s-ob-papers-input-2026
[S-PORTS-DISPLAY-MANAGERS]: ../reference/sources.md#s-ports-display-managers
[S-PORTS-GNOME]: ../reference/sources.md#s-ports-gnome
[S-PORTS-KDE]: ../reference/sources.md#s-ports-kde
[S-PORTS-LXQT]: ../reference/sources.md#s-ports-lxqt
[S-PORTS-MATE]: ../reference/sources.md#s-ports-mate
[S-PORTS-SESSION]: ../reference/sources.md#s-ports-session
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
[S-SRC-APMD]: ../reference/sources.md#s-src-apmd
[S-SRC-LOGIN-WSCONS]: ../reference/sources.md#s-src-login-wscons
[S-XFCE-RELEASES]: ../reference/sources.md#s-xfce-releases
[S-XFCE-WAYLAND-ROADMAP]: ../reference/sources.md#s-xfce-wayland-roadmap
